import React from "react";
import d from "../data5.json";
import { ease, grow, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const ORDER = d.features.map((f, i) => ({ f, w: d.weights[i] })).sort((a, b) => b.w - a.w);
const MAXW = Math.max(...d.weights.map(Math.abs));
const ROW_H = 34;
const BASE = 1090;
const MID = 470;
const HALF = 230;

export const Model3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const bars = grow(t, at(0.58), 1.6);
  return (
    <Scene index={index} title="The model · logistic regression, 18 weights, chosen by 42 experiments" t={t}>
      <div style={{ position: "absolute", left: 72, top: 120, width: 1000 }}>
        <Reveal t={t} at={at(0.03)}>
          <Tex tex={"\\hat z = \\sum_{j=1}^{17} w_j\\, z_j + b, \\qquad p = \\sigma(\\hat z + \\Delta_k) = \\frac{1}{1 + e^{-(\\hat z + \\Delta_k)}}"} size={38} />
        </Reveal>
        <Reveal t={t} at={at(0.12)}>
          <div style={{ fontSize: 25, color: C.muted, lineHeight: 1.4, marginTop: 4 }}>
            z<sub>j</sub> = standardised input, w<sub>j</sub> = its weight, b = bias, Δ<sub>k</sub> = the prior shift of hospital k. One weighted sum, one squash to (0, 1).
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.2)} style={{ marginTop: 26 }}>
          <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted, marginBottom: 8 }}>why no hidden layer · 42 federations, 3 seeds each, validation loss (mean ± s.e.)</div>
          <div style={{ display: "grid", gridTemplateColumns: "300px 120px 240px 1fr", rowGap: 6, fontSize: 23, fontFamily: FONT.mono }}>
            {d.sweep.map(([name, params, loss], i) => {
              const chosen = name === "logistic regression";
              return (
                <React.Fragment key={String(name)}>
                  <div style={{ color: chosen ? C.ok : C.text, opacity: ease(t, at(0.24 + i * 0.05)) }}>{name}</div>
                  <div style={{ color: C.muted, opacity: ease(t, at(0.24 + i * 0.05)) }}>{params} w</div>
                  <div style={{ opacity: ease(t, at(0.24 + i * 0.05)) }}>{loss}</div>
                  <div style={{ color: chosen ? C.ok : C.faint, opacity: ease(t, at(0.26 + i * 0.05)) }}>{chosen ? "◀ simplest within one s.e. → chosen" : ""}</div>
                </React.Fragment>
              );
            })}
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.5)} style={{ marginTop: 22, fontSize: 24, color: C.text, lineHeight: 1.4 }}>
          All five land within one standard error of the best. The one-standard-error rule picks the simplest: a hidden layer buys nothing measurable on these 17 inputs, and 18 weights can be read one by one.
        </Reveal>
      </div>

      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, fontFamily: FONT.mono }}>
        <text x={BASE} y={150} fill={C.muted} fontSize={22} opacity={ease(t, at(0.55))}>the 17 learned weights w_j · kept round {d.best_round} · bias b = {d.bias >= 0 ? "+" : ""}{d.bias}</text>
        <line x1={BASE + MID} y1={170} x2={BASE + MID} y2={170 + 17 * ROW_H + 10} stroke={C.line} strokeWidth={2} opacity={ease(t, at(0.55))} />
        {ORDER.map(({ f, w }, i) => {
          const p = Math.max(0, Math.min(1, bars * 17 - i));
          const len = (Math.abs(w) / MAXW) * HALF * p;
          const y = 170 + i * ROW_H + ROW_H / 2;
          const pos = w >= 0;
          return (
            <g key={f} opacity={p > 0 ? 1 : 0}>
              <rect x={pos ? BASE + MID : BASE + MID - len} y={y - 12} width={len} height={24} rx={4} fill={pos ? C.warn : C.ok} opacity={0.9} />
              <text x={pos ? BASE + MID - 12 : BASE + MID + 12} y={y + 7} fill={C.text} fontSize={20} textAnchor={pos ? "end" : "start"}>{f}</text>
              <text x={pos ? BASE + MID + len + 10 : BASE + MID - len - 10} y={y + 7} fill={C.muted} fontSize={19} textAnchor={pos ? "start" : "end"}>{w >= 0 ? "+" : ""}{w.toFixed(2)}</text>
            </g>
          );
        })}
        <text x={BASE + MID + 40} y={170 + 17 * ROW_H + 44} fill={C.warn} fontSize={21} opacity={ease(t, at(0.86))}>→ towards disease</text>
        <text x={BASE + MID - 40} y={170 + 17 * ROW_H + 44} fill={C.ok} fontSize={21} textAnchor="end" opacity={ease(t, at(0.86))}>towards healthy ←</text>
      </svg>
    </Scene>
  );
};
