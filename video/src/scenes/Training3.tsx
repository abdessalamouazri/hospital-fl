import React from "react";
import { LineChart } from "../charts";
import d from "../data5.json";
import { ease, grow, useT } from "../cue";
import { C, FONT } from "../theme";
import { Reveal, Scene } from "../ui";

const W = 1000;
const H = 520;
/** Same x mapping as LineChart (pad.l = 86, pad.r = 150). */
const xOf = (round: number) => 86 + ((round - 1) / (d.rounds.length - 1)) * (W - 86 - 150);

const RULES: [string, string][] = [
  ["train.rounds: 40", "a ceiling, not a choice"],
  ["train.patience: 3", "stop after 3 rounds without improvement"],
  ["train.min_delta: 0.001", "smaller gains do not count"],
  ["kept round", `${d.best_round} of ${d.rounds_run} · lowest validation loss`],
];
const LEDGER = [
  ["query", "Cleveland sent Σx, Σx² over 205 rows, 94 positives. No rows."],
  ["query", "Tehran sent Σx, Σx² over 205 rows, 147 positives. No rows."],
  ["round 1", "5 weight vectors in, 1 out · val loss 0.592"],
  ["round 16", "5 weight vectors in, 1 out · val loss 0.467 · new best"],
  ["round 19", "stopped: 3 rounds without 0.001 improvement"],
  ["end", "server wrote global_model.pt and the model card"],
];

export const Training3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const kept = ease(t, at(0.42));
  return (
    <Scene index={index} title="Training · the real run, 19 rounds" t={t}>
      <Reveal t={t} at={at(0.03)} style={{ position: "absolute", left: 72, top: 120 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 4 }}>aggregated loss per round · validation (blue) decides, test (grey) only watches</div>
        <div style={{ position: "relative" }}>
          <LineChart width={W} height={H} yDomain={[0.4, 0.65]} yTicks={[0.4, 0.45, 0.5, 0.55, 0.6, 0.65]}
            series={[
              { values: d.val_loss, color: C.accent, label: `val ${d.val_loss[d.val_loss.length - 1].toFixed(3)}`, progress: grow(t, at(0.1), 2.6) },
              { values: d.test_loss, color: C.muted, label: `test ${d.test_loss[d.test_loss.length - 1].toFixed(3)}`, progress: grow(t, at(0.14), 2.6) },
            ]} />
          <div style={{ position: "absolute", left: xOf(d.best_round), top: 24, width: 2, height: H - 80, background: C.text, opacity: kept * 0.8 }} />
          <div style={{ position: "absolute", left: xOf(d.best_round) + 10, top: 26, fontFamily: FONT.mono, fontSize: 20, color: C.text, opacity: kept }}>kept · round {d.best_round}</div>
        </div>
      </Reveal>
      <Reveal t={t} at={at(0.5)} style={{ position: "absolute", left: 72, top: 690, width: 1000 }}>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
          {RULES.map(([k, v], i) => (
            <div key={k} style={{ background: C.surface, borderRadius: 12, padding: "12px 18px", opacity: ease(t, at(0.52 + i * 0.05)) }}>
              <div style={{ fontFamily: FONT.mono, fontSize: 22, color: C.accent }}>{k}</div>
              <div style={{ fontSize: 22, color: C.muted, marginTop: 4 }}>{v}</div>
            </div>
          ))}
        </div>
        <div style={{ fontSize: 23, color: C.muted, marginTop: 14, lineHeight: 1.4, opacity: ease(t, at(0.7)) }}>
          Test accuracy at the kept round: {(d.test_acc[d.best_round - 1] * 100).toFixed(1)}%. Pooled scaler, prior correction and early stopping are all switches in config.yaml.
        </div>
      </Reveal>

      <Reveal t={t} at={at(0.74)} style={{ position: "absolute", left: 1140, top: 120, width: 708 }}>
        <div style={{ fontSize: 22, color: C.muted, fontFamily: FONT.mono, marginBottom: 10 }}>the ledger · what crossed the hospital boundary</div>
        {LEDGER.map(([when, what], i) => (
          <div key={i} style={{ display: "grid", gridTemplateColumns: "110px 1fr", gap: 14, padding: "12px 0", borderBottom: `1px solid ${C.line}`, opacity: ease(t, at(0.76 + i * 0.035)) }}>
            <div style={{ fontFamily: FONT.mono, fontSize: 20, color: C.accent }}>{when}</div>
            <div style={{ fontSize: 22, lineHeight: 1.35 }}>{what}</div>
          </div>
        ))}
        <div style={{ fontSize: 24, color: C.ok, marginTop: 18, fontWeight: 600, opacity: ease(t, at(0.95)) }}>Sums, weights, metrics. Never a row.</div>
      </Reveal>
    </Scene>
  );
};
