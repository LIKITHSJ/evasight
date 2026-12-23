import numpy as np
import pandas as pd
import pytest

from evasight.attacks.perturb import (
    MSS,
    perturb,
    recompute_derived,
    recompute_derived_conservative,
)

# (fwd packet lengths incl. empty SYN/ACK = 0, bwd lengths, iat_mean, iat_min, iat_max, duration, subflow_fwd_bytes)
RAW = [
    ([0, 0, 300, 300, 300], [0, 500, 350, 350], 1000, 10, 3000, 10000, 100),  # A mixed
    ([0, 0, 0], [0, 0], 500, 100, 900, 3000, 0),                              # B no payload
    ([250, 150], [0, 60], 2000, 2000, 2000, 9000, 0),                         # C all data
    ([1450, 1400, 1350, 1400], [60], 800, 50, 2000, 4000, 0),                 # D near MSS
    ([100], [50], 0, 0, 0, 1000, 0),                                          # E single packet
]


def _sd(x):
    return float(np.std(x, ddof=1)) if len(x) > 1 else 0.0


def _row(fwd, bwd, im, imin, imax, dur, sub):
    f, b = np.array(fwd, float), np.array(bwd, float)
    a = np.concatenate([f, b])
    n = len(f)
    return {
        "total_fwd_packets": n, "act_data_pkt_fwd": int((f > 0).sum()), "total_backward_packets": len(b),
        "total_length_of_fwd_packets": f.sum(), "total_length_of_bwd_packets": b.sum(),
        "fwd_packet_length_min": f.min(), "fwd_packet_length_mean": f.mean(),
        "fwd_packet_length_max": f.max(), "fwd_packet_length_std": _sd(f),
        "bwd_packet_length_min": b.min(), "bwd_packet_length_mean": b.mean(),
        "bwd_packet_length_max": b.max(), "bwd_packet_length_std": _sd(b),
        "fwd_iat_mean": im, "fwd_iat_min": imin, "fwd_iat_max": imax, "flow_iat_min": imin, "flow_iat_max": imax, "fwd_iat_total": im * (n - 1),
        "flow_duration": dur, "average_packet_size": a.mean(), "subflow_fwd_bytes": sub,
        "packet_length_mean": a.mean(), "packet_length_std": _sd(a), "packet_length_variance": _sd(a) ** 2,
        "flow_bytes_s": 0.0, "flow_packets_s": 0.0, "fwd_packets_s": 0.0, "avg_fwd_segment_size": f.mean(),
        "max_packet_length": a.max(), "min_packet_length": a.min(),
    }


@pytest.fixture
def flows():
    return pd.DataFrame([_row(*r) for r in RAW]).astype("float64")


@pytest.mark.parametrize("eps", [0.1, 0.5, 1.0])
def test_padding_invariants(flows, eps):
    q = perturb(flows, 1.0, 0.0, eps)
    n, k = flows["total_fwd_packets"], flows["act_data_pkt_fwd"]
    assert np.allclose(q["fwd_packet_length_mean"] * n, q["total_length_of_fwd_packets"])
    assert not ((q["fwd_packet_length_max"] > MSS) & (flows["fwd_packet_length_max"] <= MSS)).any()
    assert (q["fwd_packet_length_max"] >= flows["fwd_packet_length_max"]).all()
    no = k == 0
    assert (q.loc[no, "total_length_of_fwd_packets"] == flows.loc[no, "total_length_of_fwd_packets"]).all()
    assert ((q["fwd_packet_length_min"] != flows["fwd_packet_length_min"]) <= (k == n)).all()


def test_padding_value_and_cap(flows):
    q = perturb(flows, 1.0, 0.0, 0.5)
    assert q.loc[0, "total_length_of_fwd_packets"] == 900 + 150 * 3   # floor(0.5*900/3)=150 per data pkt
    assert q.loc[0, "fwd_packet_length_max"] == 450
    assert q.loc[3, "fwd_packet_length_max"] == MSS                    # D capped at the MSS


