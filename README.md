# hospital-fl: federated learning across four hospitals

Five hospitals, four from the UCI Heart Disease dataset (Cleveland, Hungary,
Switzerland, VA Long Beach) and one with a different record format (Tehran,
Z-Alizadeh Sani cohort), each train a small model on their own patients. Only model weights travel to the server, which averages them
(FedAvg). Patient rows never leave the hospital process or container.

## Transparency contract

| What | Where it is visible |
|------|---------------------|
| Every parameter (columns, dropped columns, seed, rounds, lr, ...) | `config.yaml` |
| Why columns were dropped | `reports/data_profile.md` (`python scripts/profile_data.py`) |
| Per-hospital cleaning steps, row counts, scaler mean/scale | `reports/hospital_<name>.jsonl` |
| Per-round aggregated loss / accuracy, model architecture, pooled scaler + prior | `reports/server.jsonl` |
| Final global weights | `reports/global_model.pt` |
| Model card: features, pooled scaler/prior, per-hospital prior, active fixes | `reports/global_model.json` |

## Layout

```
config.yaml              all parameters
hospital_fl/
  settings.py            loads config, derives feature list
  data/                  loader -> cleaner (audited steps, gap strategy) -> splitter (train/val/test,
                         imputation fitted on train) -> encode (one-hot + missing flags);
                         adapters.py maps a foreign schema (Tehran) onto the UCI columns
  model/                 HeartMLP (hidden_units list, [] = logistic), train (FedProx) / evaluate,
                         bundle (model card), inference, explain (which inputs moved the logit)
  augment/               AI data augmentation: per-hospital conditional VAE (cvae.py), sampling +
                         snapping to valid rows (synth.py, snap.py), frozen rows + switch (store.py),
                         realism checks (fidelity.py), readable sample patients (show.py)
  ui/                    Streamlit pages: client (QR scan / manual entry), monitor (live run,
                         per-hospital curves, ledger), inspector; theme.py, qr.py
  fl/                    Factory (hospital.py), ClientApp, ServerApp, ReportingFedAvg (best round,
                         early stopping), moments.py (pooled scaler query round), scaling.py
  report/                Observer pattern (EventBus + console + JSON), sweep.py (one-s.e. rule),
                         metrics.py (AUC, calibration, ...), tables.py (Markdown)
tests/                   pytest, incl. the 70-line rule
docker/                  Dockerfile + compose (SuperLink + 4 SuperNodes)
scripts/profile_data.py  missing-value evidence
scripts/select_model.py  federated hyperparameter sweep
scripts/evaluate_model.py, baselines.py   evaluation reports
scripts/augment_data.py  synthetic rows -> data/synthetic/, realism report -> reports/synthetic_fidelity.md
scripts/compare_runs.py  real-data run vs augmented run on the same test rows -> reports/augmentation.md
scripts/fetch_tehran.py  download + map the Tehran cohort -> data/raw/tehran.data
scripts/predict.py       score one patient from the CLI
scripts/ui.py            the interfaces: / (client), /monitor, /inspector
scripts/app.py           the inspector page on its own
docs/interface-sketches.html   the layout variants the interfaces were chosen from
```

Design patterns: **Factory** (`fl/hospital.py` builds a Hospital from a Flower
Context) and **Observer** (`report/observer.py`; training code publishes
events, listeners print and persist them).

## Run locally (simulation, 5 virtual hospitals)

```
py -3.12 -m venv .venv && .venv\Scriptsctivate     # 3.12: ray has no 3.14 wheel yet
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e . "flwr[simulation]" pytest tabulate
scriptsetch_data.ps1                                 # downloads the four UCI files
python scriptsetch_tehran.py                         # downloads + maps the Tehran cohort
python scripts\profile_data.py                         # evidence for drop_columns
set PYTHONUTF8=1
flwr run . local-sim --stream
pytest
```

Reports are written next to `config.yaml`. `HOSPITAL_FL_ROOT` overrides the
project root when the working directory is not the project (Docker sets it).
The `local-sim` federation is defined in Flower's user config
(`~/.flwr/config.toml`): `options.num-supernodes` must equal the number of
hospitals in `config.yaml` (5), or the server waits for nodes forever.
Report files append across runs; every event carries the Flower `run_id`.
`flwr run` packs the app by walking the whole project before applying
`.gitignore`; with `video/node_modules` present (26 000 files) the run sits
at "Using SuperLink" for about 20 minutes. Delete that folder before training
(`npm ci` in `video/` restores it) or run the video build elsewhere.

