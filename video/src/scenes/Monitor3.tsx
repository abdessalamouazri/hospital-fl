import React from "react";
import { useT } from "../cue";
import { Scene } from "../ui";
import { Shot } from "./Shot";

/** public/shots/monitor.png is 1440 × 1500. Scaled to 900 px high (× 0.6). */
export const Monitor3: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="Using it · the monitor, for the team running the federation" t={t}>
      <Shot file="shots/monitor.png" naturalW={1440} naturalH={1500} height={900} markerX={12} t={t} calloutLeft={1000} calloutWidth={848}
        callouts={[
          { n: 1, y: 150, at: at(0.06), title: "Pick a run", text: "Opens on the run that produced the current model. A live run refreshes every 5 seconds; earlier runs stay for comparison." },
          { n: 2, y: 250, at: at(0.22), title: "Where the run is, and why it stopped", text: "Round, kept round and validation loss, parameters and inputs, how many hospitals answered the query round and what they sent, the previous run's number." },
          { n: 3, y: 300, x: 300, at: at(0.4), title: "One curve per hospital, same scale", text: "Test loss per round. The hospital with the highest loss is drawn in red and named, so the one that drags the average shows as a shape." },
          { n: 4, y: 500, at: at(0.58), title: "Server curves and the round table", text: "Train, validation and test loss with the kept round marked; every aggregated number per round." },
          { n: 5, y: 760, at: at(0.74), title: "Hospitals and ledger tabs", text: "Each hospital's split sizes, prior, gaps and fill values as it reported them, and the ledger: every event of the run in order, one sentence each on what crossed the boundary." },
        ]} />
    </Scene>
  );
};
