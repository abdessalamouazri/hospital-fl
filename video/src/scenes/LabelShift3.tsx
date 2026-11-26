import React from "react";
import { Bars } from "../charts";
import d from "../data5.json";
import { ease, grow, useT } from "../cue";
import { FnPlot } from "../plot";
import { C, FONT, HOSPITALS5 } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const logit = (p: number) => Math.log(p / (1 - p));
const SHIFT_VA = Math.round((logit(d.prior[3]) - logit(d.global_prior)) * 100) / 100;
const SHIFT_HUN = Math.round((logit(d.prior[1]) - logit(d.global_prior)) * 100) / 100;
const sig = (z: number) => 1 / (1 + Math.exp(-z));

export const LabelShift3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const prior = ease(t, at(0.3));
  return (
    <Scene index={index} title="Prior correction · one model, five base rates" t={t}>
      <Reveal t={t} at={at(0.06)} style={{ position: "absolute", left: 72, top: 125 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 2 }}>sick share (training rows) · dashed = pooled prior {d.global_prior}</div>
        <Bars width={800} height={420} values={d.prior} colors={HOSPITALS5.map((h) => h.color)} labels={HOSPITALS5.map((h) => (h.key === "va" ? "Long Beach" : h.name))}
          progress={[0.1, 0.14, 0.18, 0.22, 0.26].map((f) => grow(t, at(f), 0.8))} max={1} format={(v) => `${Math.round(v * 100)}%`}
          markers={{ values: d.prior.map(() => d.global_prior), progress: prior, label: "" }} />
      </Reveal>
      <Reveal t={t} at={at(0.64)} style={{ position: "absolute", left: 72, top: 580 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>the correction moves the decision boundary · p = σ(ẑ + Δ)</div>
        <FnPlot width={820} height={400} xDomain={[-4, 4]} yDomain={[0, 1]} xTicks={[-3, -2, -1, 0, 1, 2, 3]} yTicks={[0.5, 1]}
          curves={[
            { fn: sig, color: C.muted, label: "pooled: σ(ẑ)", progress: grow(t, at(0.66), 1.0) },
            { fn: (z) => sig(z + SHIFT_VA), color: C.va, label: `Long Beach: σ(ẑ + ${SHIFT_VA})`, progress: grow(t, at(0.72), 1.0) },
            { fn: (z) => sig(z + SHIFT_HUN), color: C.hungarian, label: `Budapest: σ(ẑ − ${Math.abs(SHIFT_HUN)})`, progress: grow(t, at(0.78), 1.0) },
            { fn: () => 0.5, color: C.line, label: "", progress: grow(t, at(0.66), 0.5), dashed: true, width: 2 },
          ]}
          xLabel="ẑ (raw logit)" legend="br" />
      </Reveal>

      <div style={{ position: "absolute", left: 960, top: 130, width: 890 }}>
        <Reveal t={t} at={at(0.36)}>
          <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>Bayes' rule, written in logits</div>
          <Tex tex="\mathrm{logit}\, p(y{=}1 \mid x) = \underbrace{\log \tfrac{p(x \mid y{=}1)}{p(x \mid y{=}0)}}_{\text{what the shared weights learn}} + \underbrace{\mathrm{logit}\, \pi}_{\text{prior}}" size={34} />
        </Reveal>
        <Reveal t={t} at={at(0.47)}>
          <div style={{ fontSize: 25, color: C.muted, marginTop: 2 }}>Only the prior differs per hospital, so swap the pooled one for the local one:</div>
          <Tex tex="z_k(x) = \hat z(x) \;-\; \mathrm{logit}\,\hat\pi \;+\; \mathrm{logit}\,\pi_k" size={40} color={C.accent} />
        </Reveal>
        <Reveal t={t} at={at(0.56)}>
          <div style={{ display: "grid", gridTemplateColumns: "150px 1fr", rowGap: 6, alignItems: "baseline" }}>
            <div style={{ fontSize: 22, color: C.va, fontFamily: FONT.mono }}>Long Beach</div>
            <Tex tex={`\\Delta = \\mathrm{logit}(${d.prior[3]}) - \\mathrm{logit}(${d.global_prior}) = \\mathbf{${SHIFT_VA >= 0 ? "+" : ""}${SHIFT_VA.toFixed(2)}}`} size={27} />
            <div style={{ fontSize: 22, color: C.hungarian, fontFamily: FONT.mono }}>Budapest</div>
            <Tex tex={`\\Delta = \\mathrm{logit}(${d.prior[1]}) - \\mathrm{logit}(${d.global_prior}) = \\mathbf{${SHIFT_HUN.toFixed(2)}}`} size={27} />
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.86)}>
          <div style={{ background: C.surface, borderRadius: 14, padding: "16px 22px", marginTop: 8 }}>
            <div style={{ fontSize: 26, lineHeight: 1.4 }}>Same evidence ẑ, different base rate: a patient with raw logit −0.5 is "no disease" in Budapest and "disease" in Long Beach. The shared weights stay shared; only this one additive shift is local.</div>
          </div>
        </Reveal>
      </div>
    </Scene>
  );
};
