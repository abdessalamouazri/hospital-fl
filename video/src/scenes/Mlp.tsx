import React from "react";
import { ease, grow, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const FEATURES = ["age", "sex", "cp", "trestbps", "restecg", "thalach", "exang", "oldpeak"];
const X = { input: 300, hidden: 640, output: 980 };
const inY = (i: number) => 230 + i * 86;
const hidY = (j: number) => 180 + j * 46;
const OUT_Y = 531;

const Curve: React.FC<{ fn: (x: number) => number; color: string; label: string; progress: number; yMax: number }> = ({ fn, color, label, progress, yMax }) => {
  const w = 300;
  const h = 150;
  const pts = Array.from({ length: 61 }, (_, i) => {
    const x = -4 + (i / 60) * 8;
    return `${(i / 60) * w},${h - (fn(x) / yMax) * (h - 10)}`;
  });
  const shown = Math.max(2, Math.round(progress * pts.length));
  return (
    <svg width={w} height={h + 36} style={{ overflow: "visible" }}>
      <line x1={0} x2={w} y1={h} y2={h} stroke={C.line} />
      <line x1={w / 2} x2={w / 2} y1={0} y2={h} stroke={C.line} />
      <polyline points={pts.slice(0, shown).join(" ")} fill="none" stroke={color} strokeWidth={4} />
      <text x={w / 2} y={h + 28} fill={C.muted} fontSize={20} fontFamily={FONT.mono} textAnchor="middle">{label}</text>
    </svg>
  );
};

export const Mlp: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const edges1 = grow(t, at(0.12), 1.4);
  const edges2 = grow(t, at(0.18), 1.0);
  return (
    <Scene index={index} title="The model · multilayer perceptron" t={t}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {FEATURES.map((_, i) =>
          Array.from({ length: 16 }, (_, j) => {
            const k = (i * 16 + j) / 128;
            return <line key={`${i}-${j}`} x1={X.input} y1={inY(i)} x2={X.hidden} y2={hidY(j)} stroke={C.accent} strokeWidth={1} opacity={edges1 > k ? 0.35 : 0} />;
          }),
        )}
        {Array.from({ length: 16 }, (_, j) => (
          <line key={j} x1={X.hidden} y1={hidY(j)} x2={X.output} y2={OUT_Y} stroke={C.ok} strokeWidth={1.5} opacity={edges2 > j / 16 ? 0.5 : 0} />
        ))}
        {FEATURES.map((f, i) => (
          <g key={f} opacity={ease(t, at(0.07) + i * 0.08, 0.4)}>
            <circle cx={X.input} cy={inY(i)} r={16} fill={C.surface2} stroke={C.text} strokeWidth={2} />
            <text x={X.input - 30} y={inY(i) + 7} fill={C.muted} fontSize={22} fontFamily={FONT.mono} textAnchor="end">{f}</text>
          </g>
        ))}
        {Array.from({ length: 16 }, (_, j) => (
          <circle key={j} cx={X.hidden} cy={hidY(j)} r={13} fill={C.surface2} stroke={C.accent} strokeWidth={2} opacity={ease(t, at(0.12) + j * 0.04, 0.4)} />
        ))}
        <g opacity={ease(t, at(0.18))}>
          <circle cx={X.output} cy={OUT_Y} r={20} fill={C.surface2} stroke={C.ok} strokeWidth={3} />
          <text x={X.output + 36} y={OUT_Y + 8} fill={C.text} fontSize={26} fontFamily={FONT.mono}>z → σ(z) = p</text>
        </g>
        <text x={X.input} y={930} fill={C.muted} fontSize={22} fontFamily={FONT.mono} textAnchor="middle" opacity={ease(t, at(0.09))}>8 inputs</text>
        <text x={X.hidden} y={930} fill={C.muted} fontSize={22} fontFamily={FONT.mono} textAnchor="middle" opacity={ease(t, at(0.13))}>16 hidden · ReLU</text>
        <text x={X.output} y={930} fill={C.muted} fontSize={22} fontFamily={FONT.mono} textAnchor="middle" opacity={ease(t, at(0.18))}>1 logit</text>
      </svg>

      <div style={{ position: "absolute", left: 1180, top: 150, width: 680 }}>
        <Reveal t={t} at={at(0.22)}>
          <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono }}>parameters</div>
          <Tex tex="\underbrace{8\times16 + 16}_{W_1,\;b_1} + \underbrace{16 + 1}_{w_2,\;b_2} = 161" size={40} />
        </Reveal>
        <Reveal t={t} at={at(0.5)} style={{ marginTop: 30 }}>
          <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono }}>forward pass</div>
        </Reveal>
        <Reveal t={t} at={at(0.56)}>
          <Tex tex="h = \mathrm{ReLU}(W_1 x + b_1)" size={38} />
          <Tex tex="\mathrm{ReLU}(u) = \max(0, u)" size={30} color={C.muted} display={false} style={{ textAlign: "center" }} />
        </Reveal>
        <Reveal t={t} at={at(0.78)}>
          <Tex tex="z = w_2^{\top} h + b_2" size={38} />
        </Reveal>
        <Reveal t={t} at={at(0.87)}>
          <Tex tex="p = \sigma(z) = \frac{1}{1 + e^{-z}} \in (0, 1)" size={38} />
        </Reveal>
        <div style={{ display: "flex", gap: 60, marginTop: 24 }}>
          <Curve fn={(u) => Math.max(0, u)} color={C.accent} label="ReLU(u)" progress={grow(t, at(0.64), 1.0)} yMax={4} />
          <Curve fn={(z) => 1 / (1 + Math.exp(-z))} color={C.ok} label="σ(z)" progress={grow(t, at(0.89), 1.0)} yMax={1} />
        </div>
      </div>
    </Scene>
  );
};
