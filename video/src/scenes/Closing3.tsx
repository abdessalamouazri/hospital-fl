import React from "react";
import { ease, useT } from "../cue";
import { C, FONT, HOSPITALS5 } from "../theme";
import { Reveal, Scene } from "../ui";

const RUN: [string, string][] = [
  ["scripts\\fetch_data.ps1", "the four UCI files"],
  ["python scripts\\fetch_tehran.py", "the Tehran cohort, mapped onto the UCI columns"],
  ["flwr run . local-sim --stream", "the federation, 5 virtual hospitals"],
  ["docker compose -f docker/compose.yaml up -d  ·  flwr run . docker", "the same run in 6 containers"],
  ["python scripts\\evaluate_model.py  ·  python scripts\\baselines.py", "the reports"],
  ["streamlit run scripts\\ui.py", "client at /, monitor at /monitor"],
];
const TAKE: [string, string][] = [
  ["Data stays home", "Each hospital sees one file. Sums, weights and metrics are all that ever travel; the ledger lists every one of them."],
  ["Every choice has a number", "Dropped columns by missing rates, the model by 42 federations, the rounds by early stopping, the fifth site by an ablation."],
  ["Every prediction opens up", "A clinician can read the inputs that moved the logit and the exact equation, and the same patient at every hospital."],
];
const NEXT: [string, string][] = [
  ["Calibration and thresholds per hospital", "Long Beach calls almost everyone sick at 0.5; the threshold table says 0.7 would keep every sick patient and halve the false alarms."],
  ["Secure aggregation", "Flower SecAgg+, so the server only ever sees the sum of the weights, never one hospital's."],
];

export const Closing3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="Run it, and what to take away" t={t}>
      <div style={{ position: "absolute", left: 72, top: 120, width: 860 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted, marginBottom: 10 }}>from the project folder, Python 3.12 venv active</div>
        {RUN.map(([cmd, what], i) => (
          <div key={cmd} style={{ background: C.surface, borderRadius: 10, padding: "12px 18px", marginBottom: 10, opacity: ease(t, at(0.04 + i * 0.05)) }}>
            <div style={{ fontFamily: FONT.mono, fontSize: 21, color: C.accent }}>{cmd}</div>
            <div style={{ fontSize: 20, color: C.muted, marginTop: 2 }}>{what}</div>
          </div>
        ))}
        <div style={{ display: "flex", gap: 14, marginTop: 18, opacity: ease(t, at(0.36)) }}>
          {HOSPITALS5.map((h) => (
            <div key={h.key} style={{ width: 40, height: 40, borderRadius: 12, background: h.color }} />
          ))}
          <div style={{ fontSize: 22, color: C.muted, alignSelf: "center", marginLeft: 8 }}>config.yaml holds every parameter · reports/ holds every number</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 1000, top: 120, width: 848 }}>
        {TAKE.map(([k, v], i) => (
          <Reveal key={k} t={t} at={at(0.42 + i * 0.1)} style={{ marginBottom: 22 }}>
            <div style={{ fontSize: 32, fontWeight: 600 }}>{k}</div>
            <div style={{ fontSize: 23, color: C.muted, lineHeight: 1.4, marginTop: 4 }}>{v}</div>
          </Reveal>
        ))}
        <Reveal t={t} at={at(0.76)} style={{ marginTop: 30 }}>
          <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted, marginBottom: 8 }}>next</div>
          {NEXT.map(([k, v]) => (
            <div key={k} style={{ borderLeft: `4px solid ${C.ok}`, paddingLeft: 16, marginBottom: 16 }}>
              <div style={{ fontSize: 26, fontWeight: 600 }}>{k}</div>
              <div style={{ fontSize: 21, color: C.muted, lineHeight: 1.35 }}>{v}</div>
            </div>
          ))}
        </Reveal>
      </div>
    </Scene>
  );
};
