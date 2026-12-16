'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { Copy, Check, Code2, Sparkles, Sliders, Download, Volume2 } from 'lucide-react';
import { playWebAudioSfx } from '@/lib/webaudio-sfx';
import { useStudioStore } from '@/lib/studio-store';

interface EffectMetadata {
  id: string;
  name: string;
  category: string;
  timing: string;
  howItWorks: string;
  dependencies: string;
  renderingReq: string;
  prompt: string;
  code: string;
  sfx: string;
  defaultScale: number;
}

const DEMO_EFFECTS: EffectMetadata[] = [
  {
    id: 'globe_001',
    name: 'Rotating 3D Globe + Neural Arcs',
    category: 'Three.js / CPU 3D',
    timing: '2.0s – 5.2s ("evolve ayindi")',
    howItWorks: 'Sphere wireframe meridians + great-circle neural node connections orbiting smoothly behind presenter or in safe side-panel.',
    dependencies: 'Three.js (WebGL) or Pillow + NumPy CPU 3D projection',
    renderingReq: 'CPU-compatible (10 rings in Low-Spec mode)',
    prompt: 'Add a rotating 3D cyan wireframe globe with neural network arcs behind the presenter from 2.0s to 5.2s synced with a soft whoosh.',
    code: `{\n  "id": "globe_001",\n  "type": "threejs",\n  "component": "RotatingGlobe",\n  "start": 2.0,\n  "end": 5.2,\n  "depth": "behind_presenter",\n  "sound": { "asset": "whoosh", "offset": 0 }\n}`,
    sfx: 'whoosh',
    defaultScale: 0.85,
  },
  {
    id: 'captions_active',
    name: 'Active-Word Tinglish Captions',
    category: 'Caption Studio',
    timing: '0.3s – 8.45s (Synced to speech)',
    howItWorks: 'Word-level timestamps highlight active spoken Tinglish word in cyan inside lower safe margin with brand spelling normalization.',
    dependencies: 'FFmpeg libass or Pillow RGBA badge compositor',
    renderingReq: 'CPU-fast single-pass filter',
    prompt: 'Apply Active-Word Tinglish captions with brand spelling correction (ChatGPT, Claude, Antigravity) inside lower safe zone y=0.78.',
    code: `motionguru captions style words.srt --style active_word --output captions.ass`,
    sfx: 'pop',
    defaultScale: 1.0,
  },
  {
    id: 'camera_push',
    name: 'Smooth 2D Camera Push-In',
    category: 'Camera Lab',
    timing: '2.0s – 5.0s (1.00 -> 1.12 scale)',
    howItWorks: 'Applies deterministic ease-in-out crop interpolation to flat talking-head footage without needing 3D camera geometry.',
    dependencies: 'Pillow Lanczos/Bilinear or FFmpeg zoompan',
    renderingReq: 'CPU-friendly 2D simulated camera',
    prompt: 'Add a subtle 2D simulated push-in from 1.00 to 1.12 scale over 3 seconds using ease-in-out during the evolution line.',
    code: `{"preset": "push_in", "mode": "2d_simulated", "start": 2.0, "end": 5.0, "intensity": 0.12}`,
    sfx: 'whoosh',
    defaultScale: 1.1,
  },
  {
    id: 'brand_cards',
    name: 'Authorized Brand Cards (ChatGPT / Claude)',
    category: 'Motion Graphics',
    timing: '0.3s & 3.5s (Negative Space)',
    howItWorks: 'Places clean obsidian glass feature cards with procedural geometric glyphs in upper negative space so presenter face stays clear.',
    dependencies: 'Pillow RGBA + Face-aware tracking',
    renderingReq: 'CPU-fast RGBA alpha composite',
    prompt: 'Introduce clean floating product cards for ChatGPT and Claude positioned in negative space without obscuring the speaker.',
    code: `{"type": "logo", "component": "BrandFeatureCard", "title": "Claude", "depth": "safe_side_panel"}`,
    sfx: 'notification',
    defaultScale: 0.85,
  },
  {
    id: 'workflow_auto',
    name: 'Animated Workflow Pipeline',
    category: 'Business Motion',
    timing: '6.2s – 8.4s ("automate cheyochu")',
    howItWorks: 'Draws connected node graph (Script -> Voice -> 3D FX -> MP4) with animated progress beam and mechanical SFX.',
    dependencies: 'Canvas2D / Pillow RGBA',
    renderingReq: 'Zero GPU required',
    prompt: 'Reveal an animated 4-node workflow diagram synced to mechanical interface sound as automation is mentioned.',
    code: `{"type": "motion", "component": "WorkflowDiagram", "nodes": ["Script", "Voice", "3D FX", "MP4"]}`,
    sfx: 'mechanical',
    defaultScale: 0.9,
  },
];

