"""Numerical worker for the guarded original-flow development diagnostic."""

import importlib.metadata
from time import perf_counter

from benchmark_phase6_original_flow import (
    DATA,
    MLP,
    MODELS,
    ROOT,
    LimeTabularExplainer,
    Probability,
    digest,
    joblib,
    np,
    pd,
    peak_memory,
    pq,
    shap,
    torch,
)
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score

SEEDS = (42, 43, 42)


def registry():
    import json

    ledger = ROOT / "artifacts/phase6b_qualification/prior_use_exclusion_ledger.json"
    test = DATA / "test.parquet"
    previous = ROOT / "artifacts/phase6_adaptive/development_benchmark.json"
    if digest(ledger) != "1fdce04dba0dccbf5987b8cffc386dfda44149c406b12225605bf8f10b2759cd":
        raise ValueError("Unexpected exclusion ledger identity")
    binding = json.loads(ledger.read_text(encoding="utf-8"))
    if digest(test) != binding["dataset"]["sha256"]:
        raise ValueError("Unexpected test snapshot identity")
    checkpoint_path = MODELS / "mlp_cic2017_improved.pt"
    preprocessor_path = MODELS / "mlp_cic2017_improved_preprocessor.joblib"
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    features = list(checkpoint["numeric_features"])
    if features != list(checkpoint["selected_features"]):
        raise ValueError("Inconsistent checkpoint feature ordering")
    architecture = checkpoint["architecture"]
    model = MLP(len(features), architecture["categorical_cardinalities"], architecture["dropout"])
    model.load_state_dict(checkpoint["state_dict"], strict=True)
    model = Probability(model).eval()
    scaler = joblib.load(preprocessor_path)["standard_scaler"]
    train, validation = DATA / "train.parquet", DATA / "val.parquet"
    rng = np.random.default_rng(61306)
    block = next(pq.ParquetFile(train).iter_batches(batch_size=4096, columns=features))
    background_ids = rng.choice(block.num_rows, 128, replace=False)
    background = scaler.transform(block.to_pandas().to_numpy()[background_ids]).astype("float32")
    validation_frame = pd.read_parquet(validation, columns=[*features, "label"])
    prior = json.loads(previous.read_text(encoding="utf-8"))
    if prior["inputs"][str(validation.relative_to(ROOT))] != digest(validation):
        raise ValueError("Previous validation positions are not bound to current file")
    excluded = prior["validation_ids"]
    ids = [
        int(row)
        for label in (0, 1)
        for row in rng.choice(
            np.setdiff1d(np.flatnonzero(validation_frame.label.to_numpy() == label), excluded),
            3, replace=False,
        )
    ]
    observations = scaler.transform(
        validation_frame.iloc[ids][features].to_numpy()
    ).astype("float32")
    if not np.isfinite(background).all() or not np.isfinite(observations).all():
        raise ValueError("Nonfinite model input")
    paths = (ledger, test, previous, checkpoint_path, preprocessor_path, train, validation)
    identity = {
        "inputs": {str(path.relative_to(ROOT)): digest(path) for path in paths},
        "development_ids": ids, "labels": [0, 0, 0, 1, 1, 1],
        "previous_development_ids": excluded,
        "background_ids": background_ids.tolist(), "features": features,
        "scope": "validation development only; no test explanation outcomes",
    }
    return model, background, observations, identity


def shap_records(model, predict, background, observations):
    explainer = shap.GradientExplainer(model, torch.from_numpy(background), batch_size=64)
    expected = float(predict(background).mean())
    scores = predict(observations)
    records = []
    for seed in SEEDS:
        start = perf_counter()
        values = np.asarray(explainer.shap_values(
            torch.from_numpy(observations), nsamples=512, rseed=seed,
        ))
        if values.shape == (*observations.shape, 1):
            values = values[..., 0]
        if values.shape != observations.shape:
            raise ValueError(f"Unexpected SHAP output shape {values.shape}")
        seconds = perf_counter() - start
        for index, (value, score) in enumerate(zip(values, scores, strict=True)):
            valid = bool(np.isfinite(value).all())
            records.append({
                "index": index, "seed": seed, "batch_seconds": seconds,
                "weights": value.tolist() if valid else None,
                "residual": float(score - expected - value.sum()) if valid else None,
            })
    return records