## Run with Docker (real server + 5 client containers)

```
docker compose -f docker/compose.yaml up --build -d   # SuperLink + 5 SuperNodes
flwr run . docker --stream                            # submits the app, streams rounds
docker compose -f docker/compose.yaml down
```

The SuperLink exposes one HTTP API on port 9093; SuperNodes connect to it
inside the compose network and `flwr run` connects from the host. Each
hospital container sees exactly one data file, mounted read-only.

## Training fixes (switches in `config.yaml`)

The first run (all switches off) reached 0.77 global accuracy but only 0.52 at
VA Long Beach, below its 0.79 majority baseline. Three causes, three fixes:

| Cause | Fix | Switch | Where |
|-------|-----|--------|-------|
| Label shift: VA is 79% sick, the model learned a 54% prior | shift every logit by logit(π_hospital) − logit(π_global) at inference | `fixes.prior_correction` | `fl/scaling.py`, `model/inference.py` |
| Four scalers, one network: the same patient gets four different z-scores | one query round pools per-hospital sums (never rows) into one mean/std | `fixes.scaler: global` | `fl/moments.py`, `fl/scaling.py` |
| Client drift: the 70% majority drags the average every round | fewer local steps and FedProx term μ/2·‖w − w_global‖² | `train.local_epochs`, `train.proximal_mu` | `model/trainer.py` |

What leaves a hospital in the query round: per-feature sum and sum of squares,
row count and number of positives. All of it is published in the reports.

## Interfaces

The server writes `reports/global_model.pt` (weights) and
`reports/global_model.json` (model card). Every interface loads them and shows
every intermediate number: encoded inputs, z-scores, raw logit, prior shift,
probability.

```
pip install -e .[ui]
streamlit run scripts\ui.py                         # three pages, one app
python scripts\predict.py va thalach=150 age=63     # CLI, JSON output
python scripts\predict.py --all thalach=150         # same patient at every hospital
```

| page | for whom | what it does |
|------|----------|--------------|
| `/` client | nurse or doctor, one patient | scan the intake sheet's QR code (camera or photo) or type the eight values; "exercise test not done" imputes the three exercise inputs the way training did; result as a word, a bar, the same patient at every hospital, the inputs that moved the logit, and the full breakdown one tap down. "Print this patient's QR" makes the code for the sheet: it encodes a link to this page with the values, so a phone camera opens it prefilled (`ui.client_url`). Values only, no identifier. |
| `/monitor` | the team running a federation | pick a run (live runs refresh every 5 s): round progress and why it stopped, what left the hospitals in the query round, one test-loss curve per hospital on a shared scale (the one with the highest loss drawn in red and named), the server's curves, the round table, each hospital's data audit, and a ledger of every event saying what crossed the hospital boundary. Reads `reports/*.jsonl`. |
| `/inspector` | the engineer | the original tester: eight raw inputs in the sidebar, every intermediate number. |

![client page](docs/shots/client.png) ![monitor page](docs/shots/monitor.png)

The layouts were chosen from sketched variants (`docs/interface-sketches.html`):
monitor "control room", client "phone first", tone "clinical lab report".
The QR payload is `{"v": 1, "hospital": ..., "age": ..., ...}`; the scanner
accepts the link, the bare token or raw JSON (`hospital_fl/ui/qr.py`).

## Select, evaluate, compare

```
python scripts\select_model.py      # federated sweep, 42 runs -> reports/model_selection.md
python scripts\evaluate_model.py    # per-hospital AUC, sensitivity, calibration -> reports/evaluation.md
python scripts\baselines.py         # central MLP / logistic / GBDT on the same splits -> reports/baselines.md
python scripts\augment_data.py      # AI synthetic rows per hospital + realism report (Phase 8d)
python scripts\compare_runs.py real augmented   # side-by-side report of two kept bundles
```

## Results (10 rounds, seed 42; simulation and Docker give the same numbers)

Test accuracy of the final global model per hospital, for three settings of
the switches above. Run ids are in `reports/server.jsonl`.

