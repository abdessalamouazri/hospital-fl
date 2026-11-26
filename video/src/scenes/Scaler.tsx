import React from "react";
import { ease, grow, lerp, useT } from "../cue";
import { COVARIATES, THALACH_MEAN, THALACH_Z150 } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const AXIS = { x0: 420, x1: 1360, lo: 90, hi: 200 };
const px = (bpm: number) => lerp((bpm - AXIS.lo) / (AXIS.hi - AXIS.lo), AXIS.x0, AXIS.x1);

export const Scaler: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const landing = [0.27, 0.46, 0.5, 0.38].map((f) => grow(t, at(f), 0.9));
  return (
    <Scene index={index} title="Cause 2 · four scalers, one network" t={t}>
      <Reveal t={t} at={at(0.06)} style={{ position: "absolute", left: 72, top: 130 }}>
        <Tex tex="z = \frac{x - \mu^{(k)}}{\sigma^{(k)}} \qquad \text{same } x,\ \text{different } k \Rightarrow \text{different } z" size={40} display={false} />
      </Reveal>
      <Reveal t={t} at={at(0.18)} style={{ position: "absolute", left: 72, top: 230 }}>
        <div style={{ fontSize: 28 }}>
          One patient, maximum heart rate <span style={{ fontFamily: FONT.mono, color: C.accent }}>thalach = 150 bpm</span>
        </div>
      </Reveal>

      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, fontFamily: FONT.mono }}>
        {HOSPITALS.map((h, i) => {
          const y = 330 + i * 110;
          const mu = THALACH_MEAN[i];
          const p = landing[i];
          const dotX = lerp(p, px(150), px(150));
          return (
            <g key={h.key} opacity={ease(t, at(0.2) + i * 0.1)}>
              <text x={AXIS.x0 - 30} y={y + 8} fill={h.color} fontSize={26} textAnchor="end">{h.name}</text>
              <line x1={AXIS.x0} x2={AXIS.x1} y1={y} y2={y} stroke={C.line} strokeWidth={2} />
              <line x1={px(mu)} x2={px(mu)} y1={y - 22} y2={y + 22} stroke={h.color} strokeWidth={3} />
              <text x={px(mu)} y={y + 50} fill={h.color} fontSize={20} textAnchor="middle">μ = {mu.toFixed(1)}</text>
              <line x1={px(mu)} x2={lerp(p, px(mu), px(150))} y1={y} y2={y} stroke={C.accent} strokeWidth={6} opacity={p > 0 ? 0.9 : 0} />
              <circle cx={dotX} cy={y} r={12} fill={C.accent} opacity={p > 0 ? 1 : 0} />
              <text x={AXIS.x1 + 40} y={y + 10} fill={C.text} fontSize={34} opacity={p}>
                z = {THALACH_Z150[i].toFixed(2)}
              </text>
            </g>
          );
        })}
        <text x={px(150)} y={300} fill={C.accent} fontSize={22} textAnchor="middle" opacity={ease(t, at(0.2))}>150</text>
      </svg>

      <Reveal t={t} at={at(0.6)} style={{ position: "absolute", left: 72, top: 790 }}>
        <div style={{ fontSize: 30, color: C.warn }}>The same patient reaches the shared weights as z = 0.00 or z = 1.34, depending on where they walked in.</div>
      </Reveal>

      <Reveal t={t} at={at(0.72)} style={{ position: "absolute", left: 72, top: 870, width: 1776 }}>
        <div style={{ display: "grid", gridTemplateColumns: "420px repeat(4, 1fr)", rowGap: 8, fontFamily: FONT.mono, fontSize: 24 }}>
          <div style={{ color: C.muted }}>covariate shift · train means</div>
          {HOSPITALS.map((h) => (
            <div key={h.key} style={{ color: h.color }}>{h.name}</div>
          ))}
          {COVARIATES.filter((c) => c.name !== "thalach (bpm)").map((c, r) => (
            <React.Fragment key={c.name}>
              <div style={{ color: C.text, opacity: ease(t, at(0.77 + r * 0.06)) }}>{c.name}</div>
              {c.values.map((v, i) => (
                <div key={i} style={{ color: i === 3 ? C.text : C.muted, opacity: ease(t, at(0.77 + r * 0.06)) }}>{v}</div>
              ))}
            </React.Fragment>
          ))}
        </div>
      </Reveal>
    </Scene>
  );
};