@pytest.mark.parametrize("eps", [0.1, 0.5, 1.0])
def test_padding_matches_direct_computation(flows, eps):
    """Pad the real packet lists, recompute every statistic directly, compare with the attack output."""
    q = recompute_derived(flows, perturb(flows, 1.0, 0.0, eps))
    for i, (fwd, bwd, *_) in enumerate(RAW):
        f, b = np.array(fwd, float), np.array(bwd, float)
        p = q.loc[i, "fwd_packet_length_max"] - f.max()
        f2 = np.where(f > 0, f + p, 0.0)
        a2 = np.concatenate([f2, b])
        want = {
            "total_length_of_fwd_packets": f2.sum(), "fwd_packet_length_mean": f2.mean(),
            "fwd_packet_length_std": _sd(f2), "fwd_packet_length_min": f2.min(),
            "fwd_packet_length_max": f2.max(), "average_packet_size": a2.mean(),
            "packet_length_mean": a2.mean(), "packet_length_std": _sd(a2),
            "packet_length_variance": _sd(a2) ** 2, "max_packet_length": a2.max(),
            "min_packet_length": a2.min(),
        }
        for col, v in want.items():
            assert q.loc[i, col] == pytest.approx(v, rel=1e-9, abs=1e-9), (i, col, eps)


@pytest.mark.parametrize("eps", [0.1, 0.5, 1.0])
def test_delay_invariants(flows, eps):
    q = perturb(flows, 0.0, 1.0, eps)
    n = flows["total_fwd_packets"]
    multi = n > 1
    assert np.allclose(q.loc[multi, "fwd_iat_total"], (n[multi] - 1) * q.loc[multi, "fwd_iat_mean"])
    assert (q.loc[~multi, "fwd_iat_mean"] == flows.loc[~multi, "fwd_iat_mean"]).all()
    assert (q["fwd_iat_min"] >= flows["fwd_iat_min"]).all()


def test_zero_budget_is_identity(flows):
    pd.testing.assert_frame_equal(perturb(flows, 1.0, 1.0, 0.0), flows)


def test_zero_budget_recompute_keeps_stats(flows):
    r = recompute_derived(flows, perturb(flows, 1.0, 0.0, 0.0))
    for c in ("packet_length_mean", "packet_length_std", "packet_length_variance", "average_packet_size"):
        assert np.allclose(r[c], flows[c], rtol=1e-9, atol=1e-9), c


def test_zero_action_recompute_is_exact_and_does_not_mutate(flows):
    original = flows.copy(deep=True)
    transformed = recompute_derived(flows, perturb(flows, 0.0, 0.0, 1.0))
    pd.testing.assert_frame_equal(transformed, original)
    pd.testing.assert_frame_equal(flows, original)


@pytest.mark.parametrize("eps", [-0.1, np.nan, np.inf, -np.inf])
def test_perturb_rejects_invalid_eps(flows, eps):
    with pytest.raises(ValueError):
        perturb(flows, 0.0, 0.0, eps)


@pytest.mark.parametrize("pad", [-0.1, 1.1, np.nan, np.inf, -np.inf])
def test_perturb_rejects_invalid_padding(flows, pad):
    with pytest.raises(ValueError):
        perturb(flows, pad, 0.0, 0.5)


@pytest.mark.parametrize("delay", [-0.1, 1.1, np.nan, np.inf, -np.inf])
def test_perturb_rejects_invalid_delay(flows, delay):
    with pytest.raises(ValueError):
        perturb(flows, 0.0, delay, 0.5)


def test_perturb_rejects_wrong_parameter_vector_lengths(flows):
    with pytest.raises(ValueError, match="one value per row"):
        perturb(flows, np.zeros(len(flows) - 1), 0.0, 0.5)
    with pytest.raises(ValueError, match="one value per row"):
        perturb(flows, 0.0, np.zeros(len(flows) - 1), 0.5)


