"""Execute the frozen Phase 8 qualification once with the bounded guard."""

import json

from .phase8_guard import run_worker
from .phase8_model import ROOT


def main():
    output = ROOT / "artifacts/phase8_final/qualification.json"
    if output.exists():
        raise FileExistsError(output)
    result = run_worker({"operation": "qualification"}, seconds=120, memory=4 * 1024**3)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in (
        "parity", "methods", "wall_seconds", "peak_working_set_bytes",
    )}, indent=2))


if __name__ == "__main__":
    main()
