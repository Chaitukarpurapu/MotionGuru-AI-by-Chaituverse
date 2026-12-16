import { deterministicProgress } from '../shared';

export const MOTION_EASINGS = {
  linear: (t: number) => t,
  'ease-in': (t: number) => t * t * t,
  'ease-out': (t: number) => 1 - Math.pow(1 - t, 3),
  'ease-in-out': (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  spring: (t: number) => (t >= 1 ? 1 : 1 - Math.exp(-6.5 * t) * Math.cos(11 * t)),
};

export function evaluateMotionCurve(
  timeSec: number,
  startSec: number,
  endSec: number,
  easing: keyof typeof MOTION_EASINGS = 'ease-out'
): number {
  const p = deterministicProgress(timeSec, startSec, endSec);
  return (MOTION_EASINGS[easing] ?? MOTION_EASINGS['ease-out'])(p);
}
