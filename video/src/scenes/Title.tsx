import React from "react";
import { AbsoluteFill } from "remotion";
import { ease, useT } from "../cue";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal } from "../ui";

const CHAPTERS = ["Data & features", "Network & math", "Federated training", "Diagnosis & fixes", "A real case"];

export const Title: React.FC<{ dur: number; index: number }> = ({ dur }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <AbsoluteFill style={{ background: C.bg, color: C.text, fontFamily: FONT.sans }}>
      <div style={{ position: "absolute", left: 160, top: 250 }}>
        <div style={{ display: "flex", gap: 18, marginBottom: 36, opacity: ease(t, 0.2) }}>
          {HOSPITALS.map((h, i) => (
            <div
              key={h.key}
              style={{
                width: 64,
                height: 64,
                borderRadius: 18,
                background: h.color,
                transform: `scale(${ease(t, 0.25 + i * 0.12, 0.6)})`,
              }}
            />
          ))}
        </div>
        <Reveal t={t} at={0.1} dur={0.9} dy={30}>
          <div style={{ fontSize: 112, fontWeight: 600, letterSpacing: -4, lineHeight: 1 }}>
            Four Hospitals,
            <br />
            One Model
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.15)} style={{ marginTop: 34 }}>
          <div style={{ fontSize: 36, color: C.muted }}>
            Federated learning on the UCI Heart Disease dataset, explained with the math.
          </div>
        </Reveal>
        <div style={{ display: "flex", gap: 22, marginTop: 110 }}>
          {CHAPTERS.map((label, i) => (
            <Reveal key={label} t={t} at={at([0.4, 0.48, 0.56, 0.66, 0.82][i])} dy={14}>
              <div
                style={{
                  padding: "14px 26px",
                  border: `1.5px solid ${C.line}`,
                  borderRadius: 14,
                  fontSize: 28,
                  fontFamily: FONT.mono,
                  color: C.text,
                  background: C.surface,
                }}
              >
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
