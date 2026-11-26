"""The two interfaces (and the engineer's inspector) as one Streamlit app.

    streamlit run scripts/ui.py              # http://localhost:8501/ (client), /monitor, /inspector

client     a nurse or doctor scores one patient (QR scan or manual entry)
monitor    the team watches a federation run and audits what left each hospital
inspector  the original transparent tester (scripts/app.py) as a page
"""
import streamlit as st

from hospital_fl.ui import client, inspector, monitor

PAGES = [
    st.Page(client.page, title="Client", default=True),         # served at /
    st.Page(monitor.page, title="Monitor", url_path="monitor"),
    st.Page(inspector.page, title="Inspector", url_path="inspector"),
]

st.navigation(PAGES, position="top").run()
