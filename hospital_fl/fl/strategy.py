"""FedAvg that publishes every aggregated round to the event bus, remembers
the best round by aggregated validation loss, and tells the server when to
stop (early stopping: config.yaml -> train.patience, 0 = off; an improvement
smaller than train.min_delta does not count, as in Keras)."""
import math

from flwr.serverapp.strategy import FedAvg

from hospital_fl.report.observer import Publisher


class ReportingFedAvg(FedAvg):
    def __init__(self, bus: Publisher, patience: int = 0, min_delta: float = 0.0, **kwargs) -> None:
        super().__init__(**kwargs)
        self.bus = bus
        self.patience = patience
        self.min_delta = min_delta
        self.latest = None  # arrays aggregated in the current round
        self.best = {"round": 0, "val_loss": math.inf, "arrays": None}

    def aggregate_train(self, server_round, replies):
        arrays, metrics = super().aggregate_train(server_round, replies)
        self.latest = arrays
        self.bus.publish("round_trained", round=server_round,
                         clients=len(replies), **dict(metrics or {}))
        return arrays, metrics

    def aggregate_evaluate(self, server_round, replies):
        metrics = super().aggregate_evaluate(server_round, replies)
        values = dict(metrics or {})
        self.best = better_of(self.best, server_round, float(values.get("val_loss", math.inf)), self.latest, self.min_delta)
        self.bus.publish("round_evaluated", round=server_round, clients=len(replies),
                         best_round=self.best["round"], **values)
        return metrics

    def should_stop(self, server_round: int, result) -> bool:
        """Stop when validation loss has not improved for `patience` rounds."""
        return stale_for(server_round, self.best["round"], self.patience)


def better_of(best: dict, rnd: int, val_loss: float, arrays, min_delta: float = 0.0) -> dict:
    """This round replaces the best only if it improves validation loss by more than min_delta."""
    candidate = {"round": rnd, "val_loss": val_loss, "arrays": arrays}
    return {True: candidate, False: best}[val_loss < best["val_loss"] - min_delta]


def stale_for(rnd: int, best_round: int, patience: int) -> bool:
    """Early-stopping rule as a pure function (patience 0 disables it)."""
    return patience > 0 and rnd - best_round >= patience
