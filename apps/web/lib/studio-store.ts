'use client';

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { DEFAULT_BRANDS } from './catalog';

export interface StudioLayer {
  id: string;
  type: string;
  component: string;
  title: string;
  subtitle?: string;
  start: number;
  end: number;
  position: { x: number; y: number };
  scale: number;
  rotation?: number;
  opacity?: number;
  depth: 'behind_presenter' | 'safe_side_panel' | 'foreground';
  accent: string;
  locked?: boolean;
  animation: { entry: string; exit: string; easing: string };
  sound: { asset: string; offset: number };
}

export interface StudioProject {
  schema_version: string;
  id: string;
  name: string;
  updated_at: string;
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
  };
  scenes: Array<{ id: string; name: string; start: number; end: number; locked: boolean }>;
  tracks: {
    captions: { style: string; language: string; y: number; safe_zone: boolean; color_override?: string };
    motion_layers: StudioLayer[];
    camera_events: Array<{ preset: string; mode: string; start: number; end: number; intensity: number; easing: string }>;
    transitions: Array<{ preset: string; at: number; duration: number }>;
    sfx_events: Array<{ time: number; asset: string; volume: number }>;
    music: { path: string | null; volume: number; ducking: boolean };
  };
  locks: { scenes: string[]; layers: string[] };
}

export interface BrandProfile {
  id: string;
  name: string;
  category: string;
  primary_color: string;
  secondary_color: string;
  surface_color: string;
  font_head: string;
  font_body: string;
  caption_style: string;
  language: string;
  intensity: string;
  aspect_ratio: string;
  custom_instructions: string;
}

export function makeDefaultDemoProject(): StudioProject {
  return {
    schema_version: '2.0',
    id: 'proj_ai_tech_demo',
    name: 'AI Technology Evolution (Tinglish Demo)',
    updated_at: new Date().toISOString(),
    metadata: {
      width: 1080,
      height: 1920,
      fps: 30,
      duration: 8.5,
      aspect: '9:16',
      performance_mode: 'low_spec',
    },
    transcript: {
      language: 'tinglish',
      words: [
        { w: 'ChatGPT', s: 0.3, e: 0.9 },
        { w: 'ippudu', s: 1.0, e: 1.4 },
        { w: 'chaala', s: 1.5, e: 1.9 },
        { w: 'evolve', s: 2.0, e: 2.6 },
        { w: 'ayindi.', s: 2.7, e: 3.2 },
        { w: 'Claude', s: 3.5, e: 4.0 },
        { w: 'and', s: 4.1, e: 4.3 },
        { w: 'Antigravity', s: 4.4, e: 5.1 },
        { w: 'laanti', s: 5.2, e: 5.6 },
        { w: 'AI', s: 5.7, e: 6.0 },
        { w: 'tools', s: 6.1, e: 6.5 },
        { w: 'tho', s: 6.6, e: 6.9 },
        { w: 'editing', s: 7.0, e: 7.5 },
        { w: 'automate', s: 7.6, e: 8.1 },
        { w: 'cheyochu.', s: 8.1, e: 8.45 },
      ],
    },
    scenes: [
      { id: 'scene_01', name: 'ChatGPT Evolution Hook', start: 0.0, end: 3.3, locked: false },
      { id: 'scene_02', name: 'Claude & Antigravity Automation', start: 3.3, end: 8.5, locked: false },
    ],
    tracks: {
      captions: { style: 'active_word', language: 'tinglish', y: 0.78, safe_zone: true },
      motion_layers: [
        {
          id: 'chatgpt_card_01',
          type: 'logo',
          component: 'BrandFeatureCard',
          title: 'ChatGPT',
          subtitle: 'AI Assistant',
          start: 0.3,
          end: 2.4,
          position: { x: 0.24, y: 0.23 },
          scale: 0.85,
          opacity: 1,
          depth: 'safe_side_panel',
          accent: '#10A37F',
          animation: { entry: 'float_in', exit: 'fade_out', easing: 'ease-out' },
          sound: { asset: 'pop', offset: 0 },
        },
        {
          id: 'globe_001',
          type: 'threejs',
          component: 'RotatingGlobe',
          title: 'NEURAL EVOLUTION',
          subtitle: '3D Globe + Neural Arcs',
          start: 2.0,
          end: 5.2,
          position: { x: 0.72, y: 0.33 },
          scale: 0.85,
          opacity: 1,
          depth: 'behind_presenter',
          accent: '#38BDF8',
          animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
          sound: { asset: 'whoosh', offset: 0 },
        },
        {
          id: 'claude_card_02',
          type: 'logo',
          component: 'BrandFeatureCard',
          title: 'Claude',
          subtitle: 'Anthropic AI',
          start: 3.5,
          end: 5.8,
          position: { x: 0.24, y: 0.23 },
          scale: 0.85,
          opacity: 1,
          depth: 'safe_side_panel',
          accent: '#D97757',
          animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
          sound: { asset: 'notification', offset: 0 },
        },
        {
          id: 'antigravity_03',
          type: 'ui',
          component: 'FloatingInterfaceCard',
          title: 'Google Antigravity',
          subtitle: 'Agentic IDE',
          start: 4.4,
          end: 7.0,
          position: { x: 0.76, y: 0.25 },
          scale: 0.86,
          opacity: 1,
          depth: 'safe_side_panel',
          accent: '#8B5CF6',
          animation: { entry: 'float_in', exit: 'fade_out', easing: 'spring' },
          sound: { asset: 'digital_interface', offset: 0 },
        },
        {
          id: 'workflow_04',
          type: 'motion',
          component: 'WorkflowDiagram',
          title: 'AUTO-EDIT PIPELINE',
          subtitle: 'Script -> Voice -> 3D FX -> MP4',
          start: 6.2,
          end: 8.4,
          position: { x: 0.5, y: 0.24 },
          scale: 0.9,
          opacity: 1,
          depth: 'safe_side_panel',
          accent: '#38BDF8',
          animation: { entry: 'slide_up', exit: 'fade_out', easing: 'ease-out' },
          sound: { asset: 'mechanical', offset: 0 },
        },
      ],
      camera_events: [{ preset: 'push_in', mode: '2d_simulated', start: 2.0, end: 5.0, intensity: 0.1, easing: 'ease-in-out' }],
      transitions: [{ preset: 'whip_pan', at: 3.3, duration: 0.35 }],
      sfx_events: [
        { time: 0.3, asset: 'pop', volume: 0.65 },
        { time: 2.0, asset: 'whoosh', volume: 0.7 },
        { time: 3.5, asset: 'notification', volume: 0.65 },
        { time: 4.4, asset: 'digital_interface', volume: 0.7 },
        { time: 6.2, asset: 'mechanical', volume: 0.65 },
      ],
      music: { path: null, volume: 0.16, ducking: true },
    },
    locks: { scenes: [], layers: [] },
  };
}

