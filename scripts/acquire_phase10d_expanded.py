"""Bounded acquisition of the five smallest remaining official v1 flow tables."""

import json
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path
from urllib.request import Request, urlopen

from scripts.audit_phase10d_iot23_flows import ROOT_URL, sha

FILES = {60: 467559811, 48: 531738215, 49: 853630635, 9: 993459767, 35: 1340179107}
BUDGET = 6_000_000_000
INDEX_ALLOWANCE = 12_000_000_000
RESERVE = 8_000_000_000


def acquire(directory):
    directory.mkdir(exist_ok=True)
    free = shutil.disk_usage(directory).free
    required = 2 * sum(FILES.values()) + INDEX_ALLOWANCE + RESERVE
    if free < required:
        raise ValueError(f"Free bytes {free} below required {required}")
    plan = []
    for number, size in FILES.items():
        scenario = f"CTU-IoT-Malware-Capture-{number}-1"
        url = f"{ROOT_URL}{scenario}/bro/conn.log.labeled"
        with urlopen(Request(url, method="HEAD"), timeout=30) as response:
            if response.geturl() != url or int(response.headers["Content-Length"]) != size:
                raise ValueError(f"Unexpected HEAD for {scenario}")
        plan.append((scenario, size, url))
    print(f"Free bytes {free}; acquisition {sum(FILES.values())}; reserved {RESERVE}", flush=True)
    started = time.perf_counter()
    chunk_size = 8 * 1024**2

    def paths_for(scenario):
        file = directory / f"{scenario}.conn.log.labeled"
        return file, file.with_suffix(".partial")

    jobs = []
    for scenario, size, url in plan:
        file, partial = paths_for(scenario)
        if file.exists():
            if file.stat().st_size != size:
                raise ValueError(f"Existing file has unexpected size: {scenario}")
            jobs.append([])
            continue
        prefix = partial.stat().st_size if partial.exists() else 0
        if prefix > size:
            raise ValueError(f"Unexpected partial file length for {scenario}")
        jobs.append([(scenario, size, url, start, min(start + chunk_size, size) - 1)
                     for start in range(prefix, size, chunk_size)])

    def piece_path(scenario, start):
        return directory / f"{scenario}.range-{start}"

    def fetch(job):
        scenario, size, url, start, end = job
        piece = piece_path(scenario, start)
        saved = piece.stat().st_size if piece.exists() else 0
        offset = start + saved
        if offset > end + 1:
            raise ValueError(f"Invalid saved range for {scenario}")
        if offset == end + 1:
            return 0
        request = Request(url, headers={"Range": f"bytes={offset}-{end}"})
        with urlopen(request, timeout=35) as response:
            if (response.geturl() != url or response.status != 206
                    or response.headers.get("Content-Range") != f"bytes {offset}-{end}/{size}"):
                raise ValueError(f"Unexpected range for {scenario}")
            with piece.open("ab") as stream:
                while block := response.read(1024**2):
                    offset += len(block)
                    if offset > end + 1:
                        raise ValueError("Transfer exceeded authorized range")
                    stream.write(block)
        if offset != end + 1:
            raise ValueError(f"Incomplete range for {scenario}")
        return offset - start - saved

    def retry(job):
        for attempt in range(3):
            try:
                return fetch(job)
            except OSError:
                if attempt == 2:
                    raise
        raise RuntimeError("Range retry exhausted")

    round_robin = [job for group in zip_longest(*jobs) for job in group if job is not None]
    with ThreadPoolExecutor(max_workers=16) as pool:
        transferred = 0
        for count, received in enumerate(pool.map(retry, round_robin), 1):
            transferred += received
            if count % 20 == 0:
                print(f"Verified {count}/{len(round_robin)} remaining ranges", flush=True)

    report = {}
    for (scenario, size, url), pieces in zip(plan, jobs, strict=True):
        file, partial = paths_for(scenario)
        if not file.exists():
            with partial.open("ab") as stream:
                for _, _, _, start, end in pieces:
                    piece = piece_path(scenario, start)
                    if piece.stat().st_size != end - start + 1:
                        raise ValueError(f"Incomplete range for {scenario}")
                    with piece.open("rb") as incoming:
                        shutil.copyfileobj(incoming, stream, 1024**2)
            if partial.stat().st_size != size:
                raise ValueError(f"Incomplete flow table for {scenario}")
            partial.replace(file)
        readme_url = f"{ROOT_URL}{scenario}/README.md"
        readme = directory / f"{scenario}.README.md"
        if not readme.exists():
            with urlopen(readme_url, timeout=30) as response:
                content = response.read(65537)
            if not 0 < len(content) <= 65536:
                raise ValueError(f"Unexpected README size for {scenario}")
            with readme.open("xb") as stream:
                stream.write(content)
        report[scenario] = {
            "size": size, "url": url, "sha256": sha(file), "readme_url": readme_url,
            "readme_bytes": readme.stat().st_size, "readme_sha256": sha(readme),
        }
        print(f"Acquired and hashed {scenario}: {size} bytes", flush=True)
    return {
        "release": "1.0.0", "doi": "10.5281/zenodo.4743746", "license": "CC BY 4.0",
        "free_start_bytes": free, "free_end_bytes": shutil.disk_usage(directory).free,
        "planning_required_bytes": required, "reserve_bytes": RESERVE, "index_allowance_bytes": INDEX_ALLOWANCE,
        "authorized_flow_bytes": BUDGET, "planned_flow_bytes": sum(FILES.values()),
        "flow_bytes_transferred_this_run": transferred, "seconds": time.perf_counter() - started,
        "captures": report,
    }


if __name__ == "__main__":
    destination = Path(sys.argv[2])
    if destination.exists():
        raise FileExistsError(destination)
    record = acquire(Path(sys.argv[1]))
    with destination.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
        stream.write("\n")
