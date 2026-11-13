# Project phases

Each phase ends with something runnable and a short review together.

## Phase 1 - Data (done)
- Download the four hospital files (`scripts/fetch_data.ps1`).
- Profile missing values -> `reports/data_profile.md`.
- Decide and document `drop_columns` in `config.yaml`.
- Cleaning pipeline with an audit dict per step; per-hospital stratified split.
- Tests: cleaner, splitter.

## Phase 2 - Model (done)
- `HeartMLP` (8 -> 16 -> 1), BCE loss, Adam. Shape and hyperparameters from config.
- `trainer.train` / `trainer.evaluate` as pure functions.
- Tests: forward shape, parameter count, Flower round-trip, loss decreases.

## Phase 3 - Federation (done)
- Flower ClientApp (train / evaluate per hospital) and ServerApp (FedAvg).
- Factory pattern builds a Hospital from the Flower Context.
- Observer pattern publishes every event to console + JSON reports.
- Local simulation run verified: 10 rounds, 4 hospitals, 0.77 global accuracy.

## Phase 4 - Docker (done)
- One image, compose with SuperLink + 4 SuperNodes.
- Each hospital container mounts only its own data file, read-only.
- Verified: full run across 5 containers gives the same metrics as simulation.

## Phase 5 - Transparency report (next)
- `scripts/make_report.py`: turn the JSON Lines events into one Markdown run report
  (parameters, per-hospital data audit, per-round metrics table, final model).
- Optional: plot accuracy per round.

## Phase 6 - Hardening (next)
- Baseline comparison: central training on pooled data vs federated, to show
  the privacy cost in accuracy.
- Reproducibility check: two runs with the same seed give the same metrics.
- CI: run pytest + the 70-line rule on every push.

## Rules in force
No co-author lines in commits. No file above 70 lines (enforced by
`tests/test_rules.py`). No nested conditionals: dispatch dicts, early returns,
polymorphism. Every parameter lives in `config.yaml` and shows up in a report.
