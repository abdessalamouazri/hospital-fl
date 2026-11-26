"""What the clinician reads after the inputs: the decision word and bar, the
same patient at every hospital, the inputs that moved the logit, and the full
breakdown one tap down."""
import pandas as pd
import streamlit as st

from hospital_fl.model import explain
from hospital_fl.model.inference import Predictor
from hospital_fl.ui import theme

KEYS = ("probability", "label", "prior_shift", "logit")


def elsewhere(predictor: Predictor, patient: dict, hospital: str, cfg: dict) -> None:
    labels = cfg["ui"]["labels"]["hospitals"]
    rows = [{"hospital": labels.get(h, h), **{k: predictor.predict(patient, h)[k] for k in KEYS}} for h in cfg["data"]["hospitals"]]
    here = next(r for r, h in zip(rows, cfg["data"]["hospitals"]) if h == hospital)
    others = [r for r in rows if r is not here]
    span = f"{min(r['probability'] for r in others):.0%} to {max(r['probability'] for r in others):.0%}"
    theme.muted(f"The same values at the other hospitals give {span}: the inputs are scored identically, "
                f"only the prior shift changes with how common disease is at each site.")
    st.dataframe(pd.DataFrame(rows).style.format({"probability": "{:.1%}", "prior_shift": "{:+.2f}", "logit": "{:+.2f}"}),
                 hide_index=True, width="stretch")


def drivers(predictor: Predictor, patient: dict, hospital: str, result: dict) -> None:
    z = predictor.standardise(patient, hospital)
    explained = explain.contributions(predictor.model, z, predictor.card["features"])
    top = explain.top(explained, k=5)
    st.markdown("#### What moved the number")
    theme.muted("Standardised input × its weight. Positive pushes towards disease. The rest of the raw logit is the bias "
                f"({explained['bias']:+.2f}) and the smaller inputs.", small=True)
    st.dataframe(pd.DataFrame(top)[["input", "z", "contribution", "direction"]].style.format({"z": "{:+.2f}", "contribution": "{:+.2f}"}),
                 hide_index=True, width="stretch")


def breakdown(predictor: Predictor, patient: dict, hospital: str, result: dict) -> None:
    card = predictor.card
    encoded = predictor.encode(patient, hospital)
    stats = {"global": card["global"], "local": card["hospitals"][hospital]}[card["fixes"]["scaler"]]
    rows = [{"input": f, "encoded": float(v), "mean": m, "scale": s, "z": z}
            for f, v, m, s, z in zip(card["features"], encoded, stats["scaler_mean"], stats["scaler_scale"], result["z"].values())]
    st.dataframe(pd.DataFrame(rows).style.format({"encoded": "{:.2f}", "mean": "{:.2f}", "scale": "{:.2f}", "z": "{:+.3f}"}),
                 hide_index=True, width="stretch")
    st.latex(rf"\hat z = {result['logit_raw']:.3f},\quad z = \hat z + ({result['prior_shift']:+.3f}) = {result['logit']:.3f},"
             rf"\quad p = \sigma(z) = {result['probability']:.3f}")
    fill = card["hospitals"][hospital].get("fill", {})
    missing = [f for f in fill if f not in patient]
    theme.muted({True: "Imputed from this hospital's training medians: " + ", ".join(f"{m} = {fill[m]:g}" for m in missing),
                 False: "Every input was observed; no imputation."}[bool(missing)], small=True)
