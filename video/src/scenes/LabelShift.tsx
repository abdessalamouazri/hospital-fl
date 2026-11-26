import React from "react";
import { Bars } from "../charts";
import { ease, grow, useT } from "../cue";
import { GLOBAL_PRIOR, PREVALENCE } from "../data";
import { FnPlot } from "../plot";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const SHIFT = 1.13;
const sig = (z: number) => 1 / (1 + Math.exp(-z));

export const LabelShift: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const prior = ease(t, at(0.3));
  return (
    <Scene index={index} title="Cause 1 · label shift" t={t}>
      <Reveal t={t} at={at(0.06)} style={{ position: "absolute", left: 72, top: 125 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 2 }}>sick share per hospital · dashed = learned prior {GLOBAL_PRIOR}</div>
        <Bars width={760} height={420} values={PREVALENCE} colors={HOSPITALS.map((h) => h.color)} labels={HOSPITALS.map((h) => h.name)}
          progress={[0.1, 0.14, 0.18, 0.22].map((f) => grow(t, at(f), 0.8))} max={1} format={(v) => `${Math.round(v * 100)}%`}
          markers={{ values: [GLOBAL_PRIOR, GLOBAL_PRIOR, GLOBAL_PRIOR, GLOBAL_PRIOR], progress: prior, label: "" }} />
      </Reveal>
      <Reveal t={t} at={at(0.64)} style={{ position: "absolute", left: 72, top: 580 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>the correction moves the decision boundary · p = σ(ẑ + Δ)</div>
        <FnPlot width={820} height={400} xDomain={[-4, 4]} yDomain={[0, 1]} xTicks={[-3, -2, -1, 0, 1, 2, 3]} yTicks={[0.5, 1]}
          curves={[
            { fn: sig, color: C.muted, label: "learned: σ(ẑ)", progress: grow(t, at(0.66), 1.0) },
            { fn: (z) => sig(z + SHIFT), color: C.va, label: `Long Beach: σ(ẑ + ${SHIFT})`, progress: grow(t, at(0.74), 1.0) },
            { fn: () => 0.5, color: C.line, label: "", progress: grow(t, at(0.66), 0.5), dashed: true, width: 2 },
          ]}
          marks={[{ x: -SHIFT, y: 0.5, color: C.va, label: `boundary ẑ = −${SHIFT}`, progress: ease(t, at(0.84)) }]}
          xLabel="ẑ (raw logit)" legend="br" />
      </Reveal>

      <div style={{ position: "absolute", left: 930, top: 130, width: 920 }}>
        <Reveal t={t} at={at(0.36)}>
          <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>Bayes' rule, written in logits</div>
          <Tex tex="\mathrm{logit}\, p(y{=}1 \mid x) = \underbrace{\log \tfrac{p(x \mid y{=}1)}{p(x \mid y{=}0)}}_{\text{what the network learns}} + \underbrace{\mathrm{logit}\, \pi}_{\text{prior}}" size={34} />
        </Reveal>
        <Reveal t={t} at={at(0.47)}>
          <div style={{ fontSize: 25, color: C.muted, marginTop: 2 }}>Only the prior differs per hospital, so swap the learned one for the local one:</div>
          <Tex tex="z_k(x) = \hat z(x) \;-\; \mathrm{logit}\,\hat\pi \;+\; \mathrm{logit}\,\pi_k" size={40} color={C.accent} />
        </Reveal>
        <Reveal t={t} at={at(0.56)}>
          <div style={{ display: "flex", gap: 40, alignItems: "baseline" }}>
            <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>Long Beach</div>
            <Tex tex="\Delta_{\mathrm{VA}} = \mathrm{logit}(0.79) - \mathrm{logit}(0.543) \approx 1.30 - 0.17 = \mathbf{+1.13}" size={27} />
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.88)}>
          <div style={{ background: C.surface, borderRadius: 14, padding: "16px 22px", marginTop: 8 }}>
            <div style={{ fontSize: 26 }}>A patient with raw logit −0.5 is "healthy" for the learned prior and "sick" in Long Beach. Same evidence, different base rate.</div>
            <div style={{ fontSize: 24, color: C.muted, marginTop: 8, opacity: ease(t, at(0.94)) }}>Applied alone on the baseline model: Long Beach 0.517 → 0.586. Part of the gap, not all of it.</div>
          </div>
        </Reveal>
      </div>
    </Scene>
  );
};
