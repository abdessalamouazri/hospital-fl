import React from "react";
import d from "../data5.json";
import { ease, grow, useT } from "../cue";
import { C, FONT, HOSPITALS5 } from "../theme";
import { Reveal, Scene } from "../ui";

const RAW_ROWS = [303, 294, 123, 200, 303];
const PLACE = ["Cleveland Clinic, Ohio", "Hungarian Institute of Cardiology, Budapest", "University hospitals, Zurich & Basel", "VA Medical Center, Long Beach", "Shaheed Rajaei hospital, Tehran"];
const SOURCE = ["UCI Heart Disease", "UCI Heart Disease", "UCI Heart Disease", "UCI Heart Disease", "Z-Alizadeh Sani · 56 columns"];
const NOTE = ["almost complete records", "ST slope and thallium scan missing", "cholesterol never recorded", "28% without an exercise test", "different record format · no exercise test at all"];

export const Problem3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="The problem · five hospitals, no shared rows" t={t}>
      <div style={{ position: "absolute", left: 72, top: 125, width: 1776, display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 18 }}>
        {HOSPITALS5.map((h, i) => {
          const bar = grow(t, at(0.38 + i * 0.05), 0.9);
          return (
            <Reveal key={h.key} t={t} at={at(0.05 + i * 0.07)} dur={0.6}>
              <div style={{ background: C.surface, borderRadius: 16, padding: "18px 20px", height: 440, boxSizing: "border-box", borderTop: `5px solid ${h.color}` }}>
                <div style={{ fontSize: 32, fontWeight: 600 }}>{h.name}</div>
                <div style={{ fontSize: 20, color: C.muted, lineHeight: 1.3, marginTop: 4, minHeight: 52 }}>{PLACE[i]}</div>
                <div style={{ fontFamily: FONT.mono, fontSize: 18, color: C.faint, marginTop: 6 }}>{SOURCE[i]}</div>
                <div style={{ fontFamily: FONT.mono, fontSize: 40, marginTop: 22 }}>{RAW_ROWS[i]}<span style={{ fontSize: 20, color: C.muted }}> patients</span></div>
                <div style={{ marginTop: 22, fontFamily: FONT.mono, fontSize: 20, color: C.muted }}>share with disease</div>
                <div style={{ marginTop: 8, height: 14, background: C.line, borderRadius: 7, overflow: "hidden" }}>
                  <div style={{ width: `${d.prior[i] * 100 * bar}%`, height: "100%", background: h.color }} />
                </div>
                <div style={{ fontFamily: FONT.mono, fontSize: 30, marginTop: 8, opacity: bar }}>{Math.round(d.prior[i] * 100)}%</div>
                <div style={{ fontSize: 20, color: h.key === "tehran" ? C.warn : C.muted, marginTop: 18, lineHeight: 1.3, opacity: ease(t, at(0.62 + i * 0.03)) }}>{NOTE[i]}</div>
              </div>
            </Reveal>
          );
        })}
      </div>
      <Reveal t={t} at={at(0.82)} style={{ position: "absolute", left: 72, top: 630, width: 1776 }}>
        <div style={{ display: "flex", gap: 24, alignItems: "stretch" }}>
          <div style={{ flex: 1, background: C.surface2, borderRadius: 16, padding: "24px 28px", borderLeft: `6px solid ${C.warn}` }}>
            <div style={{ fontSize: 34, fontWeight: 600 }}>Patient rows may not leave the hospital</div>
            <div style={{ fontSize: 26, color: C.muted, marginTop: 8, lineHeight: 1.4 }}>Medical secrecy and data-protection law rule out pooling the five files on one machine.</div>
          </div>
          <div style={{ flex: 1, background: C.surface2, borderRadius: 16, padding: "24px 28px", borderLeft: `6px solid ${C.ok}` }}>
            <div style={{ fontSize: 34, fontWeight: 600 }}>So the model travels to the data</div>
            <div style={{ fontSize: 26, color: C.muted, marginTop: 8, lineHeight: 1.4 }}>Each hospital trains on its own rows; only weights and a few sums go to a server that averages them. Federated learning with Flower.</div>
          </div>
        </div>
      </Reveal>
      <Reveal t={t} at={at(0.92)} style={{ position: "absolute", left: 72, top: 880, width: 1776 }}>
        <div style={{ fontSize: 26, color: C.muted }}>1,223 patients in total · {d.train_rows_total} used for training, the rest held out for validation and test, split inside each hospital.</div>
      </Reveal>
    </Scene>
  );
};
