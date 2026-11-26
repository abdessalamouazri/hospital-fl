import React from "react";
import { ease, grow, lerp, useT } from "../cue";
import { N_TRAIN } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene } from "../ui";

const SERVER = { x: 960, y: 250, w: 560, h: 120 };
const NODE_Y = 600;
const NODE_W = 340;
const nodeX = (i: number) => 72 + 60 + i * (NODE_W + 112);
const NODE_H = 196;
const STEPS = ["1 · broadcast weights", "2 · train locally (1 epoch)", "3 · return weights + n", "4 · average (FedAvg)"];

export const Architecture: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const down = grow(t, at(0.35), 1.2);
  const train = grow(t, at(0.44), 2.2);
  const up = grow(t, at(0.57), 1.4);
  const avg = ease(t, at(0.73), 0.8);
  const repeat = grow(t, at(0.82), 2.4);
  const round = Math.max(1, Math.min(10, Math.ceil(repeat * 10)));
  const active = [down, train, up, avg].map((p) => p > 0 && p < 1);
  const stepIdx = active.lastIndexOf(true);
  return (
    <Scene index={index} title="Architecture · one round" t={t}>
      <Reveal t={t} at={at(0.06)} style={{ position: "absolute", left: SERVER.x - SERVER.w / 2, top: SERVER.y - SERVER.h / 2 }}>
        <div style={{ width: SERVER.w, height: SERVER.h, borderRadius: 20, background: C.surface2, border: `1.5px solid ${avg > 0 ? C.accent : C.line}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxSizing: "border-box" }}>
          <div style={{ fontSize: 34, fontWeight: 600 }}>Flower SuperLink (server)</div>
          <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted }}>
            {repeat > 0 ? `round ${round} / 10` : "docker: superlink · port 9093"}
          </div>
        </div>
      </Reveal>

      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {HOSPITALS.map((h, i) => {
          const nx = nodeX(i) + NODE_W / 2;
          const top = NODE_Y;
          const sy = SERVER.y + SERVER.h / 2;
          const sx = lerp(0.5, SERVER.x, nx);
          return (
            <g key={h.key} opacity={ease(t, at(0.15 + i * 0.03))}>
              <path d={`M ${sx} ${sy} C ${sx} ${sy + 120}, ${nx} ${top - 150}, ${nx} ${top}`} fill="none" stroke={C.line} strokeWidth={2} />
              {down > 0 && down < 1 ? <circle cx={lerp(down, sx, nx)} cy={lerp(down, sy, top)} r={12} fill={C.accent} /> : null}
              {up > 0 && up < 1 ? (
                <g>
                  <circle cx={lerp(up, nx, sx)} cy={lerp(up, top, sy)} r={12} fill={h.color} />
                  <text x={lerp(up, nx, sx) + 20} y={lerp(up, top, sy)} fill={C.text} fontSize={22} fontFamily={FONT.mono}>
                    w{i + 1}, n={N_TRAIN[i]}
                  </text>
                </g>
              ) : null}
            </g>
          );
        })}
      </svg>

      {HOSPITALS.map((h, i) => {
        const loss = lerp(Math.min(1, Math.max(0, train * 1.2 - i * 0.05)), 0.9, 0.35);
        return (
          <Reveal key={h.key} t={t} at={at(0.15 + i * 0.03)} style={{ position: "absolute", left: nodeX(i), top: NODE_Y }}>
            <div style={{ width: NODE_W, height: NODE_H, padding: 20, borderRadius: 18, background: C.surface, borderTop: `6px solid ${h.color}`, boxSizing: "border-box" }}>
              <div style={{ fontSize: 28, fontWeight: 600, whiteSpace: "nowrap" }}>{h.name}</div>
              <div style={{ fontFamily: FONT.mono, fontSize: 18, color: C.faint }}>SuperNode</div>
              <div style={{ fontFamily: FONT.mono, fontSize: 19, color: C.muted, marginTop: 6 }}>data/raw/{h.key}.data · read-only</div>
              <div style={{ marginTop: 16, height: 10, background: C.line, borderRadius: 5, overflow: "hidden", opacity: train > 0 ? 1 : 0.3 }}>
                <div style={{ width: `${loss * 100}%`, height: "100%", background: h.color }} />
              </div>
              <div style={{ fontFamily: FONT.mono, fontSize: 19, color: C.muted, marginTop: 8 }}>
                {train > 0 ? `local loss ${loss.toFixed(2)} · epoch ${Math.min(3, Math.ceil(train * 3))}/3` : "local MLP · 161 weights"}
              </div>
            </div>
          </Reveal>
        );
      })}

      <div style={{ position: "absolute", left: 72, top: 880, display: "flex", gap: 20, opacity: ease(t, at(0.29)) }}>
        {STEPS.map((s, i) => (
          <div key={s} style={{ padding: "14px 24px", borderRadius: 12, fontFamily: FONT.mono, fontSize: 24, background: stepIdx === i ? C.accent : C.surface, color: stepIdx === i ? C.bg : C.muted, border: `1.5px solid ${C.line}` }}>
            {s}
          </div>
        ))}
      </div>
      <Reveal t={t} at={at(0.87)} style={{ position: "absolute", right: 72, top: 120 }}>
        <div style={{ fontSize: 30, textAlign: "right", color: C.text, width: 560 }}>
          161 numbers cross the network per hospital. <span style={{ color: C.ok }}>0 patients.</span>
        </div>
      </Reveal>
    </Scene>
  );
};
