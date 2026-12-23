"""Constraint-respecting perturbation primitives for the forward-direction feature block."""
from __future__ import annotations

import numpy as np
import pandas as pd

MSS = 1460.0  # max TCP payload per packet on Ethernet
FLOW_TIMEOUT_US = 120_000_000  # CICFlowMeter splits longer flows (measured: max flow_duration)
ACTIVITY_TIMEOUT_US = 5_000_000  # a gap above this counts as idle (measured: min nonzero idle_min)

# Improved CIC-IDS2017 column names -> canonical names used by the attack code.
CANON = {"total_fwd_packet": "total_fwd_packets", "total_bwd_packets": "total_backward_packets",
         "total_length_of_fwd_packet": "total_length_of_fwd_packets",
         "total_length_of_bwd_packet": "total_length_of_bwd_packets",
         "fwd_segment_size_avg": "avg_fwd_segment_size",
         "packet_length_max": "max_packet_length", "packet_length_min": "min_packet_length",
         "fwd_act_data_pkts": "act_data_pkt_fwd",
         "fwd_init_win_bytes": "init_win_bytes_forward", "fwd_seg_size_min": "min_seg_size_forward",
         # CSE-CIC-IDS2018 (CICFlowMeter-V3 short names)
         "tot_fwd_pkts": "total_fwd_packets",
         "tot_bwd_pkts": "total_backward_packets",
         "totlen_fwd_pkts": "total_length_of_fwd_packets",
         "totlen_bwd_pkts": "total_length_of_bwd_packets",
         "fwd_pkt_len_max": "fwd_packet_length_max",
         "fwd_pkt_len_min": "fwd_packet_length_min",
         "fwd_pkt_len_mean": "fwd_packet_length_mean",
         "fwd_pkt_len_std": "fwd_packet_length_std",
         "bwd_pkt_len_max": "bwd_packet_length_max",
         "bwd_pkt_len_min": "bwd_packet_length_min",
         "bwd_pkt_len_mean": "bwd_packet_length_mean",
         "bwd_pkt_len_std": "bwd_packet_length_std",
         "flow_byts_s": "flow_bytes_s",
         "flow_pkts_s": "flow_packets_s",
         "fwd_iat_tot": "fwd_iat_total",
         "bwd_iat_tot": "bwd_iat_total",
         "fwd_header_len": "fwd_header_length",
         "bwd_header_len": "bwd_header_length",
         "fwd_pkts_s": "fwd_packets_s",
         "bwd_pkts_s": "bwd_packets_s",
         "pkt_len_min": "min_packet_length",
         "pkt_len_max": "max_packet_length",
         "pkt_len_mean": "packet_length_mean",
         "pkt_len_std": "packet_length_std",
         "pkt_len_var": "packet_length_variance",
         "pkt_size_avg": "average_packet_size",
         "fin_flag_cnt": "fin_flag_count",
         "syn_flag_cnt": "syn_flag_count",
         "rst_flag_cnt": "rst_flag_count",
         "psh_flag_cnt": "psh_flag_count",
         "ack_flag_cnt": "ack_flag_count",
         "urg_flag_cnt": "urg_flag_count",
         "ece_flag_cnt": "ece_flag_count",
         "fwd_seg_size_avg": "avg_fwd_segment_size",
         "bwd_seg_size_avg": "avg_bwd_segment_size",
         "fwd_byts_b_avg": "fwd_avg_bytes_bulk",
         "bwd_byts_b_avg": "bwd_avg_bytes_bulk",
         "fwd_pkts_b_avg": "fwd_avg_packets_bulk",
         "bwd_pkts_b_avg": "bwd_avg_packets_bulk",
         "fwd_blk_rate_avg": "fwd_avg_bulk_rate",
         "bwd_blk_rate_avg": "bwd_avg_bulk_rate",
         "subflow_fwd_pkts": "subflow_fwd_packets",
         "subflow_fwd_byts": "subflow_fwd_bytes",
         "subflow_bwd_pkts": "subflow_bwd_packets",
         "subflow_bwd_byts": "subflow_bwd_bytes",
         "init_fwd_win_byts": "init_win_bytes_forward",
         "init_bwd_win_byts": "init_win_bytes_backward",
}


def canon(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=CANON)


