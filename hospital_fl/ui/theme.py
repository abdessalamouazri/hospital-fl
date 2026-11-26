"""One look for every page: a calm clinical report. Tokens live here and in
.streamlit/config.toml; pages only call the helpers below."""
import streamlit as st

TOKENS = {"ink": "#1c2430", "ink2": "#4b5665", "ink3": "#8a94a3", "rule": "#cfd6de", "paper": "#f8f9fb",
          "fed": "#3b5b8c", "fed_soft": "#dbe4f1", "sick": "#9b2335", "sick_soft": "#f3dde0",
          "ok": "#2f6b4f", "ok_soft": "#dcebe2"}

CSS = """
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600&family=Atkinson+Hyperlegible:wght@400;700&display=swap">
<style>
html, body, p, label, input, button, td, th, li, select, textarea {{ font-family: "Atkinson Hyperlegible", "Segoe UI", system-ui, sans-serif; }}
h1, h2, h3, .hf-word {{ font-family: "Literata", Georgia, serif !important; font-weight: 600 !important; letter-spacing: -0.01em; }}
h1 {{ font-size: 2rem !important; }} h2 {{ font-size: 1.35rem !important; margin-top: 1.2rem !important; }}
.hf-eyebrow {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; color: {ink3}; }}
.hf-word {{ font-size: 2.6rem; line-height: 1.05; color: {ok}; }} .hf-word.sick {{ color: {sick}; }}
.hf-bar {{ height: 10px; background: {rule}; border-radius: 3px; overflow: hidden; margin: .5rem 0 .3rem; }}
.hf-bar span {{ display: block; height: 100%; background: {ok}; }} .hf-bar.sick span {{ background: {sick}; }}
.hf-muted {{ color: {ink2}; font-size: .92rem; }} .hf-small {{ color: {ink3}; font-size: .8rem; }}
.hf-rail {{ border-left: 2px solid {fed}; padding-left: 1rem; }} .hf-rail p {{ margin: 0 0 .55rem; }}
.hf-pill {{ display: inline-block; padding: 1px 9px; border-radius: 999px; font-size: .8rem; background: {fed_soft}; color: {fed}; }}
.hf-pill.sick {{ background: {sick_soft}; color: {sick}; }} .hf-pill.ok {{ background: {ok_soft}; color: {ok}; }}
.hf-narrow .block-container {{ max-width: 760px; }}
[data-testid="stMetricValue"] {{ font-family: "Literata", Georgia, serif; }}
</style>
"""


def inject() -> None:
    st.markdown(CSS.format(**TOKENS), unsafe_allow_html=True)


def eyebrow(text: str) -> None:
    st.markdown(f'<div class="hf-eyebrow">{text}</div>', unsafe_allow_html=True)


def muted(text: str, small: bool = False) -> None:
    st.markdown(f'<div class="{"hf-small" if small else "hf-muted"}">{text}</div>', unsafe_allow_html=True)


def pill(text: str, kind: str = "") -> str:
    return f'<span class="hf-pill {kind}">{text}</span>'


def decision(result: dict) -> None:
    """The word first, then the bar: the two things a clinician reads."""
    sick = result["label"] == "disease"
    kind = {True: "sick", False: ""}[sick]
    p = result["probability"]
    st.markdown(
        f'<div class="hf-word {kind}">{result["label"]}</div>'
        f'<div class="hf-bar {kind}"><span style="width:{p:.1%}"></span></div>'
        f'<div class="hf-muted">probability of heart disease <strong>{p:.0%}</strong> · prior shift {result["prior_shift"]:+.2f} logits</div>',
        unsafe_allow_html=True)


def rail(lines: list[str]) -> None:
    st.markdown('<div class="hf-rail">' + "".join(f"<p>{line}</p>" for line in lines) + "</div>", unsafe_allow_html=True)
