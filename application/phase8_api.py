"""Local bounded inference service for previously verified original positions."""

import importlib.metadata
import json
import logging
import os
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationError,
    field_validator,
)

from .phase8_guard import Cancelled, run_worker
from .phase8_model import INPUTS, MODEL_ID, ROOT
from .phase10b_release import qualified_shap
from .phase10c_release import qualified_lime
from .phase10e_models import load_release, shap_state
from .phase10e_models import model_state as released_state

logger = logging.getLogger("evasight.execution")
Operation = Literal["predict", "shap", "lime"]
Runnable = Literal["cic2017-full-mlp", "cic2017-xgb-study", "cic2018-xgb-study", "unsw-xgb-study"]
State = Literal["qualified", "partially qualified", "incompatible", "missing evidence", "disabled", "experimental"]
JobState = Literal["running", "cancelling", "cancelled", "failed", "timed-out", "complete"]
TestPosition = Annotated[int, Field(strict=True, ge=0, lt=274132)]


class Original(BaseModel):
    model_config = ConfigDict(strict=True)
    position: TestPosition
    category: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    label: Literal[0, 1]

    @field_validator("label", mode="before")
    @classmethod
    def validate_label(cls, value):
        if type(value) is not int:
            raise ValueError("Label must be an integer")
        return value


class Row(Original):
    position: Annotated[int, Field(strict=True, ge=0)]


class ModelCapability(BaseModel):
    id: str
    dataset: str
    label: str
    state: State
    reason: str
    methods: dict[Operation, State]
    warning: str | None = None


class Capabilities(BaseModel):
    models: list[ModelCapability]
    methods: dict[str, State]
    max_jobs: int = 1
    job_timeout_seconds: int = 30


class Browse(BaseModel):
    rows: list[Row]
    total: int


