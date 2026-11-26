import React from "react";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { Sequence, staticFile } from "remotion";
import voice from "./voice.json";
import { Title } from "./scenes/Title";
import { Problem } from "./scenes/Problem";
import { Architecture } from "./scenes/Architecture";
import { Data } from "./scenes/Data";
import { Features } from "./scenes/Features";
import { Evidence } from "./scenes/Evidence";
import { Standardise } from "./scenes/Standardise";
import { Mlp } from "./scenes/Mlp";
import { Loss } from "./scenes/Loss";
import { Adam } from "./scenes/Adam";
import { FedAvg } from "./scenes/FedAvg";
import { Results } from "./scenes/Results";
import { LabelShift } from "./scenes/LabelShift";
import { Scaler } from "./scenes/Scaler";
import { Drift } from "./scenes/Drift";
import { FixesCode } from "./scenes/FixesCode";
import { After } from "./scenes/After";
import { Case } from "./scenes/Case";
import { CaseDecision } from "./scenes/CaseDecision";
import { Fixes } from "./scenes/Fixes";

export const FPS = 30;
const VOICE_DELAY = 0.5;
const TAIL = 1.3;
const FADE = 15;

type SceneComp = React.FC<{ dur: number; index: number }>;

/** Scene order = order of voice.json (= tools/narration.json). The chip number is the position. */
const SCENES: Record<string, SceneComp> = {
  title: Title,
  problem: Problem,
  architecture: Architecture,
  data: Data,
  features: Features,
  evidence: Evidence,
  standardise: Standardise,
  mlp: Mlp,
  loss: Loss,
  adam: Adam,
  fedavg: FedAvg,
  results: Results,
  labelshift: LabelShift,
  scaler: Scaler,
  drift: Drift,
  fixescode: FixesCode,
  after: After,
  case: Case,
  casedecision: CaseDecision,
  fixes: Fixes,
};

export const sceneFrames = (seconds: number) => Math.round((seconds + VOICE_DELAY + TAIL) * FPS);

export const totalFrames = () =>
  voice.reduce((sum, v) => sum + sceneFrames(v.seconds), 0) - FADE * (voice.length - 1);

export const Video: React.FC = () => (
  <TransitionSeries>
    {voice.flatMap((v, i) => {
      const Comp = SCENES[v.id];
      const scene = (
        <TransitionSeries.Sequence key={v.id} durationInFrames={sceneFrames(v.seconds)}>
          <Sequence from={Math.round(VOICE_DELAY * FPS)} layout="none">
            <Audio src={staticFile(`voice/${v.id}.mp3`)} />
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