interface StudioState {
  project: StudioProject;
  undoStack: StudioProject[];
  redoStack: StudioProject[];
  projects: StudioProject[];
  favorites: Array<{ key: string; kind: string; title: string; route: string }>;
  collections: Array<{ id: string; name: string; items: string[] }>;
  brands: BrandProfile[];
  activeBrandId: string;
  performanceMode: 'low_spec' | 'balanced' | 'high_quality';
  pronunciationDict: Record<string, string>;
  setProject: (proj: StudioProject, pushUndo?: boolean) => void;
  addLayer: (layer: Omit<StudioLayer, 'id'>) => void;
  updateLayer: (id: string, patch: Partial<StudioLayer>) => void;
  removeLayer: (id: string) => void;
  toggleLayerLock: (id: string) => void;
  toggleSceneLock: (sceneId: string) => void;
  applyNaturalLanguageLocal: (instruction: string) => string[];
  undo: () => void;
  redo: () => void;
  toggleFavorite: (item: { key: string; kind: string; title: string; route: string }) => void;
  createCollection: (name: string) => void;
  addToCollection: (colId: string, itemKey: string) => void;
  updateBrand: (brand: BrandProfile) => void;
  setActiveBrand: (id: string) => void;
  setPerformanceMode: (mode: 'low_spec' | 'balanced' | 'high_quality') => void;
  setDictEntry: (wrong: string, right: string) => void;
  resetCreativeMemory: () => void;
}

const initialProject = makeDefaultDemoProject();

