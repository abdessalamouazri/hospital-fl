import React from "react";
import kase from "../case.json";
import { ease, grow, lerp, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const MEANING: Record<string, string> = {
  age: "63 years old", sex: "male", cp: "asymptomatic chest pain", trestbps: "140 mm Hg at rest",
  restecg: "normal resting ECG", thalach: "150 bpm peak in the stress test", exang: "no angina under effort", oldpeak: "1.0 mm ST depression",
};
const IN_X = 1020;
const HID_X = 1380;
const OUT_X = 1770;
const inY = (i: number) => 175 + i * 86;
const hidY = (j: number) => 150 + j * 45;
const OUT_Y = 480;

export const Case: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const zs = kase.features.map((_, i) => ease(t, at(0.3 + i * 0.025)));
  const wires = grow(t, at(0.52), 1.0);
  const hidden = grow(t, at(0.6), 1.2);
  const out = grow(t, at(0.76), 1.0);
  const top = kase.contrib.map((c, j) => ({ c, j })).sort((a, b) => Math.abs(b.c) - Math.abs(a.c)).slice(0, 3);
  return (
    <Scene index={index} title="A real case · Long Beach VA tests the model" t={t}>
      <Reveal t={t} at={at(0.03)} style={{ position: "absolute", left: 72, top: 120, width: 820 }}>
        <div style={{ background: C.surface, borderRadius: 16, padding: "18px 24px", borderTop: `5px solid ${C.va}` }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
            <div style={{ fontSize: 28, fontWeight: 600, whiteSpace: "nowrap" }}>Cardiology clinic · new patient</div>
            <div style={{ fontFamily: FONT.mono, fontSize: 20, color: C.muted }}>nothing leaves the room</div>
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "150px 90px 1fr 110px", rowGap: 9, marginTop: 14, fontSize: 23, alignItems: "baseline" }}>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 19 }}>feature</div>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 19 }}>x</div>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 19 }}>meaning</div>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 19, opacity: zs[0] }}>z (pooled μ, σ)</div>
            {kase.features.map((f, i) => (
              <React.Fragment key={f}>
                <div style={{ fontFamily: FONT.mono, color: C.accent, opacity: ease(t, at(0.06 + i * 0.025)) }}>{f}</div>
                <div style={{ fontFamily: FONT.mono, opacity: ease(t, at(0.06 + i * 0.025)) }}>{(kase.patient as Record<string, number>)[f]}</div>
                <div style={{ color: C.muted, opacity: ease(t, at(0.06 + i * 0.025)) }}>{MEANING[f]}</div>
                <div style={{ fontFamily: FONT.mono, color: C.ok, opacity: zs[i] }}>{kase.z[i] >= 0 ? "+" : ""}{kase.z[i].toFixed(2)}</div>
              </React.Fragment>
            ))}
          </div>
        </div>
      </Reveal>
      <Reveal t={t} at={at(0.28)} style={{ position: "absolute", left: 72, top: 650, width: 820 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>step 1 · standardise with the pooled μ, σ from the model card</div>
        <Tex tex={`z_{\\text{thalach}} = \\frac{150 - ${kase.global.mean[5]}}{${kase.global.scale[5]}} = ${kase.z[5] >= 0 ? "+" : ""}${kase.z[5].toFixed(2)}`} size={34} />
        <div style={{ fontSize: 24, color: C.muted, marginTop: 2, opacity: ease(t, at(0.44)) }}>Same μ and σ in every hospital now. This patient gets the same z whichever door they walk through.</div>
      </Reveal>

      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, fontFamily: FONT.mono }}>
        <text x={IN_X - 70} y={126} fill={C.muted} fontSize={22} opacity={ease(t, at(0.5))}>step 2 · forward pass through the 161 shared weights</text>
        {kase.features.map((_, i) =>
          kase.h.map((hv, j) => (
            <line key={`${i}-${j}`} x1={IN_X + 70} y1={inY(i)} x2={HID_X - 26} y2={hidY(j)} stroke={hv > 0 ? C.line : C.surface} strokeWidth={1}
              opacity={wires * (hv > 0 ? 0.9 : 0.35)} />
          )),
        )}
        {kase.features.map((f, i) => (
          <g key={f} opacity={zs[i]}>
            <rect x={IN_X - 70} y={inY(i) - 22} width={140} height={44} rx={8} fill={C.surface2} />
            <text x={IN_X} y={inY(i) + 8} fill={C.ok} fontSize={22} textAnchor="middle">{kase.z[i] >= 0 ? "+" : ""}{kase.z[i].toFixed(2)}</text>
          </g>
        ))}
        {kase.h.map((hv, j) => {
          const p = Math.max(0, Math.min(1, hidden * 16 - j));
          const r = lerp(p, 4, 8 + hv * 12);
          return (
            <g key={j} opacity={p > 0 ? 1 : 0}>
              <line x1={HID_X + 16} y1={hidY(j)} x2={OUT_X - 40} y2={OUT_Y} stroke={hv > 0 ? C.line : C.surface} strokeWidth={hv > 0 ? 1.5 : 1} opacity={out > 0 ? 1 : 0} />
              <circle cx={HID_X} cy={hidY(j)} r={r} fill={hv > 0 ? C.accent : "none"} stroke={hv > 0 ? C.accent : C.faint} strokeWidth={2} />
              <text x={HID_X + 34} y={hidY(j) + 7} fill={hv > 0 ? C.text : C.faint} fontSize={18}>{hv > 0 ? hv.toFixed(2) : "0 (ReLU)"}</text>
            </g>
          );
        })}
        <g opacity={out}>
          <circle cx={OUT_X} cy={OUT_Y} r={30} fill={C.warn} />
          <text x={OUT_X} y={OUT_Y + 9} fill={C.bg} fontSize={22} textAnchor="middle" fontWeight={600}>ẑ</text>
          <text x={OUT_X} y={OUT_Y + 66} fill={C.text} fontSize={30} textAnchor="middle">{kase.logit_raw.toFixed(3)}</text>
        </g>
      </svg>
      <Reveal t={t} at={at(0.86)} style={{ position: "absolute", left: 950, top: 890, width: 900 }}>
        <div style={{ fontSize: 24, color: C.text, lineHeight: 1.4 }}>
          {kase.h.filter((v) => v > 0).length} of 16 hidden units fire. Largest contributions w₂ᵢ·hᵢ: {top.map(({ c, j }) => `unit ${j + 1}: ${c >= 0 ? "+" : ""}${c.toFixed(2)}`).join(", ")}. With b₂ = {kase.b2.toFixed(2)} the raw logit is <span style={{ fontFamily: FONT.mono, color: C.warn }}>ẑ = {kase.logit_raw.toFixed(3)}</span>.
        </div>
      </Reveal>
    </Scene>
  );
};
