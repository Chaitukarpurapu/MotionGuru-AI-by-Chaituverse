export function computeSimulatedCameraTransform(
  preset: string,
  progress: number,
  intensity = 0.12
): { scale: number; translateX: number; translateY: number; rotateDeg: number; blurPx: number } {
  const p = Math.max(0, Math.min(1, progress));
  const ease = 1 - Math.pow(1 - p, 2);
  switch (preset) {
    case 'push_in':
    case 'slow_cinematic_zoom':
    case 'dolly_in':
    case 'macro_push_in':
      return { scale: 1 + intensity * ease, translateX: 0, translateY: 0, rotateDeg: 0, blurPx: 0 };
    case 'pull_out':
    case 'dolly_out':
      return { scale: 1 + intensity * (1 - ease), translateX: 0, translateY: 0, rotateDeg: 0, blurPx: 0 };
    case 'punch_zoom':
    case 'crash_zoom':
      return { scale: 1 + intensity * 1.6 * ease, translateX: 0, translateY: 0, rotateDeg: 0, blurPx: 0 };
    case 'pan_left':
      return { scale: 1.12, translateX: -28 * ease, translateY: 0, rotateDeg: 0, blurPx: 0 };
    case 'pan_right':
      return { scale: 1.12, translateX: 28 * ease, translateY: 0, rotateDeg: 0, blurPx: 0 };
    case 'tilt_up':
      return { scale: 1.12, translateX: 0, translateY: -22 * ease, rotateDeg: 0, blurPx: 0 };
    case 'tilt_down':
      return { scale: 1.12, translateX: 0, translateY: 22 * ease, rotateDeg: 0, blurPx: 0 };
    case 'dutch_angle':
    case 'camera_roll':
      return { scale: 1.14, translateX: 0, translateY: 0, rotateDeg: 7 * ease, blurPx: 0 };
    case 'handheld_sim':
      return { scale: 1.06, translateX: Math.sin(p * Math.PI * 6) * 5, translateY: Math.cos(p * Math.PI * 4) * 4, rotateDeg: Math.sin(p * Math.PI * 3) * 0.8, blurPx: 0 };
    case 'rack_focus':
      return { scale: 1.04, translateX: 0, translateY: 0, rotateDeg: 0, blurPx: Math.sin(p * Math.PI) * 5 };
    case 'whip_pan':
      return { scale: 1.15, translateX: (p - 0.5) * 90, translateY: 0, rotateDeg: 0, blurPx: Math.sin(p * Math.PI) * 8 };
    default:
      return { scale: 1 + intensity * 0.8 * ease, translateX: 0, translateY: 0, rotateDeg: 0, blurPx: 0 };
  }
}
