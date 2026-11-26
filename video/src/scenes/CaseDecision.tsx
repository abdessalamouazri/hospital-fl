import React from "react";
import { Img, staticFile } from "remotion";
import kase from "../case.json";
import { ease, useT } from "../cue";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const VA = kase.hospitals.va;
const STEPS = [
  { label: "raw logit ẑ", value: kase.logit_raw.toFixed(3), color: C.warn },
  { label: `+ Δ_VA · logit(${VA.prior}) − logit(${kase.global.prior})`, value: `+${VA.shift.toFixed(3)}`, color: C.accent },
  { label: "logit z", value: VA.logit.toFixed(3), color: C.text },
  { label: "p = σ(z)", value: `${(VA.p * 100).toFixed(1)}%`, color: C.va },
];

export const CaseDecision: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="A real case · the decision, and what the doctor sees" t={t}>
      <div style={{ position: "absolute", left: 72, top: 125, display: "flex", gap: 12, alignItems: "center" }}>
        {STEPS.map((s, i) => (
          <React.Fragment key={s.label}>
            <Reveal t={t} at={at(0.04 + i * 0.09)}>
              <div style={{ background: C.surface, borderRadius: 14, padding: "12px 16px", minWidth: 120 }}>
                <div style={{ fontFamily: FONT.mono, fontSize: 15, color: C.muted, whiteSpace: "nowrap" }}>{s.label}</div>
                <div style={{ fontFamily: FONT.mono, fontSize: 34, color: s.color, marginTop: 2 }}>{s.value}</div>
              </div>
            </Reveal>
            {i < STEPS.length - 1 ? <div style={{ fontSize: 28, color: C.faint, opacity: ease(t, at(0.08 + i * 0.09)) }}>→</div> : null}
          </React.Fragment>
        ))}
      </div>
      <Reveal t={t} at={at(0.36)} style={{ position: "absolute", left: 72, top: 250, width: 900 }}>
        <Tex tex={`p = \\sigma(${kase.logit_raw.toFixed(3)} + ${VA.shift.toFixed(3)}) = \\frac{1}{1 + e^{-${VA.logit.toFixed(3)}}} = ${VA.p.toFixed(3)}`} size={34} />
        <div style={{ fontSize: 28, marginTop: 4 }}>
          Output: <span style={{ color: C.va, fontWeight: 600 }}>{(VA.p * 100).toFixed(0)}% probability of heart disease</span>, above the 50% threshold → flagged for follow-up.
        </div>
      </Reveal>

      <Reveal t={t} at={at(0.5)} style={{ position: "absolute", left: 72, top: 520, width: 900 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>same patient, another door · only the prior changes</div>
        <div style={{ display: "grid", gridTemplateColumns: "200px 100px 110px 110px 110px 1fr", rowGap: 8, marginTop: 8, fontFamily: FONT.mono, fontSize: 23, alignItems: "baseline" }}>
          {["hospital", "π_k", "Δ", "z", "p", "decision"].map((h) => <div key={h} style={{ color: C.muted, fontSize: 19 }}>{h}</div>)}
          {HOSPITALS.map((h, i) => {
            const r = (kase.hospitals as Record<string, { prior: number; shift: number; logit: number; p: number; label: string }>)[h.key];
            const o = ease(t, at(0.54 + i * 0.05));
            return (
              <React.Fragment key={h.key}>
                <div style={{ color: h.color, opacity: o }}>{h.name}</div>
                <div style={{ opacity: o }}>{r.prior.toFixed(2)}</div>
                <div style={{ opacity: o }}>{r.shift >= 0 ? "+" : ""}{r.shift.toFixed(2)}</div>
                <div style={{ opacity: o }}>{r.logit.toFixed(2)}</div>
                <div style={{ opacity: o }}>{(r.p * 100).toFixed(0)}%</div>
                <div style={{ opacity: o, color: r.label === "disease" ? C.warn : C.ok }}>{r.label}</div>
              </React.Fragment>
            );
          })}
        </div>
        <div style={{ fontSize: 24, color: C.muted, marginTop: 12, lineHeight: 1.4, opacity: ease(t, at(0.76)) }}>
          In Hungary, where only 36% of patients are sick, the same evidence lands at 49%: just under the line. The base rate is part of the diagnosis, and the model says so out loud.
        </div>
      </Reveal>

      <Reveal t={t} at={at(0.3)} style={{ position: "absolute", left: 1000, top: 125 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 6 }}>streamlit run scripts/app.py · what the clinician sees</div>
        <div style={{ width: 848, height: 590, overflow: "hidden", borderRadius: 14, border: `1.5px solid ${C.line}`, position: "relative", background: "#0e1117" }}>
          <Img src={staticFile("shots/ui.png")} style={{ position: "absolute", width: 1920 * 0.56, left: 0, top: -60 * 0.56 }} />
        </div>
      </Reveal>
      <Reveal t={t} at={at(0.86)} style={{ position: "absolute", left: 1000, top: 860, width: 848 }}>
        <div style={{ fontSize: 24, color: C.text, lineHeight: 1.4 }}>
          A probability, the base rate used, every z-score, and the model card. Not a verdict: the cardiologist decides. <span style={{ color: C.muted }}>CLI: <span style={{ fontFamily: FONT.mono }}>python scripts/predict.py va thalach=150 age=63</span></span>
        </div>
      </Reveal>
    </Scene>
  );
};