| Hospital | Test rows | Majority baseline | No fix | Pooled scaler + prior | + 1 epoch + FedProx μ=0.1 |
|----------|----------:|------------------:|-------:|----------------------:|--------------------------:|
| Cleveland | 61 | 0.54 | 0.852 | 0.885 | 0.885 |
| Hungary | 59 | 0.64 | 0.797 | 0.780 | 0.814 |
| Switzerland | 24 | 0.92 | 0.792 | 0.875 | 0.875 |
| VA Long Beach | 29 | 0.79 | 0.517 | 0.759 | 0.759 |
| **Weighted global** | 173 | | **0.769** | **0.827** | **0.838** |
| Global test loss | | | 0.682 | 0.418 | 0.409 |

VA's test loss on the global model used to climb from 0.99 to 1.71 over the
ten rounds (client drift); with the fixes it stays between 0.50 and 0.57.
Honest footnote: with 29 and 24 test rows, VA and Switzerland still sit one
patient below their majority baselines. The fixes remove the drift and the
pipeline mismatch, not the class imbalance itself.

### Phase 6: keep every patient (imputation + one-hot inputs)

`impute.strategy: median` keeps the 68 rows that used to be dropped (59 of
them at VA), fills gaps with the hospital's own training medians, adds a 0/1
"was imputed" input for `thalach` and `trestbps`, and encodes chest-pain type
and resting ECG one-hot. Inputs 8 -> 15, parameters 161 -> 273. Same seed,
same fixes, 10 rounds. The test sets grow too, so the two rows are not on the
same patients: the new test set contains the harder rows (no exercise test).

| | rows kept | test rows | global acc | global loss | Cleveland | Hungary | Switzerland | VA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Phase 5 (drop gaps) | 852 | 173 | 0.838 | 0.409 | 0.885 | 0.814 | 0.875 | 0.759 |
| Phase 6 (impute) | 920 | 185 | 0.832 | 0.386 | 0.836 | 0.847 | 0.880 | 0.775 |

Each hospital now also holds a validation split (`data.val_fraction`), used
by Phase 7 for early stopping and model selection; the test rows are never
used for either.

### Phase 7: how the hidden layers and the number of rounds were chosen

Not by hand. `scripts/select_model.py` ran 42 real federations (3 seeds per
configuration, 20-round ceiling, early stopping with patience 3 on the
aggregated validation loss) and applied the one-standard-error rule: take the
simplest configuration whose mean validation loss is within one standard
error of the best, ignoring configurations that were still improving when
the ceiling cut them off. Full table: `reports/model_selection.md`.

| architecture (stage A) | params | val loss (mean ± s.e.) | test acc |
|---|---:|---:|---:|
| two layers of 16 | 545 | 0.413 ± 0.022 | 0.807 |
| 32 | 545 | 0.417 ± 0.017 | 0.805 |
| **logistic regression** | **16** | **0.425 ± 0.015** | **0.814** |
| 8 | 137 | 0.425 ± 0.014 | 0.800 |
| 16 | 273 | 0.431 ± 0.012 | 0.805 |

All five sit within one standard error of each other, so the rule picks the
16-weight logistic regression: on these 15 inputs the hidden layer buys
nothing measurable. Stage B (learning rate 0.003/0.01/0.03 × FedProx mu
0/0.1/0.5 on that model) landed between 0.424 and 0.428; the simplest
converged setting is lr 0.01, mu 0. The number of rounds is now decided per
run by early stopping (best round kept), not fixed in advance.

### Final model (logistic regression on 15 inputs, seed 42)

Early stopping kept round 14 of 17. Running the same configuration twice in
simulation, and once more across the five Docker containers, gave the same
metrics to 7 decimals (accuracy 0.8703, loss 0.3893, best round 14). Test rows, prior-corrected probability,
threshold 0.5 (`reports/evaluation.md` has validation rows, Brier score,
calibration error and a threshold table):

