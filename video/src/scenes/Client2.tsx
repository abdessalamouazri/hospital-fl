import React from "react";
import d from "../data5.json";
import { useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene } from "../ui";
import { Shot } from "./Shot";

/** public/shots/client_result.png is 1100 × 925, cropped from the page at y = 1335. Scaled to 760 px high (× 0.82). */
export const Client2: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const demo = d.demo;
  return (
    <Scene index={index} title="Using it · reading the result" t={t}>
      <Shot file="shots/client_result.png" naturalW={1100} naturalH={925} height={760} markerX={12} t={t} calloutLeft={1000} calloutWidth={848}
        callouts={[
          { n: 1, y: 40, at: at(0.06), title: "The word, then the bar", text: `"disease" or "no disease" at threshold 0.5, with the probability underneath. Our example: ${Math.round(demo.probability * 100)}% at Long Beach, prior shift ${demo.prior_shift >= 0 ? "+" : ""}${demo.prior_shift.toFixed(2)} logits.` },
          { n: 2, y: 215, at: at(0.3), title: "What moved the number", text: "Each input's standardised value times its weight, sorted. Exact for logistic regression: they add up to the raw logit together with the bias." },
          { n: 3, y: 470, at: at(0.5), title: "Same patient, every hospital", text: "Identical inputs, identical raw logit; only the prior shift differs. The clinician sees the range the same values would give elsewhere." },
          { n: 4, y: 641, at: at(0.68), title: "Every number behind it", text: "Encoded inputs, pooled mean and deviation, z-scores, the equation with the actual numbers, and which values were imputed." },
          { n: 5, y: 687, at: at(0.8), title: "Print this patient's QR", text: "Generates the code for the intake sheet. It encodes a link to this page with the values only: no name, no identifier, no diagnosis." },
        ]} />
      <Reveal t={t} at={at(0.88)} style={{ position: "absolute", left: 72, top: 905, width: 900 }}>
        <div style={{ fontFamily: FONT.mono, fontSize: 21, color: C.muted, lineHeight: 1.5 }}>
          ẑ = {demo.logit_raw.toFixed(3)} · z = ẑ + ({demo.prior_shift >= 0 ? "+" : ""}{demo.prior_shift.toFixed(3)}) = {demo.logit.toFixed(3)} · p = σ(z) = {demo.probability.toFixed(3)}
        </div>
      </Reveal>
    </Scene>
  );
};
