import React from "react";
import { ease, useT } from "../cue";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene } from "../ui";

const TAKEAWAYS = [
  { k: "Data stays home", v: "Each hospital sees one file. 161 weights and four sums per feature are all that ever travel." },
  { k: "Every number is traceable", v: "config.yaml holds every parameter; reports/*.jsonl every round; global_model.json the card used at inference." },
  { k: "The global score lied", v: "76.9% hid a 51.7% at Long Beach. Report every hospital next to its majority baseline." },
  { k: "Three causes, three switches", v: "Pooled scaler, prior correction, fewer steps + FedProx: 83.8% global, 75.9% at Long Beach." },
  { k: "Still open", v: "A personalised output layer per hospital, a central-training baseline, and CI that runs the 27 tests on every push." },
];

export const Fixes: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const closing = ease(t, at(0.8), 0.9);
  return (
    <Scene index={index} title="What to take away" t={t}>
      <div style={{ position: "absolute", left: 72, top: 130, width: 1776, opacity: 1 - closing }}>
        {TAKEAWAYS.map((f, i) => (
          <Reveal key={f.k} t={t} at={at(0.04 + i * 0.14)} style={{ display: "flex", gap: 28, alignItems: "baseline", marginBottom: 20, padding: "18px 26px", background: C.surface, borderRadius: 16 }}>
            <div style={{ fontSize: 30, fontWeight: 600, width: 470, flexShrink: 0 }}>{f.k}</div>
            <div style={{ fontSize: 26, color: C.muted, lineHeight: 1.35 }}>{f.v}</div>
          </Reveal>
        ))}
        <Reveal t={t} at={at(0.7)} style={{ marginTop: 16, fontSize: 24, color: C.muted, fontFamily: FONT.mono }}>
          flwr run . local-sim · docker compose up · pytest · streamlit run scripts/app.py
        </Reveal>
      </div>

      <div style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center", opacity: closing }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ display: "flex", gap: 18, justifyContent: "center", marginBottom: 36 }}>
            {HOSPITALS.map((h) => (
              <div key={h.key} style={{ width: 56, height: 56, borderRadius: 16, background: h.color }} />
            ))}
          </div>
          <div style={{ fontSize: 96, fontWeight: 600, letterSpacing: -3, lineHeight: 1.05 }}>Four Hospitals, One Model</div>
          <div style={{ fontSize: 32, color: C.muted, marginTop: 22 }}>Flower · FedAvg + FedProx · PyTorch MLP 8→16→1 · Docker Compose · Streamlit · 27 tests</div>
        </div>
      </div>
    </Scene>
  );
};
