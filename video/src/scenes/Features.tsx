import React from "react";
import { ease, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene } from "../ui";

type Feature = { key: string; name: string; kind: string; why: string; sick: string };

/** Clinical meaning of each kept column; the "sick" figures are P(disease | value)
 *  computed on the 852 cleaned rows (video/src/features.json). */
export const FEATURES: Feature[] = [
  { key: "age", name: "Age", kind: "years · continuous", why: "Coronary arteries narrow with time.", sick: "under 45: 31% sick · over 57: 72%" },
  { key: "sex", name: "Sex", kind: "0 female · 1 male", why: "Men in this cohort develop the disease earlier.", sick: "women 26% · men 63%" },
  { key: "cp", name: "Chest pain type", kind: "1 typical angina · 2 atypical · 3 non-anginal · 4 asymptomatic", why: "How the pain presents is the first thing a cardiologist asks.", sick: "type 2: 14% · type 4: 79%" },
  { key: "trestbps", name: "Resting blood pressure", kind: "mm Hg · continuous", why: "Hypertension strains the heart muscle and vessels.", sick: "weak alone: 46% to 82% across bins" },
  { key: "restecg", name: "Resting ECG", kind: "0 normal · 1 ST-T abnormality · 2 LV hypertrophy", why: "Electrical trace of damaged or thickened muscle.", sick: "normal 51% · ST-T abnormal 66%" },
  { key: "thalach", name: "Max heart rate (stress test)", kind: "bpm · continuous", why: "A heart that cannot speed up under load is starved of oxygen.", sick: "under 120 bpm: ~78% · over 165: 16%" },
  { key: "exang", name: "Exercise-induced angina", kind: "0 no · 1 yes", why: "Pain appearing under effort points to blocked arteries.", sick: "absent 36% · present 83%" },
  { key: "oldpeak", name: "ST depression after exercise", kind: "mm · continuous", why: "The ST segment drops when the muscle lacks blood.", sick: "above 2.3 mm: ~90% sick" },
];

const DROPPED = [
  ["chol", "cholesterol", "100% missing in Switzerland"],
  ["fbs", "fasting blood sugar", "61% missing in Switzerland"],
  ["slope", "ST slope", "65% missing in Hungary"],
  ["ca", "vessels coloured", "99% missing outside Cleveland"],
  ["thal", "thallium scan", "90% missing in Hungary"],
];

export const Features: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="The eight features · what a doctor reads in them" t={t}>
      <div style={{ position: "absolute", left: 72, top: 120, width: 1776, display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 18 }}>
        {FEATURES.map((f, i) => (
          <Reveal key={f.key} t={t} at={at(0.05 + i * 0.095)} dur={0.6}>
            <div style={{ background: C.surface, borderRadius: 16, padding: "18px 20px", height: 300, boxSizing: "border-box", borderTop: `4px solid ${C.accent}` }}>
              <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.accent }}>{f.key}</div>
              <div style={{ fontSize: 30, fontWeight: 600, lineHeight: 1.1, marginTop: 4 }}>{f.name}</div>
              <div style={{ fontFamily: FONT.mono, fontSize: 18, color: C.muted, marginTop: 8, lineHeight: 1.3 }}>{f.kind}</div>
              <div style={{ fontSize: 22, color: C.text, marginTop: 14, lineHeight: 1.3 }}>{f.why}</div>
              <div style={{ fontFamily: FONT.mono, fontSize: 18, color: C.warn, marginTop: 12, opacity: ease(t, at(0.09 + i * 0.095)) }}>{f.sick}</div>
            </div>
          </Reveal>
        ))}
      </div>
      <Reveal t={t} at={at(0.86)} style={{ position: "absolute", left: 72, top: 790, width: 1776 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 20, color: C.muted, marginBottom: 8 }}>five columns were dropped, not because they are useless but because they are missing where it matters</div>
        <div style={{ display: "flex", gap: 14 }}>
          {DROPPED.map(([k, name, why]) => (
            <div key={k} style={{ flex: 1, background: C.surface, borderRadius: 12, padding: "12px 16px", borderTop: `4px solid ${C.warn}` }}>
              <span style={{ fontFamily: FONT.mono, fontSize: 20, color: C.warn, textDecoration: "line-through" }}>{k}</span>
              <span style={{ fontSize: 20, marginLeft: 10 }}>{name}</span>
              <div style={{ fontSize: 18, color: C.muted, marginTop: 4 }}>{why}</div>
            </div>
          ))}
        </div>
      </Reveal>
    </Scene>
  );
};
