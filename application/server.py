"""Local API and static frontend for Evasight."""

import csv
import io
import ipaddress
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, TypeAdapter
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .evidence import ROOT, ArtifactStatus, Catalog, EvidenceUnavailable, Registry
from .phase8_api import Execution, Original
from .phase8_model import trusted

VERSION = "0.2.0-rc.1"
DIST = ROOT / "application/web/dist"
OBSERVATION_REGISTRY = TypeAdapter(list[Original])
PAGES = frozenset({
    "datasets", "performance", "shap", "lime", "stability", "diagnostics", "reports", "methodology", "predict",
})
DOCS = {
    "paper": "paper/evasight_paper.md",
    "manuscript": "paper/manuscript.md",
    "protocol": "docs/phase6_original_flow_protocol_v1.md",
    "quality": "docs/phase6_explanation_quality_results.md",
    "readiness": "docs/phase6_application_readiness.md",
    "reproducibility": "docs/phase6_reproducibility.md",
    "qualification": "docs/phase6b_cohort_qualification.md",
    "datasets": "docs/phase6_alternative_dataset_audit.md",
}
Scalar = str | float | int | bool | None
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=500_000)]
logger = logging.getLogger("evasight.evidence")


class Rows(BaseModel):
    artifact: ArtifactStatus
    total: int
    rows: list[dict[str, Scalar]]


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    version: str = VERSION
    mode: Literal["read-only", "local-research"] = "read-only"


class Document(BaseModel):
    artifact: ArtifactStatus
    data: dict


def local_client(request):
    """There are no logins, so only this computer may connect, however the server was started."""
    host = request.client.host if request.client else ""
    if host == "testclient":  # Starlette's in-process test client. Network peers always have an IP address.
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def cell(value):
    if value in ("", "NA"):
        return None
    try:
        return float(value)
    except ValueError:
        return value


