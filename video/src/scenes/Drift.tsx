import React from "react";
import { LineChart } from "../charts";
import { ease, grow, lerp, useT } from "../cue";
import { VA_TEST_LOSS, VA_TRAIN_LOSS } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const START = { x: 500, y: 540 };
const OPTIMA = [
  { x: 230, y: 380 },
  { x: 250, y: 720 },
  { x: 820, y: 330 },
  { x: 860, y: 760 },
];
const SHARES = [0.356, 0.343, 0.135, 0.165];
/** Local steps per round scale with rows: ceil(n_k/16) batches x 3 epochs = 48, 45, 18, 21. */
const STEPS = [48, 45, 18, 21].map((s) => (s / 48) * 0.8);

export const Drift: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const walk = grow(t, at(0.1), 2.2);
  const pull = grow(t, at(0.32), 1.6);
  const locals = OPTIMA.map((o, i) => ({ x: lerp(walk * STEPS[i], START.x, o.x), y: lerp(walk * STEPS[i], START.y, o.y) }));
  const avg = locals.reduce((acc, p, i) => ({ x: acc.x + p.x * SHARES[i], y: acc.y + p.y * SHARES[i] }), { x: 0, y: 0 });
  const newGlobal = { x: lerp(pull, START.x, avg.x), y: lerp(pull, START.y, avg.y) };
  return (
    <Scene index={index} title="Cause 3 · client drift" t={t}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, fontFamily: FONT.mono }}>
        <text x={72} y={150} fill={C.muted} fontSize={24} opacity={ease(t, at(0.05))}>weight space (schematic) · steps per round: 48, 45, 18, 21</text>
        {OPTIMA.map((o, i) => (
          <g key={i} opacity={ease(t, at(0.08) + i * 0.05)}>
            <circle cx={o.x} cy={o.y} r={9} fill="none" stroke={HOSPITALS[i].color} strokeWidth={3} strokeDasharray="6 5" />
            <text x={o.x + 16} y={o.y - 12} fill={HOSPITALS[i].color} fontSize={22}>w*{HOSPITALS[i].short}</text>
          </g>
        ))}
        {locals.map((p, i) => (
          <g key={i} opacity={walk > 0 ? 1 : 0}>
            <line x1={START.x} y1={START.y} x2={p.x} y2={p.y} stroke={HOSPITALS[i].color} strokeWidth={3} />
            <circle cx={p.x} cy={p.y} r={11} fill={HOSPITALS[i].color} />
          </g>
        ))}
        <g opacity={pull > 0 ? 1 : 0}>
          <line x1={START.x} y1={START.y} x2={newGlobal.x} y2={newGlobal.y} stroke={C.text} strokeWidth={4} strokeDasharray="10 8" />
          <circle cx={newGlobal.x} cy={newGlobal.y} r={14} fill={C.text} />
          <text x={newGlobal.x - 22} y={newGlobal.y - 24} fill={C.text} fontSize={24} textAnchor="end">w(r+1)</text>
        </g>
        <circle cx={START.x} cy={START.y} r={14} fill={C.surface2} stroke={C.text} strokeWidth={3} />
        <text x={START.x + 22} y={START.y + 40} fill={C.text} fontSize={24}>w(r)</text>
      </svg>
      <Reveal t={t} at={at(0.34)} style={{ position: "absolute", left: 72, top: 840, width: 880 }}>
        <Tex tex="w^{(r+1)} - w^{(r)} = \sum_k \tfrac{n_k}{n}\,\big(w_k^{(r)} - w^{(r)}\big)" size={32} />
        <div style={{ fontSize: 26, color: C.muted, textAlign: "center" }}>The 70% majority sets the direction, every round.</div>
      </Reveal>

      <Reveal t={t} at={at(0.52)} style={{ position: "absolute", left: 1000, top: 130 }}>
        <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono, marginBottom: 4 }}>Long Beach · loss per round (reports/hospital_va.jsonl)</div>
        <LineChart
          width={860}
          height={560}
          yDomain={[0.3, 1.8]}
          yTicks={[0.5, 1.0, 1.5]}
          series={[
            { values: VA_TRAIN_LOSS, color: C.ok, label: "train 0.43", progress: grow(t, at(0.57), 1.6) },
            { values: VA_TEST_LOSS, color: C.warn, label: "test 1.71", progress: grow(t, at(0.69), 1.6) },
          ]}
        />
      </Reveal>
      <Reveal t={t} at={at(0.85)} style={{ position: "absolute", left: 1000, top: 760, width: 860 }}>
        <div style={{ fontSize: 30, color: C.warn }}>Local train loss falls 0.50 → 0.43. Test loss on the global model climbs 0.99 → 1.71.</div>
        <div style={{ fontSize: 26, color: C.muted, marginTop: 8 }}>Every round the average walks away from the hospital that needs the model most.</div>
      </Reveal>
    </Scene>
  );
};
