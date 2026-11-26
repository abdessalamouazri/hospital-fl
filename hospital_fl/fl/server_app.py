"""Flower ServerApp: owns the global model, never touches patient data.

Order of a run: query round (pool scaler + prior) -> up to `rounds` FedAvg
rounds with the pooled statistics in every round's config, stopping early
when the aggregated validation loss stalls -> save the best round's weights
and the model card.
"""
from flwr.app import ArrayRecord, Context
from flwr.serverapp import Grid, ServerApp

from hospital_fl import settings
from hospital_fl.fl import moments
from hospital_fl.fl.strategy import ReportingFedAvg
from hospital_fl.model import bundle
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

    pooled = moments.collect(grid, cfg)
    bus.publish("moments_pooled", **pooled)

    strategy = ReportingFedAvg(
        bus, patience=int(cfg["train"].get("patience", 0)), min_delta=float(cfg["train"].get("min_delta", 0.0)),
        min_available_nodes=n_hospitals,
        min_train_nodes=n_hospitals, min_evaluate_nodes=n_hospitals,
    )
    result = strategy.start(
        grid=grid,
        initial_arrays=ArrayRecord(model.state_dict()),
        num_rounds=cfg["train"]["rounds"],
        train_config=moments.shared_config(pooled),
        evaluate_config=moments.shared_config(pooled),
        should_stop=strategy.should_stop,
    )

    best = strategy.best
    model.load_state_dict(best["arrays"].to_torch_state_dict())
    card = bundle.save(REPORTS_DIR, model, pooled, cfg, context.run_id)
    final = result.evaluate_metrics_clientapp.get(best["round"], {})
    bus.publish("run_finished", final_metrics=dict(final), best_round=best["round"],
                rounds_run=len(result.evaluate_metrics_clientapp), fixes=card["fixes"],
                parameters=card["model"]["parameters"], hidden_units=cfg["model"]["hidden_units"],
                model_path=str(REPORTS_DIR / bundle.WEIGHTS), card_path=str(REPORTS_DIR / bundle.CARD))
