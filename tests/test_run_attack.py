from unittest.mock import Mock

import pytest

from scripts import run_attack


@pytest.fixture
def runner_io(monkeypatch):
    out = Mock()
    read_dataset = Mock()
    load_scorer = Mock()
    search = Mock()
    monkeypatch.setattr(run_attack.pd, "read_parquet", read_dataset)
    monkeypatch.setattr(run_attack, "load_scorer", load_scorer)
    monkeypatch.setattr(run_attack, "grid_attack", search)
    yield out
    out.mkdir.assert_not_called()
    read_dataset.assert_not_called()
    load_scorer.assert_not_called()
    search.assert_not_called()


@pytest.mark.parametrize(
    "tag", ["xgb_unsw", "xgb_unsw40_s1", "xgb_unsw40_s2", "xgb_unsw_nottl_s0"]
)
def test_conservative_mode_rejects_unsw_family_before_io(tag, runner_io):
    with pytest.raises(ValueError, match="does not support the custom UNSW perturbation"):
        run_attack.main([0.0], out=runner_io, tag=tag, execution_mode="conservative_sensitivity")


@pytest.mark.parametrize("kwargs", [{}, {"execution_mode": "blocked"}])
def test_runner_preserves_blocked_mode(kwargs, runner_io):
    with pytest.raises(run_attack.PrimaryExecutionNotApprovedError):
        run_attack.main([0.0], out=runner_io, **kwargs)


def test_runner_rejects_invalid_mode(runner_io):
    with pytest.raises(ValueError, match="execution_mode must be"):
        run_attack.main([0.0], out=runner_io, execution_mode="invalid")


@pytest.mark.parametrize(
    ("tag", "mode"),
    [
        ("xgb_improved", "conservative_sensitivity"),
        ("xgb_cic2018_improved", "conservative_sensitivity"),
        ("xgb_unsw40_s1", "historical"),
    ],
)
def test_supported_runner_modes_reach_budget_validation(tag, mode, runner_io):
    with pytest.raises(ValueError, match="eps_list cannot contain negative values"):
        run_attack.main([-1.0], out=runner_io, tag=tag, execution_mode=mode)