def neighborhood(explainer, observation):
    # LIME 0.2.0.1 uses this generator and scales its interpretable representation.
    data, inverse = explainer._LimeTabularExplainer__data_inverse(observation, 1024)
    scaled = (data - explainer.scaler.mean_) / explainer.scaler.scale_
    weights = explainer.base.kernel_fn(np.linalg.norm(scaled - scaled[0], axis=1))
    return scaled, inverse, weights


def lime_records(predict, background, observations):
    if importlib.metadata.version("lime") != "0.2.0.1":
        raise RuntimeError("Unqualified LIME neighborhood implementation")
    records = []
    for discretize in (False, True):
        for seed in SEEDS:
            for index, observation in enumerate(observations):
                start = perf_counter()
                explainer = LimeTabularExplainer(
                    background, discretize_continuous=discretize,
                    feature_selection="none", random_state=seed,
                )
                fit, fit_inverse, fit_weights = neighborhood(explainer, observation)
                # A separate generator and seed keep the fidelity draws out of fit.
                holdout = LimeTabularExplainer(
                    background, discretize_continuous=discretize,
                    feature_selection="none", random_state=seed + 10000,
                )
                test, test_inverse, test_weights = neighborhood(holdout, observation)
                fit_y = predict(fit_inverse)
                test_y = predict(test_inverse[1:])
                reg = Ridge(alpha=1).fit(fit, fit_y, sample_weight=fit_weights)
                w = test_weights[1:]
                prediction = reg.predict(test[1:])
                weighted_variance = np.average(
                    (test_y - np.average(test_y, weights=w)) ** 2, weights=w,
                )
                r2 = (
                    float(r2_score(test_y, prediction, sample_weight=w))
                    if weighted_variance > 1e-12 else None
                )
                outside = (test_inverse[1:] < background.min(axis=0)) | (
                    test_inverse[1:] > background.max(axis=0)
                )
                nonconstant = np.ptp(background, axis=0) > 0
                records.append({
                    "index": index, "seed": seed, "discretize": discretize,
                    "weights": reg.coef_.tolist(), "heldout_r2": r2,
                    "fitted_r2": float(reg.score(fit, fit_y, sample_weight=fit_weights)),
                    "anchor_error": abs(float(reg.predict(fit[:1])[0]) - float(fit_y[0])),
                    "effective_holdout_n": float(w.sum() ** 2 / np.square(w).sum()),
                    "outside_background_fraction_nonconstant": float(outside[:, nonconstant].mean()),
                    "seconds": perf_counter() - start,
                })
    return records


def evaluate(method):
    torch.set_num_threads(2)
    model, background, observations, identity = registry()

    def predict(values):
        with torch.no_grad():
            return model(torch.as_tensor(values, dtype=torch.float32)).numpy().ravel()

    variable_background = background[:, np.ptp(background, axis=0) > 0]
    correlation = np.corrcoef(variable_background, rowvar=False)
    high_correlation_pairs = int(np.triu(np.abs(correlation) >= .9, k=1).sum())
    start = perf_counter()
    records = (
        shap_records(model, predict, background, observations)
        if method == "shap" else lime_records(predict, background, observations)
    )
    return {
        "registry": identity, "records": records,
        "compute_seconds": perf_counter() - start,
        "worker_peak_bytes": peak_memory(), "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "high_correlation_pairs": high_correlation_pairs,
        "packages": {name: importlib.metadata.version(name) for name in ("shap", "lime", "numpy")},
    }
