import React from "react";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { Sequence, staticFile } from "remotion";
import voice from "./voice3.json";
import { FPS, sceneFrames } from "./Video";
import { Title3 } from "./scenes/Title3";
import { Problem3 } from "./scenes/Problem3";
import { Pipeline } from "./scenes/Pipeline";
import { Features } from "./scenes/Features";
import { Encoding } from "./scenes/Encoding";
import { Standardise } from "./scenes/Standardise";
import { Model3 } from "./scenes/Model3";
import { Loss } from "./scenes/Loss";
import { Adam } from "./scenes/Adam";
import { FedAvg3 } from "./scenes/FedAvg3";
import { LabelShift3 } from "./scenes/LabelShift3";
import { Training3 } from "./scenes/Training3";
import { Results3 } from "./scenes/Results3";
import { Client1 } from "./scenes/Client1";
import { Client2 } from "./scenes/Client2";
import { Monitor3 } from "./scenes/Monitor3";
import { Closing3 } from "./scenes/Closing3";

const VOICE_DELAY = 0.5;
const FADE = 15;

type SceneComp = React.FC<{ dur: number; index: number }>;

/** Version 3 (five hospitals, interfaces). Scene order = tools/narration3.json. */
const SCENES: Record<string, SceneComp> = {
  title3: Title3, problem3: Problem3, pipeline: Pipeline, features: Features, encoding: Encoding,
  standardise: Standardise, model3: Model3, loss: Loss, adam: Adam, fedavg: FedAvg3, labelshift: LabelShift3,
  training3: Training3, results3: Results3, client1: Client1, client2: Client2, monitor3: Monitor3, closing3: Closing3,
};

export const totalFrames3 = () => voice.reduce((sum, v) => sum + sceneFrames(v.seconds), 0) - FADE * (voice.length - 1);

export const Video3: React.FC = () => (
  <TransitionSeries>
    {voice.flatMap((v, i) => {
      const Comp = SCENES[v.id];
      const scene = (
        <TransitionSeries.Sequence key={v.id} durationInFrames={sceneFrames(v.seconds)}>
          <Sequence from={Math.round(VOICE_DELAY * FPS)} layout="none">
            <Audio src={staticFile(`voice3/${v.id}.mp3`)} />
          </Sequence>
          <Sequence from={Math.round(VOICE_DELAY * FPS)} layout="none">
            <Comp dur={v.seconds} index={i} />
          </Sequence>
        </TransitionSeries.Sequence>
      );
      const transition = (
        <TransitionSeries.Transition key={`${v.id}-fade`} presentation={fade()} timing={linearTiming({ durationInFrames: FADE })} />
      );
      return i < voice.length - 1 ? [scene, transition] : [scene];
    })}
  </TransitionSeries>
);
