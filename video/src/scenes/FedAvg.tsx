import React from "react";
import { ease, grow, lerp, useT } from "../cue";
import { N_TRAIN, N_TRAIN_TOTAL } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const BAR_X = 72;
const BAR_W = 1776;
const BAR_Y = 470;
const BAR_H = 90;

/** Schematic: one weight, four local values after a round; the average lands near the majority. */
const LOCAL = [-0.7, -0.2, 1.7, 1.2];
const MEAN = LOCAL.reduce((s, w, i) => s + (w * N_TRAIN[i]) / N_TRAIN_TOTAL, 0);
const AXIS = { x0: 160, x1: 1760, y: 860, lo: -1.2, hi: 2.1 };
const ax = (w: number) => lerp((w - AXIS.lo) / (AXIS.hi - AXIS.lo), AXIS.x0, AXIS.x1);

export const FedAvg: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const appear = [0.22, 0.29, 0.35, 0.41].map((f) => grow(t, at(f), 0.8));
  const seventy = ease(t, at(0.5));
  const pts = ease(t, at(0.62), 0.8);
  const pull = grow(t, at(0.74), 1.4);
  let x = BAR_X;
  return (
    <Scene index={index} title="Aggregation · FedAvg" t={t}>
      <div style={{ position: "absolute", left: 72, top: 125, width: 1776 }}>
        <Reveal t={t} at={at(0.03)}>
          <Tex tex="w^{(r+1)} = \sum_{k=1}^{4} \frac{n_k}{n}\, w_k^{(r)}, \qquad n = \sum_k n_k = 679" size={40} />
        </Reveal>
        <Reveal t={t} at={at(0.12)}>
          <div style={{ fontSize: 26, color: C.muted, marginTop: 2 }}>
            n<sub>k</sub> = training rows a hospital reports with its weights. Its share of the update is n<sub>k</sub> / n. Nothing else is weighted.
          </div>
        </Reveal>
      </div>

      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, fontFamily: FONT.mono }}>
        {HOSPITALS.map((h, i) => {
          const w = (N_TRAIN[i] / N_TRAIN_TOTAL) * BAR_W;
          const x0 = x;
          x += w;
          const share = Math.round((N_TRAIN[i] / N_TRAIN_TOTAL) * 1000) / 10;
          return (
            <g key={h.key}>
              <rect x={x0 + 1} y={BAR_Y} width={Math.max(0, w * appear[i] - 2)} height={BAR_H} rx={4} fill={h.color} />
              <text x={x0 + w / 2} y={BAR_Y + BAR_H / 2 + 10} fill={C.bg} fontSize={30} textAnchor="middle" opacity={appear[i]} fontWeight={600}>{N_TRAIN[i]}</text>
              <text x={x0 + w / 2} y={BAR_Y - 20} fill={C.text} fontSize={26} fontFamily={FONT.sans} textAnchor="middle" opacity={appear[i]}>{h.name}</text>
              <text x={x0 + w / 2} y={BAR_Y + BAR_H + 40} fill={C.muted} fontSize={26} textAnchor="middle" opacity={appear[i]}>{share}%</text>
            </g>
          );
        })}
        <g opacity={seventy}>
          <path d={`M ${BAR_X} ${BAR_Y + BAR_H + 70} v 18 H ${BAR_X + ((N_TRAIN[0] + N_TRAIN[1]) / N_TRAIN_TOTAL) * BAR_W} v -18`} fill="none" stroke={C.accent} strokeWidth={3} />
          <text x={BAR_X + (((N_TRAIN[0] + N_TRAIN[1]) / N_TRAIN_TOTAL) * BAR_W) / 2} y={BAR_Y + BAR_H + 128} fill={C.accent} fontSize={32} fontFamily={FONT.sans} textAnchor="middle" fontWeight={600}>Cleveland + Hungary = 70% of every update</text>
          <text x={BAR_X + ((N_TRAIN[0] + N_TRAIN[1] + N_TRAIN[2] / 2) / N_TRAIN_TOTAL) * BAR_W + 180} y={BAR_Y + BAR_H + 128} fill={C.switzerland} fontSize={28} fontFamily={FONT.sans} textAnchor="middle" fontWeight={600}>Switzerland 14% · Long Beach 16%</text>
        </g>

        <g opacity={pts}>
          <text x={AXIS.x0} y={AXIS.y - 112} fill={C.muted} fontSize={22}>one weight after local training · each hospital proposes a value w_k (schematic)</text>
          <line x1={AXIS.x0} x2={AXIS.x1} y1={AXIS.y} y2={AXIS.y} stroke={C.line} strokeWidth={2} />
          {[-1, 0, 1, 2].map((v) => (
            <text key={v} x={ax(v)} y={AXIS.y + 30} fill={C.faint} fontSize={18} textAnchor="middle">{v}</text>
          ))}
          {HOSPITALS.map((h, i) => (
            <g key={h.key}>
              <circle cx={ax(LOCAL[i])} cy={AXIS.y} r={10 + (N_TRAIN[i] / N_TRAIN_TOTAL) * 70} fill={h.color} opacity={0.85} />
              <text x={ax(LOCAL[i])} y={i % 2 === 0 ? AXIS.y - 34 - (N_TRAIN[i] / N_TRAIN_TOTAL) * 70 : AXIS.y + 56 + (N_TRAIN[i] / N_TRAIN_TOTAL) * 70} fill={h.color} fontSize={22} textAnchor="middle">w_{h.short} · n={N_TRAIN[i]}</text>
            </g>
          ))}
        </g>
        <g opacity={pull > 0 ? 1 : 0}>
          <line x1={ax(lerp(pull, 0.45, MEAN))} x2={ax(lerp(pull, 0.45, MEAN))} y1={AXIS.y - 50} y2={AXIS.y + 50} stroke={C.text} strokeWidth={4} />
          <text x={ax(MEAN)} y={AXIS.y + 112} fill={C.text} fontSize={26} textAnchor="middle" opacity={pull >= 1 ? 1 : 0}>weighted mean = {MEAN.toFixed(2)} · it sits with the big hospitals</text>
        </g>
      </svg>
      <Reveal t={t} at={at(0.9)} style={{ position: "absolute", left: 72, top: 1010, width: 1776 }}>
        <div style={{ fontSize: 26, color: C.muted }}>The sick-heavy hospitals (Switzerland 93%, Long Beach 79% disease) hold only 30% of the vote. Keep that in mind.</div>
      </Reveal>
    </Scene>
  );
};