def validate_attack_parameters(a_pad, a_delay, eps: float) -> tuple[np.ndarray, np.ndarray, float]:
    """Validate scalar/per-row grid parameters and relative budget values."""
    try:
        eps_value = float(eps)
    except (TypeError, ValueError) as exc:
        raise ValueError("eps must be a finite real number") from exc
    if not np.isfinite(eps_value) or eps_value < 0.0:
        raise ValueError("eps must be finite and non-negative")

    pad_values = np.asarray(a_pad, dtype=np.float64)
    delay_values = np.asarray(a_delay, dtype=np.float64)

    if pad_values.ndim not in (0, 1):
        raise ValueError("padding parameter must be scalar or one-dimensional")
    if delay_values.ndim not in (0, 1):
        raise ValueError("delay parameter must be scalar or one-dimensional")

    if not np.isfinite(pad_values).all():
        raise ValueError("padding parameter must contain only finite values")
    if not np.isfinite(delay_values).all():
        raise ValueError("delay parameter must contain only finite values")
    if np.any(pad_values < 0.0) or np.any(pad_values > 1.0):
        raise ValueError("padding parameter must be in [0, 1]")
    if np.any(delay_values < 0.0) or np.any(delay_values > 1.0):
        raise ValueError("delay parameter must be in [0, 1]")
    return pad_values, delay_values, eps_value


def perturb(d: pd.DataFrame, a_pad, a_delay, eps: float) -> pd.DataFrame:
    """Return a perturbed copy of d (float64 CIC-IDS2017 columns).

    a_pad, a_delay in [0, 1] (scalar or per-flow array); eps is the relative budget.
    pad:   +p bytes on every forward packet (only when every packet carries payload),
           capped so no packet exceeds the MSS.
    delay: +t on every forward inter-arrival gap (only for flows with >= 2 packets),
           capped so the flow stays within the CICFlowMeter flow timeout and no gap
           crosses the activity timeout (which would change active_*/idle_*).
    Derived relationships stay exact by construction.
    """
    pad_values, delay_values, eps_value = validate_attack_parameters(a_pad, a_delay, eps)
    if pad_values.size not in (1, len(d)):
        raise ValueError("padding parameter must be scalar or contain one value per row")
    if delay_values.size not in (1, len(d)):
        raise ValueError("delay parameter must be scalar or contain one value per row")
    out = d.copy()
    pad_zero = bool(np.all(pad_values == 0.0))
    delay_zero = bool(np.all(delay_values == 0.0))
    if eps_value == 0.0 or (pad_zero and delay_zero):
        return out
    n = d["total_fwd_packets"]
    # Forward bulk features depend on per-packet timing we cannot reconstruct; leave such flows unperturbed.
    bulk = (d[[c for c in ('fwd_bytes_bulk_avg', 'fwd_packet_bulk_avg', 'fwd_bulk_rate_avg', 'fwd_avg_bytes_bulk', 'fwd_avg_packets_bulk', 'fwd_avg_bulk_rate') if c in d]] != 0).any(axis=1).to_numpy()

    k = d["act_data_pkt_fwd"]  # forward packets that carry payload; SYN/ACK stay empty
    lf = d["total_length_of_fwd_packets"]
    # Budget: eps * mean payload of a data packet; capped so no packet exceeds the MSS.
    p = np.floor(pad_values * eps_value * lf / k.where(k > 0))
    p = np.minimum(p, np.maximum(MSS - d["fwd_packet_length_max"], 0))
    p = np.nan_to_num(np.asarray(p, dtype=float))  # k == 0 -> no payload -> no padding
    p = np.where(bulk, 0.0, p)
    # Reconstruct packet statistics only for rows where padding was actually
    # realized. Rows with p == 0 must retain their original stored values:
    # recomputing means/std from byte totals can introduce float32 rounding
    # differences even though no packet payload changed.
    padding_mask = p > 0.0
    lf_new = lf + p * k

    out["total_length_of_fwd_packets"] = lf.where(
        ~padding_mask, lf_new
    )

    computed_mean = lf_new / n
    out["fwd_packet_length_mean"] = d["fwd_packet_length_mean"].where(
        ~padding_mask, computed_mean
    )

    computed_max = d["fwd_packet_length_max"] + p
    out["fwd_packet_length_max"] = d["fwd_packet_length_max"].where(
        ~padding_mask, computed_max
    )

    computed_min = d["fwd_packet_length_min"] + np.where(
        k == n, p, 0.0
    )
    out["fwd_packet_length_min"] = d["fwd_packet_length_min"].where(
        ~padding_mask, computed_min
    )

    # Exact sum-of-squares update for rows with realized padding.
    ss = (
        (n - 1) * d["fwd_packet_length_std"] ** 2
        + n * d["fwd_packet_length_mean"] ** 2
    )
    ss_new = ss + 2 * p * lf + k * p ** 2
    var_f = (
        ss_new - n * computed_mean ** 2
    ) / (n - 1).where(n > 1)
    computed_std = np.sqrt(np.maximum(var_f, 0.0)).fillna(0.0)

    out["fwd_packet_length_std"] = d["fwd_packet_length_std"].where(
        ~padding_mask, computed_std
    )

    nn = n.to_numpy(dtype=float)
    t = np.where(nn > 1, delay_values * eps_value * d["fwd_iat_mean"].to_numpy(), 0.0)
    # Validity caps. Only min/max gaps are known, so be conservative:
    # all gaps idle -> no crossing possible; all active -> stay <= threshold; mixed -> no delay.
    lo, hi = d["flow_iat_min"].to_numpy(), d["flow_iat_max"].to_numpy()
    t_act = np.where(lo > ACTIVITY_TIMEOUT_US, np.inf,
                     np.where(hi <= ACTIVITY_TIMEOUT_US, ACTIVITY_TIMEOUT_US - hi, 0.0))
    # flow_duration grows by t * (n - 1) (see recompute_derived); keep it within the flow timeout.
    t_flow = np.maximum(FLOW_TIMEOUT_US - d["flow_duration"].to_numpy(), 0.0) / np.maximum(nn - 1, 1)
    t = np.nan_to_num(np.floor(np.minimum(t, np.minimum(t_act, t_flow))))  # unknown -> 0
    t = np.where(bulk, 0.0, t)
    for c in ("fwd_iat_mean", "fwd_iat_min", "fwd_iat_max"):
        out[c] = d[c] + t
    out["fwd_iat_total"] = d["fwd_iat_total"] + t * (nn - 1)
    return out