| Hospital | test rows | majority baseline | accuracy | AUC | sensitivity | specificity |
|----------|----------:|------------------:|---------:|----:|------------:|------------:|
| Cleveland | 61 | 0.541 | 0.885 | 0.952 | 0.821 | 0.939 |
| Hungary | 59 | 0.644 | 0.881 | 0.910 | 0.667 | 1.000 |
| Switzerland | 25 | 0.920 | 0.880 | – (2 healthy rows) | 0.957 | 0.000 |
| VA Long Beach | 40 | 0.750 | 0.825 | 0.847 | 1.000 | 0.300 |
| **All test rows** | 185 | 0.551 | **0.870** | **0.906** | 0.873 | 0.867 |

Long Beach is now above its majority baseline and misses no sick patient at
threshold 0.5; the price is 7 false alarms among 10 healthy patients, and
the threshold table shows 0.7 would keep sensitivity at 1.0 with 4 false
alarms. Switzerland has 2 healthy test patients, so its specificity and AUC
are not measurable.

**Price of privacy** (`reports/baselines.md`, same splits, trained centrally
on all 623 training rows pooled, no per-hospital prior):

| model | pooled test accuracy | AUC |
|-------|---------------------:|----:|
| federated logistic + prior correction (this project) | **0.870** | **0.906** |
| central, same architecture | 0.859 | 0.907 |
| central sklearn logistic regression | 0.854 | 0.908 |
| central gradient-boosted trees | 0.870 | 0.890 |

Keeping the data in the hospitals cost nothing measurable here: the federated
model matches the best central model, partly because the per-hospital prior
correction gives it something a single pooled model does not have.

### Phase 8: a fifth hospital with a different record format

Tehran (Z-Alizadeh Sani cohort, UCI id 412, 303 angiography patients) joins
through `scripts/fetch_tehran.py`: its columns are mapped onto the UCI schema
by the rules in `config.yaml -> sources.tehran` (age, sex, blood pressure,
chest-pain type, resting ECG and the angiography label map directly; the
exercise test was never done there, so heart rate, ST depression and
exercise angina are gaps filled by `impute.fallback` with their `_missing`
flags set). Inputs 15 -> 17, five SuperNodes. Early stopping now ignores
improvements under `train.min_delta` (0.001), ceiling 40 rounds.

Same model (logistic regression, lr 0.01, mu 0), seed 42, kept round 16 of 19
(`reports/evaluation.md`):

| Hospital | test rows | majority baseline | accuracy | AUC | sensitivity | specificity |
|----------|----------:|------------------:|---------:|----:|------------:|------------:|
| Cleveland | 61 | 0.541 | 0.836 | 0.937 | 0.714 | 0.939 |
| Hungary | 59 | 0.644 | 0.729 | 0.927 | 0.333 | 0.947 |
| Switzerland | 25 | 0.920 | 0.920 | – | 1.000 | 0.000 |
| VA Long Beach | 40 | 0.750 | 0.825 | 0.767 | 1.000 | 0.300 |
| **Tehran** | 61 | 0.705 | **0.787** | 0.795 | 0.977 | 0.333 |
| **All test rows** | 246 | 0.589 | **0.805** | **0.869** | 0.841 | 0.752 |

What the fifth site costs the first four: with the same encoding and stopping
rule but without Tehran, the 185 UCI test rows score 0.838; with Tehran they
score 0.811, Hungary falling most (sensitivity 0.667 -> 0.333). Treating
Tehran's chest-pain variable as unrecorded made things worse (pooled 0.793,
Tehran 0.738), so the mapping stays. Central baselines on the five-site
splits: logistic 0.846, same architecture 0.854, gradient-boosted trees 0.870
(`reports/baselines.md`). The four-site reports are kept as
`reports/evaluation_4hospitals.md` and `reports/baselines_4hospitals.md`.

Progress line, pooled test accuracy on the rows each phase had:
Phase 3-4 `0.769` -> Phase 5 fixes `0.838` -> Phase 6 data `0.832` ->
Phase 7 selection `0.870` (185 rows) -> Phase 8 five sites `0.805` (246 rows,
harder mix: 59% sick, one site without an exercise test).

### Phase 8d: AI data augmentation, with the real data kept apart

The school asked for the data to be augmented by an AI without losing the
true records. The raw files in `data/raw/` are untouched; synthetic patients
live in `data/synthetic/<hospital>.csv` with a `.json` audit (seed, rows,
generator settings, residual noise), made by `scripts/augment_data.py`:

