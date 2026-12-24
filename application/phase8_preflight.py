"""Report local evidence availability without loading trained weights."""

from .evidence import ROOT, Registry
from .phase8_api import Execution


def main():
    registry = Registry()
    print("Evidence:", ", ".join(f"{key}={registry.status(key).state}" for key in registry.artifacts))
    execution = Execution(ROOT)
    try:
        print("Local prediction:", execution.model_state()[0])
    finally:
        execution.close()


if __name__ == "__main__":
    main()
