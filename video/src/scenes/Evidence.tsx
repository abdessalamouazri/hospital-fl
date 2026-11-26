import React from "react";
import { ease, grow, useT } from "../cue";
import features from "../features.json";
import { C, FONT } from "../theme";
import { Reveal, Scene } from "../ui";

type Hist = { bins: string[]; healthy: number[]; sick: number[]; rate: number[]; means: number[] };
const KEYS = ["age", "sex", "cp", "trestbps", "restecg", "thalach", "exang", "oldpeak"] as const;
const UNITS: Record<string, string> = { age: "years", sex: "0 = f · 1 = m", cp: "type", trestbps: "mm Hg", restecg: "code", thalach: "bpm", exang: "0 · 1", oldpeak: "mm" };

const W = 420;
const H = 290;

/** Paired bars: share of healthy vs share of sick patients per bin, plus P(sick | bin) as a line. */
const MiniHist: React.FC<{ h: Hist; p: number; key_: string }> = ({ h, p, key_ }) => {
  const pad = { l: 40, r: 16, t: 40, b: 46 };
  const n = h.bins.length;
  const slot = (W - pad.l - pad.r) / n;
  const max = Math.max(...h.healthy, ...h.sick);
  const y = (v: number) => pad.t + (1 - v / max) * (H - pad.t - pad.b);
  const yr = (v: number) => pad.t + (1 - v) * (H - pad.t - pad.b);
  const pts = h.rate.map((r, i) => `${pad.l + slot * (i + 0.5)},${yr(r)}`).join(" ");
  return (
    <svg width={W} height={H} style={{ fontFamily: FONT.mono }}>
      <text x={pad.l} y={24} fill={C.text} fontSize={24} fontWeight={600}>{key_}</text>
      <text x={W - pad.r} y={24} fill={C.muted} fontSize={18} textAnchor="end">{UNITS[key_]}</text>
      {h.bins.map((b, i) => {
        const x0 = pad.l + slot * i + 4;
        const bw = (slot - 8) / 2;
        return (
          <g key={b}>
            <rect x={x0} y={y(h.healthy[i] * p)} width={bw} height={(H - pad.b) - y(h.healthy[i] * p)} fill={C.cleveland} opacity={0.75} rx={2} />
            <rect x={x0 + bw} y={y(h.sick[i] * p)} width={bw} height={(H - pad.b) - y(h.sick[i] * p)} fill={C.warn} opacity={0.85} rx={2} />
            <text x={pad.l + slot * (i + 0.5)} y={H - pad.b + 22} fill={C.muted} fontSize={n > 6 ? 14 : 18} textAnchor="middle">{b}</text>
          </g>
        );
      })}
      <polyline points={pts} fill="none" stroke={C.text} strokeWidth={2.5} opacity={p >= 1 ? 1 : 0} strokeDasharray="5 4" />
      {h.rate.map((r, i) => (
        <circle key={i} cx={pad.l + slot * (i + 0.5)} cy={yr(r)} r={4} fill={C.text} opacity={p >= 1 ? 1 : 0} />
      ))}
      <line x1={pad.l} x2={W - pad.r} y1={H - pad.b} y2={H - pad.b} stroke={C.line} />
      <text x={pad.l - 6} y={yr(1) + 6} fill={C.faint} fontSize={14} textAnchor="end">100%</text>
      <text x={pad.l - 6} y={yr(0.5) + 6} fill={C.faint} fontSize={14} textAnchor="end">50%</text>
    </svg>
  );
};

export const Evidence: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const data = features as unknown as Record<string, Hist>;
  return (
    <Scene index={index} title="Why we keep them · the data agrees" t={t}>
      <Reveal t={t} at={at(0.03)} style={{ position: "absolute", left: 72, top: 112, display: "flex", gap: 36, fontFamily: FONT.mono, fontSize: 22, color: C.muted }}>
        <span><span style={{ display: "inline-block", width: 16, height: 16, background: C.cleveland, borderRadius: 3, marginRight: 8 }} />healthy patients, share per bin</span>
        <span><span style={{ display: "inline-block", width: 16, height: 16, background: C.warn, borderRadius: 3, marginRight: 8 }} />sick patients, share per bin</span>
        <span><span style={{ display: "inline-block", width: 16, height: 3, background: C.text, marginRight: 8, verticalAlign: "middle" }} />P(sick | bin)</span>
      </Reveal>
      <div style={{ position: "absolute", left: 72, top: 150, width: 1776, display: "grid", gridTemplateColumns: "repeat(4, 1fr)", rowGap: 16, columnGap: 32 }}>
        {KEYS.map((k, i) => (
          <Reveal key={k} t={t} at={at(0.06 + i * 0.1)} dur={0.5}>
            <div style={{ background: C.surface, borderRadius: 14, padding: "6px 8px" }}>
              <MiniHist h={data[k]} p={grow(t, at(0.08 + i * 0.1), 0.8)} key_={k} />
            </div>
          </Reveal>
        ))}
      </div>
      <Reveal t={t} at={at(0.9)} style={{ position: "absolute", left: 72, top: 790, width: 1776 }}>
        <div style={{ fontSize: 28, color: C.text }}>
          Where the two colours separate, the feature carries signal. <span style={{ color: C.muted }}>852 cleaned patients, 463 of them sick (54%). Every feature shifts P(sick) by at least 20 points across its range.</span>
        </div>
        <div style={{ fontSize: 24, color: C.muted, marginTop: 10, opacity: ease(t, at(0.95)) }}>These are pooled curves drawn for this video only. During training no hospital ever sees another hospital's rows.</div>
      </Reveal>
    </Scene>
  );
};
