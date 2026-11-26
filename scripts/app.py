"""Standalone inspector: the original interface to test the finished model.

    streamlit run scripts/app.py

The same page is mounted at /inspector by scripts/ui.py, next to the client
and monitor pages.
"""
from hospital_fl.ui.inspector import page

page()
