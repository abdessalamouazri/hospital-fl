import React from "react";
import d from "../data5.json";
import { ease, useT } from "../cue";
import { C, FONT, TEHRAN } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const MAP: { raw: string; inputs: string[]; why: string }[] = [
  { raw: "age", inputs: ["age"], why: "as is" },
  { raw: "sex", inputs: ["sex"], why: "already 0/1" },
  { raw: "cp", inputs: ["cp_1", "cp_2", "cp_3", "cp_4"], why: "4 categories, not a scale" },
  { raw: "trestbps", inputs: ["trestbps", "trestbps_missing"], why: "0 mm Hg was a gap" },
  { raw: "restecg", inputs: ["restecg_0", "restecg_1", "restecg_2"], why: "3 categories" },
  { raw: "thalach", inputs: ["thalach", "thalach_missing"], why: "stress test" },
  { raw: "exang", inputs: ["exang", "exang_missing"], why: "stress test" },
  { raw: "oldpeak", inputs: ["oldpeak", "oldpeak_missing"], why: "stress test" },
];
const TEHRAN_ROW: [string, string, string][] = [
  ["age", "53", "53"], ["sex", "Male", "1"], ["cp", "typical / atypical / none → 4", "cp_4 = 1"], ["trestbps", "110", "110 · flag 0"],
  ["restecg", "ST depression = 1 → 1", "restecg_1 = 1"], ["thalach", "? never measured", `${d.fill_tehran.thalach} · flag 1`],
  ["exang", "? never measured", `${d.fill_tehran.exang} · flag 1`], ["oldpeak", "? never measured", `${d.fill_tehran.oldpeak} · flag 1`],
];

export const Encoding: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  let k = 0;
  return (
    <Scene index={index} title="Inputs and output · 8 raw values, 17 model inputs, 1 probability" t={t}>
      <div style={{ position: "absolute", left: 72, top: 120, width: 900 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted, marginBottom: 10 }}>raw column → model inputs</div>
        {MAP.map((m, i) => (
          <Reveal key={m.raw} t={t} at={at(0.04 + i * 0.045)} dur={0.5} style={{ display: "grid", gridTemplateColumns: "150px 40px 1fr 230px", alignItems: "center", marginBottom: 10 }}>
            <div style={{ fontFamily: FONT.mono, fontSize: 24, color: C.accent }}>{m.raw}</div>
            <div style={{ color: C.faint, fontSize: 24 }}>→</div>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {m.inputs.map((name) => {
                const idx = k++;
                const flag = name.endsWith("_missing");
                return (
                  <span key={name} style={{ fontFamily: FONT.mono, fontSize: 20, padding: "5px 12px", borderRadius: 8, background: flag ? "#3a2a1f" : C.surface2, color: flag ? C.warn : C.text, border: `1px solid ${flag ? C.warn : C.line}`, opacity: ease(t, at(0.06 + i * 0.045 + idx * 0.004)) }}>
                    {name}
                  </span>
                );
              })}
            </div>
            <div style={{ fontSize: 20, color: C.muted }}>{m.why}</div>
          </Reveal>
        ))}
        <Reveal t={t} at={at(0.46)} style={{ marginTop: 14, fontSize: 24, color: C.text, lineHeight: 1.4 }}>
          <span style={{ color: C.warn, fontFamily: FONT.mono }}>_missing</span> is 1 when the value was imputed. The filled value is a constant, so the flag's weight learns what "not measured" means.
        </Reveal>
      </div>

      <Reveal t={t} at={at(0.52)} style={{ position: "absolute", left: 1030, top: 120, width: 818 }}>
        <div style={{ background: C.surface, borderRadius: 16, padding: "18px 24px", borderTop: `5px solid ${TEHRAN}` }}>
          <div style={{ fontSize: 28, fontWeight: 600 }}>One Tehran patient through the encoder</div>
          <div style={{ display: "grid", gridTemplateColumns: "130px 1fr 230px", rowGap: 8, marginTop: 12, fontSize: 21 }}>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 18 }}>column</div>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 18 }}>in the Tehran sheet</div>
            <div style={{ color: C.muted, fontFamily: FONT.mono, fontSize: 18 }}>model input</div>
            {TEHRAN_ROW.map(([c, src, out], i) => (
              <React.Fragment key={c}>
                <div style={{ fontFamily: FONT.mono, color: C.accent, opacity: ease(t, at(0.56 + i * 0.03)) }}>{c}</div>
                <div style={{ color: src.startsWith("?") ? C.warn : C.text, opacity: ease(t, at(0.56 + i * 0.03)) }}>{src}</div>
                <div style={{ fontFamily: FONT.mono, color: out.includes("flag 1") ? C.warn : C.ok, opacity: ease(t, at(0.58 + i * 0.03)) }}>{out}</div>
              </React.Fragment>
            ))}
          </div>
        </div>
      </Reveal>

      <Reveal t={t} at={at(0.84)} style={{ position: "absolute", left: 1030, top: 640, width: 818 }}>
        <div style={{ background: C.surface2, borderRadius: 16, padding: "18px 24px", borderTop: `5px solid ${C.ok}` }}>
          <div style={{ fontSize: 28, fontWeight: 600 }}>The output</div>
          <Tex tex={"p = \\sigma(\\hat z + \\Delta_{\\text{hospital}}) \\in (0, 1)"} size={34} />
          <div style={{ fontSize: 23, color: C.muted, lineHeight: 1.4 }}>
            Probability of coronary artery disease for this patient at this hospital. Decision: <span style={{ color: C.warn, fontFamily: FONT.mono }}>disease</span> if p ≥ 0.5, else <span style={{ color: C.ok, fontFamily: FONT.mono }}>no disease</span>. The threshold is a clinical choice; the report shows the trade-off at 0.3 to 0.7.
          </div>
        </div>
      </Reveal>
    </Scene>
  );
};
