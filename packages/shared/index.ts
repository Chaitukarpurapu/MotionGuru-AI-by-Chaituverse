export interface MotionLayerSpec {
  id: string;
  type: string;
  component: string;
  title?: string;
  subtitle?: string;
  start: number;
  end: number;
  position: { x: number; y: number };
  scale: number;
  depth: 'behind_presenter' | 'safe_side_panel' | 'foreground';
  accent?: string;
  animation: {
    entry: string;
    exit: string;
    easing?: string;
  };
  sound?: {
    asset: string;
    offset: number;
  };
}

export interface TimelineProject {
  schema_version: string;
  id: string;
  name: string;
  metadata: {
    width: number;
    height: number;
    fps: number;
    duration: number;
    aspect: string;
    performance_mode: string;
  };
  transcript: {
    language: string;
    words: Array<{ w: string; s: number; e: number }>;
    sentences?: Array<{ id: string; start: number; end: number; text: string }>;
  };
  scenes: Array<{ id: string; name?: string; start: number; end: number; locked?: boolean }>;
  tracks: {
    captions: { style: string; language: string; y: number; safe_zone: boolean; color_override?: string };
    motion_layers: MotionLayerSpec[];
    camera_events: Array<{ preset: string; mode: string; start: number; end: number; intensity: number }>;
    transitions: Array<{ preset: string; at: number; duration: number }>;
    sfx_events: Array<{ time: number; asset: string; volume: number; reason?: string }>;
    music?: { path?: string | null; volume: number; ducking?: boolean } | null;
  };
  locks: { scenes: string[]; layers: string[] };
}

export function deterministicProgress(timeSec: number, startSec: number, endSec: number): number {
  if (endSec <= startSec) return 0;
  return Math.max(0, Math.min(1, (timeSec - startSec) / (endSec - startSec)));
}
