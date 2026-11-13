"""Flower ServerApp: owns the global model, never touches patient data."""
import torch
from flwr.app import ArrayRecord, ConfigRecord, Context
from flwr.serverapp import Grid, ServerApp

from hospital_fl import settings
from hospital_fl.fl.strategy import ReportingFedAvg
from hospital_fl.model.mlp import build_model, describe
from hospital_fl.report.bus_factory import REPORTS_DIR, make_bus

app = ServerApp()


@app.main()
def main(grid: Grid, context: Context) -> None:
    cfg = settings.load()
    bus = make_bus("server", context.run_id)
    model = build_model(len(settings.features(cfg)), cfg)
    n_hospitals = len(cfg["data"]["hospitals"])
    bus.publish("run_started", config=cfg, model=describe(model),
                features=settings.features(cfg), expected_clients=n_hospitals)

    strategy = ReportingFedAvg(
        bus, min_available_nodes=n_hospitals,
        min_train_nodes=n_hospitals, min_evaluate_nodes=n_hospitals,
    )
    result = strategy.start(
        grid=grid,
        initial_arrays=ArrayRecord(model.state_dict()),
        num_rounds=cfg["train"]["rounds"],
        train_config=ConfigRecord({"local_epochs": cfg["train"]["local_epochs"]}),
    )

    model.load_state_dict(result.arrays.to_torch_state_dict())
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), REPORTS_DIR / "global_model.pt")
    final = result.evaluate_metrics_clientapp.get(cfg["train"]["rounds"], {})
    bus.publish("run_finished", final_metrics=dict(final),
                model_path=str(REPORTS_DIR / "global_model.pt"))