export function ClickAnyEffectShowcase() {
  const [selected, setSelected] = useState<EffectMetadata>(DEMO_EFFECTS[0]);
  const [beforeMode, setBeforeMode] = useState<'after' | 'before'>('after');
  const [scaleVal, setScaleVal] = useState(0.85);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const { addLayer } = useStudioStore();

  const copyText = (key: string, val: string) => {
    navigator.clipboard?.writeText(val);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 1500);
  };

  const downloadTemplate = () => {
    const blob = new Blob([selected.code], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${selected.id}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  };

  return (
    <section className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Signature Interactive Discovery · Click Any Effect
          </p>
          <h2 className="text-2xl sm:text-3xl font-semibold text-white">
            Click inside the demo frame to inspect every layer.
          </h2>
        </div>
        <div className="inline-flex rounded-lg bg-[#11131B] border border-white/10 p-1 self-start">
          <button
            type="button"
            onClick={() => setBeforeMode('before')}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              beforeMode === 'before' ? 'bg-white/15 text-white' : 'text-slate-400 hover:text-white'
            }`}
          >
            Before (Raw Footage)
          </button>
          <button
            type="button"
            onClick={() => setBeforeMode('after')}
            className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors ${
              beforeMode === 'after' ? 'bg-[#8B5CF6] text-white' : 'text-slate-400 hover:text-white'
            }`}
          >
            After (MotionGuru Directed)
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
        {/* Interactive Clickable Video Stage */}
        <div className="lg:col-span-6 surface-graphite rounded-2xl p-5 flex flex-col justify-between min-h-[420px] relative overflow-hidden">
          <div className="flex items-center justify-between text-[11px] font-mono-tech text-slate-400 mb-3">
            <span>DEMO: TINGLISH AI EXPLAINER (9:16)</span>
            <span>{beforeMode === 'before' ? 'RAW TAKE · NO FX' : 'CLICK AN OVERLAY TO INSPECT'}</span>
          </div>

          <div className="relative flex-1 rounded-xl bg-[#07080D] border border-white/10 overflow-hidden p-4 flex flex-col justify-between min-h-[310px]">
            {/* Synthetic Presenter Silhouette in center */}
            <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
              <div className="flex flex-col items-center opacity-80">
                <div className="w-20 h-20 rounded-full bg-slate-700/80 border border-white/15" />
                <div className="w-40 h-28 rounded-t-3xl bg-slate-800/80 border-t border-white/15 mt-2" />
              </div>
            </div>

            {beforeMode === 'after' ? (
              <>
                <div className="relative z-10 flex items-start justify-between gap-3">
                  <button
                    type="button"
                    onClick={() => setSelected(DEMO_EFFECTS[3])}
                    className={`px-3 py-2 rounded-xl border text-left transition-all ${
                      selected.id === 'brand_cards'
                        ? 'bg-[#10A37F]/20 border-[#10A37F] text-white'
                        : 'bg-[#11131B]/90 border-white/15 text-slate-200 hover:border-[#10A37F]'
                    }`}
                  >
                    <span className="text-[10px] font-mono-tech block text-[#10A37F]">BRAND CARD</span>
                    <span className="text-xs font-semibold">ChatGPT · Claude</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => setSelected(DEMO_EFFECTS[0])}
                    className={`px-3 py-2 rounded-xl border text-left transition-all ${
                      selected.id === 'globe_001'
                        ? 'bg-[#38BDF8]/20 border-[#38BDF8] text-white'
                        : 'bg-[#11131B]/90 border-white/15 text-slate-200 hover:border-[#38BDF8]'
                    }`}
                  >
                    <span className="text-[10px] font-mono-tech block text-[#38BDF8]">3D LAYER</span>
                    <span className="text-xs font-semibold">Rotating Globe</span>
                  </button>
                </div>

                <div className="relative z-10 flex flex-wrap justify-between items-center gap-2 my-auto pt-12">
                  <button
                    type="button"
                    onClick={() => setSelected(DEMO_EFFECTS[2])}
                    className={`px-2.5 py-1.5 rounded-lg border text-[11px] font-mono-tech ${
                      selected.id === 'camera_push' ? 'border-[#8B5CF6] bg-[#8B5CF6]/20 text-white' : 'border-white/15 bg-[#090A0F]/80 text-slate-300'
                    }`}
                  >
                    Camera: Push-In (2D Sim)
                  </button>
                  <button
                    type="button"
                    onClick={() => setSelected(DEMO_EFFECTS[4])}
                    className={`px-2.5 py-1.5 rounded-lg border text-[11px] font-mono-tech ${
                      selected.id === 'workflow_auto' ? 'border-[#38BDF8] bg-[#38BDF8]/20 text-white' : 'border-white/15 bg-[#090A0F]/80 text-slate-300'
                    }`}
                  >
                    Workflow: Script → MP4
                  </button>
                </div>

                <button
                  type="button"
                  onClick={() => setSelected(DEMO_EFFECTS[1])}
                  className={`relative z-10 mx-auto px-4 py-2 rounded-lg border text-sm font-bold tracking-tight transition-all ${
                    selected.id === 'captions_active'
                      ? 'bg-[#090A0F]/95 border-[#8B5CF6] text-white'
                      : 'bg-[#090A0F]/85 border-white/15 text-slate-100 hover:border-[#8B5CF6]'
                  }`}
                >
                  ChatGPT ippudu chaala <span className="text-[#38BDF8]">EVOLVE</span> ayindi
                </button>
              </>
            ) : (
              <div className="relative z-10 mt-auto text-center text-xs font-mono-tech text-slate-400 bg-[#090A0F]/80 py-2 rounded-lg border border-white/10">
                Raw talking-head recording · No captions, 3D globe, camera push-in, or SFX applied
              </div>
            )}
          </div>

          <div className="mt-3 flex flex-wrap gap-1.5">
            {DEMO_EFFECTS.map((eff) => (
              <button
                key={eff.id}
                type="button"
                onClick={() => {
                  setSelected(eff);
                  setScaleVal(eff.defaultScale);
                }}
                className={`px-2.5 py-1 rounded-md text-[11px] font-medium border ${
                  selected.id === eff.id
                    ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white'
                    : 'bg-[#090A0F] border-white/10 text-slate-300 hover:text-white'
                }`}
              >
                {eff.name}
              </button>
            ))}
          </div>
        </div>

        {/* Effect Inspector Panel */}
        <div className="lg:col-span-6 surface-graphite rounded-2xl p-5 sm:p-6 space-y-4 flex flex-col justify-between">
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="px-2.5 py-1 rounded-md bg-[#8B5CF6]/15 border border-[#8B5CF6]/40 text-[#C4B5FD] text-[11px] font-mono-tech">
                {selected.category}
              </span>
              <span className="text-xs font-mono-tech text-slate-400">{selected.timing}</span>
            </div>

            <h3 className="text-xl font-semibold text-white">{selected.name}</h3>
            <p className="text-sm text-slate-300 leading-relaxed">{selected.howItWorks}</p>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10">
                <span className="text-slate-500 font-mono-tech text-[10px] uppercase block mb-1">Dependencies</span>
                <span className="text-slate-200">{selected.dependencies}</span>
              </div>
              <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10">
                <span className="text-slate-500 font-mono-tech text-[10px] uppercase block mb-1">Rendering Profile</span>
                <span className="text-[#38BDF8]">{selected.renderingReq}</span>
              </div>
            </div>

            <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="inline-flex items-center gap-1.5 text-slate-300">
                  <Sliders className="w-3.5 h-3.5 text-[#8B5CF6]" /> Editable Scale Parameter
                </span>
                <span className="font-mono-tech text-[#38BDF8]">{scaleVal.toFixed(2)}x</span>
              </div>
              <input
                type="range"
                min={0.5}
                max={1.4}
                step={0.05}
                value={scaleVal}
                onChange={(e) => setScaleVal(Number(e.target.value))}
                className="w-full accent-[#8B5CF6]"
              />
            </div>

            <pre className="p-3 rounded-xl bg-[#07080D] border border-white/10 text-[11px] font-mono-tech text-slate-300 overflow-x-auto">
              {selected.code}
            </pre>
          </div>

          <div className="flex flex-wrap gap-2 pt-2">
            <button
              type="button"
              onClick={() => copyText('prompt', selected.prompt)}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 hover:border-white/35"
            >
              {copiedKey === 'prompt' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              Copy Prompt
            </button>
            <button
              type="button"
              onClick={() => copyText('code', selected.code)}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 hover:border-white/35"
            >
              {copiedKey === 'code' ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Code2 className="w-3.5 h-3.5" />}
              Get Source Code
            </button>
            <button
              type="button"
              onClick={downloadTemplate}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 hover:border-white/35"
            >
              <Download className="w-3.5 h-3.5" /> Template JSON
            </button>
            <button
              type="button"
              onClick={() => playWebAudioSfx(selected.sfx)}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 hover:border-white/35"
            >
              <Volume2 className="w-3.5 h-3.5 text-[#38BDF8]" /> Audition SFX
            </button>
            <Link
              href="/studio"
              onClick={() =>
                addLayer({
                  type: 'threejs',
                  component: selected.id === 'globe_001' ? 'RotatingGlobe' : 'BrandFeatureCard',
                  title: selected.name,
                  start: 1.0,
                  end: 4.0,
                  position: { x: 0.72, y: 0.34 },
                  scale: scaleVal,
                  depth: 'safe_side_panel',
                  accent: '#38BDF8',
                  animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                  sound: { asset: selected.sfx, offset: 0 },
                })
              }
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold hover:bg-[#7C3AED]"
            >
              <Sparkles className="w-3.5 h-3.5" /> Apply to My Video
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}
