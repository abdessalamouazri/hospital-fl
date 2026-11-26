import React from "react";
import d from "../data5.json";
import { ease, grow, useT } from "../cue";
import { C, FONT, HOSPITALS5 } from "../theme";
import { Reveal, Scene } from "../ui";

const R = d.results;
const COLS = ["hospital", "test rows", "majority", "accuracy", "AUC", "sensitivity", "specificity"];
const fmt = (v: number | null) => (v === null ? "–" : v.toFixed(3));

export const Results3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  const rows = [...HOSPITALS5.map((h, i) => ({ name: h.name, color: h.color, n: R.n[i], maj: R.majority[i], acc: R.acc[i], auc: R.auc[i], sens: R.sens[i], spec: R.spec[i] })),
    { name: "All test rows", color: C.text, n: R.pooled.n, maj: R.pooled.majority, acc: R.pooled.acc, auc: R.pooled.auc, sens: R.pooled.sens, spec: R.pooled.spec }];
  return (
    <Scene index={index} title="Results · 246 held-out patients" t={t}>
      <div style={{ position: "absolute", left: 72, top: 120, width: 1776 }}>
        <div style={{ display: "grid", gridTemplateColumns: "300px 120px 130px 420px 120px 150px 150px", columnGap: 24, rowGap: 0, fontFamily: FONT.mono, fontSize: 22, alignItems: "center" }}>
          {COLS.map((c, i) => (
            <div key={c} style={{ color: C.muted, fontSize: 19, paddingBottom: 10, borderBottom: `1px solid ${C.line}`, gridColumn: i === 3 ? "4" : undefined, opacity: ease(t, at(0.03)) }}>{c}</div>
          ))}
          {rows.map((r, i) => {
            const on = ease(t, at(0.08 + i * 0.08));
            const bar = grow(t, at(0.12 + i * 0.08), 0.8);
            const pooled = i === rows.length - 1;
            return (
              <React.Fragment key={r.name}>
                <div style={{ fontFamily: FONT.sans, fontSize: 26, fontWeight: pooled ? 600 : 400, color: pooled ? C.text : r.color, padding: "14px 0", opacity: on }}>{r.name}</div>
                <div style={{ opacity: on }}>{r.n}</div>
                <div style={{ color: C.muted, opacity: on }}>{r.maj.toFixed(3)}</div>
                <div style={{ position: "relative", height: 30, opacity: on }}>
                  <div style={{ position: "absolute", left: 0, top: 4, width: 300, height: 22, background: C.line, borderRadius: 4 }} />
                  <div style={{ position: "absolute", left: 0, top: 4, width: 300 * r.acc * bar, height: 22, background: pooled ? C.accent : r.color, borderRadius: 4 }} />
                  <div style={{ position: "absolute", left: 300 * r.maj - 1, top: 0, width: 3, height: 30, background: C.text, opacity: bar }} />
                  <div style={{ position: "absolute", left: 316, top: 2, fontSize: 24, fontWeight: 600, opacity: bar }}>{r.acc.toFixed(3)}</div>
                </div>
                <div style={{ opacity: on }}>{fmt(r.auc)}</div>
                <div style={{ opacity: on }}>{r.sens.toFixed(3)}</div>
                <div style={{ opacity: on }}>{r.spec.toFixed(3)}</div>
              </React.Fragment>
            );
          })}
        </div>
        <div style={{ fontSize: 20, color: C.faint, marginTop: 6, opacity: ease(t, at(0.3)) }}>white tick = majority baseline ("always predict the common class") · Switzerland has 2 healthy test patients, so AUC and specificity are not measurable there · threshold 0.5</div>
      </div>

      <div style={{ position: "absolute", left: 72, top: 720, width: 1776, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
        <Reveal t={t} at={at(0.62)}>
          <div style={{ background: C.surface, borderRadius: 16, padding: "20px 26px", borderTop: `5px solid ${C.warn}`, height: 250, boxSizing: "border-box" }}>
            <div style={{ fontSize: 30, fontWeight: 600 }}>The price of the fifth site</div>
            <div style={{ display: "flex", gap: 40, marginTop: 14, fontFamily: FONT.mono, fontSize: 24 }}>
              <div><div style={{ color: C.muted, fontSize: 19 }}>4 UCI sites, Tehran left out</div><div style={{ fontSize: 44 }}>{d.baselines.without_tehran_4sites.toFixed(3)}</div></div>
              <div><div style={{ color: C.muted, fontSize: 19 }}>same 185 rows, Tehran in</div><div style={{ fontSize: 44, color: C.warn }}>{d.baselines.with_tehran_4sites.toFixed(3)}</div></div>
              <div><div style={{ color: C.muted, fontSize: 19 }}>Tehran itself</div><div style={{ fontSize: 44, color: C.ok }}>{R.acc[4].toFixed(3)}</div></div>
            </div>
            <div style={{ fontSize: 22, color: C.muted, marginTop: 10, lineHeight: 1.35 }}>A foreign format and no stress test cost the original four about 2.7 points, Budapest most. A fifth population is served, at a price that is measured, not hidden.</div>
          </div>
        </Reveal>
        <Reveal t={t} at={at(0.8)}>
          <div style={{ background: C.surface, borderRadius: 16, padding: "20px 26px", borderTop: `5px solid ${C.accent}`, height: 250, boxSizing: "border-box" }}>
            <div style={{ fontSize: 30, fontWeight: 600 }}>The price of privacy</div>
            <div style={{ display: "flex", gap: 40, marginTop: 14, fontFamily: FONT.mono, fontSize: 24 }}>
              <div><div style={{ color: C.muted, fontSize: 19 }}>federated, rows never move</div><div style={{ fontSize: 44, color: C.accent }}>{d.baselines.federated.toFixed(3)}</div></div>
              <div><div style={{ color: C.muted, fontSize: 19 }}>central, same model, all rows pooled</div><div style={{ fontSize: 44 }}>{d.baselines.central_same.toFixed(3)}</div></div>
              <div><div style={{ color: C.muted, fontSize: 19 }}>central gradient boosting</div><div style={{ fontSize: 44 }}>{d.baselines.gbdt.toFixed(3)}</div></div>
            </div>
            <div style={{ fontSize: 22, color: C.muted, marginTop: 10, lineHeight: 1.35 }}>Same splits, same encoding. About five points separate "never move a record" from "pool everything on one machine".</div>
          </div>
        </Reveal>
      </div>
    </Scene>
  );
};
