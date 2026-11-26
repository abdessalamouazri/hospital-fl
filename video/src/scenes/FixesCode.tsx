import React from "react";
import { ease, grow, useT } from "../cue";
import { FnPlot } from "../plot";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

const SWITCHES = [
  { line: "fixes.scaler: global", file: "fl/moments.py · fl/scaling.py", what: "one query round pools Σx and Σx² per feature into one μ, σ for everyone" },
  { line: "fixes.prior_correction: true", file: "fl/scaling.py · model/inference.py", what: "every logit shifted by logit(π_k) − logit(π̂) at evaluation and in the UI" },
  { line: "train.local_epochs: 1  ·  proximal_mu: 0.1", file: "model/trainer.py", what: "fewer local steps, and a FedProx penalty that holds each hospital near the global model" },
];

/** FedProx in one dimension: local loss with its own optimum, the proximal bowl, their sum. */
const W_G = 0;
const W_K = 1.6;
const MU = 1.2;
const local = (w: number) => 0.5 * (w - W_K) ** 2 + 0.2;
const prox = (w: number) => (MU / 2) * (w - W_G) ** 2;
const total = (w: number) => local(w) + prox(w);
const W_PROX = (W_K + MU * W_G) / (1 + MU);

export const FixesCode: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="The fixes, implemented · three switches" t={t}>
      <div style={{ position: "absolute", left: 72, top: 125, width: 900 }}>
        {SWITCHES.map((s, i) => (
          <Reveal key={s.line} t={t} at={at(0.04 + i * 0.13)} style={{ background: C.surface, borderRadius: 14, padding: "16px 22px", marginBottom: 16, borderLeft: `5px solid ${C.accent}` }}>
            <div style={{ fontFamily: FONT.mono, fontSize: 26, color: C.accent }}>{s.line}</div>
            <div style={{ fontSize: 24, color: C.text, marginTop: 6, lineHeight: 1.35 }}>{s.what}</div>
            <div style={{ fontFamily: FONT.mono, fontSize: 18, color: C.faint, marginTop: 6 }}>{s.file}</div>
          </Reveal>
        ))}
        <Reveal t={t} at={at(0.46)} style={{ marginTop: 10 }}>
          <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>query round · what leaves hospital k</div>
          <Tex tex="S_k = \textstyle\sum_i x_i,\qquad Q_k = \sum_i x_i^2,\qquad n_k,\qquad \#\{y_i{=}1\}" size={28} />
          <Tex tex="\mu = \tfrac{\sum_k S_k}{n},\qquad \sigma^2 = \tfrac{\sum_k Q_k}{n} - \mu^2,\qquad \hat\pi = \tfrac{\sum_k \#\{y{=}1\}}{n}" size={28} color={C.accent} />
          <div style={{ fontSize: 24, color: C.muted, marginTop: 2 }}>Four numbers per feature. Not one patient row. All of it is printed in the reports.</div>
        </Reveal>
      </div>

      <div style={{ position: "absolute", left: 1010, top: 125, width: 840 }}>
        <Reveal t={t} at={at(0.58)}>
          <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono }}>FedProx · local objective of hospital k</div>
          <Tex tex="\min_w\ \mathcal{L}_k(w) + \frac{\mu}{2}\,\lVert w - w^{(r)} \rVert^2" size={40} />
        </Reveal>
        <Reveal t={t} at={at(0.66)}>
          <FnPlot width={840} height={430} xDomain={[-0.6, 2.3]} yDomain={[0, 3.8]} xTicks={[0, 1, 2]} yTicks={[1, 2, 3]} legend="tl"
            curves={[
              { fn: local, color: C.va, label: "local loss L_k(w)", progress: grow(t, at(0.68), 1.0) },
              { fn: prox, color: C.accent, label: "μ/2 · (w − w⁽ʳ⁾)²", progress: grow(t, at(0.76), 1.0) },
              { fn: total, color: C.text, label: "sum", progress: grow(t, at(0.84), 1.0) },
            ]}
            marks={[
              { x: W_G, color: C.accent, label: "w⁽ʳ⁾ global", progress: grow(t, at(0.76), 0.5), side: "right", at: "bottom" },
              { x: W_PROX, y: total(W_PROX), color: C.text, label: "where it stops", progress: ease(t, at(0.9)), side: "right" },
              { x: W_K, y: local(W_K), color: C.va, label: "local optimum", progress: grow(t, at(0.72), 0.5), side: "left" },
            ]}
            xLabel="w" />
        </Reveal>
        <Reveal t={t} at={at(0.92)}>
          <div style={{ fontSize: 25, color: C.muted, lineHeight: 1.4 }}>The penalty bends every local walk back toward the global model, so the four proposals stay close and the average stops drifting.</div>
        </Reveal>
      </div>
    </Scene>
  );
};
