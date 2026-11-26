import React from "react";
import { ease, grow, lerp, useT } from "../cue";
import { RAW_ROWS } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene } from "../ui";

const CARD_W = 360;
const CARD_Y = 190;
const cardX = (i: number) => 72 + i * (CARD_W + 112);
const CENTER = { x: 960, y: 800 };

const Dots: React.FC<{ n: number; color: string }> = ({ n, color }) => (
  <div style={{ display: "grid", gridTemplateColumns: "repeat(15, 16px)", gap: 6, marginTop: 18 }}>
    {Array.from({ length: n }, (_, i) => (
      <div key={i} style={{ width: 16, height: 16, borderRadius: 8, background: color, opacity: 0.85 }} />
    ))}
  </div>
);

export const Problem: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const pool = grow(t, at(0.42), 1.4);
  const blocked = ease(t, at(0.62), 0.5);
  const flip = ease(t, at(0.78), 0.8);
  const travel = grow(t, at(0.84), 1.6);
  return (
    <Scene index={index} title="The problem" t={t}>
      {HOSPITALS.map((h, i) => (
        <Reveal key={h.key} t={t} at={at(0.1 + i * 0.05)} style={{ position: "absolute", left: cardX(i), top: CARD_Y }}>
          <div
            style={{
              width: CARD_W,
              padding: 24,
              background: C.surface,
              borderRadius: 18,
              borderTop: `6px solid ${h.color}`,
              boxSizing: "border-box",
            }}
          >
            <div style={{ fontSize: 32, fontWeight: 600 }}>{h.name}</div>
            <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted, marginTop: 4 }}>
              {RAW_ROWS[i]} patient records
            </div>
            <Dots n={Math.round(RAW_ROWS[i] / 5)} color={h.color} />
          </div>
        </Reveal>
      ))}

      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
        {HOSPITALS.map((h, i) => {
          const sx = cardX(i) + CARD_W / 2;
          const sy = CARD_Y + 330;
          const ex = lerp(pool, sx, CENTER.x);
          const ey = lerp(pool, sy, CENTER.y - 70);
          return (
            <g key={h.key}>
              <line x1={sx} y1={sy} x2={ex} y2={ey} stroke={blocked > 0 ? C.warn : h.color} strokeWidth={3} opacity={(1 - flip) * (pool > 0 ? 0.8 : 0)} strokeDasharray="12 10" />
              {travel > 0 ? (
                <circle
                  cx={lerp(travel < 0.5 ? travel * 2 : 2 - travel * 2, CENTER.x, sx)}
                  cy={lerp(travel < 0.5 ? travel * 2 : 2 - travel * 2, CENTER.y - 70, sy)}
                  r={14}
                  fill={C.accent}
                />
              ) : null}
              <line x1={sx} y1={sy} x2={CENTER.x} y2={CENTER.y - 70} stroke={C.accent} strokeWidth={2} opacity={flip * 0.5} />
            </g>
          );
        })}
      </svg>

      <div style={{ position: "absolute", left: CENTER.x - 220, top: CENTER.y - 80, width: 440, textAlign: "center", opacity: ease(t, at(0.4)) * (1 - flip) }}>
        <div style={{ fontSize: 30, padding: "26px 0", background: C.surface2, borderRadius: 18, border: `1.5px solid ${C.line}` }}>
          Pooled database
        </div>
        <div style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center", opacity: blocked }}>
          <div style={{ fontSize: 120, color: C.warn, fontWeight: 600, lineHeight: 1 }}>×</div>
        </div>
        <div style={{ marginTop: 18, fontSize: 28, color: C.warn, opacity: blocked }}>Patient data cannot leave the hospital</div>
      </div>

      <div style={{ position: "absolute", left: CENTER.x - 260, top: CENTER.y - 80, width: 520, textAlign: "center", opacity: flip }}>
        <div style={{ fontSize: 30, padding: "26px 0", background: C.surface2, borderRadius: 18, border: `1.5px solid ${C.accent}` }}>
          Shared model · 161 weights
        </div>
        <div style={{ marginTop: 18, fontSize: 28, color: C.accent }}>The model travels. The data stays home.</div>
      </div>
    </Scene>
  );
};