export const useStudioStore = create<StudioState>()(
  persist(
    (set, get) => ({
      project: initialProject,
      undoStack: [],
      redoStack: [],
      projects: [initialProject],
      favorites: [
        { key: 'globe_001', kind: '3D', title: 'Rotating 3D Globe', route: '/3d' },
        { key: 'active_word', kind: 'Caption', title: 'Active-Word Highlighting', route: '/captions' },
        { key: 'whoosh', kind: 'SFX', title: 'Whoosh Transition', route: '/sound' },
      ],
      collections: [
        { id: 'col_ai_reels', name: 'AI Tech Reels Kit', items: ['globe_001', 'active_word', 'whoosh'] },
        { id: 'col_doc', name: 'Documentary Dossier', items: ['documentary', 'paper_movement'] },
      ],
      brands: DEFAULT_BRANDS,
      activeBrandId: 'chaituverse',
      performanceMode: 'low_spec',
      pronunciationDict: {
        'chat gpt': 'ChatGPT',
        'anti gravity': 'Antigravity',
        'chaitu verse': 'Chaituverse',
      },
      setProject: (proj, pushUndo = true) => {
        const cur = get().project;
        const stamped = { ...proj, updated_at: new Date().toISOString() };
        set((s) => ({
          project: stamped,
          undoStack: pushUndo ? [...s.undoStack.slice(-29), cur] : s.undoStack,
          redoStack: pushUndo ? [] : s.redoStack,
          projects: [stamped, ...s.projects.filter((p) => p.id !== stamped.id)].slice(0, 20),
        }));
      },
      addLayer: (layer) => {
        const cur = get().project;
        const newLayer: StudioLayer = { ...layer, id: `layer_${Date.now().toString().slice(-5)}` };
        get().setProject({
          ...cur,
          tracks: {
            ...cur.tracks,
            motion_layers: [...cur.tracks.motion_layers, newLayer],
          },
        });
      },
      updateLayer: (id, patch) => {
        const cur = get().project;
        if (cur.locks.layers.includes(id)) return;
        get().setProject({
          ...cur,
          tracks: {
            ...cur.tracks,
            motion_layers: cur.tracks.motion_layers.map((l) => (l.id === id ? { ...l, ...patch } : l)),
          },
        });
      },
      removeLayer: (id) => {
        const cur = get().project;
        if (cur.locks.layers.includes(id)) return;
        get().setProject({
          ...cur,
          tracks: {
            ...cur.tracks,
            motion_layers: cur.tracks.motion_layers.filter((l) => l.id !== id),
          },
        });
      },
      toggleLayerLock: (id) => {
        const cur = get().project;
        const exists = cur.locks.layers.includes(id);
        const layers = exists ? cur.locks.layers.filter((x) => x !== id) : [...cur.locks.layers, id];
        get().setProject({ ...cur, locks: { ...cur.locks, layers } });
      },
      toggleSceneLock: (sceneId) => {
        const cur = get().project;
        const exists = cur.locks.scenes.includes(sceneId);
        const scenesLock = exists ? cur.locks.scenes.filter((x) => x !== sceneId) : [...cur.locks.scenes, sceneId];
        get().setProject({
          ...cur,
          scenes: cur.scenes.map((sc) => (sc.id === sceneId ? { ...sc, locked: !exists } : sc)),
          locks: { ...cur.locks, scenes: scenesLock },
        });
      },
      applyNaturalLanguageLocal: (instruction) => {
        const cur = structuredClone(get().project);
        const low = instruction.toLowerCase();
        const changes: string[] = [];
        const tMatch = low.match(/(\d+(?:\.\d+)?)\s*(?:sec|seconds|s|daggara)/);
        const t0 = tMatch ? Number(tMatch[1]) : 5.0;

        if (low.includes('globe') || low.includes('earth')) {
          cur.tracks.motion_layers.push({
            id: `globe_${Date.now().toString().slice(-4)}`,
            type: 'threejs',
            component: 'RotatingGlobe',
            title: '3D Rotating Globe',
            start: Math.min(cur.metadata.duration - 1.5, t0),
            end: Math.min(cur.metadata.duration, t0 + 3.0),
            position: { x: 0.72, y: 0.35 },
            scale: 0.85,
            opacity: 1,
            depth: low.includes('venakala') || low.includes('behind') ? 'behind_presenter' : 'safe_side_panel',
            accent: '#38BDF8',
            animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
            sound: { asset: 'whoosh', offset: 0 },
          });
          changes.push(`Added RotatingGlobe at ${t0.toFixed(1)}s`);
        }
        if (low.includes('chatgpt') || low.includes('claude') || low.includes('logo')) {
          const brand = low.includes('claude') ? 'Claude' : 'ChatGPT';
          cur.tracks.motion_layers.push({
            id: `logo_${Date.now().toString().slice(-4)}`,
            type: 'logo',
            component: 'BrandFeatureCard',
            title: brand,
            subtitle: 'Authorized Mark',
            start: 1.0,
            end: Math.min(cur.metadata.duration, 3.6),
            position: { x: 0.5, y: 0.35 },
            scale: 0.9,
            opacity: 1,
            depth: 'behind_presenter',
            accent: '#10A37F',
            animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
            sound: { asset: 'pop', offset: 0 },
          });
          changes.push(`Placed ${brand} card behind presenter`);
        }
        if (low.includes('caption') || low.includes('subtitle')) {
          if (low.includes('professional') || low.includes('clean')) {
            cur.tracks.captions.style = 'minimal_pro';
            changes.push('Updated captions to minimal_pro');
          }
          if (low.includes('white')) {
            cur.tracks.captions.color_override = '#FFFFFF';
            changes.push('Set caption color to #FFFFFF');
          }
        }
        if (low.includes('music') && (low.includes('thagginchu') || low.includes('lower') || low.includes('reduce'))) {
          cur.tracks.music.volume = Math.max(0.05, Number((cur.tracks.music.volume * 0.6).toFixed(2)));
          changes.push(`Lowered music volume to ${cur.tracks.music.volume}`);
        }
        if (low.includes('push-in') || low.includes('push in') || low.includes('energetic')) {
          cur.tracks.camera_events.push({ preset: 'push_in', mode: '2d_simulated', start: 0, end: 3.0, intensity: 0.12, easing: 'ease-in-out' });
          changes.push('Added smooth 2D simulated camera push-in');
        }
        if (changes.length === 0) {
          changes.push(`Applied studio directive: "${instruction}"`);
        }
        get().setProject(cur);
        return changes;
      },
      undo: () => {
        const { undoStack, project, redoStack } = get();
        if (!undoStack.length) return;
        const prev = undoStack[undoStack.length - 1];
        set({
          project: prev,
          undoStack: undoStack.slice(0, -1),
          redoStack: [...redoStack, project],
        });
      },
      redo: () => {
        const { redoStack, project, undoStack } = get();
        if (!redoStack.length) return;
        const next = redoStack[redoStack.length - 1];
        set({
          project: next,
          redoStack: redoStack.slice(0, -1),
          undoStack: [...undoStack, project],
        });
      },
      toggleFavorite: (item) =>
        set((s) => {
          const exists = s.favorites.some((f) => f.key === item.key);
          return {
            favorites: exists ? s.favorites.filter((f) => f.key !== item.key) : [...s.favorites, item],
          };
        }),
      createCollection: (name) =>
        set((s) => ({
          collections: [...s.collections, { id: `col_${Date.now().toString().slice(-5)}`, name, items: [] }],
        })),
      addToCollection: (colId, itemKey) =>
        set((s) => ({
          collections: s.collections.map((c) =>
            c.id === colId && !c.items.includes(itemKey) ? { ...c, items: [...c.items, itemKey] } : c
          ),
        })),
      updateBrand: (brand) =>
        set((s) => ({
          brands: s.brands.map((b) => (b.id === brand.id ? brand : b)),
        })),
      setActiveBrand: (id) => set({ activeBrandId: id }),
      setPerformanceMode: (mode) =>
        set((s) => ({
          performanceMode: mode,
          project: { ...s.project, metadata: { ...s.project.metadata, performance_mode: mode } },
        })),
      setDictEntry: (wrong, right) =>
        set((s) => ({
          pronunciationDict: { ...s.pronunciationDict, [wrong.toLowerCase()]: right },
        })),
      resetCreativeMemory: () =>
        set({
          brands: DEFAULT_BRANDS,
          activeBrandId: 'chaituverse',
          performanceMode: 'low_spec',
          pronunciationDict: { 'chat gpt': 'ChatGPT', 'anti gravity': 'Antigravity', 'chaitu verse': 'Chaituverse' },
        }),
    }),
    {
      name: 'motionguru-studio-storage-v1',
    }
  )
);
