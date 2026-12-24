"""Run frozen original-flow diagnostics in bounded Windows job processes."""

import ctypes
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts/phase6_final/original_flow_diagnostics.json"
PROTOCOL = ROOT / "docs/phase6_original_flow_protocol_v1.md"
MEMORY_LIMIT = 4 * 1024**3
WALL_LIMIT = 120
SEEDS = (42, 43, 42)


class BasicLimits(ctypes.Structure):
    _fields_ = [
        ("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64),
        ("flags", wintypes.DWORD), ("min_working_set", ctypes.c_size_t),
        ("max_working_set", ctypes.c_size_t), ("active_processes", wintypes.DWORD),
        ("affinity", ctypes.c_size_t), ("priority", wintypes.DWORD),
        ("scheduling", wintypes.DWORD),
    ]


class ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("basic", BasicLimits), ("io", ctypes.c_uint64 * 6),
        ("process_memory", ctypes.c_size_t), ("job_memory", ctypes.c_size_t),
        ("peak_process", ctypes.c_size_t), ("peak_job", ctypes.c_size_t),
    ]


class ProcessMemory(ctypes.Structure):
    _fields_ = [
        ("size", wintypes.DWORD), ("faults", wintypes.DWORD),
        ("peak_working_set", ctypes.c_size_t), ("other", ctypes.c_size_t * 7),
    ]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def guarded_worker(method):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    job = kernel.CreateJobObjectW(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    handle = wintypes.HANDLE(job)
    process = None
    try:
        limits = ExtendedLimits()
        # JOB_OBJECT_LIMIT_JOB_MEMORY | JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        limits.basic.flags = 0x200 | 0x2000
        limits.job_memory = MEMORY_LIMIT
        if not kernel.SetInformationJobObject(handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
            raise ctypes.WinError(ctypes.get_last_error())
        with tempfile.TemporaryFile(mode="w+b") as output:
            started = time.perf_counter()
            process = subprocess.Popen(
                [sys.executable, "-B", __file__, "--worker", method],
                stdin=subprocess.PIPE, stdout=output, cwd=ROOT,
            )
            process_handle = wintypes.HANDLE(int(process._handle))
            if not kernel.AssignProcessToJobObject(handle, process_handle):
                raise ctypes.WinError(ctypes.get_last_error())
            # The worker waits here before importing numerical libraries.
            process.stdin.write(b"guarded\n")
            process.stdin.close()
            peak = 0
            while process.poll() is None:
                if time.perf_counter() - started >= WALL_LIMIT:
                    raise TimeoutError(f"{method} exceeded its wall limit")
                counters = ProcessMemory()
                counters.size = ctypes.sizeof(counters)
                if not psapi.GetProcessMemoryInfo(
                    process_handle, ctypes.byref(counters), counters.size
                ):
                    if process.poll() is None:
                        raise ctypes.WinError(ctypes.get_last_error())
                    break
                peak = max(peak, counters.peak_working_set)
                if peak >= MEMORY_LIMIT:
                    raise MemoryError(f"{method} exceeded its working-set ceiling")
                time.sleep(0.02)
            if process.wait() != 0:
                raise RuntimeError(f"{method} worker exited with {process.returncode}")
            output.seek(0)
            result = json.load(output)
            result["wall_seconds_including_imports"] = time.perf_counter() - started
            result["peak_working_set_bytes"] = max(peak, result["worker_peak_bytes"])
            if result["peak_working_set_bytes"] >= MEMORY_LIMIT:
                raise MemoryError(f"{method} exceeded its working-set ceiling")
            return result
    finally:
        kernel.CloseHandle(handle)
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()


def worker(method):
    if sys.stdin.readline().strip() != "guarded":
        raise RuntimeError("Worker requires an active resource guard")
    from phase6_original_flow_worker import evaluate

    print(json.dumps(evaluate(method), allow_nan=False))


def main():
    if os.name != "nt":
        raise RuntimeError("The benchmark resource guard requires Windows")
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    results = {method: guarded_worker(method) for method in ("shap", "lime")}
    assert results["shap"]["registry"] == results["lime"]["registry"]
    manifest = {
        "protocol_sha256": sha(PROTOCOL),
        "source_sha256": {name: sha(ROOT / "scripts" / name) for name in (
            Path(__file__).name, "phase6_original_flow_worker.py",
            "benchmark_phase6_original_flow.py",
        )},
        "limits": {"wall_seconds_per_worker": WALL_LIMIT, "memory_bytes": MEMORY_LIMIT},
        "methods": results,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--worker" and sys.argv[2] in ("shap", "lime"):
        worker(sys.argv[2])
    else:
        main()
