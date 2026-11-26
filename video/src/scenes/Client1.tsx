import React from "react";
import { useT } from "../cue";
import { Scene } from "../ui";
import { Shot } from "./Shot";

/** public/shots/client_top.png is 1100 × 1250, cropped from the page at y = 100. Scaled to 900 px high (× 0.72). */
export const Client1: React.FC<{ dur: number; index: number }> = ({ dur, index }) => {
  const t = useT();
  const at = (f: number) => f * dur;
  return (
    <Scene index={index} title="Using it · the client page, getting the patient in" t={t}>
      <Shot file="shots/client_top.png" naturalW={1100} naturalH={1250} height={900} markerX={12} t={t} calloutLeft={940} calloutWidth={908}
        callouts={[
          { n: 1, y: 250, at: at(0.08), title: "Scan the intake sheet", text: "Point the camera at the QR code printed on the sheet. The eight values fill themselves in, and the hospital is preselected. On a phone, the camera app alone works too: the code is a link." },
          { n: 2, y: 465, at: at(0.26), title: "Or upload a photo of it", text: "Same decoder (zxing-cpp). The page says so if no code is found: closer, less glare." },
          { n: 3, y: 553, at: at(0.4), title: "Where did the patient walk in?", text: "Selects the prior correction. The same values give a different probability in Budapest and in Long Beach, on purpose." },
          { n: 4, y: 700, at: at(0.55), title: "Enter or correct by hand", text: "Clinical words, not codes: chest pain type and resting ECG are lists; age, blood pressure, heart rate and ST depression are numbers with safe ranges." },
          { n: 5, y: 870, at: at(0.76), title: "Exercise stress test not done", text: "Leaves heart rate, ST depression and exercise angina out. The model imputes them from this hospital's own fill values and sets the three flags, exactly as in training for Tehran." },
        ]} />
    </Scene>
  );
};
