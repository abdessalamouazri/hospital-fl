import React from "react";
import { Composition } from "remotion";
import { FPS, totalFrames, Video } from "./Video";
import { totalFrames3, Video3 } from "./Video3";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="FiveHospitalsOneModel" component={Video3} durationInFrames={totalFrames3()} fps={FPS} width={1920} height={1080} />
    <Composition id="FourHospitalsOneModel" component={Video} durationInFrames={totalFrames()} fps={FPS} width={1920} height={1080} />
  </>
);
