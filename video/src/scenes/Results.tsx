import React from "react";
import { Bars, LineChart } from "../charts";
import { ease, grow, useT } from "../cue";
import { FINAL_ACC, GLOBAL_ACC, GLOBAL_TEST_LOSS, GLOBAL_TRAIN_LOSS, MAJORITY } from "../data";
import { C, FONT, HOSPITALS } from "../theme";
import { Reveal, Scene } from "../ui";

export const Results: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const below = ease(t, at(0.87));
  return (
    <Scene index={index} title="Results · 10 rounds, 173 test patients" t={t}>
      <Reveal t={t} at={at(0.03)} style={{ position: "absolute", left: 72, top: 120 }}>
        <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono, marginBottom: 4 }}>global test accuracy per round</div>
        <LineChart width={920} height={360} yDomain={[0.5, 1]} yTicks={[0.5, 0.75, 1]} series={[{ values: GLOBAL_ACC, color: C.accent, label: "0.77", progress: grow(t, at(0.05), 2.4) }]} />
      </Reveal>
      <Reveal t={t} at={at(0.22)} style={{ position: "absolute", left: 72, top: 540 }}>
        <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono, marginBottom: 4 }}>global loss per round · test rises while train falls</div>
        <LineChart
          width={920}
          height={360}
          yDomain={[0.3, 0.7]}
          yTicks={[0.3, 0.5, 0.7]}
          series={[
            { values: GLOBAL_TEST_LOSS, color: C.warn, label: "test 0.68", progress: grow(t, at(0.24), 2.2) },
            { values: GLOBAL_TRAIN_LOSS, color: C.ok, label: "train 0.36", progress: grow(t, at(0.3), 2.2) },
          ]}
        />
      </Reveal>
      <Reveal t={t} at={at(0.45)} style={{ position: "absolute", left: 1040, top: 120 }}>
        <div style={{ fontSize: 24, color: C.muted, fontFamily: FONT.mono, marginBottom: 4 }}>final model · accuracy per hospital vs majority baseline (dashed)</div>
        <Bars
          width={800}
          height={720}
          values={FINAL_ACC}
          colors={HOSPITALS.map((h) => h.color)}
          labels={HOSPITALS.map((h) => h.name)}
          progress={[0.55, 0.6, 0.64, 0.68].map((f) => grow(t, at(f), 0.8))}
          max={1}
          format={(v) => v.toFixed(3)}
          markers={{ values: MAJORITY, progress: ease(t, at(0.73)), label: "majority" }}
        />
      </Reveal>
      <div style={{ position: "absolute", left: 1040, top: 910, width: 800, opacity: below }}>
        <div style={{ fontSize: 30, color: C.warn, fontWeight: 600 }}>Switzerland 0.792 &lt; 0.917 · Long Beach 0.517 &lt; 0.793</div>
        <div style={{ fontSize: 26, color: C.muted, marginTop: 6 }}>Both below "always predict sick". The global 0.77 hid it.</div>
      </div>
    </Scene>
  );
};
