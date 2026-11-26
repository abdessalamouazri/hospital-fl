import React from "react";
import after from "../after.json";
import { LineChart } from "../charts";
import { ease, grow, useT } from "../cue";
import { MAJORITY, N_TEST } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene } from "../ui";

type Run = { global_acc: number[]; global_loss: number[]; hospitals: Record<string, { acc: number; loss: number[]; train: number[] }> };
const RUNS = after as unknown as Record<"baseline" | "scaler_prior" | "all_fixes", Run>;
const VARIANTS: { key: keyof typeof RUNS; label: string; color: string }[] = [
  { key: "baseline", label: "baseline (no fix)", color: C.faint },
  { key: "scaler_prior", label: "+ pooled scaler + prior", color: C.accent },
  { key: "all_fixes", label: "+ 1 epoch + FedProx", color: C.ok },
];
const pct = (v: number) => `${Math.round(v * 1000) / 10}%`;

export const After: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const bars = VARIANTS.map((_, j) => grow(t, at(0.1 + j * 0.12), 0.9));
  const colW = 300;
  const base = 560;
  const h = (v: number) => v * 380;
  return (
    <Scene index={index} title="After the fixes · same seed, same data" t={t}>
      <Reveal t={t} at={at(0.03)} style={{ position: "absolute", left: 72, top: 120 }}>
        <div style={{ display: "flex", gap: 34, fontFamily: FONT.mono, fontSize: 22, color: C.muted }}>
          {VARIANTS.map((v) => (
            <span key={v.key}><span style={{ display: "inline-block", width: 16, height: 16, background: v.color, borderRadius: 3, marginRight: 8 }} />{v.label}</span>
          ))}
          <span><span style={{ display: "inline-block", width: 16, height: 3, background: C.warn, marginRight: 8, verticalAlign: "middle" }} />majority baseline</span>
        </div>
      </Reveal>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, fontFamily: FONT.mono }}>
        {HOSPITALS.map((hosp, i) => {
          const x0 = 72 + i * (colW + 20);
          return (
            <g key={hosp.key}>
              <text x={x0 + colW / 2} y={base + 40} fill={hosp.color} fontSize={24} textAnchor="middle">{hosp.name}</text>
              <text x={x0 + colW / 2} y={base + 68} fill={C.faint} fontSize={18} textAnchor="middle">{N_TEST[i]} test rows</text>
              {VARIANTS.map((v, j) => (
                <rect key={v.key} x={x0 + j * 96} y={base - h(RUNS[v.key].hospitals[hosp.key].acc) * bars[j]} width={84} height={h(RUNS[v.key].hospitals[hosp.key].acc) * bars[j]} rx={4} fill={v.color} />
              ))}
              <line x1={x0 - 6} x2={x0 + colW - 6} y1={base - h(MAJORITY[i])} y2={base - h(MAJORITY[i])} stroke={C.warn} strokeWidth={3} strokeDasharray="10 8" opacity={ease(t, at(0.5))} />
              {VARIANTS.map((v, j) => {
                const hh = h(RUNS[v.key].hospitals[hosp.key].acc) * bars[j];
                return (
                  <g key={`${v.key}-label`}>
                    <rect x={x0 + j * 96 + 6} y={base - hh - 30} width={72} height={26} rx={4} fill={C.bg} opacity={bars[j]} />
                    <text x={x0 + j * 96 + 42} y={base - hh - 10} fill={C.text} fontSize={21} textAnchor="middle" opacity={bars[j]}>{pct(RUNS[v.key].hospitals[hosp.key].acc)}</text>
                  </g>
                );
              })}
            </g>
          );
        })}
        <line x1={60} x2={1360} y1={base} y2={base} stroke={C.line} />
      </svg>

      <Reveal t={t} at={at(0.36)} style={{ position: "absolute", left: 1400, top: 160, width: 450 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>global test accuracy · round 10</div>
        {VARIANTS.map((v, j) => (
          <div key={v.key} style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginTop: 10, opacity: bars[j] }}>
            <span style={{ fontSize: 24, color: v.color }}>{v.label}</span>
            <span style={{ fontFamily: FONT.mono, fontSize: 40, color: C.text }}>{pct(RUNS[v.key].global_acc[9])}</span>
          </div>
        ))}
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginTop: 26 }}>global test loss · round 10</div>
        <div style={{ fontFamily: FONT.mono, fontSize: 36, marginTop: 6, opacity: bars[2] }}>
          <span style={{ color: C.faint }}>{RUNS.baseline.global_loss[9].toFixed(2)}</span> → <span style={{ color: C.ok }}>{RUNS.all_fixes.global_loss[9].toFixed(2)}</span>
        </div>
      </Reveal>

      <Reveal t={t} at={at(0.62)} style={{ position: "absolute", left: 72, top: 690 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>Long Beach · test loss per round on the global model</div>
        <LineChart width={960} height={340} yDomain={[0.3, 1.8]} yTicks={[0.5, 1.0, 1.5]}
          series={[
            { values: RUNS.baseline.hospitals.va.loss, color: C.faint, label: "old 1.71", progress: grow(t, at(0.64), 1.4) },
            { values: RUNS.all_fixes.hospitals.va.loss, color: C.va, label: "new 0.57", progress: grow(t, at(0.72), 1.4) },
          ]} />
      </Reveal>
      <Reveal t={t} at={at(0.84)} style={{ position: "absolute", left: 1080, top: 720, width: 770 }}>
        <div style={{ fontSize: 28, color: C.text, lineHeight: 1.35 }}>Long Beach: 51.7% → 75.9%. Switzerland: 79.2% → 87.5%. Global: 76.9% → 83.8%.</div>
        <div style={{ fontSize: 24, color: C.muted, marginTop: 10, lineHeight: 1.4, opacity: ease(t, at(0.9)) }}>
          Honest footnote: Long Beach (29 test rows) still sits one patient below its 79.3% majority baseline, and Switzerland below 91.7%. The drift is tamed, not the data imbalance.
        </div>
      </Reveal>
    </Scene>
  );
};