def test_conservative_padding_preserves_category_b_and_c(flows):
    original = flows.copy(deep=True)
    original["active_mean"] = [100.0, 200.0, 300.0, 400.0, 500.0]
    original["idle_mean"] = [10.0, 20.0, 30.0, 40.0, 50.0]
    perturbed = perturb(original, 1.0, 0.0, 0.5)
    transformed = recompute_derived_conservative(original, perturbed)

    pd.testing.assert_series_equal(
        transformed["active_mean"],
        original["active_mean"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        transformed["idle_mean"],
        original["idle_mean"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        transformed["fwd_iat_total"],
        original["fwd_iat_total"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        transformed["flow_duration"],
        original["flow_duration"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        transformed["average_packet_size"],
        original["average_packet_size"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        transformed["subflow_fwd_bytes"],
        original["subflow_fwd_bytes"],
        check_names=False,
    )

    pad_rows = transformed["fwd_packet_length_max"] > original["fwd_packet_length_max"]
    sec = original.loc[pad_rows, "flow_duration"].to_numpy(dtype=np.float64) / 1e6
    lf = transformed.loc[pad_rows, "total_length_of_fwd_packets"].to_numpy(dtype=np.float64)
    lb = original.loc[pad_rows, "total_length_of_bwd_packets"].to_numpy(dtype=np.float64)
    np.testing.assert_allclose(
        transformed.loc[pad_rows, "flow_bytes_s"].to_numpy(dtype=np.float64),
        (lf + lb) / sec,
        rtol=1e-12,
        atol=1e-12,
    )


def test_conservative_delay_and_combined_preserve_category_b_and_c(flows):
    original = flows.copy(deep=True)
    original["active_mean"] = [100.0, 200.0, 300.0, 400.0, 500.0]
    original["idle_mean"] = [10.0, 20.0, 30.0, 40.0, 50.0]

    delay = recompute_derived_conservative(
        original,
        perturb(original, 0.0, 1.0, 0.5),
    )
    combined = recompute_derived_conservative(
        original,
        perturb(original, 1.0, 1.0, 0.5),
    )

    for transformed in (delay, combined):
        pd.testing.assert_series_equal(
            transformed["active_mean"],
            original["active_mean"],
            check_names=False,
        )
        pd.testing.assert_series_equal(
            transformed["idle_mean"],
            original["idle_mean"],
            check_names=False,
        )
        pd.testing.assert_series_equal(
            transformed["average_packet_size"],
            original["average_packet_size"],
            check_names=False,
        )
        pd.testing.assert_series_equal(
            transformed["subflow_fwd_bytes"],
            original["subflow_fwd_bytes"],
            check_names=False,
        )


def test_conservative_mixed_operator_flow_bytes_per_row(flows):
    original = flows.iloc[:3].copy(deep=True)
    padding = perturb(original, 1.0, 0.0, 0.5)
    delay = perturb(original, 0.0, 1.0, 0.5)
    combined = perturb(original, 1.0, 1.0, 0.5)

    mixed = original.copy(deep=True)
    mixed.iloc[0] = padding.iloc[0]
    mixed.iloc[1] = delay.iloc[1]
    mixed.iloc[2] = combined.iloc[2]

    transformed = recompute_derived_conservative(original, mixed)

    sec_0 = original.iloc[0]["flow_duration"] / 1e6
    lf_0 = mixed.iloc[0]["total_length_of_fwd_packets"]
    lb_0 = original.iloc[0]["total_length_of_bwd_packets"]
    assert transformed.iloc[0]["flow_bytes_s"] == pytest.approx((lf_0 + lb_0) / sec_0)

    assert transformed.iloc[1]["flow_bytes_s"] == original.iloc[1]["flow_bytes_s"]
    assert transformed.iloc[2]["flow_bytes_s"] == original.iloc[2]["flow_bytes_s"]


def test_conservative_empty_and_single_row_batches(flows):
    empty = flows.iloc[0:0].copy(deep=True)
    assert recompute_derived_conservative(empty, empty).empty

    single = flows.iloc[[0]].copy(deep=True)
    perturbed = perturb(single, 1.0, 0.0, 0.5)
    transformed = recompute_derived_conservative(single, perturbed)
    assert len(transformed) == 1


def test_conservative_rejects_ambiguous_unsupported_changes(flows):
    original = flows.iloc[:1].copy(deep=True)
    perturbed = original.copy(deep=True)
    perturbed.loc[:, "flow_bytes_s"] = perturbed["flow_bytes_s"] + 1.0
    with pytest.raises(ValueError, match="unsupported direct feature changes"):
        recompute_derived_conservative(original, perturbed)


@pytest.mark.parametrize(
    "feature",
    [
        "average_packet_size",
        "packet_length_mean",
        "packet_length_variance",
        "packet_length_std",
        "subflow_fwd_bytes",
        "fwd_iat_total",
        "fwd_iat_mean",
        "fwd_iat_min",
        "fwd_iat_max",
        "flow_duration",
        "flow_packets_s",
        "fwd_packets_s",
    ],
)
def test_conservative_preserves_b_features_except_operator_flow_bytes(flows, feature):
    original = flows.copy(deep=True)
    transformed = recompute_derived_conservative(
        original,
        perturb(original, 0.0, 1.0, 0.5),
    )
    pd.testing.assert_series_equal(
        transformed[feature],
        original[feature],
        check_names=False,
    )


@pytest.mark.parametrize("operator", ["padding", "delay", "combined"])
def test_conservative_flow_bytes_s_operator_policy(flows, operator):
    original = flows.copy(deep=True)
    if operator == "padding":
        perturbed = perturb(original, 1.0, 0.0, 0.5)
    elif operator == "delay":
        perturbed = perturb(original, 0.0, 1.0, 0.5)
    else:
        perturbed = perturb(original, 1.0, 1.0, 0.5)
    transformed = recompute_derived_conservative(original, perturbed)
    if operator == "padding":
        changed = (
            perturbed["fwd_packet_length_max"].to_numpy()
            != original["fwd_packet_length_max"].to_numpy()
        )
        if changed.any():
            sec = original.loc[changed, "flow_duration"].to_numpy(dtype=np.float64) / 1e6
            lf = perturbed.loc[changed, "total_length_of_fwd_packets"].to_numpy(dtype=np.float64)
            lb = original.loc[changed, "total_length_of_bwd_packets"].to_numpy(dtype=np.float64)
            np.testing.assert_allclose(
                transformed.loc[changed, "flow_bytes_s"].to_numpy(dtype=np.float64),
                (lf + lb) / sec,
            )
    elif operator == "combined":
        padding_changed = (
            perturbed["fwd_packet_length_max"].to_numpy()
            != original["fwd_packet_length_max"].to_numpy()
        )
        delay_changed = (
            perturbed["fwd_iat_total"].to_numpy()
            != original["fwd_iat_total"].to_numpy()
        )
        both = padding_changed & delay_changed
        pad_only = padding_changed & ~delay_changed
        for index in np.flatnonzero(pad_only):
            sec = original.iloc[index]["flow_duration"] / 1e6
            lf = perturbed.iloc[index]["total_length_of_fwd_packets"]
            lb = original.iloc[index]["total_length_of_bwd_packets"]
            assert transformed.iloc[index]["flow_bytes_s"] == pytest.approx((lf + lb) / sec)
        for index in np.flatnonzero(both):
            assert transformed.iloc[index]["flow_bytes_s"] == original.iloc[index]["flow_bytes_s"]
        for index in np.flatnonzero(~padding_changed & ~delay_changed):
            assert transformed.iloc[index]["flow_bytes_s"] == original.iloc[index]["flow_bytes_s"]
    else:
        pd.testing.assert_series_equal(
            transformed["flow_bytes_s"],
            original["flow_bytes_s"],
            check_names=False,
        )


@pytest.mark.parametrize(
    "feature",
    [
        "active_mean",
        "active_std",
        "active_max",
        "active_min",
        "idle_mean",
        "idle_std",
        "idle_max",
        "idle_min",
    ],
)
def test_conservative_preserves_all_c_features(flows, feature):
    original = flows.copy(deep=True)
    original[feature] = np.arange(len(original), dtype=np.float64)
    transformed = recompute_derived_conservative(
        original,
        perturb(original, 1.0, 1.0, 0.5),
    )
    pd.testing.assert_series_equal(
        transformed[feature],
        original[feature],
        check_names=False,
    )


def test_subflow_bytes_scales_and_zero_stays_zero(flows):
    r = recompute_derived(flows, perturb(flows, 1.0, 0.0, 0.5))
    assert r.loc[0, "subflow_fwd_bytes"] == pytest.approx(100 * 1350 / 900)
    assert (r.loc[flows["subflow_fwd_bytes"] == 0, "subflow_fwd_bytes"] == 0).all()



def test_delay_respects_cicflowmeter_timeouts():
    from evasight.attacks.perturb import ACTIVITY_TIMEOUT_US as A
    from evasight.attacks.perturb import FLOW_TIMEOUT_US as F
    # rows: normal, near activity timeout, mixed active/idle, all idle near flow timeout
    d = pd.DataFrame({
        "total_fwd_packets":           [5, 5, 5, 3],
        "act_data_pkt_fwd":            [0, 0, 0, 0],
        "total_length_of_fwd_packets": [0., 0, 0, 0],
        "fwd_packet_length_max":       [0., 0, 0, 0],
        "fwd_packet_length_min":       [0., 0, 0, 0],
        "fwd_packet_length_mean":      [0., 0, 0, 0],
        "fwd_packet_length_std":       [0., 0, 0, 0],
        "fwd_iat_mean":                [500., 1e6, 1e6, 6.5e6],
        "fwd_iat_min":                 [100., 10, 10, 6e6],
        "fwd_iat_max":                 [1000., A - 1000, 6e6, 7e6],
        "fwd_iat_total":               [2000., 4e6, 4e6, 13e6],
        "flow_iat_min":                [100., 10, 10, 6e6],
        "flow_iat_max":                [1000., A - 1000, 6e6, 7e6],
        "flow_duration":               [5000., 6e6, 2e7, F - 100_000],
    })
    t = (perturb(d, 0.0, 1.0, 1.0)["fwd_iat_max"] - d["fwd_iat_max"]).to_numpy()
    np.testing.assert_array_equal(t, [500, 1000, 0, 50_000])



def test_flows_with_forward_bulk_are_not_perturbed(flows):
    f = flows.assign(fwd_bytes_bulk_avg=[0.0, 0.0, 0.0, 500.0, 0.0])  # row D: bulk, padding would apply
    q = perturb(f, 1.0, 1.0, 1.0)
    pd.testing.assert_series_equal(q.iloc[3], f.iloc[3], check_names=False)
    assert (q.iloc[0] != f.iloc[0]).any()  # a non-bulk row still changes

# Additional conservative-policy regression tests.

@pytest.mark.parametrize("parameter", ["padding", "delay"])
def test_rejects_multidimensional_attack_parameters(flows, parameter):
    matrix = np.zeros((len(flows), 1), dtype=np.float64)

    if parameter == "padding":
        with pytest.raises(ValueError, match="one-dimensional"):
            perturb(flows, matrix, 0.0, 1.0)
    else:
        with pytest.raises(ValueError, match="one-dimensional"):
            perturb(flows, 0.0, matrix, 1.0)


def test_per_row_all_zero_parameters_are_exact_identity(flows):
    pad = np.zeros(len(flows), dtype=np.float64)
    delay = np.zeros(len(flows), dtype=np.float64)
    original = flows.copy(deep=True)

    perturbed = perturb(flows, pad, delay, 1.0)

    pd.testing.assert_frame_equal(perturbed, original)

    conservative = recompute_derived_conservative(flows, perturbed)
    pd.testing.assert_frame_equal(conservative, original)

    # Neither operation may mutate the caller's original DataFrame.
    pd.testing.assert_frame_equal(flows, original)


def test_conservative_reconstruction_rejects_row_index_mismatch(flows):
    perturbed = flows.copy(deep=True)
    perturbed.index = perturbed.index + 100

    with pytest.raises(ValueError, match="identical row indexes"):
        recompute_derived_conservative(flows, perturbed)


def test_conservative_reconstruction_rejects_column_order_mismatch(flows):
    perturbed = flows.loc[:, list(reversed(flows.columns))].copy()

    with pytest.raises(ValueError, match="identical feature order"):
        recompute_derived_conservative(flows, perturbed)


def test_conservative_reconstruction_rejects_partial_padding_changes(flows):
    perturbed = flows.copy(deep=True)

    # Change a padding-related statistic without changing forward bytes.
    perturbed.loc[0, "fwd_packet_length_mean"] += 1.0

    with pytest.raises(ValueError, match="inconsistent conservative padding"):
        recompute_derived_conservative(flows, perturbed)


def test_conservative_reconstruction_rejects_partial_delay_changes(flows):
    perturbed = flows.copy(deep=True)

    # Change one IAT statistic without a corresponding IAT-total change.
    perturbed.loc[0, "fwd_iat_min"] += 1.0

    with pytest.raises(ValueError, match="inconsistent conservative delay"):
        recompute_derived_conservative(flows, perturbed)


@pytest.mark.parametrize("operator", ["padding", "delay", "combined"])
def test_conservative_preserves_all_active_idle_features(flows, operator):
    temporal_features = (
        "active_mean", "active_std", "active_max", "active_min",
        "idle_mean", "idle_std", "idle_max", "idle_min",
    )

    original = flows.copy(deep=True)

    # Add explicit values so this test independently checks all eight
    # category-C features, regardless of the base fixture's columns.
    for position, feature in enumerate(temporal_features, start=1):
        original[feature] = np.arange(len(original), dtype=np.float64) + position * 100.0

    if operator == "padding":
        perturbed = perturb(original, 1.0, 0.0, 0.5)
    elif operator == "delay":
        perturbed = perturb(original, 0.0, 1.0, 0.5)
    else:
        perturbed = perturb(original, 1.0, 1.0, 0.5)

    reconstructed = recompute_derived_conservative(original, perturbed)

    for feature in temporal_features:
        np.testing.assert_array_equal(
            reconstructed[feature].to_numpy(),
            original[feature].to_numpy(),
            err_msg=f"Category-C feature changed: {feature}",
        )

def test_padding_flow_bytes_s_rejects_zero_duration(flows):
    original = flows.copy(deep=True)

    # Deliberately create an invalid flow-duration boundary.
    original.loc[0, "flow_duration"] = 0.0

    perturbed = perturb(original, 1.0, 0.0, 0.5)

    with pytest.raises(
        ValueError,
        match="strictly positive original flow durations",
    ):
        recompute_derived_conservative(original, perturbed)

@pytest.mark.parametrize(
    "feature",
    [
        "fwd_packet_length_mean",
        "fwd_packet_length_min",
        "fwd_packet_length_std",
        "total_length_of_fwd_packets",
    ],
)
def test_conservative_rejects_numerically_inconsistent_padding_statistics(flows, feature):
    original = flows.copy(deep=True)
    perturbed = perturb(original, 1.0, 0.0, 0.5)

    changed_rows = np.flatnonzero(
        perturbed["fwd_packet_length_max"].to_numpy()
        != original["fwd_packet_length_max"].to_numpy()
    )
    assert changed_rows.size > 0

    row = int(changed_rows[0])
    column = perturbed.columns.get_loc(feature)
    perturbed.iloc[row, column] += 1.0

    with pytest.raises(ValueError, match="inconsistent conservative padding"):
        recompute_derived_conservative(original, perturbed)


@pytest.mark.parametrize("feature", ["fwd_iat_min", "fwd_iat_max"])
def test_conservative_rejects_numerically_inconsistent_delay_statistics(flows, feature):
    original = flows.copy(deep=True)
    perturbed = perturb(original, 0.0, 1.0, 0.5)

    changed_rows = np.flatnonzero(
        perturbed["fwd_iat_total"].to_numpy()
        != original["fwd_iat_total"].to_numpy()
    )
    assert changed_rows.size > 0

    row = int(changed_rows[0])
    column = perturbed.columns.get_loc(feature)
    perturbed.iloc[row, column] += 1.0

    with pytest.raises(ValueError, match="inconsistent conservative delay"):
        recompute_derived_conservative(original, perturbed)


def test_conservative_zero_action_with_nan_is_exact_identity():
    original = pd.DataFrame({"value": [np.nan, 1.0, np.nan]})

    transformed = recompute_derived_conservative(
        original,
        original.copy(deep=True),
    )

    pd.testing.assert_frame_equal(transformed, original)


def test_zero_realized_padding_preserves_original_packet_statistics(flows):
    original = flows.copy(deep=True)

    # Simulate stored feature precision: byte totals and packet means may
    # differ by a small floating-point rounding amount.
    row = 0
    mean_column = original.columns.get_loc("fwd_packet_length_mean")
    original.iloc[row, mean_column] = (
        float(original.iloc[row, mean_column]) + 1e-7
    )

    packet_columns = (
        "total_length_of_fwd_packets",
        "fwd_packet_length_mean",
        "fwd_packet_length_max",
        "fwd_packet_length_min",
        "fwd_packet_length_std",
    )

    perturbed = perturb(
        original,
        a_pad=0.0,
        a_delay=0.25,
        eps=0.1,
    )

    for column in packet_columns:
        np.testing.assert_array_equal(
            perturbed[column].to_numpy(dtype=np.float64),
            original[column].to_numpy(dtype=np.float64),
            err_msg=f"Zero-padding operation changed {column}",
        )

    reconstructed = recompute_derived_conservative(original, perturbed)
    pd.testing.assert_frame_equal(reconstructed, original)
