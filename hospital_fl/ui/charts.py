"""Altair charts for the monitor. One scale per panel row, so hospitals compare by shape."""
import altair as alt
import pandas as pd

from hospital_fl.ui.theme import TOKENS

AXIS = {"labelColor": TOKENS["ink2"], "titleColor": TOKENS["ink2"], "gridColor": TOKENS["rule"], "domainColor": TOKENS["rule"]}


def _base(df: pd.DataFrame) -> alt.Chart:
    return alt.Chart(df).configure_axis(**AXIS).configure_view(strokeWidth=0).configure_legend(labelColor=TOKENS["ink2"])


def small_multiples(df: pd.DataFrame, best_round: int | None, worst: str | None, labels: dict) -> alt.Chart:
    """One test-loss curve per hospital, shared y axis; the hospital with the highest
    current loss is drawn in the disease colour and named in its title."""
    df = df.assign(name=df["hospital"].map(lambda h: labels.get(h, h) + {True: " · highest loss", False: ""}[h == worst]),
                   emphasis=df["hospital"] == worst, best=best_round or 0)
    line = alt.Chart().mark_line(strokeWidth=2).encode(
        x=alt.X("round:Q", title="round", axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("loss:Q", title="test loss", scale=alt.Scale(zero=False)),
        color=alt.Color("emphasis:N", legend=None, scale=alt.Scale(domain=[False, True], range=[TOKENS["fed"], TOKENS["sick"]])))
    rule = alt.Chart().mark_rule(strokeDash=[3, 3], color=TOKENS["ink3"]).encode(x="best:Q")
    panel = alt.layer(line, rule, data=df).properties(width=190, height=120)   # same data in both layers, so facet works
    return panel.facet(facet=alt.Facet("name:N", title=None, header=alt.Header(labelColor=TOKENS["ink"], labelFontSize=12)), columns=3
                       ).configure_axis(**AXIS).configure_view(strokeWidth=0)


def aggregate(df: pd.DataFrame, best_round: int | None) -> alt.Chart:
    """Server view: train loss, validation loss (drives early stopping) and test loss per round."""
    cols = [c for c in ("train_loss", "val_loss", "loss") if c in df.columns]
    long = df.melt(id_vars="round", value_vars=cols, var_name="series", value_name="value").dropna()
    names = {"train_loss": "train loss", "val_loss": "validation loss", "loss": "test loss"}
    long["series"] = long["series"].map(names)
    lines = alt.Chart(long).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=18)).encode(
        x=alt.X("round:Q", title="round", axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("value:Q", title="loss", scale=alt.Scale(zero=False)),
        color=alt.Color("series:N", title=None, sort=list(names.values()), legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=list(names.values()), range=[TOKENS["ink3"], TOKENS["fed"], TOKENS["ink"]])),
        tooltip=["round", "series", alt.Tooltip("value:Q", format=".3f")])
    rule = alt.Chart(pd.DataFrame({"round": [best_round or 0], "label": ["kept"]})).mark_rule(
        strokeDash=[3, 3], color=TOKENS["ink3"]).encode(x="round:Q")
    text = rule.mark_text(align="left", dx=4, dy=-60, color=TOKENS["ink2"]).encode(text="label:N")
    return _base(long) if long.empty else alt.layer(lines, rule, text).properties(height=260).configure_axis(**AXIS).configure_view(strokeWidth=0)