def recompute_derived(orig: pd.DataFrame, pert: pd.DataFrame) -> pd.DataFrame:
    """Update features derived from the forward block after perturb(); backward side untouched.

    Assumptions (to state in the paper): the unexplained per-flow residual in
    average_packet_size is constant under perturbation; flow_duration grows by the growth
    of the forward span.
    """
    if orig.columns.equals(pert.columns) and np.array_equal(
        orig.to_numpy(dtype=np.float64),
        pert.to_numpy(dtype=np.float64),
    ):
        return orig.copy()

    padding_realized = (
        pert["fwd_packet_length_max"].to_numpy(dtype=np.float64)
        != orig["fwd_packet_length_max"].to_numpy(dtype=np.float64)
    ) | (
        pert["total_length_of_fwd_packets"].to_numpy(dtype=np.float64)
        != orig["total_length_of_fwd_packets"].to_numpy(dtype=np.float64)
    )
    delay_realized = (
        pert["fwd_iat_total"].to_numpy(dtype=np.float64)
        != orig["fwd_iat_total"].to_numpy(dtype=np.float64)
    )
    if not padding_realized.any() and not delay_realized.any():
        return orig.copy()

    o, out = orig, pert.copy()
    nf, nb = o["total_fwd_packets"], o["total_backward_packets"]
    n = nf + nb
    lf, lb = pert["total_length_of_fwd_packets"], o["total_length_of_bwd_packets"]
    resid = o["average_packet_size"] * n - (o["total_length_of_fwd_packets"] + lb)
    out["average_packet_size"] = (lf + lb + resid) / n
    out["packet_length_mean"] = out["average_packet_size"]  # improved release: identical (old release had n/(n+1))
    mf_new, sf_new = pert["fwd_packet_length_mean"], pert["fwd_packet_length_std"]
    ss_all = ((nf - 1) * sf_new ** 2 + nf * mf_new ** 2
              + (nb - 1).clip(lower=0) * o["bwd_packet_length_std"] ** 2 + nb * o["bwd_packet_length_mean"] ** 2)
    var_all = (ss_all - (lf + lb) ** 2 / n) / (n - 1).where(n > 1)
    out["packet_length_variance"] = np.maximum(var_all, 0.0).fillna(0.0)
    out["packet_length_std"] = np.sqrt(out["packet_length_variance"])
    dur = o["flow_duration"] + (pert["fwd_iat_total"] - o["fwd_iat_total"])
    sec = dur / 1e6
    out["flow_duration"] = dur
    out["flow_bytes_s"] = (lf + lb) / sec
    out["flow_packets_s"] = n / sec
    out["fwd_packets_s"] = nf / sec
    out["avg_fwd_segment_size"] = pert["fwd_packet_length_mean"]
    # Improved release: subflow_fwd_bytes != total fwd bytes (often 0, ~15x smaller otherwise).
    # Assumption: it scales in proportion to total forward bytes; zeros stay zero.
    ratio = lf / o["total_length_of_fwd_packets"].where(lambda s: s > 0)
    out["subflow_fwd_bytes"] = (o["subflow_fwd_bytes"] * ratio).fillna(o["subflow_fwd_bytes"])
    out["max_packet_length"] = np.maximum(pert["fwd_packet_length_max"], o["bwd_packet_length_max"])
    out["min_packet_length"] = np.minimum(
        np.where(nf > 0, pert["fwd_packet_length_min"], 1e9),
        np.where(nb > 0, o["bwd_packet_length_min"], 1e9))
    return out


