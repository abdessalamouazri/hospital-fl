"""Client page: one patient, by QR or by hand, scored at the hospital they
walked into. Phone first: the scanner is at the top, manual entry folds
below it, the decision word comes before any table."""
import streamlit as st

from hospital_fl import settings
from hospital_fl.model.inference import Predictor
from hospital_fl.report.bus_factory import REPORTS_DIR
from hospital_fl.ui import client_form, client_result, client_scan, theme

HOSPITAL = "hospital_pick"


def _pick_hospital(cfg: dict, scanned: str | None) -> str:
    hospitals, labels = cfg["data"]["hospitals"], cfg["ui"]["labels"]["hospitals"]
    st.session_state.setdefault(HOSPITAL, st.query_params.get("hospital", hospitals[0]))
    st.session_state[HOSPITAL] = scanned or st.session_state[HOSPITAL]
    return st.selectbox("Where did the patient walk in?", hospitals, format_func=lambda h: labels.get(h, h), key=HOSPITAL)


def page() -> None:
    st.set_page_config(page_title="Client · hospital-fl", layout="centered")
    theme.inject()
    cfg = settings.load()
    predictor = Predictor.load(REPORTS_DIR, cfg)
    theme.eyebrow("point of care")
    st.title("Heart disease risk, at this hospital")

    linked = client_scan.from_link(cfg)
    with st.expander("Scan the intake sheet's QR code", expanded=not st.session_state.get(client_scan.APPLIED)):
        scanned = client_scan.from_image(cfg)
    hospital = _pick_hospital(cfg, scanned or linked)
    with st.expander("Enter or correct the values by hand", expanded=True):
        patient = client_form.section(cfg)

    result = predictor.predict(patient, hospital)
    theme.decision(result)
    theme.muted(f"Decision threshold 0.5 on the prior-corrected probability. Prevalence at this hospital "
                f"{predictor.card['hospitals'][hospital]['prior']:.0%}, across the federation {predictor.card['global']['prior']:.0%}.", small=True)

    client_result.drivers(predictor, patient, hospital, result)
    st.markdown("#### Same patient, every hospital")
    client_result.elsewhere(predictor, patient, hospital, cfg)
    with st.expander("Every number behind it: encoded inputs, scaler, z-scores, equation"):
        client_result.breakdown(predictor, patient, hospital, result)
    with st.expander("Print this patient's QR code for the intake sheet"):
        client_scan.maker(patient, hospital, cfg)
    with st.expander("Model card (reports/global_model.json)"):
        st.json(predictor.card)
