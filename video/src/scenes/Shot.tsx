import React from "react";
import { Img, staticFile } from "remotion";
import { ease } from "./../cue";
import { C, FONT } from "../theme";

export type Callout = { n: number; y: number; x?: number; title: string; text: string; at: number };

/** A UI screenshot scaled to a fixed height, with numbered markers on it and the matching
 *  explanations in a column on the right. `y` is the marker's vertical position in the scaled image. */
export const Shot: React.FC<{ file: string; naturalW: number; naturalH: number; height: number; left?: number; top?: number; markerX: number; callouts: Callout[]; t: number; calloutLeft: number; calloutWidth: number }> = ({
  file, naturalW, naturalH, height, left = 72, top = 120, markerX, callouts, t, calloutLeft, calloutWidth,
}) => {
  const scale = height / naturalH;
  const width = naturalW * scale;
  return (
    <>
      <div style={{ position: "absolute", left, top, width, height, borderRadius: 14, overflow: "hidden", border: `1px solid ${C.line}`, opacity: ease(t, 0.1) }}>
        <Img src={staticFile(file)} style={{ width, height, display: "block" }} />
        {callouts.map((c) => (
          <div key={c.n} style={{ position: "absolute", left: c.x ?? markerX, top: c.y - 20, width: 40, height: 40, borderRadius: 20, background: C.accent, color: C.bg, fontFamily: FONT.mono, fontSize: 24, fontWeight: 600, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 0 0 4px rgba(124,196,255,0.35)", opacity: ease(t, c.at), transform: `scale(${0.6 + 0.4 * ease(t, c.at)})` }}>
            {c.n}
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: calloutLeft, top, width: calloutWidth, display: "flex", flexDirection: "column", gap: 16 }}>
        {callouts.map((c) => {
          const p = ease(t, c.at);
          return (
            <div key={c.n} style={{ display: "grid", gridTemplateColumns: "48px 1fr", gap: 14, opacity: p, transform: `translateX(${(1 - p) * 16}px)` }}>
              <div style={{ width: 40, height: 40, borderRadius: 20, background: C.accent, color: C.bg, fontFamily: FONT.mono, fontSize: 24, fontWeight: 600, display: "flex", alignItems: "center", justifyContent: "center" }}>{c.n}</div>
              <div>
                <div style={{ fontSize: 27, fontWeight: 600, lineHeight: 1.2 }}>{c.title}</div>
                <div style={{ fontSize: 22, color: C.muted, lineHeight: 1.35, marginTop: 4 }}>{c.text}</div>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
};
