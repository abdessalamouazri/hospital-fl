"""FedAvg that publishes every aggregated round to the event bus."""
from flwr.serverapp.strategy import FedAvg

from hospital_fl.report.observer import Publisher


class ReportingFedAvg(FedAvg):
    def __init__(self, bus: Publisher, **kwargs) -> None:
        super().__init__(**kwargs)
        self.bus = bus

    def aggregate_train(self, server_round, replies):
        arrays, metrics = super().aggregate_train(server_round, replies)
        self.bus.publish("round_trained", round=server_round,
                         clients=len(replies), **dict(metrics or {}))
        return arrays, metrics

    def aggregate_evaluate(self, server_round, replies):
        metrics = super().aggregate_evaluate(server_round, replies)
        self.bus.publish("round_evaluated", round=server_round,
                         clients=len(replies), **dict(metrics or {}))
        return metrics
