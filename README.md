# hospital-fl: federated learning across four hospitals

Four real hospitals from the UCI Heart Disease dataset (Cleveland, Hungary,
Switzerland, VA Long Beach) each train a small neural network on their own
patients. Only model weights travel to the server, which averages them
(FedAvg). Patient rows never leave the hospital process or container.

## Transparency contract

| What | Where it is visible |
|------|---------------------|
| Every parameter (columns, dropped columns, seed, rounds, lr, ...) | `config.yaml` |
| Why columns were dropped | `reports/data_profile.md` (`python scripts/profile_data.py`) |
| Per-hospital cleaning steps, row counts, scaler mean/scale | `reports/hospital_<name>.jsonl` |
| Per-round aggregated loss / accuracy, model architecture | `reports/server.jsonl` |
| Final global weights | `reports/global_model.pt` |

## Layout

```
config.yaml              all parameters
hospital_fl/
  settings.py            loads config, derives feature list
  data/                  loader -> cleaner (audited pipeline) -> splitter
  model/                 HeartMLP + train/evaluate functions
  fl/                    Factory (hospital.py), ClientApp, ServerApp, ReportingFedAvg
  report/                Observer pattern: EventBus + console + JSON listeners
tests/                   pytest, incl. the 70-line rule
docker/                  Dockerfile + compose (SuperLink + 4 SuperNodes)
scripts/profile_data.py  missing-value evidence
```

Design patterns: **Factory** (`fl/hospital.py` builds a Hospital from a Flower
Context) and **Observer** (`report/observer.py`; training code publishes
events, listeners print and persist them).

## Run locally (simulation, 4 virtual hospitals)

```
py -3.12 -m venv .venv && .venv\Scriptsctivate     # 3.12: ray has no 3.14 wheel yet
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e . "flwr[simulation]" pytest tabulate
scriptsetch_data.ps1                                 # downloads the four UCI files
python scripts\profile_data.py                         # evidence for drop_columns
set PYTHONUTF8=1
flwr run . local-sim --stream
pytest
```

Reports are written next to `config.yaml`. `HOSPITAL_FL_ROOT` overrides the
project root when the working directory is not the project (Docker sets it).
Report files append across runs; every event carries the Flower `run_id`.

## Run with Docker (real server + 4 client containers)

```
docker compose -f docker/compose.yaml up --build -d   # SuperLink + 4 SuperNodes
flwr run . docker --stream                            # submits the app, streams rounds
docker compose -f docker/compose.yaml down
```

The SuperLink exposes one HTTP API on port 9093; SuperNodes connect to it
inside the compose network and `flwr run` connects from the host. Each
hospital container sees exactly one data file, mounted read-only.

## Results (10 rounds, seed 42, identical in simulation and Docker)

| Hospital | Train rows | Test rows | Test accuracy |
|----------|-----------:|----------:|--------------:|
| Cleveland | 242 | 61 | 0.85 |
| Hungary | 233 | 59 | 0.80 |
| Switzerland | 92 | 24 | 0.79 |
| VA Long Beach | 112 | 29 | 0.52 |
| **Weighted global** | | 173 | **0.77** |

VA is the hardest site: 28% of its rows were dropped for missing values and
its feature distribution differs most from the others (non-IID data).
```