class Submission(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    model: Runnable
    position: Annotated[int, Field(strict=True, ge=0, lt=1210959)]
    operation: Operation


class Job(BaseModel):
    id: UUID
    status: JobState
    result: dict | None = None
    detail: str | None = None


class Execution:
    def __init__(self, root, worker=run_worker):
        self.root = root.resolve()
        file = self.root / "application/phase8_qualification.json"
        self.release = json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}
        self.study = load_release(self.root)
        self.worker = worker
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="evasight-worker")
        self.lock = threading.Lock()
        self.active = None
        self.cancel = None
        self.jobs = {}

    def model_state(self, operation="predict"):
        if not self.release:
            return "missing evidence", "Qualification record unavailable"
        needed = ["model", "scaler", "test"]
        if operation != "predict":
            needed.append("train")
        if any(not (self.root / INPUTS[key][0]).is_file() for key in needed):
            return "missing evidence", "Required local model, split or preprocessor is missing"
        if self.root != ROOT or os.name != "nt":
            return "disabled", "Windows worker guard and canonical repository are required"
        names = ("torch", "numpy", "pandas", "pyarrow", "scikit-learn")
        names += (operation,) if operation != "predict" else ()
        try:
            if any(importlib.metadata.version(name) != self.release["packages"][name] for name in names):
                return "incompatible", "Installed ML packages differ from the qualification environment"
        except importlib.metadata.PackageNotFoundError:
            return "missing evidence", "Required ML package is missing"
        if operation == "shap":
            try:
                qualified_shap(self.root)
            except FileNotFoundError:
                return "missing evidence", "Phase 10B SHAP qualification evidence is unavailable"
            except (OSError, ValueError):
                return "disabled", "Phase 10B SHAP qualification evidence failed verification"
            return "qualified", "Phase 10B permutation SHAP on raw probability passed all frozen gates"
        if operation == "lime":
            try:
                qualified_lime(self.root)
            except FileNotFoundError:
                return "missing evidence", "Phase 10C LIME qualification evidence is unavailable"
            except (OSError, ValueError):
                return "disabled", "Phase 10C LIME qualification evidence failed verification"
            return "qualified", "Phase 10C anchor-weighted empirical LIME passed all frozen gates"
        return "qualified", "32 checksum-bound reference cases passed raw and calibrated parity"

    def study_model(self, model_id):
        return next((item for item in self.study.get("models", []) if item["id"] == model_id), None)

    def state_of(self, model_id, operation="predict"):
        if model_id == MODEL_ID:
            return self.model_state(operation)
        if operation == "lime":
            return "disabled", "LIME is not qualified for this model"
        model = self.study_model(model_id)
        if model is None:
            return "missing evidence", "Phase 10E release record unavailable"
        check = shap_state if operation == "shap" else released_state
        return check(self.root, self.study, model)

    def observations(self, model_id):
        source = self.release if model_id == MODEL_ID else self.study_model(model_id)
        return source["observations"]

    def capabilities(self):
        methods = {method: self.model_state(method)[0] for method in ("predict", "shap", "lime")}
        state, detail = self.model_state()
        study = []
        for item in self.study.get("models", []):
            status, reason = self.state_of(item["id"])
            study.append(ModelCapability(
                id=item["id"], dataset=item["dataset"], label=item["label"], state=status, reason=reason,
                methods={"predict": status, "shap": self.state_of(item["id"], "shap")[0], "lime": "disabled"},
                warning=item["warning"],
            ))
        return Capabilities(models=[
            ModelCapability(id=MODEL_ID, dataset="cic2017", label="Full MLP", state=state, reason=detail,
                            methods=methods),
            *study,
            *[ModelCapability(id=key, dataset=dataset, label=label, state=status, reason=reason,
                              methods=dict.fromkeys(("predict", "shap", "lime"), "disabled"))
              for key, dataset, label, status, reason in [
                  ("cic2017-xgb", "cic2017", "XGBoost (unverified file)", "missing evidence", "No bound row-level parity record"),
                  ("cic2018-mlp", "cic2018", "MLP", "partially qualified", "Schema checked; prediction lineage unresolved"),
                  ("cic2018-rerun", "cic2018", "MLP rerun", "partially qualified", "Separate checkpoint; no parity gate"),
                  ("cic2018-xgb", "cic2018", "XGBoost (unverified file)", "missing evidence", "No bound row-level parity record"),
                  ("unsw-mlp", "unsw", "Embedding MLP", "partially qualified", "Requires categorical parity"),
                  ("unsw-xgb", "unsw", "XGBoost (unverified file)", "missing evidence", "No bound row-level parity record"),
              ]],
        ], methods=methods)

    def submit(self, request):
        state, reason = self.state_of(request.model, request.operation)
        if state not in {"qualified", "experimental"}:
            raise HTTPException(409, reason)
        if not any(item["position"] == request.position for item in self.observations(request.model)):
            raise HTTPException(404, "Original is outside the qualified pool")
        with self.lock:
            if self.active is not None:
                raise HTTPException(429, "The local worker is busy")
            now = time.monotonic()
            self.jobs = {key: pair for key, pair in self.jobs.items() if now - pair[0] < 900}
            if len(self.jobs) >= 12:
                del self.jobs[next(iter(self.jobs))]
            job = Job(id=UUID(bytes=secrets.token_bytes(16)), status="running")
            self.active = job.id
            self.cancel = threading.Event()
            self.jobs[job.id] = (now, job)
            self.pool.submit(self.execute, job.id, request, self.cancel)
            return job

    def execute(self, job_id, request, cancel):
        status, result, detail = "complete", None, None
        try:
            result = self.worker(
                {"model": request.model, "operation": request.operation, "position": request.position}, cancel=cancel,
            )
        except Cancelled:
            status = "cancelled"
        except TimeoutError:
            status, detail = "timed-out", "The worker exceeded its wall-clock deadline"
        except Exception:
            logger.exception("local_worker_failed operation=%s", request.operation)
            status, detail = "failed", "Worker failed an input, integrity or resource check. See the local log."
        with self.lock:
            if cancel.is_set() and status == "complete":
                status, result = "cancelled", None
            self.jobs[job_id] = (time.monotonic(), Job(id=job_id, status=status, result=result, detail=detail))
            self.active = self.cancel = None

    def read(self, job_id):
        pair = self.jobs.get(job_id)
        if pair is None or time.monotonic() - pair[0] >= 900:
            raise HTTPException(404, "Job not found or expired")
        return pair[1]

    def close(self):
        with self.lock:
            if self.cancel is not None:
                self.cancel.set()
        self.pool.shutdown(wait=True, cancel_futures=True)

    def router(self):
        router = APIRouter(prefix="/api/local")

        def same_origin(request):
            # A cross-site browser cannot send this header without an approved preflight.
            if request.headers.get("X-Evasight-Local") != "1":
                raise HTTPException(403, "Local execution header required")
            origin = request.headers.get("origin")
            if origin is not None and origin != str(request.base_url).rstrip("/"):
                raise HTTPException(403, "Cross-origin execution is disabled")

        @router.get("/capabilities", response_model=Capabilities)
        def capabilities():
            return self.capabilities()

        @router.get("/originals", response_model=Browse)
        def originals(
            q: Annotated[str, Query(max_length=48)] = "",
            offset: Annotated[int, Query(ge=0, le=32)] = 0,
            limit: Annotated[int, Query(ge=1, le=16)] = 8,
            model: Runnable = MODEL_ID,
        ):
            if self.state_of(model)[0] != "qualified":
                return Browse(rows=[], total=0)
            token = q.casefold().strip()
            matches = [item for item in self.observations(model) if
                       token in item["category"].casefold() or token in str(item["position"])]
            return Browse(rows=matches[offset:offset + limit], total=len(matches))

        @router.post("/jobs", response_model=Job, status_code=202)
        async def submit(request: Request):
            same_origin(request)
            if request.headers.get("content-type", "").split(";", 1)[0] != "application/json":
                raise HTTPException(415, "JSON body required")
            body = bytearray()
            async for chunk in request.stream():
                if len(body) + len(chunk) > 1024:
                    raise HTTPException(413, "Local job body exceeds 1 KiB")
                body.extend(chunk)
            try:
                payload = Submission.model_validate_json(body)
            except ValidationError as exc:
                raise HTTPException(422, "Expected a model, integer position and execution operation") from exc
            return self.submit(payload)

        @router.get("/jobs/{job_id}", response_model=Job)
        def job(job_id: UUID):
            with self.lock:
                return self.read(job_id)

        @router.delete("/jobs/{job_id}", response_model=Job)
        def cancel(job_id: UUID, request: Request):
            same_origin(request)
            with self.lock:
                job = self.read(job_id)
                if self.active == job_id:
                    self.cancel.set()
                    job = job.model_copy(update={"status": "cancelling"})
                    self.jobs[job_id] = (time.monotonic(), job)
                return job

        @router.get("/jobs/{job_id}/report")
        def export(job_id: UUID):
            with self.lock:
                result = self.read(job_id)
            if result.status != "complete":
                raise HTTPException(409, "Job has no exportable result")
            return JSONResponse(result.model_dump(mode="json"), headers={
                "Content-Disposition": f'attachment; filename="evasight-{job_id}.json"',
                "Cache-Control": "no-store",
            })

        return router
