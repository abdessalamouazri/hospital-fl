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

## Phase 5 - Training fixes + interface (done)
Diagnosis (see the explainer video): the global model failed at VA Long Beach
for three reasons. Each has a fix behind a switch in `config.yaml`:
- Label shift -> `fixes.prior_correction`: logits shifted by
  logit(pi_hospital) - logit(pi_global) at inference (`fl/scaling.py`).
- Four scalers, one network -> `fixes.scaler: global`: a query round pools
  per-hospital sums into one mean/std before training (`fl/moments.py`).
- Client drift -> `train.local_epochs: 1` and FedProx `train.proximal_mu`
  (`model/trainer.py`).
- Server writes `reports/global_model.json` (model card) next to the weights.
- Interface to test the finished model: `streamlit run scripts/app.py` and
  `python scripts/predict.py <hospital> thalach=150 ...`.
- Result: global 0.769 -> 0.838, VA 0.517 -> 0.759.

## Phase 6 - More data from what we already have (done)
Goal: stop discarding 68 patients (59 of them from VA) and give the model the
categories a doctor sees.
- `impute.strategy: median`: gaps filled per hospital with that hospital's
  training medians (fitted on train rows only, applied to val/test).
  `drop` keeps the old behaviour for comparison.
- `data.missing_indicators`: a 0/1 input per listed column, 1 when the value
  was imputed ("exercise test not done" is itself a signal).
- `data.zero_is_missing`: a blood pressure of 0 is a recording gap.
- `data.one_hot`: chest pain type (4 classes) and resting ECG (3 classes)
  become one-hot inputs instead of ordinal numbers. Inputs go 8 -> 15.
- `data.val_fraction`: a validation split per hospital, next to the test
  split, so later phases can select models without touching test rows.
- Model card records the encoding; the UI keeps the 8 raw inputs.
- Result (same seed, 10 rounds): 920 rows instead of 852, test loss 0.409 ->
  0.386, VA 0.759 (29 rows) -> 0.775 (40 harder rows). README has the table.

## Phase 7 - Model selection done properly (done)
Goal: every hyperparameter justified by a number, not a guess.
- `model.hidden_units` is a list: `[]` = logistic regression, `[16, 16]` = two
  layers. Parameter count printed in the model card.
- Server-side early stopping on the aggregated validation loss
  (`train.patience: 3`), keeping the best round's weights; `train.rounds: 20`
  is a ceiling, not a choice.
- `scripts/select_model.py`: 42 real Flower runs, 3 seeds each. Stage A
  (architecture) found all five candidates within one standard error of each
  other (val loss 0.413-0.431), so the one-standard-error rule picked
  logistic regression (16 weights). Stage B on it: every learning rate / mu
  pair within 0.424-0.428; configurations still improving at the ceiling are
  not candidates, which leaves lr 0.01, mu 0. Table: `reports/model_selection.md`.
- Finding: on these 15 inputs the hidden layer buys nothing measurable.
  The MLP code stays (one config line) for the video and for comparison.
- Evaluation beyond accuracy: `scripts/evaluate_model.py` (AUC, sensitivity,
  specificity, Brier, calibration error, confusion matrix, VA threshold table)
  and `scripts/baselines.py` (central MLP / logistic / GBDT on the same splits).
- External test cohort: searched; the only public sets with these attributes
  are the four UCI sites and Statlog, which overlaps them, so none is used.

## Phase 7b - Early stopping with a minimum improvement (done)
`train.min_delta: 0.001`: an improvement of the aggregated validation loss
smaller than this does not count and does not replace the kept round (Keras
semantics). Without it the five-hospital run crept down by 0.0003 per round
and hit the 20-round ceiling; the ceiling is now 40 and runs stop on their own.

## Phase 8 - A fifth hospital with a different schema (done)
Reopened 2026-11-15 at the user's request ("we need to add more data").
- Cohort: Z-Alizadeh Sani (UCI id 412, CC BY 4.0), 303 angiography patients
  from Tehran, 56 columns, 216 with coronary artery disease. The only public
  cohort that is not a repackaging of the four UCI files.
- `hospital_fl/data/adapters.py` maps it onto the 14 UCI columns with four
  rule kinds (copy, equals, first_flag, above), all listed in
  `config.yaml -> sources.tehran`; `scripts/fetch_tehran.py` downloads,
  maps and writes `data/raw/tehran.data` plus `reports/tehran_mapping.json`.
  age, sex, blood pressure, chest-pain type, resting ECG and the label map
  directly; the exercise test (thalach, oldpeak, exang) was never done there
  ("Exertional CP" is N for all 303 rows), so those are gaps.
- `impute.fallback` fills a column a hospital never observed; its `_missing`
  flag is 1 for every patient there, so a linear model absorbs the constant.
  Inputs 15 -> 17. The model card now carries each hospital's fill values so
  the client page can score a patient whose exercise test was not done.
