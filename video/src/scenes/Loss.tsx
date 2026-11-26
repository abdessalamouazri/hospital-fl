import React from "react";
import { ease, grow, useT } from "../cue";
import { FnPlot } from "../plot";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

export const Loss: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const p1 = grow(t, at(0.15), 1.0);
  const p0 = grow(t, at(0.3), 1.0);
  return (
    <Scene index={index} title="Loss · binary cross-entropy" t={t}>
      <div style={{ position: "absolute", left: 72, top: 130, width: 900 }}>
        <Reveal t={t} at={at(0.04)}>
          <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono }}>for one patient with label y and predicted probability p</div>
          <Tex tex="\ell(y, p) = -\big[\, y \log p + (1 - y)\log(1 - p) \,\big]" size={40} />
        </Reveal>
        <Reveal t={t} at={at(0.14)}>
          <div style={{ fontSize: 26, color: C.muted, marginTop: 6, lineHeight: 1.4 }}>
            Only one of the two terms survives: <span style={{ color: C.ok }}>y = 1 → −log p</span>, <span style={{ color: C.warn }}>y = 0 → −log(1 − p)</span>. A confident wrong answer costs a lot; a confident right answer costs almost nothing.
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.5)} style={{ marginTop: 30 }}>
          <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono }}>what each hospital minimises · one batch of 16 patients</div>
          <Tex tex="\mathcal{L}(\theta) = \frac{1}{16}\sum_{i=1}^{16} \ell\big(y_i,\ \sigma(f_\theta(x_i))\big)" size={40} />
        </Reveal>
        <Reveal t={t} at={at(0.72)}>
          <div style={{ fontSize: 26, color: C.muted, lineHeight: 1.4 }}>
            θ are the 161 weights, f<sub>θ</sub>(x) the logit from the network, σ the sigmoid. Gradients of this average flow back through every weight.
          </div>
        </Reveal>
      </div>
      <Reveal t={t} at={at(0.12)} style={{ position: "absolute", left: 1020, top: 150 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 6 }}>loss as a function of the predicted probability</div>
        <FnPlot width={830} height={560} xDomain={[0, 1]} yDomain={[0, 4.2]} xTicks={[0, 0.25, 0.5, 0.75, 1]} yTicks={[1, 2, 3, 4]}
          curves={[
            { fn: (p) => -Math.log(Math.max(p, 1e-3)), color: C.ok, label: "y = 1: −log p", progress: p1 },
            { fn: (p) => -Math.log(Math.max(1 - p, 1e-3)), color: C.warn, label: "y = 0: −log(1 − p)", progress: p0 },
          ]}
          legend="tc" marks={[{ x: 0.9, y: -Math.log(0.9), color: C.ok, label: "p = 0.9, sick: loss 0.11", progress: ease(t, at(0.4)), side: "left", at: "bottom" }]}
          xLabel="p" yLabel="loss" xFormat={(v) => `${v}`} />
      </Reveal>
      <Reveal t={t} at={at(0.86)} style={{ position: "absolute", left: 1020, top: 760, width: 830 }}>
        <div style={{ fontSize: 26, color: C.text }}>Average loss over a hospital's test rows is the number the reports call <span style={{ fontFamily: FONT.mono, color: C.accent }}>loss</span>. Lower is better; 0.69 is a coin flip.</div>
      </Reveal>
    </Scene>
  );
};
