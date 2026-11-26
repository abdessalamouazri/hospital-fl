"""Getting the patient in without typing: a QR code in a camera frame or a
photo, or the `p` query parameter a phone opened. Each source is applied
once (remembered by token) so the clinician can still edit the fields after."""
import streamlit as st

from hospital_fl.ui import client_form, qr

APPLIED = "scan_applied"


def _apply(token: str, cfg: dict) -> str | None:
    """Prefill from a token unless this exact token was already applied; returns the hospital."""
    if st.session_state.get(APPLIED) == token:
        return None
    hospital, patient = qr.split(qr.parse(token))
    client_form.prefill(patient, cfg)
    st.session_state[APPLIED] = token
    return hospital


def from_link(cfg: dict) -> str | None:
    """A phone that scanned the intake sheet lands here with ?p=<token>."""
    token = st.query_params.get("p")
    return _apply(token, cfg) if token else None


def from_image(cfg: dict) -> str | None:
    """Camera frame or uploaded photo -> decoded text -> prefill."""
    frame = st.camera_input("Point the camera at the sheet's QR code", label_visibility="collapsed")
    photo = st.file_uploader("or upload a photo of it", type=["png", "jpg", "jpeg"], label_visibility="visible")
    source = frame or photo
    text = qr.decode(source.getvalue()) if source else None
    return _report(text, source, cfg)


def _report(text: str | None, source, cfg: dict) -> str | None:
    outcome = {(False, False): lambda: None,
               (True, False): lambda: (st.warning("No QR code found in that image. Try closer, with less glare."), None)[1],
               (True, True): lambda: _apply(text, cfg)}
    return outcome[(source is not None, text is not None)]()


def maker(patient: dict, hospital: str, cfg: dict) -> None:
    """Print-ready QR for this patient's intake sheet."""
    data = qr.payload(patient, hospital)
    url = qr.link(data, cfg["ui"]["client_url"])
    left, right = st.columns([1, 2])
    left.image(qr.png(url), width=180)
    right.markdown("Encodes a link to this page with the patient's values. A phone camera opens it prefilled; "
                   "the scanner above reads it too. Values only, no name, no identifier.")
    right.code(url, language=None)
    right.download_button("Download PNG", qr.png(url, scale=12), file_name=f"patient-{hospital}.png", mime="image/png")