- Docker compose and the local simulation run 5 SuperNodes.
- Result (seed 42, kept round 16 of 19): pooled test accuracy 0.805 over 246
  rows, AUC 0.869; Tehran 0.787 against a 0.705 majority baseline, AUC 0.795.
  Price on the four UCI sites: Cleveland 0.836, Hungary 0.729, Switzerland
  0.920, VA 0.825 (0.811 pooled over those 185 rows). Ablation with the same
  encoding and stopping rule but without Tehran: 0.838 on the same 185 rows,
  so Tehran costs the original sites about 2.7 points, Hungary most (its
  sensitivity fell from 0.667 to 0.333). A second run with Tehran's chest-pain
  variable treated as unrecorded was worse (pooled 0.793, Tehran 0.738), so
  the mapping stays. Central baselines on the same 5-site splits: logistic
  0.846, same-arch 0.854, GBDT 0.870 (reports/baselines.md).
- Honest reading: a fifth site with a different schema and a different
  chest-pain construct makes the federation more realistic and the pooled
  number lower. Hungary's drop is the next thing to understand (Phase 9:
  per-hospital calibration and thresholds; Phase 7's sweep rerun on 5 sites).

## Phase 8b - Two interfaces (done)
Sketched as variants (`docs/interface-sketches.html`), user chose monitor
"control room", client "phone first", tone "clinical lab report".
- `streamlit run scripts/ui.py`: `/` client (QR scan by camera or photo,
  manual entry with clinical labels, "exercise test not done", decision word
  and bar, same patient at every hospital, the inputs that moved the logit,
  full breakdown, QR maker that encodes a prefilled link), `/monitor` (run
  picker, live refresh, rail with status and what left each hospital,
  per-hospital test-loss small multiples, server curves, round table, data
  audit, ledger of every event), `/inspector` (the Phase 5 page).
- `hospital_fl/model/explain.py`: gradient x input attributions, exact for
  logistic regression (they add up to the raw logit).
- `hospital_fl/ui/qr.py`: segno to make, zxing-cpp to read; payload is a link
  with `?p=<urlsafe base64 JSON>`; values only, no identifier.

## Phase 8c - Explainer video, version 3 (done)
17 scenes on the five-site project: pipeline, inputs and output, training,
results, and how to use the client page and the monitor. `video/`,
composition `FiveHospitalsOneModel`, narration `tools/narration3.json`.

## Phase 8d - AI data augmentation, true data kept apart (done)
Goal (asked by the school): augment the data with an AI model without losing
or altering the real records, and show what it changes.
- `hospital_fl/augment/`: conditional VAE per hospital fitted on its real
  TRAIN rows only; sampling adds residual noise; `snap.py` makes every row
  valid (Bernoulli for 0/1, one category per one-hot group, numeric values
  snapped to those the hospital recorded, flagged columns = fill value).
- `scripts/augment_data.py` freezes `data/synthetic/<hospital>.csv` (+ .json
  audit) and writes `reports/synthetic_fidelity.md`: marginals, correlation
  gap, copies vs real twins, detectability AUC (flag > 0.8), 5 real + 5
  synthetic sample patients per hospital. First version flagged everywhere
  (0.84-0.98); after the snapping rules 0.61-0.67 everywhere.
- `augment.enabled` (default false) adds the frozen rows to the gradient
  steps only; scaler, prior, FedAvg weight, val/test stay real.
- `scripts/compare_runs.py real augmented` -> `reports/augmentation.md`.
- Result: pooled test accuracy 0.805 in both runs (AUC 0.869 -> 0.873,
  sensitivity 0.841 -> 0.807, specificity 0.752 -> 0.802), validation 0.812
  -> 0.779, kept round 16/19 -> 6/9. No real gain: the generator only
  re-expresses the real rows. Served model stays the real-data one.

## Phase 9 - Smarter inference (partly done)
- Done here: per-prediction attributions in the client page; "exercise test
  not done" uses the imputation path with the hospital's own fill values.
- Next: per-hospital calibration (temperature on the corrected logit) and a
  decision threshold chosen from the cost of a missed case, not fixed at 0.5.
- Confidence interval per prediction from several seeds (deep ensemble).
- Rerun `scripts/select_model.py` on the five-site federation.

## Phase 10 - Stronger privacy (next)
- Secure aggregation (Flower SecAgg+) so the server never sees one
  hospital's weights, only the sum.
- Optional differential privacy (Flower DP mods); the privacy budget epsilon
  is printed in the report and the model card.
- Query round audited the same way: only sums leave, now masked.

## Phase 11 - Report, CI (next)
- (Baselines moved to Phase 7: `reports/baselines.md`.)
- `scripts/make_report.py`: one Markdown run report from the JSON Lines
  events (parameters, data audit, per-round table, selection table, card).
- Reproducibility check: two runs with the same seed give identical metrics.
- CI: pytest + the 70-line rule on every push.

## Rules in force
No co-author lines in commits. No file above 70 lines (enforced by
`tests/test_rules.py`). No nested conditionals: dispatch dicts, early returns,
polymorphism. Every parameter lives in `config.yaml` and shows up in a report.
