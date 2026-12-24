"""Read-only, checksum-bound evidence access."""

import csv
import hashlib
import io
import json
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 8 * 1024 * 1024


class EvidenceUnavailable(Exception):
    def __init__(self, state):
        self.state = state


class Artifact(BaseModel):
    path: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    dataset: str
    model: str
    experiment: str
    source_commit: str
    evidence: str
    fields: list[str]
    limitation: str


class ArtifactStatus(BaseModel):
    id: str
    sha256: str
    dataset: str
    model: str
    experiment: str
    source_commit: str
    evidence: str
    fields: list[str]
    limitation: str
    state: Literal["verified", "missing", "integrity-failed"]


class Partition(BaseModel):
    rows: int
    sha256: str
    categories: dict[str, int]


class Dataset(BaseModel):
    id: str
    name: str
    partitions: dict[str, Partition]
    features: list[str]
    limitation: str
    evidence: str


class ModelRecord(BaseModel):
    dataset: str
    family: str
    checkpoint: str
    sha256: str
    calibration: str
    evidence: str


class Catalog(BaseModel):
    version: int
    datasets: list[Dataset]
    models: list[ModelRecord]
    artifacts: dict[str, ArtifactStatus]


class Registry:
    def __init__(self, root=ROOT):
        self.root = root.resolve()
        document = json.loads((self.root / "application/catalog.json").read_text(encoding="utf-8"))
        self.version = document["version"]
        self.datasets = [Dataset.model_validate(item) for item in document["datasets"]]
        self.models = [ModelRecord.model_validate(item) for item in document["models"]]
        self.artifacts = {
            key: Artifact.model_validate(item) for key, item in document["artifacts"].items()
        }

    def read(self, key):
        item = self.artifacts[key]
        path = (self.root / item.path).resolve()
        if not path.is_relative_to(self.root / "artifacts"):
            raise EvidenceUnavailable("integrity-failed")
        try:
            info = path.stat()
            if info.st_size > MAX_BYTES or not path.is_file():
                raise EvidenceUnavailable("integrity-failed")
            return verified_bytes(path, item.sha256, info.st_mtime_ns, info.st_ctime_ns, info.st_size)
        except FileNotFoundError as exc:
            raise EvidenceUnavailable("missing") from exc
        except OSError as exc:
            raise EvidenceUnavailable("integrity-failed") from exc

    def status(self, key):
        state = "verified"
        try:
            self.read(key)
        except EvidenceUnavailable as exc:
            state = exc.state
        return ArtifactStatus(
            id=key, state=state, **self.artifacts[key].model_dump(exclude={"path"}),
        )

    def json(self, key):
        return json.loads(self.read(key))

    def csv(self, key):
        return list(csv.DictReader(io.StringIO(self.read(key).decode("utf-8-sig"))))


@lru_cache(maxsize=10)
def verified_bytes(path, expected, modified, changed, size):
    with path.open("rb") as stream:
        content = stream.read(MAX_BYTES + 1)
    if len(content) != size or hashlib.sha256(content).hexdigest() != expected:
        raise EvidenceUnavailable("integrity-failed")
    return content
