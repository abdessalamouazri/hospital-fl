import React from "react";
import { ease, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene } from "../ui";

type Stage = { n: string; title: string; what: string; why: string; writes: string; where: "hospital" | "server" | "both" };

const STAGES: Stage[] = [
  { n: "1", title: "Raw file", what: "14 UCI columns per hospital. Tehran's 56-column sheet is mapped by a declarative adapter.", why: "one schema, one pipeline", writes: "data/raw/<hospital>.data · tehran_mapping.json", where: "hospital" },
  { n: "2", title: "Clean", what: "Drop 5 columns that are mostly missing, treat blood pressure 0 as a gap, diagnosis 0–4 → 0/1.", why: "every step returns an audit dict", writes: "hospital_<name>.jsonl · data_prepared", where: "hospital" },
  { n: "3", title: "Split", what: "Test 20 %, then validation 15 % of the rest, stratified by diagnosis, seed 42.", why: "test rows never touch training or selection", writes: "train / val / test counts in the audit", where: "hospital" },
  { n: "4", title: "Impute + encode", what: "Gaps filled with the hospital's own training medians; one-hot categories; 0/1 missing flags. 8 raw → 17 inputs.", why: "no row discarded; 'test not done' becomes a signal", writes: "fill values in the model card", where: "hospital" },
  { n: "5", title: "Query round", what: "Each hospital sends Σx, Σx², row count, positives. Server pools them into one mean, one deviation, one prior.", why: "same z-score for the same patient everywhere", writes: "server.jsonl · moments_pooled", where: "both" },
  { n: "6", title: "FedAvg rounds", what: "1 local epoch (Adam, batches of 16) → weights back → weighted average. Early stopping on validation loss.", why: "rounds decided by the data, not by hand", writes: "server.jsonl · round_trained / round_evaluated", where: "both" },
  { n: "7", title: "Model card", what: "Weights of the kept round + pooled scaler + each hospital's prior and fill values + the active switches.", why: "inference reproduces training exactly", writes: "global_model.pt · global_model.json", where: "server" },
  { n: "8", title: "Interfaces", what: "Client page (QR scan or manual entry), monitor (live run, ledger), CLI, evaluation reports.", why: "every prediction can be opened up", writes: "evaluation.md · baselines.md", where: "both" },
];
const WHERE = { hospital: ["inside the hospital", C.ok], server: ["on the server", C.accent], both: ["hospital ⇄ server", C.warn] } as const;

export const Pipeline: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="The pipeline · raw file to prediction" t={t}>
      <div style={{ position: "absolute", left: 72, top: 120, width: 1776, display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 22, rowGap: 56 }}>
        {STAGES.map((s, i) => {
          const [place, color] = WHERE[s.where];
          const on = ease(t, at(0.04 + i * 0.1), 0.6);
          return (
            <div key={s.n} style={{ position: "relative", opacity: on, transform: `translateY(${(1 - on) * 16}px)` }}>
              <div style={{ background: C.surface, borderRadius: 16, padding: "16px 20px", height: 330, boxSizing: "border-box", borderTop: `5px solid ${color}` }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                  <div style={{ fontSize: 30, fontWeight: 600 }}><span style={{ color: C.accent, fontFamily: FONT.mono, marginRight: 12 }}>{s.n}</span>{s.title}</div>
                  <div style={{ fontFamily: FONT.mono, fontSize: 17, color }}>{place}</div>
                </div>
                <div style={{ fontSize: 21, color: C.text, marginTop: 12, lineHeight: 1.35 }}>{s.what}</div>
                <div style={{ fontSize: 20, color: C.muted, marginTop: 10, lineHeight: 1.3 }}>why: {s.why}</div>
                <div style={{ position: "absolute", left: 20, right: 20, bottom: 14, fontFamily: FONT.mono, fontSize: 16, color: C.faint, lineHeight: 1.3 }}>writes {s.writes}</div>
              </div>
              {i % 4 < 3 ? (
                <div style={{ position: "absolute", right: -24, top: 150, fontSize: 30, color: C.faint, opacity: ease(t, at(0.1 + i * 0.1)) }}>→</div>
              ) : i === 3 ? (
                <div style={{ position: "absolute", left: "50%", bottom: -48, fontSize: 30, color: C.faint, opacity: ease(t, at(0.42)) }}>↓</div>
              ) : null}
            </div>
          );
        })}
      </div>
      <Reveal t={t} at={at(0.9)} style={{ position: "absolute", left: 72, top: 930, width: 1776 }}>
        <div style={{ fontSize: 26, color: C.muted }}>
          Green boxes never see another hospital's data. Blue runs on the server, which never sees a patient row. Every box appends to a report, so every number in this video traces back to a file.
        </div>
      </Reveal>
    </Scene>
  );
};
