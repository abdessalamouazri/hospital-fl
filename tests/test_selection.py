"""Early stopping (strategy) and the one-standard-error selection rule (sweep)."""
import math

from hospital_fl.fl.strategy import better_of, stale_for
from hospital_fl.report import sweep


def test_best_round_tracks_lowest_validation_loss():
    best = {"round": 0, "val_loss": math.inf, "arrays": None}
    for rnd, loss in [(1, 0.6), (2, 0.5), (3, 0.55), (4, 0.5)]:
        best = better_of(best, rnd, loss, arrays=f"w{rnd}")
    assert best == {"round": 2, "val_loss": 0.5, "arrays": "w2"}   # ties keep the earlier round


def test_min_delta_ignores_tiny_improvements():
    best = {"round": 1, "val_loss": 0.5, "arrays": "w1"}
    assert better_of(best, 2, 0.4995, "w2", min_delta=0.001)["round"] == 1   # 0.0005 better: not an improvement
    assert better_of(best, 2, 0.498, "w2", min_delta=0.001)["round"] == 2


def test_patience_rule():
    assert not stale_for(rnd=5, best_round=3, patience=3)
    assert stale_for(rnd=6, best_round=3, patience=3)
    assert not stale_for(rnd=100, best_round=1, patience=0)         # 0 disables early stopping


def _row(name, seed, params, val, mu=0.0, lr=0.01):
    return {"name": name, "seed": seed, "parameters": params, "best_round": 5, "val_loss": val,
            "accuracy": 0.8, "loss": val, "proximal_mu": mu, "learning_rate": lr}


def test_one_se_rule_prefers_the_simplest_model_within_one_se():
    rows = [_row("h32", s, 300, v) for s, v in zip(range(3), [0.40, 0.42, 0.41])]      # best mean 0.41, sem ~0.006
    rows += [_row("h16", s, 161, v) for s, v in zip(range(3), [0.41, 0.42, 0.415])]    # within one s.e.
    rows += [_row("linear", s, 9, v) for s, v in zip(range(3), [0.50, 0.52, 0.51])]    # clearly worse
    summary = sweep.summarise(rows)
    chosen = sweep.one_se_choice(summary)
    assert chosen["name"] == "h16"
    assert {s["name"]: s["runs"] for s in summary} == {"h32": 3, "h16": 3, "linear": 3}


def test_one_se_rule_skips_configs_that_hit_the_round_ceiling():
    rows = [_row("slow", 0, 16, 0.40, lr=0.003) | {"best_round": 20}, _row("fast", 0, 16, 0.40, lr=0.01) | {"best_round": 9}]
    assert sweep.one_se_choice(sweep.summarise(rows), ceiling=20)["name"] == "fast"
    assert sweep.one_se_choice(sweep.summarise(rows))["name"] == "slow"      # no ceiling given: plain rule


def test_one_se_rule_breaks_ties_by_smaller_mu_then_lr():
    rows = [_row("lr0.01_mu0.5", 0, 161, 0.40, mu=0.5), _row("lr0.01_mu0.0", 0, 161, 0.40, mu=0.0),
            _row("lr0.03_mu0.0", 0, 161, 0.40, mu=0.0, lr=0.03)]
    assert sweep.one_se_choice(sweep.summarise(rows))["name"] == "lr0.01_mu0.0"


def test_markdown_marks_the_choice():
    summary = sweep.summarise([_row("a", 0, 9, 0.5), _row("b", 0, 161, 0.4)])
    text = sweep.markdown("Stage", summary, sweep.one_se_choice(summary))
    assert "| b | 1 | 161 |" in text and "**chosen**" in text and "**b**" in text
