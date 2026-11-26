"""Inspector page: the original transparent tester (eight raw inputs in the
sidebar, every intermediate number), kept for the engineer. scripts/app.py
runs it standalone; scripts/ui.py mounts it as the third page."""
import pandas as pd
import streamlit as st

from hospital_fl import settings

from hospital_fl.model.inference import Predictor
from hospital_fl.report.bus_factory import REPORTS_DIR

KEYS = ("logit_raw", "prior_shift", "logit", "probability", "label")


def inputs(cfg: dict) -> dict:
    """One number input per feature, ranges from config.yaml -> ui.ranges."""
    return {
        name: st.sidebar.number_input(name, min_value=lo, max_value=hi, value=default, step=step)
        for name, (lo, hi, step, default) in cfg["ui"]["ranges"].items()
    }


def headline(result: dict) -> None:
    a, b, c = st.columns(3)
    a.metric("P(heart disease)", f"{result['probability']:.1%}")
    b.metric("Decision", result["label"])
    c.metric("Prior shift (logits)", f"{result['prior_shift']:+.2f}")


def breakdown(result: dict, predictor: Predictor, patient: dict, hospital: str) -> None:
    """One row per model input: the encoded value (raw, one-hot or imputed flag) and its z-score."""
    st.subheader("How the number was produced")
    encoded = predictor.encode(patient, hospital)
    rows = [{"input": f, "encoded value": float(v), "z": z} for f, v, z in zip(result["z"], encoded, result["z"].values())]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.latex(rf"\hat z = {result['logit_raw']:.3f},\quad z = \hat z + ({result['prior_shift']:+.3f})"
             rf" = {result['logit']:.3f},\quad p = \sigma(z) = {result['probability']:.3f}")


def everywhere(predictor: Predictor, patient: dict, hospitals: list[str]) -> None:
    st.subheader("Same patient, every hospital")
    rows = [{"hospital": h, **{k: predictor.predict(patient, h)[k] for k in KEYS}} for h in hospitals]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def page() -> None:
    cfg = settings.load()
    predictor = Predictor.load(REPORTS_DIR, cfg)
    st.title("Four hospitals, one model")
    card = predictor.card
    st.caption(f"Global model {len(card['features'])} → {' → '.join(map(str, cfg['model']['hidden_units'] + [1]))} "
               f"({card['model']['parameters']} parameters) trained with Flower FedAvg. Fixes active: "
               f"scaler = {card['fixes']['scaler']}, prior correction = {card['fixes']['prior_correction']}.")
    hospitals = cfg["data"]["hospitals"]          # ?hospital=va in the URL preselects a site
    start = hospitals.index(st.query_params.get("hospital", hospitals[0]))
    hospital = st.sidebar.selectbox("Hospital the patient walks into", hospitals, index=start)
    patient = inputs(cfg)
    result = predictor.predict(patient, hospital)
    headline(result)
    breakdown(result, predictor, patient, hospital)
    everywhere(predictor, patient, cfg["data"]["hospitals"])
    with st.expander("Model card (reports/global_model.json)"):
        st.json(predictor.card)


