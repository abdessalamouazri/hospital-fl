"""Flower ClientApp: one hospital answers three kinds of message.

query    -> sums of its training features and labels (no rows), once per run,
            plus its own scaler and imputation values
train    -> local epochs on standardised data (real + any synthetic rows), returns weights + n
evaluate -> loss/accuracy on its own validation and test rows, with the
            configured prior shift (val drives early stopping on the server)
"""
from flwr.app import ArrayRecord, ConfigRecord, Context, Message, MetricRecord, RecordDict
from flwr.clientapp import ClientApp

from hospital_fl import settings
from hospital_fl.fl import scaling
from hospital_fl.fl.hospital import Hospital, from_context
from hospital_fl.model import trainer
from hospital_fl.model.mlp import build_model

app = ClientApp()


def _model_from(msg: Message, hospital: Hospital):
    model = build_model(hospital.n_features, settings.load())
    model.load_state_dict(msg.content["arrays"].to_torch_state_dict())
    return model


def _reply(msg: Message, **records) -> Message:
    return Message(RecordDict(records), reply_to=msg)


@app.query()
def moments(msg: Message, context: Context) -> Message:
    hospital, cfg = from_context(context), settings.load()
    stats = {**hospital.split.moments(), "local_mean": hospital.split.scaler_mean,
             "local_scale": hospital.split.scaler_scale,
             "fill": [float(hospital.split.fill[c]) for c in settings.raw_features(cfg)],
             "synthetic_rows": len(hospital.split.y_synth)}
    hospital.bus.publish("moments_shared", hospital=hospital.name,
                         n=stats["n"], positives=stats["positives"])
    return _reply(msg, moments=MetricRecord(stats), meta=ConfigRecord({"hospital": hospital.name}))


@app.train()
def train(msg: Message, context: Context) -> Message:
    hospital, cfg, shared = from_context(context), settings.load(), msg.content["config"]
    model = _model_from(msg, hospital)
    x_train, _, _ = scaling.arrays(hospital, shared, cfg)
    loss = trainer.train(model, x_train, hospital.split.y_fit, cfg)
    metrics = {"train_loss": loss, "num-examples": len(hospital.split.y_train),  # FedAvg weight: real rows only
               "synthetic_rows": len(hospital.split.y_synth)}
    hospital.bus.publish("local_train", hospital=hospital.name,
                         round=int(shared["server-round"]), **metrics)
    return _reply(msg, arrays=ArrayRecord(model.state_dict()), metrics=MetricRecord(metrics))


@app.evaluate()
def evaluate(msg: Message, context: Context) -> Message:
    hospital, cfg, shared = from_context(context), settings.load(), msg.content["config"]
    model = _model_from(msg, hospital)
    _, x_val, x_test = scaling.arrays(hospital, shared, cfg)
    shift = scaling.prior_shift(hospital, shared, cfg)
    val = trainer.evaluate(model, x_val, hospital.split.y_val, shift)
    test = trainer.evaluate(model, x_test, hospital.split.y_test, shift)
    metrics = {**test, "val_loss": val["loss"], "val_accuracy": val["accuracy"],
               "num-examples": len(hospital.split.y_test)}
    hospital.bus.publish("local_evaluate", hospital=hospital.name,
                         round=int(shared["server-round"]), prior_shift=shift, **metrics)
    return _reply(msg, metrics=MetricRecord(metrics))