def create_app(root: Path = ROOT, dist: Path = DIST):
    registry = Registry(root)
    execution = Execution(root)

    @asynccontextmanager
    async def lifespan(_app):
        try:
            yield
        finally:
            execution.close()

    app = FastAPI(
        title="Evasight Research API", version=VERSION, docs_url=None, redoc_url=None,
        openapi_url="/api/openapi.json", lifespan=lifespan,
    )
    app.include_router(execution.router())
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])

    @app.middleware("http")
    async def local_response_headers(request: Request, call_next):
        if local_client(request):
            response = await call_next(request)
        else:
            logger.warning("remote_client_refused")
            response = JSONResponse({"detail": "Evasight accepts connections from this computer only"}, status_code=403)
        if request.url.path.startswith("/api/local/"):
            response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; "
            "img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
            "form-action 'self'"
        )
        return response

    @app.exception_handler(EvidenceUnavailable)
    async def unavailable(request: Request, exc: EvidenceUnavailable):
        logger.warning("evidence_unavailable route=%s state=%s", request.url.path, exc.state)
        return JSONResponse({"detail": exc.state}, status_code=404 if exc.state == "missing" else 409)

    @app.get("/api/health", response_model=Health)
    def health():
        return Health(mode="local-research" if execution.model_state()[0] == "qualified" else "read-only")

    def readiness_response(ready, **details):
        return JSONResponse({"ready": ready, **details}, status_code=200 if ready else 503,
                            headers={"Cache-Control": "no-store"})

    def viewer_status():
        evidence = {key: registry.status(key).state for key in registry.artifacts}
        frontend = all((dist / path).is_file() for path in ("index.html", "assets/main.js", "assets/main.css"))
        return frontend and bool(evidence) and all(state == "verified" for state in evidence.values()), frontend, evidence

    def prediction_status():
        try:
            state, _ = execution.model_state()
        except (KeyError, TypeError):
            return "integrity-failed"
        if state == "qualified":
            records = execution.release.get("observations")
            if records is None or records == []:
                return "missing evidence"
            try:
                observations = OBSERVATION_REGISTRY.validate_python(records, strict=True)
                if len({record.position for record in observations}) != len(observations):
                    return "integrity-failed"
                for key in ("model", "scaler", "test"):
                    trusted(key, execution.root)
            except FileNotFoundError:
                return "missing evidence"
            except (OSError, ValueError):
                return "integrity-failed"
        return state

    @app.get("/api/readiness")
    def readiness():
        viewer, frontend, evidence = viewer_status()
        prediction = prediction_status()
        inference = prediction == "qualified"
        return readiness_response(
            viewer and inference, frontend=frontend, evidence=evidence, prediction=prediction,
            viewer=viewer, inference=inference, shared=False,
        )

    @app.get("/api/readiness/viewer")
    def viewer_readiness():
        ready, frontend, evidence = viewer_status()
        return readiness_response(ready, frontend=frontend, evidence=evidence)

    @app.get("/api/readiness/inference")
    def inference_readiness():
        prediction = prediction_status()
        return readiness_response(prediction == "qualified", prediction=prediction)

    @app.get("/api/readiness/shared")
    def shared_readiness():
        return readiness_response(False, reason="Shared deployment is not supported.")

    @app.get("/api/catalog", response_model=Catalog)
    def catalog():
        return Catalog(
            version=registry.version, datasets=registry.datasets, models=registry.models,
            artifacts={key: registry.status(key) for key in registry.artifacts},
        )

    @app.get("/api/experiments", response_model=list[ArtifactStatus])
    def experiments():
        return [registry.status(key) for key in registry.artifacts]

    @app.get("/api/experiments/{artifact_id}", response_model=ArtifactStatus)
    def experiment(artifact_id: str):
        if artifact_id not in registry.artifacts:
            raise HTTPException(404, "Unknown artifact")
        return registry.status(artifact_id)

    @app.get("/api/results/{key}", response_model=Document)
    def result(key: Literal["diagnostics", "performance", "ledger"]):
        data = registry.json(key)
        if key == "ledger":
            data = {field: data[field] for field in ("counts", "limitations", "remaining_by_label")}
        return Document(artifact=registry.status(key), data=data)

    @app.get("/api/tables/{key}", response_model=Rows)
    def table(
        key: Literal["global", "observations", "group-summary"], offset: Offset = 0,
        limit: Limit = 50, budget: Annotated[float | None, Query(ge=0, le=10)] = None,
    ):
        data = registry.csv(key)
        if budget is not None:
            data = [row for row in data if cell(row.get("epsilon", "")) == budget]
        return Rows(
            artifact=registry.status(key), total=len(data),
            rows=[{key: cell(value) for key, value in item.items()} for item in data[offset:offset + limit]],
        )

    @app.get("/api/predictions", response_model=Rows)
    def predictions(offset: Offset = 0, limit: Limit = 25):
        with np.load(io.BytesIO(registry.read("predictions")), allow_pickle=False) as record:
            raw = record["raw_probabilities"]
            calibrated = record["calibrated_probabilities"]
            labels = record["labels"]
            categories = record["attack_categories"]
            total = len(raw)
            rows = [{
                "position": i, "raw": float(raw[i]), "calibrated": float(calibrated[i]),
                "label": int(labels[i]), "category": str(categories[i]),
            } for i in range(offset, min(total, offset + limit))]
        return Rows(artifact=registry.status("predictions"), total=total, rows=rows)

    @app.get("/api/reports/{report_id}.csv")
    def report(report_id: Literal["datasets", "models", "stability", "quality"]):
        if report_id == "datasets":
            data = [{
                "dataset": item.name, "split": split, "category": category, "records": count,
                "split_sha256": part.sha256, "evidence": item.evidence, "limitation": item.limitation,
            } for item in registry.datasets for split, part in item.partitions.items()
                for category, count in part.categories.items()]
        elif report_id == "models":
            data = [item.model_dump() for item in registry.models]
        else:
            key = "group-summary" if report_id == "stability" else "diagnostics"
            metadata = registry.artifacts[key]
            provenance = {
                "experiment": metadata.experiment, "dataset": metadata.dataset,
                "model": metadata.model, "sha256": metadata.sha256,
                "evidence": metadata.evidence, "limitation": metadata.limitation,
            }
            if key == "group-summary":
                data = [{**row, **provenance} for row in registry.csv(key)]
            else:
                methods = registry.json(key)["methods"]
                data = [
                    {**provenance, "method": method, **{k: v for k, v in row.items() if k != "weights"}}
                    for method, block in methods.items() for row in block["records"]
                ]
        rows = data[:1000]
        columns = list(dict.fromkeys(field for row in rows for field in row))
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: "'" + value if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@"))
                else value for key, value in row.items()
            })
        return Response(
            output.getvalue(), media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="evasight-{report_id}.csv"'},
        )

    @app.get("/api/documents/{document_id}")
    def document(document_id: str):
        if document_id not in DOCS:
            raise HTTPException(404, "Unknown document")
        if not (root / DOCS[document_id]).is_file():
            raise HTTPException(404, "Document file is missing")
        return FileResponse(root / DOCS[document_id], media_type="text/plain; charset=utf-8")

    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    @app.get("/{page}", include_in_schema=False)
    def frontend(page: str = ""):
        if page and page not in PAGES:
            raise HTTPException(404, "Unknown page")
        if not (dist / "index.html").is_file():
            raise HTTPException(503, "Frontend build unavailable. Run start_evasight.ps1.")
        return FileResponse(dist / "index.html", headers={"Cache-Control": "no-cache"})

    return app


app = create_app()