def recompute_derived_conservative(orig: pd.DataFrame, pert: pd.DataFrame) -> pd.DataFrame:
    """Conservative aggregate-flow reconstruction without B/C assumption formulas.

    This path is intentionally not a primary-experiment implementation. It preserves
    category-B and category-C features unless an approved deterministic dependency is
    explicitly covered below.
    """
    if not isinstance(orig, pd.DataFrame) or not isinstance(pert, pd.DataFrame):
        raise TypeError("orig and pert must both be pandas DataFrames")

    if orig.shape != pert.shape:
        raise ValueError("orig and pert must have identical shapes")

    if not orig.index.equals(pert.index):
        raise ValueError("orig and pert must have identical row indexes")

    if not orig.columns.equals(pert.columns):
        raise ValueError("orig and pert must have identical feature order")

    if not orig.columns.is_unique:
        raise ValueError("duplicate feature columns are not supported")

    # Exact identity must work even for generic DataFrames that do not
    # contain the CIC-specific features required by non-zero reconstruction.
    if np.array_equal(
        orig.to_numpy(dtype=np.float64),
        pert.to_numpy(dtype=np.float64),
        equal_nan=True,
    ):
        return orig.copy()

    required_columns = {
        "total_fwd_packets",
        "act_data_pkt_fwd",
        "total_backward_packets",
        "total_length_of_fwd_packets",
        "total_length_of_bwd_packets",
        "fwd_packet_length_mean",
        "fwd_packet_length_max",
        "fwd_packet_length_min",
        "fwd_packet_length_std",
        "bwd_packet_length_max",
        "bwd_packet_length_min",
        "fwd_iat_mean",
        "fwd_iat_min",
        "fwd_iat_max",
        "fwd_iat_total",
        "flow_duration",
        "avg_fwd_segment_size",
        "max_packet_length",
        "min_packet_length",
        "flow_bytes_s",
    }
    missing_columns = sorted(required_columns.difference(orig.columns))
    if missing_columns:
        raise ValueError(
            "missing required conservative features: "
            + ", ".join(missing_columns)
        )

    out = orig.copy()
    nf = orig["total_fwd_packets"]
    nb = orig["total_backward_packets"]

    def column_changed(column: str) -> np.ndarray:
        original_values = orig[column].to_numpy(dtype=np.float64)
        perturbed_values = pert[column].to_numpy(dtype=np.float64)
        return ~np.isclose(
            original_values,
            perturbed_values,
            rtol=0.0,
            atol=0.0,
            equal_nan=True,
        )

    padding_columns = (
        "total_length_of_fwd_packets",
        "fwd_packet_length_mean",
        "fwd_packet_length_max",
        "fwd_packet_length_min",
        "fwd_packet_length_std",
    )
    delay_columns = (
        "fwd_iat_mean",
        "fwd_iat_min",
        "fwd_iat_max",
        "fwd_iat_total",
    )

    padding_changed = np.logical_or.reduce(
        [column_changed(column) for column in padding_columns]
    )
    delay_changed = np.logical_or.reduce(
        [column_changed(column) for column in delay_columns]
    )

    # The built-in perturbation changes forward bytes and maximum length together.
    padding_total_changed = column_changed("total_length_of_fwd_packets")
    padding_max_changed = column_changed("fwd_packet_length_max")

    if not np.array_equal(padding_changed, padding_total_changed):
        raise ValueError(
            "inconsistent conservative padding changes: "
            "packet-length changes must correspond to changed forward-byte totals"
        )

    if not np.array_equal(padding_total_changed, padding_max_changed):
        raise ValueError(
            "inconsistent conservative padding changes: "
            "forward-byte totals and maximum packet length must change together"
        )

    # The built-in uniform-gap transformation changes IAT mean and total together.
    delay_total_changed = column_changed("fwd_iat_total")
    delay_mean_changed = column_changed("fwd_iat_mean")

    if not np.array_equal(delay_changed, delay_total_changed):
        raise ValueError(
            "inconsistent conservative delay changes: "
            "IAT changes must correspond to changed forward-IAT totals"
        )

    if not np.array_equal(delay_total_changed, delay_mean_changed):
        raise ValueError(
            "inconsistent conservative delay changes: "
            "forward-IAT mean and total must change together"
        )

    # Validate numerical consistency, not only whether related columns changed.
    # The built-in padding operator adds one integer byte amount to every
    # forward data packet. Its amount is recoverable from the max-length delta.
    def require_reconstruction_match(operation, feature, expected, actual):
        expected_values = np.asarray(expected, dtype=np.float64)
        actual_values = np.asarray(actual, dtype=np.float64)

        if (
            expected_values.shape != actual_values.shape
            or not np.isfinite(expected_values).all()
            or not np.isfinite(actual_values).all()
            or not np.allclose(
                expected_values,
                actual_values,
                rtol=1e-12,
                atol=1e-9,
            )
        ):
            raise ValueError(
                f"inconsistent conservative {operation}: "
                f"{feature} does not match the built-in operator"
            )

    padding_rows = np.flatnonzero(padding_changed)
    if padding_rows.size:
        n_pad = orig["total_fwd_packets"].to_numpy(dtype=np.float64)[padding_rows]
        k_pad = orig["act_data_pkt_fwd"].to_numpy(dtype=np.float64)[padding_rows]
        lf_original = orig["total_length_of_fwd_packets"].to_numpy(dtype=np.float64)[padding_rows]
        mean_original = orig["fwd_packet_length_mean"].to_numpy(dtype=np.float64)[padding_rows]
        max_original = orig["fwd_packet_length_max"].to_numpy(dtype=np.float64)[padding_rows]
        min_original = orig["fwd_packet_length_min"].to_numpy(dtype=np.float64)[padding_rows]
        std_original = orig["fwd_packet_length_std"].to_numpy(dtype=np.float64)[padding_rows]

        max_perturbed = pert["fwd_packet_length_max"].to_numpy(dtype=np.float64)[padding_rows]
        pad_per_packet = max_perturbed - max_original

        inputs = (n_pad, k_pad, lf_original, mean_original,
                  max_original, min_original, std_original, pad_per_packet)
        if not all(np.isfinite(values).all() for values in inputs):
            raise ValueError(
                "inconsistent conservative padding: non-finite reconstruction inputs"
            )

        if (
            np.any(n_pad <= 0.0)
            or np.any(k_pad <= 0.0)
            or np.any(k_pad > n_pad)
            or not np.allclose(n_pad, np.rint(n_pad), rtol=0.0, atol=1e-9)
            or not np.allclose(k_pad, np.rint(k_pad), rtol=0.0, atol=1e-9)
            or np.any(pad_per_packet <= 0.0)
            or not np.allclose(
                pad_per_packet,
                np.rint(pad_per_packet),
                rtol=0.0,
                atol=1e-9,
            )
            or np.any(max_perturbed > MSS + 1e-9)
        ):
            raise ValueError(
                "inconsistent conservative padding: invalid packet counts "
                "or per-packet padding amount"
            )

        expected_lf = lf_original + pad_per_packet * k_pad
        expected_mean = expected_lf / n_pad
        expected_min = min_original + np.where(k_pad == n_pad, pad_per_packet, 0.0)

        # Reproduce the same sum-of-squares calculation used by perturb().
        ss_original = (
            (n_pad - 1.0) * std_original ** 2
            + n_pad * mean_original ** 2
        )
        ss_perturbed = (
            ss_original
            + 2.0 * pad_per_packet * lf_original
            + k_pad * pad_per_packet ** 2
        )
        expected_variance = np.zeros_like(n_pad)
        multi_packet = n_pad > 1.0
        expected_variance[multi_packet] = (
            ss_perturbed[multi_packet]
            - n_pad[multi_packet] * expected_mean[multi_packet] ** 2
        ) / (n_pad[multi_packet] - 1.0)
        expected_std = np.sqrt(np.maximum(expected_variance, 0.0))

        require_reconstruction_match(
            "padding", "total_length_of_fwd_packets", expected_lf,
            pert["total_length_of_fwd_packets"].to_numpy(dtype=np.float64)[padding_rows],
        )
        require_reconstruction_match(
            "padding", "fwd_packet_length_mean", expected_mean,
            pert["fwd_packet_length_mean"].to_numpy(dtype=np.float64)[padding_rows],
        )
        require_reconstruction_match(
            "padding", "fwd_packet_length_min", expected_min,
            pert["fwd_packet_length_min"].to_numpy(dtype=np.float64)[padding_rows],
        )
        require_reconstruction_match(
            "padding", "fwd_packet_length_std", expected_std,
            pert["fwd_packet_length_std"].to_numpy(dtype=np.float64)[padding_rows],
        )

    # The built-in delay operator adds the same integer amount to each
    # forward inter-arrival gap. Check min, max and total against that amount.
    delay_rows = np.flatnonzero(delay_changed)
    if delay_rows.size:
        n_delay = orig["total_fwd_packets"].to_numpy(dtype=np.float64)[delay_rows]
        original_mean = orig["fwd_iat_mean"].to_numpy(dtype=np.float64)[delay_rows]
        original_min = orig["fwd_iat_min"].to_numpy(dtype=np.float64)[delay_rows]
        original_max = orig["fwd_iat_max"].to_numpy(dtype=np.float64)[delay_rows]
        original_total = orig["fwd_iat_total"].to_numpy(dtype=np.float64)[delay_rows]

        perturbed_mean = pert["fwd_iat_mean"].to_numpy(dtype=np.float64)[delay_rows]
        delay_per_gap = perturbed_mean - original_mean

        inputs = (
            n_delay, original_mean, original_min, original_max,
            original_total, perturbed_mean, delay_per_gap,
        )
        if not all(np.isfinite(values).all() for values in inputs):
            raise ValueError(
                "inconsistent conservative delay: non-finite reconstruction inputs"
            )

        if (
            np.any(n_delay <= 1.0)
            or not np.allclose(n_delay, np.rint(n_delay), rtol=0.0, atol=1e-9)
            or np.any(delay_per_gap <= 0.0)
            or not np.allclose(
                delay_per_gap,
                np.rint(delay_per_gap),
                rtol=0.0,
                atol=1e-9,
            )
        ):
            raise ValueError(
                "inconsistent conservative delay: invalid packet counts "
                "or per-gap delay amount"
            )

        expected_min = original_min + delay_per_gap
        expected_max = original_max + delay_per_gap
        expected_total = original_total + delay_per_gap * (n_delay - 1.0)

        require_reconstruction_match(
            "delay", "fwd_iat_min", expected_min,
            pert["fwd_iat_min"].to_numpy(dtype=np.float64)[delay_rows],
        )
        require_reconstruction_match(
            "delay", "fwd_iat_max", expected_max,
            pert["fwd_iat_max"].to_numpy(dtype=np.float64)[delay_rows],
        )
        require_reconstruction_match(
            "delay", "fwd_iat_total", expected_total,
            pert["fwd_iat_total"].to_numpy(dtype=np.float64)[delay_rows],
        )

        # Verify that the reported delay did not exceed either timeout cap
        # used by the built-in perturbation operator.
        flow_iat_min = orig["flow_iat_min"].to_numpy(dtype=np.float64)[delay_rows]
        flow_iat_max = orig["flow_iat_max"].to_numpy(dtype=np.float64)[delay_rows]
        flow_duration = orig["flow_duration"].to_numpy(dtype=np.float64)[delay_rows]

        if not np.isfinite(flow_duration).all():
            raise ValueError(
                "inconsistent conservative delay: non-finite flow duration"
            )

        activity_cap = np.where(
            flow_iat_min > ACTIVITY_TIMEOUT_US,
            np.inf,
            np.where(
                flow_iat_max <= ACTIVITY_TIMEOUT_US,
                ACTIVITY_TIMEOUT_US - flow_iat_max,
                0.0,
            ),
        )
        flow_cap = (
            np.maximum(FLOW_TIMEOUT_US - flow_duration, 0.0)
            / np.maximum(n_delay - 1.0, 1.0)
        )

        if (
            np.any(delay_per_gap > activity_cap + 1e-9)
            or np.any(delay_per_gap > flow_cap + 1e-9)
        ):
            raise ValueError(
                "inconsistent conservative delay: timeout cap exceeded"
            )

    padding_only = padding_changed & ~delay_changed
    combined = padding_changed & delay_changed

    allowed_direct_changes = {
        "total_length_of_fwd_packets",
        "fwd_packet_length_mean",
        "fwd_packet_length_max",
        "fwd_packet_length_min",
        "fwd_packet_length_std",
        "fwd_iat_mean",
        "fwd_iat_min",
        "fwd_iat_max",
        "fwd_iat_total",
    }

    unexpected = [
        col for col in orig.columns
        if col not in allowed_direct_changes and column_changed(col).any()
    ]
    if unexpected:
        raise ValueError(
            "ambiguous conservative input: unsupported direct feature changes: "
            + ", ".join(sorted(unexpected))
        )

    if padding_only.any():
        rows = np.flatnonzero(padding_only)
        lf_new = pert["total_length_of_fwd_packets"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("total_length_of_fwd_packets")] = lf_new
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_mean")] = pert["fwd_packet_length_mean"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_max")] = pert["fwd_packet_length_max"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_min")] = pert["fwd_packet_length_min"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_std")] = pert["fwd_packet_length_std"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("avg_fwd_segment_size")] = pert["fwd_packet_length_mean"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("max_packet_length")] = np.maximum(
            pert.iloc[rows]["fwd_packet_length_max"].to_numpy(dtype=np.float64),
            orig.iloc[rows]["bwd_packet_length_max"].to_numpy(dtype=np.float64),
        )
        out.iloc[rows, out.columns.get_loc("min_packet_length")] = np.minimum(
            np.where(
                nf.iloc[rows].to_numpy(dtype=np.float64) > 0,
                pert.iloc[rows]["fwd_packet_length_min"].to_numpy(dtype=np.float64),
                1e9,
            ),
            np.where(
                nb.iloc[rows].to_numpy(dtype=np.float64) > 0,
                orig.iloc[rows]["bwd_packet_length_min"].to_numpy(dtype=np.float64),
                1e9,
            ),
        )
        sec = orig.iloc[rows]["flow_duration"].to_numpy(dtype=np.float64) / 1e6
        lb = orig.iloc[rows]["total_length_of_bwd_packets"].to_numpy(dtype=np.float64)
        lf = lf_new.to_numpy(dtype=np.float64)

        if not np.isfinite(sec).all() or np.any(sec <= 0.0):
            raise ValueError(
                "padding-only flow_bytes_s reconstruction requires "
                "finite, strictly positive original flow durations"
            )

        out.iloc[rows, out.columns.get_loc("flow_bytes_s")] = (lf + lb) / sec

    if combined.any():
        rows = np.flatnonzero(combined)
        lf_new = pert["total_length_of_fwd_packets"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("total_length_of_fwd_packets")] = lf_new
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_mean")] = pert["fwd_packet_length_mean"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_max")] = pert["fwd_packet_length_max"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_min")] = pert["fwd_packet_length_min"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("fwd_packet_length_std")] = pert["fwd_packet_length_std"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("avg_fwd_segment_size")] = pert["fwd_packet_length_mean"].iloc[rows]
        out.iloc[rows, out.columns.get_loc("max_packet_length")] = np.maximum(
            pert.iloc[rows]["fwd_packet_length_max"].to_numpy(dtype=np.float64),
            orig.iloc[rows]["bwd_packet_length_max"].to_numpy(dtype=np.float64),
        )
        out.iloc[rows, out.columns.get_loc("min_packet_length")] = np.minimum(
            np.where(
                nf.iloc[rows].to_numpy(dtype=np.float64) > 0,
                pert.iloc[rows]["fwd_packet_length_min"].to_numpy(dtype=np.float64),
                1e9,
            ),
            np.where(
                nb.iloc[rows].to_numpy(dtype=np.float64) > 0,
                orig.iloc[rows]["bwd_packet_length_min"].to_numpy(dtype=np.float64),
                1e9,
            ),
        )

    # Delay-only and combined category-B IAT/duration fields and category-C fields remain unchanged.
    return out
