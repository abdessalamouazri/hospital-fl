import React from "react";
import { evolvePath } from "@remotion/paths";
import { C, FONT } from "./theme";

export type Curve = { fn: (x: number) => number; color: string; label: string; progress: number; dashed?: boolean; width?: number };
export type Mark = { x: number; y?: number; color: string; label: string; progress: number; side?: "left" | "right"; at?: "top" | "bottom" };
type LegendPos = "tl" | "tc" | "tr" | "bl" | "bc" | "br";

const FS = 21;
const textW = (s: string) => s.length * FS * 0.6 + 14;

/** Text with a dark backing rect so it stays readable over curves. */
const Label: React.FC<{ x: number; y: number; text: string; color: string; anchor: "start" | "middle" | "end"; opacity: number }> = ({ x, y, text, color, anchor, opacity }) => {
  const w = textW(text);
  const x0 = anchor === "start" ? x - 6 : anchor === "end" ? x - w + 6 : x - w / 2;
  return (
    <g opacity={opacity}>
      <rect x={x0} y={y - FS + 3} width={w} height={FS + 8} rx={5} fill={C.bg} opacity={0.88} />
      <text x={x} y={y} fill={color} fontSize={FS} textAnchor={anchor}>{text}</text>
    </g>
  );
};

/** Function plotter: axes, ticks, several curves drawn progressively, optional point marks. */
export const FnPlot: React.FC<{
  width: number;
  height: number;
  xDomain: [number, number];
  yDomain: [number, number];
  xTicks: number[];
  yTicks: number[];
  curves: Curve[];
  marks?: Mark[];
  legend?: LegendPos;
  xLabel?: string;
  yLabel?: string;
  xFormat?: (v: number) => string;
  yFormat?: (v: number) => string;
  samples?: number;
}> = ({ width, height, xDomain, yDomain, xTicks, yTicks, curves, marks = [], legend = "tr", xLabel, yLabel, xFormat = (v) => `${v}`, yFormat = (v) => `${v}`, samples = 140 }) => {
  const pad = { l: 78, r: 30, t: 24, b: 58 };
  const sx = (x: number) => pad.l + ((x - xDomain[0]) / (xDomain[1] - xDomain[0])) * (width - pad.l - pad.r);
  const sy = (y: number) => pad.t + (1 - (y - yDomain[0]) / (yDomain[1] - yDomain[0])) * (height - pad.t - pad.b);
  const clampY = (y: number) => Math.max(yDomain[0], Math.min(yDomain[1], y));
  const path = (fn: (x: number) => number) =>
    Array.from({ length: samples }, (_, i) => {
      const x = xDomain[0] + (i / (samples - 1)) * (xDomain[1] - xDomain[0]);
      return `${i === 0 ? "M" : "L"} ${sx(x).toFixed(2)} ${sy(clampY(fn(x))).toFixed(2)}`;
    }).join(" ");
  const axisY = sy(clampY(0));
  const axisX = sx(Math.max(xDomain[0], Math.min(xDomain[1], 0)));
  const legendX = legend[1] === "l" ? pad.l + 12 : legend[1] === "r" ? width - pad.r - 6 : (pad.l + width - pad.r) / 2;
  const legendAnchor = legend[1] === "l" ? "start" : legend[1] === "r" ? "end" : "middle";
  const visible = curves.filter((c) => c.label);
  const legendY = (i: number) => (legend[0] === "t" ? pad.t + 22 + i * 28 : height - pad.b - 14 - (visible.length - 1 - i) * 28);
  const mid = (xDomain[0] + xDomain[1]) / 2;
  return (
    <svg width={width} height={height} style={{ fontFamily: FONT.mono, overflow: "visible" }}>
      {yTicks.map((v) => (
        <g key={`y${v}`}>
          <line x1={pad.l} x2={width - pad.r} y1={sy(v)} y2={sy(v)} stroke={C.line} strokeWidth={1} />
          <text x={pad.l - 12} y={sy(v) + 7} fill={C.muted} fontSize={19} textAnchor="end">{yFormat(v)}</text>
        </g>
      ))}
      {xTicks.map((v) => (
        <g key={`x${v}`}>
          <line x1={sx(v)} x2={sx(v)} y1={axisY - 5} y2={axisY + 5} stroke={C.muted} strokeWidth={1} />
          <text x={sx(v)} y={height - pad.b + 30} fill={C.muted} fontSize={19} textAnchor="middle">{xFormat(v)}</text>
        </g>
      ))}
      <line x1={pad.l} x2={width - pad.r} y1={axisY} y2={axisY} stroke={C.muted} strokeWidth={1.5} />
      <line x1={axisX} x2={axisX} y1={pad.t} y2={height - pad.b} stroke={C.muted} strokeWidth={1.5} />
      {xLabel ? <text x={width - pad.r} y={height - 8} fill={C.faint} fontSize={18} textAnchor="end">{xLabel}</text> : null}
      {yLabel ? <text x={pad.l + 8} y={pad.t - 6} fill={C.faint} fontSize={18}>{yLabel}</text> : null}
      {curves.map((c) => {
        const d = path(c.fn);
        const { strokeDasharray, strokeDashoffset } = evolvePath(c.progress, d);
        return (
          <g key={c.label || d.slice(0, 20)} opacity={c.progress > 0 ? 1 : 0}>
            <path d={d} fill="none" stroke={c.color} strokeWidth={c.width ?? 4} strokeLinecap="round"
              strokeDasharray={c.dashed ? "10 8" : strokeDasharray} strokeDashoffset={c.dashed ? 0 : strokeDashoffset}
              opacity={c.dashed ? c.progress : 1} />
          </g>
        );
      })}
      {marks.map((m, i) => {
        const side = m.side ?? (m.x < mid ? "right" : "left");
        const y = m.at === "bottom" ? height - pad.b - 14 - i * 28 : pad.t + 22 + i * 28;
        return (
          <g key={m.label} opacity={m.progress}>
            <line x1={sx(m.x)} x2={sx(m.x)} y1={pad.t} y2={height - pad.b} stroke={m.color} strokeWidth={2} strokeDasharray="6 6" />
            {m.y !== undefined ? <circle cx={sx(m.x)} cy={sy(m.y)} r={9} fill={m.color} stroke={C.bg} strokeWidth={2} /> : null}
            <Label x={sx(m.x) + (side === "right" ? 12 : -12)} y={y} text={m.label} color={m.color} anchor={side === "right" ? "start" : "end"} opacity={1} />
          </g>
        );
      })}
      {visible.map((c, i) => (
        <Label key={`l${c.label}`} x={legendX} y={legendY(i)} text={c.label} color={c.color} anchor={legendAnchor} opacity={c.progress} />
      ))}
    </svg>
  );
};