- **Generator.** One small conditional variational autoencoder per hospital
  (`hospital_fl/augment/cvae.py`, latent 4, hidden 32, 300 epochs), fitted on
  that hospital's **real training rows only**, so no patient data leaves a site
  and each site's synthetic patients look like its own. Sampling decodes
  z ~ N(0, I) for a chosen label and adds the decoder's residual noise.
- **Valid rows by construction** (`snap.py`): 0/1 columns are Bernoulli draws,
  chest pain and ECG draw exactly one category, numeric columns take only
  values the hospital actually recorded (blood pressure 130/140, ST depression
  0/0.5/1), and a column flagged `_missing` holds the hospital's imputation
  value, exactly as real imputed patients do. Same sick/healthy ratio as the
  real rows, so the per-hospital prior is unchanged.
- **Realism gate** (`reports/synthetic_fidelity.md`): per-input means and
  standard deviations, correlation gap, copies of real patients, and a
  **detectability test**: a gradient-boosted classifier tries to tell real from
  synthetic rows (0.5 = indistinguishable; above 0.8 is flagged). Five real and
  five synthetic patients per hospital are printed side by side. The first
  generator was flagged everywhere (AUC 0.84 to 0.98: rows too smooth, sex
  always male at VA, blood pressures like 147); after the three snapping rules
  above every hospital passes (AUC 0.61 to 0.67, correlation gap 0.07 to 0.13,
  no copies except at Tehran where real patients already duplicate each other).
- **Where the rows go** (`augment.enabled` in `config.yaml`, default off):
  into the gradient steps only. Scaler moments, prior, FedAvg weight,
  validation and test use real patients only, in both runs.

Result on the same 246 real test rows (`reports/augmentation.md`,
`scripts/compare_runs.py real augmented`):

| | real data only (run 16786467691927858187) | real + AI-augmented (run 8360855776542104560) |
|---|---:|---:|
| training rows | 828 | 828 real + 828 synthetic |
| kept round / rounds run | 16 / 19 | 6 / 9 |
| pooled test accuracy | 0.805 | 0.805 |
| pooled test AUC | 0.869 | 0.873 |
| sensitivity / specificity | 0.841 / 0.752 | 0.807 / 0.802 |
| pooled validation accuracy | 0.812 | 0.779 |

Hungary (+0.034) and Tehran (+0.016) gain a little, Cleveland (-0.033) and VA
(-0.025) lose a little, the pooled score is unchanged and validation is worse.
That is the honest reading: a generator fitted on the real rows cannot add
information the real rows do not already contain, and an 18-parameter logistic
regression is not starved of data. The augmented run converges in fewer rounds
because every round takes twice the gradient steps. The served model stays
the real-data one (`reports/global_model.*`); the augmented bundle is kept as
`reports/global_model_augmented.*`, the real one also as `global_model_real.*`,
with `reports/evaluation_real.md` and `reports/evaluation_augmented.md`.

## Explainer videos

`video/` holds a Remotion project with two narrated walkthroughs.

**Version 3, `FiveHospitalsOneModel`** (17 scenes, about 13 minutes): the
problem and the five sites, the pipeline box by box, the eight raw inputs and
why a cardiologist asks for each, how they become 17 model inputs and one
probability, standardisation with the pooled scaler, the logistic regression
and the 42-run selection, cross-entropy and Adam, FedAvg over five hospitals,
the prior correction, the real 19-round run with early stopping, the results
with the price of the fifth site and of privacy, and a guided tour of the
client page (QR scan, manual entry, reading the result) and the monitor.
Numbers come from `video/src/data5.json`, generated from `reports/`;
screenshots from `video/public/shots/`.

**Version 2, `FourHospitalsOneModel`** (20 scenes, 16 minutes): the Phase 5
story on four hospitals with the MLP, every equation with its graph, and the
Long Beach case.

```powershell
cd video
npm install
py -3.12 -m pip install edge-tts                                   # neural English voice, needs internet
py -3.12 tools/make_voice.py tools/narration3.json voice3 voice3.json en-US-BrianNeural
npx remotion studio                                                # preview
npx remotion render FiveHospitalsOneModel out/five-hospitals-one-model.mp4
```

Narration lives in `video/tools/narration3.json` (v2: `narration.json`);
scene timings derive from the measured length of each clip, so editing the
text and re-running the voice script re-times the video.
