"""Manual entry for one patient: eight inputs with the words a clinician uses,
plus "exercise test not done", which leaves the three exercise inputs out so
the model imputes them (their _missing flags become 1)."""
import streamlit as st

from hospital_fl import settings

KEY = "in_"            # session_state prefix of every input widget
NOT_DONE = "in_no_exercise_test"


def prefill(patient: dict, cfg: dict) -> None:
    """Write scanned / linked values into the widgets' state before they are drawn."""
    for name, spec in cfg["ui"]["ranges"].items():
        st.session_state[KEY + name] = type(spec[3])(patient.get(name, spec[3]))
    st.session_state[NOT_DONE] = not all(name in patient for name in cfg["ui"]["exercise_test"])


def _categorical(name: str, cfg: dict):
    codes = cfg["ui"]["labels"][name]
    return st.selectbox(TITLES[name], list(codes), format_func=lambda c: codes[c], key=KEY + name)


def _numeric(name: str, cfg: dict):
    lo, hi, step, default = cfg["ui"]["ranges"][name]
    return st.number_input(TITLES[name], min_value=lo, max_value=hi, step=step, key=KEY + name)


TITLES = {"age": "Age (years)", "sex": "Sex", "cp": "Chest pain type", "trestbps": "Resting blood pressure (mm Hg)",
          "restecg": "Resting ECG", "thalach": "Maximum heart rate (bpm)", "exang": "Exercise-induced angina",
          "oldpeak": "ST depression (mm)"}
WIDGET = {"sex": _categorical, "cp": _categorical, "restecg": _categorical, "exang": _categorical}


def section(cfg: dict) -> dict:
    """Draw the inputs; return the patient dict (exercise inputs omitted when the test was not done)."""
    names = settings.raw_features(cfg)
    for name in names:
        st.session_state.setdefault(KEY + name, type(cfg["ui"]["ranges"][name][3])(cfg["ui"]["ranges"][name][3]))
    left, right = st.columns(2)
    values = {}
    for i, name in enumerate(names):
        with (left, right)[i % 2]:
            values[name] = WIDGET.get(name, _numeric)(name, cfg)
    not_done = st.checkbox("Exercise stress test not done (heart rate, ST depression and angina will be imputed)", key=NOT_DONE)
    excluded = {True: set(cfg["ui"]["exercise_test"]), False: set()}[not_done]
    return {k: float(v) for k, v in values.items() if k not in excluded}
