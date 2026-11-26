import React from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import { AbsoluteFill } from "remotion";
import { C, FONT } from "./theme";
import { ease } from "./cue";

export const Scene: React.FC<{
  index: number;
  title: string;
  t: number;
  children: React.ReactNode;
}> = ({ index, title, t, children }) => (
  <AbsoluteFill style={{ background: C.bg, color: C.text, fontFamily: FONT.sans }}>
    <div
      style={{
        position: "absolute",
        top: 44,
        left: 72,
        display: "flex",
        alignItems: "center",
        gap: 14,
        opacity: ease(t, 0.1),
        fontFamily: FONT.mono,
        fontSize: 22,
        color: C.muted,
        letterSpacing: 1,
      }}
    >
      <span style={{ color: C.accent }}>{String(index).padStart(2, "0")}</span>
      <span style={{ width: 28, height: 1, background: C.line }} />
      <span>{title.toUpperCase()}</span>
    </div>
    {children}
  </AbsoluteFill>
);

export const Reveal: React.FC<{
  t: number;
  at: number;
  dur?: number;
  dy?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ t, at, dur = 0.7, dy = 18, style, children }) => {
  const p = ease(t, at, dur);
  return (
    <div style={{ opacity: p, transform: `translateY(${(1 - p) * dy}px)`, ...style }}>
      {children}
    </div>
  );
};

export const Tex: React.FC<{
  tex: string;
  size?: number;
  color?: string;
  display?: boolean;
  style?: React.CSSProperties;
}> = ({ tex, size = 46, color = C.text, display = true, style }) => {
  const html = katex.renderToString(tex, {
    displayMode: display,
    throwOnError: false,
    trust: true,
    strict: false,
  });
  return (
    <div
      style={{ fontSize: size, color, lineHeight: 1.2, ...style }}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
};

export const H1: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({
  children,
  style,
}) => (
  <div style={{ fontSize: 56, fontWeight: 600, letterSpacing: -1, lineHeight: 1.1, ...style }}>
    {children}
  </div>
);

export const Note: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({
  children,
  style,
}) => <div style={{ fontSize: 28, color: C.muted, lineHeight: 1.4, ...style }}>{children}</div>;

export const Pill: React.FC<{ color: string; children: React.ReactNode }> = ({ color, children }) => (
  <span
    style={{
      display: "inline-flex",
      alignItems: "center",
      gap: 10,
      padding: "6px 16px",
      borderRadius: 999,
      border: `1.5px solid ${color}`,
      color: C.text,
      fontSize: 24,
      fontFamily: FONT.mono,
    }}
  >
    <span style={{ width: 12, height: 12, borderRadius: 6, background: color }} />
    {children}
  </span>
);
