import React from "react";
import { AbsoluteFill } from "remotion";
import { ease, useT } from "../cue";
import { C, FONT, HOSPITALS5 } from "../theme";
import { Reveal } from "../ui";

const CHAPTERS = ["Problem & pipeline", "Inputs & output", "Training", "Results", "Using it"];

export const Title3: React.FC<{ dur: number; index: number }> = ({ dur }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <AbsoluteFill style={{ background: C.bg, color: C.text, fontFamily: FONT.sans }}>
      <div style={{ position: "absolute", left: 160, top: 230 }}>
        <div style={{ display: "flex", gap: 18, marginBottom: 36, opacity: ease(t, 0.2) }}>
          {HOSPITALS5.map((h, i) => (
            <div key={h.key} style={{ width: 64, height: 64, borderRadius: 18, background: h.color, transform: `scale(${ease(t, 0.25 + i * 0.12, 0.6)})` }} />
          ))}
        </div>
        <Reveal t={t} at={0.1} dur={0.9} dy={30}>
          <div style={{ fontSize: 112, fontWeight: 600, letterSpacing: -4, lineHeight: 1 }}>
            Five Hospitals,
            <br />
            One Model
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.12)} style={{ marginTop: 34 }}>
          <div style={{ fontSize: 36, color: C.muted }}>Federated learning for heart disease: the project, the pipeline, the model, and how to use it.</div>
        </Reveal>
        <div style={{ display: "flex", gap: 22, marginTop: 110 }}>
          {CHAPTERS.map((label, i) => (
            <Reveal key={label} t={t} at={at([0.3, 0.42, 0.56, 0.68, 0.8][i])} dy={14}>
              <div style={{ padding: "14px 26px", border: `1.5px solid ${C.line}`, borderRadius: 14, fontSize: 28, fontFamily: FONT.mono, color: C.text, background: C.surface }}>
                <span style={{ color: C.accent, marginRight: 14 }}>{i + 1}</span>
                {label}
              </div>
            </Reveal>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
