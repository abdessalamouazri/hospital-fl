import React from "react";
import { ease, grow, useT } from "../cue";
import { FnPlot } from "../plot";
import { C, FONT } from "../theme";
import { Reveal, Scene, Tex } from "../ui";

/** Pooled statistics of thalach from reports/global_model.json (federated scaler). */
const MU = 138.0;
const SIGMA = 25.9;
const X = 150;
const Z = 0.465; // (150 - 137.98) / 25.85 with the unrounded card values
const gauss = (x: number, mu: number, s: number) => Math.exp(-0.5 * ((x - mu) / s) ** 2) / (s * Math.sqrt(2 * Math.PI));

const RAW = [
  { k: "age", v: 63, z: "+1.06" },
  { k: "trestbps", v: 140, z: "+0.43" },
  { k: "thalach", v: 150, z: "+0.47" },
  { k: "oldpeak", v: 1.0, z: "+0.14" },
  { k: "sex", v: 1, z: "+0.53" },
];

export const Standardise: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const draw = grow(t, at(0.12), 1.2);
  const drawZ = grow(t, at(0.42), 1.2);
  const mark = ease(t, at(0.3));
  return (
    <Scene index={index} title="Standardisation · the z-score" t={t}>
      <Reveal t={t} at={at(0.03)} style={{ position: "absolute", left: 72, top: 125 }}>
        <Tex tex="z = \dfrac{x - \mu}{\sigma} \qquad \mu = \text{mean},\ \ \sigma = \text{standard deviation of the training rows}" size={38} display={false} />
      </Reveal>

      <Reveal t={t} at={at(0.1)} style={{ position: "absolute", left: 72, top: 230 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted }}>thalach in bpm · pooled μ = {MU}, σ = {SIGMA}</div>
        <FnPlot width={860} height={330} xDomain={[60, 215]} yDomain={[0, 0.017]} xTicks={[86, 112, 138, 164, 190]} yTicks={[]}
          legend="tl" curves={[{ fn: (x) => gauss(x, MU, SIGMA), color: C.accent, label: "distribution of x", progress: draw }]}
          marks={[{ x: MU, color: C.muted, label: "μ", progress: draw }, { x: X, y: gauss(X, MU, SIGMA), color: C.warn, label: `x = ${X}`, progress: mark }]}
          xLabel="bpm" />
      </Reveal>
      <Reveal t={t} at={at(0.4)} style={{ position: "absolute", left: 72, top: 590 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.muted }}>same curve after z = (x − μ) / σ · mean 0, spread 1</div>
        <FnPlot width={860} height={330} xDomain={[-3.2, 3.2]} yDomain={[0, 0.45]} xTicks={[-2, -1, 0, 1, 2]} yTicks={[]}
          legend="tl" curves={[{ fn: (x) => gauss(x, 0, 1), color: C.ok, label: "distribution of z", progress: drawZ }]}
          marks={[{ x: Z, y: gauss(Z, 0, 1), color: C.warn, label: `z = ${Z.toFixed(2)}`, progress: ease(t, at(0.55)) }]}
          xLabel="standard deviations" />
      </Reveal>

      <div style={{ position: "absolute", left: 1010, top: 230, width: 840 }}>
        <Reveal t={t} at={at(0.6)}>
          <div style={{ fontSize: 30, fontWeight: 600 }}>Why bother?</div>
          <div style={{ fontSize: 26, color: C.muted, marginTop: 6, lineHeight: 1.4 }}>
            The first layer computes <span style={{ fontFamily: FONT.mono, color: C.text }}>W₁x + b₁</span>. Raw features live on wildly different scales, so the big numbers would dominate every dot product and every gradient.
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.7)} style={{ marginTop: 22 }}>
          <div style={{ display: "grid", gridTemplateColumns: "180px 1fr 1fr", rowGap: 10, fontFamily: FONT.mono, fontSize: 24 }}>
            <div style={{ color: C.muted }}>feature</div><div style={{ color: C.muted }}>raw x</div><div style={{ color: C.muted }}>z</div>
            {RAW.map((r, i) => (
              <React.Fragment key={r.k}>
                <div style={{ opacity: ease(t, at(0.72 + i * 0.03)) }}>{r.k}</div>
                <div style={{ opacity: ease(t, at(0.72 + i * 0.03)) }}>
                  <div style={{ display: "inline-block", width: Math.min(200, r.v * 1.3), height: 18, background: C.warn, borderRadius: 4, verticalAlign: "middle", marginRight: 10 }} />{r.v}
                </div>
                <div style={{ opacity: ease(t, at(0.84 + i * 0.03)) }}>
                  <div style={{ display: "inline-block", width: Math.abs(parseFloat(r.z)) * 60, height: 18, background: C.ok, borderRadius: 4, verticalAlign: "middle", marginRight: 10 }} />{r.z}
                </div>
              </React.Fragment>
            ))}
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.92)} style={{ marginTop: 24 }}>
          <div style={{ fontSize: 26, color: C.text }}>After scaling every feature speaks the same unit: standard deviations from the mean.</div>
        </Reveal>
      </div>
    </Scene>
  );
};
