import React from "react";
import { Composition } from "remotion";
import { WhaleVideo, type WhaleVideoProps } from "./WhaleVideo";

const defaults: WhaleVideoProps = {
  title: "The Secret Giant of the Deep",
  contentFormat: "Deep-Sea Mystery",
  durationMinutes: 1,
  script: "A sperm whale moves through the deep ocean.",
  hasVoice: false,
};

export const Root: React.FC = () => (
  <Composition
    id="SpermWhaleVideo"
    component={WhaleVideo}
    durationInFrames={60 * 60 * 10}
    fps={60}
    width={1080}
    height={1920}
    defaultProps={defaults}
    calculateMetadata={({ props }) => ({
      durationInFrames: props.durationMinutes * 60 * 60,
      fps: 60,
      width: 1080,
      height: 1920,
    })}
  />
);
