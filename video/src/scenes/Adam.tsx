import React from "react";
import { grow, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const B1 = 0.9;
const B2 = 0.999;
const STEPS = 60;

/** A noisy gradient sequence (deterministic), its Adam running mean m_t and sqrt(v_t). */
const g = (i: number) => 1.2 * Math.exp(-i / 28) + 0.55 * Math.sin(i * 1.7) * Math.cos(i * 0.43) + 0.25 * Math.sin(i * 5.1);
const series = (() => {
  let m = 0;
  let v = 0;
  return Array.from({ length: STEPS }, (_, i) => {
    const gi = g(i);
    m = B1 * m + (1 - B1) * gi;
    v = B2 * v + (1 - B2) * gi * gi;
    const mh = m / (1 - B1 ** (i + 1));
    const vh = v / (1 - B2 ** (i + 1));
    return { g: gi, m: mh, s: Math.sqrt(vh), step: mh / (Math.sqrt(vh) + 1e-8) };
  });
})();

const W = 900;
const H = 420;
const PAD = { l: 70, r: 30, t: 30, b: 50 };
const sx = (i: number) => PAD.l + (i / (STEPS - 1)) * (W - PAD.l - PAD.r);
const sy = (v: number) => PAD.t + (1 - (v + 1.0) / 3.0) * (H - PAD.t - PAD.b);
const line = (pick: (p: (typeof series)[number]) => number, prog: number) =>
  series.slice(0, Math.max(2, Math.round(prog * STEPS))).map((p, i) => `${sx(i)},${sy(pick(p))}`).join(" ");

export const Adam: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const pg = grow(t, at(0.1), 1.6);
  const pm = grow(t, at(0.38), 1.6);
  const ps = grow(t, at(0.56), 1.6);
  const pu = grow(t, at(0.74), 1.6);
  return (
    <Scene index={index} title="Optimiser · Adam" t={t}>
      <div style={{ position: "absolute", left: 72, top: 130, width: 860 }}>
        <Reveal t={t} at={at(0.03)}>
          <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono }}>gradient of the batch loss</div>
          <Tex tex="g_t = \nabla_\theta \mathcal{L}(\theta_{t-1})" size={38} />
        </Reveal>
        <Reveal t={t} at={at(0.34)}>
          <Tex tex="m_t = \beta_1 m_{t-1} + (1-\beta_1)\, g_t \qquad {\small\beta_1 = 0.9}" size={34} color={C.accent} />
        </Reveal>
        <Reveal t={t} at={at(0.52)}>
          <Tex tex="v_t = \beta_2 v_{t-1} + (1-\beta_2)\, g_t^{2} \qquad {\small\beta_2 = 0.999}" size={34} color={C.ok} />
        </Reveal>
        <Reveal t={t} at={at(0.7)}>
          <Tex tex="\theta_t = \theta_{t-1} - \eta\, \frac{\hat m_t}{\sqrt{\hat v_t} + \varepsilon} \qquad {\small\eta = 0.01}" size={40} color={C.text} />
        </Reveal>
        <Reveal t={t} at={at(0.88)}>
          <div style={{ fontSize: 26, color: C.muted, lineHeight: 1.4 }}>m smooths the noise, √v measures its typical size. Their ratio is a step of about one, times η, for every one of the 161 weights.</div>
        </Reveal>
      </div>

      <Reveal t={t} at={at(0.08)} style={{ position: "absolute", left: 960, top: 150 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 6 }}>one weight, 60 optimiser steps (illustration)</div>
        <svg width={W} height={H} style={{ fontFamily: FONT.mono }}>
          {[-1, 0, 1].map((v) => (
            <g key={v}>
              <line x1={PAD.l} x2={W - PAD.r} y1={sy(v)} y2={sy(v)} stroke={C.line} />
              <text x={PAD.l - 12} y={sy(v) + 7} fill={C.muted} fontSize={19} textAnchor="end">{v}</text>
            </g>
          ))}
          <text x={W - PAD.r} y={H - 10} fill={C.faint} fontSize={18} textAnchor="end">step t</text>
          <polyline points={line((p) => p.g, pg)} fill="none" stroke={C.muted} strokeWidth={2} opacity={pg > 0 ? 0.9 : 0} />
          <polyline points={line((p) => p.m, pm)} fill="none" stroke={C.accent} strokeWidth={4} opacity={pm > 0 ? 1 : 0} />
          <polyline points={line((p) => p.s, ps)} fill="none" stroke={C.ok} strokeWidth={3} strokeDasharray="8 6" opacity={ps > 0 ? 1 : 0} />
          <polyline points={line((p) => p.step, pu)} fill="none" stroke={C.text} strokeWidth={3} opacity={pu > 0 ? 1 : 0} />
          <rect x={PAD.l + 2} y={H - PAD.b - 112} width={330} height={108} rx={6} fill={C.bg} opacity={0.85} />
          <text x={PAD.l + 10} y={H - PAD.b - 90} fill={C.muted} fontSize={20} opacity={pg}>gₜ raw gradient (noisy)</text>
          <text x={PAD.l + 10} y={H - PAD.b - 64} fill={C.accent} fontSize={20} opacity={pm}>mₜ running mean</text>
          <text x={PAD.l + 10} y={H - PAD.b - 38} fill={C.ok} fontSize={20} opacity={ps}>√vₜ running size</text>
          <text x={PAD.l + 10} y={H - PAD.b - 12} fill={C.text} fontSize={20} opacity={pu}>mₜ / √vₜ  →  the step, ≈ ±1</text>
        </svg>
      </Reveal>
      <Reveal t={t} at={at(0.8)} style={{ position: "absolute", left: 960, top: 600, width: 900 }}>
        <div style={{ fontSize: 26, color: C.muted, lineHeight: 1.4 }}>
          Plain gradient descent would follow the grey line and zig-zag. Adam follows the white one: steady direction, bounded size. One hospital does ⌈n/16⌉ of these steps per epoch: 16 for Cleveland, 7 for Switzerland.
        </div>
      </Reveal>
    </Scene>
  );
};
