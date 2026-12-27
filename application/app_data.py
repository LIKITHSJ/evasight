"""Check or copy the data and model files the application needs, always by SHA-256.

    python -m application.app_data check
    python -m application.app_data list
    python -m application.app_data copy FOLDER   from another Evasight folder or a backup
    python -m application.app_data backup FOLDER to a new or existing backup folder
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

from .phase8_model import INPUTS, ROOT
from .phase10e_models import load_release


def required():
    files = dict(INPUTS.values())
    catalog = json.loads((ROOT / "application/catalog.json").read_text(encoding="utf-8"))
    files.update({item["path"]: item["sha256"] for item in catalog["artifacts"].values()})
    for model in load_release(ROOT)["models"]:
        files.update(dict(model["files"].values()))
    return files


def state(path, expected):
    if not path.is_file():
        return "missing"
    with path.open("rb") as stream:
        return "ok" if hashlib.file_digest(stream, "sha256").hexdigest() == expected else "different"


def transfer(source, target):
    """Copy what is missing. A different file already in place is reported, never overwritten."""
    problems = []
    for name, expected in required().items():
        found = state(target / name, expected)
        if found == "missing":
            found = state(source / name, expected)
            if found == "ok":
                partial = target / f"{name}.partial"
                partial.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / name, partial)
                found = state(partial, expected)
                if found == "ok":
                    partial.replace(target / name)
            else:
                found = f"{found} in {source}"
        elif found == "different":
            found = f"different in {target}, not overwritten"
        if found != "ok":
            problems.append(f"{name}: {found}")
    return problems


def main(arguments):
    if arguments == ["list"]:
        print("\n".join(required()))
        return
    if arguments == ["check"]:
        problems = [f"{name}: {found}" for name, expected in required().items()
                    if (found := state(ROOT / name, expected)) != "ok"]
    elif len(arguments) == 2 and arguments[0] in {"copy", "backup"}:
        folder = Path(arguments[1]).resolve()
        source, target = (folder, ROOT) if arguments[0] == "copy" else (ROOT, folder)
        if source == target or not source.is_dir():
            raise SystemExit("Give another existing Evasight or backup folder.")
        problems = transfer(source, target)
    else:
        raise SystemExit(__doc__)
    if problems:
        raise SystemExit("\n".join(["Problem files:", *problems]))
    print(f"All {len(required())} application files verified.")


if __name__ == "__main__":
    main(sys.argv[1:])
