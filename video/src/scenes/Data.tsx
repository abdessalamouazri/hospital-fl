import React from "react";
import { ease, grow, useT } from "../cue";
import { CLEAN_ROWS, COLUMNS, DROPPED, MISSING, RAW_ROWS } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const CELL_W = 92;
const CELL_H = 44;

const heat = (v: number) => `rgba(255, 122, 107, ${0.08 + v * 0.85})`;

export const Data: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const drop = ease(t, at(0.37), 0.8);
  const rows = grow(t, at(0.44), 1.2);
  return (
    <Scene index={index} title="Data pipeline · per hospital" t={t}>
      <Reveal t={t} at={at(0.12)} style={{ position: "absolute", left: 72, top: 130 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 20, color: C.muted, marginBottom: 10 }}>missing-value ratio per column (reports/data_profile.md)</div>
        <div style={{ display: "flex", marginLeft: 150, marginBottom: 6 }}>
          {HOSPITALS.map((h) => (
            <div key={h.key} style={{ width: CELL_W, textAlign: "center", fontFamily: FONT.mono, fontSize: 20, color: h.color }}>{h.short}</div>
          ))}
        </div>
        {COLUMNS.map((col, r) => {
          const dropped = DROPPED.includes(col);
          const fade = dropped ? 1 - drop * 0.75 : 1;
          return (
            <div key={col} style={{ display: "flex", alignItems: "center", height: CELL_H, opacity: fade * ease(t, at(0.14) + r * 0.05, 0.4) }}>
              <div style={{ width: 150, fontFamily: FONT.mono, fontSize: 22, color: dropped && drop > 0.5 ? C.warn : C.text, textDecoration: dropped && drop > 0.5 ? "line-through" : "none" }}>{col}</div>
              {MISSING[r].map((v, c) => (
                <div key={c} style={{ width: CELL_W - 4, height: CELL_H - 6, margin: 2, borderRadius: 4, background: heat(v), display: "grid", placeItems: "center", fontFamily: FONT.mono, fontSize: 18, color: v > 0.5 ? C.bg : C.muted }}>
                  {v > 0 ? `${Math.round(v * 100)}%` : ""}
                </div>
              ))}
            </div>
          );
        })}
      </Reveal>

      <div style={{ position: "absolute", left: 720, top: 150, width: 1130 }}>
        <Reveal t={t} at={at(0.37)}>
          <Step n={1} title="Drop 5 columns" body="ca, thal, slope, chol, fbs: missing in most non-Cleveland rows (chol = 0 counted as missing)." />
        </Reveal>
        <Reveal t={t} at={at(0.44)}>
          <Step n={2} title="Drop rows with any missing value">
            <div style={{ display: "flex", gap: 28, marginTop: 10 }}>
              {HOSPITALS.map((h, i) => (
                <div key={h.key} style={{ fontFamily: FONT.mono, fontSize: 22 }}>
                  <span style={{ color: h.color }}>{h.short}</span> {RAW_ROWS[i]} →{" "}
                  <span style={{ color: C.text }}>{Math.round(RAW_ROWS[i] - (RAW_ROWS[i] - CLEAN_ROWS[i]) * rows)}</span>
                </div>
              ))}
            </div>
          </Step>
        </Reveal>
        <Reveal t={t} at={at(0.52)}>
          <Step n={3} title="Binarise the target">
            <Tex tex="y = \mathbb{1}[\,\text{num} > 0\,] \qquad \{0,1,2,3,4\} \rightarrow \{0,1\}" size={34} display={false} style={{ marginTop: 8 }} />
          </Step>
        </Reveal>
        <Reveal t={t} at={at(0.62)}>
          <Step n={4} title="Stratified split" body="80% train / 20% test inside each hospital, seed 42, same disease share on both sides." />
        </Reveal>
        <Reveal t={t} at={at(0.69)}>
          <Step n={5} title="Standardise every feature">
            <Tex tex="z_{ij} = \frac{x_{ij} - \mu_j^{(k)}}{\sigma_j^{(k)}}" size={44} style={{ marginTop: 6 }} />
            <div style={{ fontSize: 26, color: ease(t, at(0.84)) > 0.5 ? C.warn : C.muted, marginTop: 4 }}>
              μ and σ are computed on hospital k's training rows only. Four hospitals, four different scalers.
            </div>
          </Step>
        </Reveal>
      </div>
    </Scene>
  );
};

const Step: React.FC<{ n: number; title: string; body?: string; children?: React.ReactNode }> = ({ n, title, body, children }) => (
  <div style={{ display: "flex", gap: 22, marginBottom: 26 }}>
    <div style={{ width: 46, height: 46, borderRadius: 23, background: C.surface2, border: `1.5px solid ${C.line}`, display: "grid", placeItems: "center", fontFamily: FONT.mono, fontSize: 24, color: C.accent, flexShrink: 0 }}>{n}</div>
    <div>
      <div style={{ fontSize: 32, fontWeight: 600 }}>{title}</div>
      {body ? <div style={{ fontSize: 26, color: C.muted, marginTop: 4 }}>{body}</div> : null}
      {children}
    </div>
  </div>
);
