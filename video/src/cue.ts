import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

/** Current time inside the enclosing sequence, in seconds. */
export const useT = (): number => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};

const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const IN_OUT = Easing.bezier(0.45, 0, 0.55, 1);

/** 0 before `start`, eases to 1 over `dur` seconds, clamped. */
export const ease = (t: number, start: number, dur = 0.7): number =>
  interpolate(t, [start, start + dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: OUT,
  });

/** Linear-ish progress for drawing lines and growing bars. */
export const grow = (t: number, start: number, dur = 1.2): number =>
  interpolate(t, [start, start + dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: IN_OUT,
  });

/** Maps a 0..1 progress to a value range. */
export const lerp = (p: number, a: number, b: number): number => a + (b - a) * p;

/** Fade out factor for the last `dur` seconds of a scene of `total` seconds. */
export const tail = (t: number, total: number, dur = 0.5): number =>
  interpolate(t, [total - dur, total], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
