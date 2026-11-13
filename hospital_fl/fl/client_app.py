"""Flower ClientApp: one hospital trains and evaluates on its own data."""
from flwr.app import ArrayRecord, Context, Message, MetricRecord, RecordDict
from flwr.clientapp import ClientApp

from hospital_fl import settings
from hospital_fl.fl.hospital import Hospital, from_context
from hospital_fl.model import trainer
from hospital_fl.model.mlp import build_model

app = ClientApp()


def _model_from(msg: Message, hospital: Hospital):
    model = build_model(hospital.n_features, settings.load())
    model.load_state_dict(msg.content["arrays"].to_torch_state_dict())
    return model


def _reply(msg: Message, arrays: ArrayRecord | None, metrics: dict) -> Message:
    content = RecordDict({"metrics": MetricRecord(metrics)})
    content.update({"arrays": arrays} if arrays is not None else {})
    return Message(content, reply_to=msg)


@app.train()
def train(msg: Message, context: Context) -> Message:
    hospital = from_context(context)
    model = _model_from(msg, hospital)
    rnd = int(msg.content["config"]["server-round"])
    loss = trainer.train(model, hospital.split.x_train, hospital.split.y_train, settings.load())
    metrics = {"train_loss": loss, "num-examples": len(hospital.split.y_train)}
    hospital.bus.publish("local_train", hospital=hospital.name, round=rnd, **metrics)
    return _reply(msg, ArrayRecord(model.state_dict()), metrics)


@app.evaluate()
def evaluate(msg: Message, context: Context) -> Message:
    hospital = from_context(context)
    model = _model_from(msg, hospital)
    rnd = int(msg.content["config"]["server-round"])
    scores = trainer.evaluate(model, hospital.split.x_test, hospital.split.y_test)
    metrics = {**scores, "num-examples": len(hospital.split.y_test)}
    hospital.bus.publish("local_evaluate", hospital=hospital.name, round=rnd, **metrics)
    return _reply(msg, None, metrics)
