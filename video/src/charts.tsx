import React from "react";
import { evolvePath } from "@remotion/paths";
import { C, FONT } from "./theme";

type Series = { values: number[]; color: string; label: string; progress: number; dashed?: boolean };

const toPath = (pts: { x: number; y: number }[]) =>
  pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ");

export const LineChart: React.FC<{
  width: number;
  height: number;
  series: Series[];
  yDomain: [number, number];
  yTicks: number[];
  yFormat?: (v: number) => string;
  xLabel?: string;
}> = ({ width, height, series, yDomain, yTicks, yFormat = (v) => v.toFixed(2), xLabel = "round" }) => {
  const pad = { l: 86, r: 150, t: 24, b: 56 };
  const n = series[0].values.length;
  const x = (i: number) => pad.l + (i / (n - 1)) * (width - pad.l - pad.r);
  const y = (v: number) =>
    pad.t + (1 - (v - yDomain[0]) / (yDomain[1] - yDomain[0])) * (height - pad.t - pad.b);
  return (
    <svg width={width} height={height} style={{ fontFamily: FONT.mono }}>
      {yTicks.map((v) => (
        <g key={v}>
          <line x1={pad.l} x2={width - pad.r} y1={y(v)} y2={y(v)} stroke={C.line} strokeWidth={1} />
          <text x={pad.l - 14} y={y(v) + 7} fill={C.muted} fontSize={20} textAnchor="end">
            {yFormat(v)}
          </text>
        </g>
      ))}
      {Array.from({ length: n }, (_, i) => (
        <text key={i} x={x(i)} y={height - pad.b + 34} fill={C.muted} fontSize={20} textAnchor="middle">
          {i + 1}
        </text>
      ))}
      <text x={(pad.l + width - pad.r) / 2} y={height - 6} fill={C.faint} fontSize={18} textAnchor="middle">
        {xLabel}
      </text>
      {series.map((s) => {
        const pts = s.values.map((v, i) => ({ x: x(i), y: y(v) }));
        const d = toPath(pts);
        const { strokeDasharray, strokeDashoffset } = evolvePath(s.progress, d);
        const last = pts[Math.max(0, Math.min(n - 1, Math.floor(s.progress * (n - 1) + 1e-6)))];
        return (
          <g key={s.label} opacity={s.progress > 0 ? 1 : 0}>
            <path
              d={d}
              fill="none"
              stroke={s.color}
              strokeWidth={4}
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray={strokeDasharray}
              strokeDashoffset={strokeDashoffset}
            />
            {s.progress >= 1 ? (
              <>
                <circle cx={last.x} cy={last.y} r={7} fill={s.color} stroke={C.bg} strokeWidth={2} />
                <text x={last.x + 16} y={last.y + 7} fill={C.text} fontSize={22}>
                  {s.label}
                </text>
              </>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
};

export const Bars: React.FC<{
  width: number;
  height: number;
  values: number[];
  colors: string[];
  labels: string[];
  progress: number[];
  max: number;
  format: (v: number) => string;
  markers?: { values: number[]; progress: number; label: string };
}> = ({ width, height, values, colors, labels, progress, max, format, markers }) => {
  const gap = 36;
  const barW = (width - gap * (values.length + 1)) / values.length;
  const base = height - 50;
  const h = (v: number) => (v / max) * (base - 70);
  return (
    <svg width={width} height={height} style={{ fontFamily: FONT.mono }}>
      {values.map((v, i) => {
        const x0 = gap + i * (barW + gap);
        const hh = h(v) * progress[i];
        return (
          <g key={labels[i]}>
            <rect x={x0} y={base - hh} width={barW} height={hh} rx={4} fill={colors[i]} />
            <text x={x0 + barW / 2} y={base - hh - 14} fill={C.text} fontSize={28} textAnchor="middle" opacity={progress[i]}>
              {format(v)}
            </text>
            <text x={x0 + barW / 2} y={base + 36} fill={C.muted} fontSize={22} textAnchor="middle">
              {labels[i]}
            </text>
            {markers ? (
              <g opacity={markers.progress}>
                <line
                  x1={x0 - 10}
                  x2={x0 + barW + 10}
                  y1={base - h(markers.values[i])}
                  y2={base - h(markers.values[i])}
                  stroke={C.text}
                  strokeWidth={3}
                  strokeDasharray="10 8"
                />
                {markers.label ? (
                  <text x={x0 + barW - 8} y={base - h(markers.values[i]) - 10} fill={C.text} fontSize={20} textAnchor="end">
                    {format(markers.values[i])}
                  </text>
                ) : null}
              </g>
            ) : null}
          </g>
        );
      })}
      <line x1={gap / 2} x2={width - gap / 2} y1={base} y2={base} stroke={C.line} />
    </svg>
  );
};
