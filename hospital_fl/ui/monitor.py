"""Monitor page: watch a federation while it runs, then audit it.

Left rail: where the run is and why it stopped, what left the hospitals in
the query round, the previous run for comparison. Right: one test-loss curve
per hospital on a shared scale. Below: the server's curves, the round table,
each hospital's data audit, and the ledger of every event.
"""
import streamlit as st

from hospital_fl import settings
from hospital_fl.ui import charts, events, frames, ledger, theme


def describe(run: dict) -> str:
    acc = "no result yet" if run["accuracy"] is None else f"acc {run['accuracy']:.3f}"
    return f"{run['started'][:16].replace('T', ' ')} UTC · run …{str(run['run_id'])[-6:]} · {run['rounds']} rounds · {acc}"


def rail(run: dict, previous: dict | None, pooled: dict) -> None:
    sent = {True: f"{len(pooled.get('hospitals', {}))} of {run['expected']} hospitals answered the query round: "
                  "Σx, Σx², row count, positives. No patient rows.", False: "query round not yet answered"}[bool(pooled)]
    compare = {True: f"previous run: accuracy {previous['accuracy']:.3f}" if previous and previous["accuracy"] is not None else
               "no earlier run to compare", False: ""}[previous is not None]
    theme.rail([f"<strong>Round {run['rounds']} of {run['ceiling'] or '?'}</strong>", events.status(run),
                f"kept round <strong>{run['best_round']}</strong> · validation loss {run['val_loss']:.3f}" if run["val_loss"] else "no round evaluated yet",
                f"{run['parameters']} parameters on {run['inputs']} inputs", sent, compare])


def body(run: dict, previous: dict | None, cfg: dict) -> None:
    server = events.for_run(events.load("server"), run["run_id"])
    pooled = events.first(server, "moments_pooled")
    per_hospital = frames.hospital_rounds(cfg, run["run_id"])
    labels = cfg["ui"]["labels"]["hospitals"]
    left, right = st.columns([1, 2.3], gap="large")
    with left:
        rail(run, previous, pooled)
    with right:
        st.altair_chart(charts.small_multiples(per_hospital, run["best_round"], frames.worst(per_hospital), labels), width='content') \
            if not per_hospital.empty else theme.muted("no hospital has evaluated a round yet")
    tabs = st.tabs(["Server rounds", "Hospitals", "Ledger"])
    with tabs[0]:
        rounds = frames.rounds(server)
        st.altair_chart(charts.aggregate(rounds, run["best_round"]), width='stretch') if not rounds.empty else theme.muted("waiting for round 1")
        st.dataframe(rounds.round(4), hide_index=True, width="stretch")
    with tabs[1]:
        theme.muted("Rows never leave; these numbers are what each hospital reported about its own split.")
        audit = frames.hospital_audit(cfg, run["run_id"])
        st.dataframe(audit.assign(**{"acc at kept round": audit["hospital"].map(frames.at_best(per_hospital, run["best_round"] or -1))}),
                     hide_index=True, width="stretch")
    with tabs[2]:
        st.dataframe(ledger.table(cfg, run["run_id"]), hide_index=True, width="stretch", height=420)


def page() -> None:
    st.set_page_config(page_title="Monitor · hospital-fl", layout="wide")
    theme.inject()
    cfg = settings.load()
    all_runs = events.runs(events.load("server"))
    theme.eyebrow("federation monitor")
    st.title("Five hospitals, one model, in the open")
    run = st.selectbox("Run", all_runs, format_func=describe, index=frames.current(all_runs)) if all_runs else None
    if run is None:
        return theme.muted("No run recorded yet. Start one with `flwr run . local-sim --stream`.")
    previous = next((r for r in all_runs if r["started"] < run["started"]), None)
    live = not run["finished"]
    theme.muted({True: "live · refreshing every 5 s", False: "finished run"}[live], small=True)
    st.fragment(lambda: body(run, previous, cfg), run_every={True: "5s", False: None}[live])()
