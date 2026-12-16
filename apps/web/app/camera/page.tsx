'use client';

import React, { useState } from 'react';
import { Copy, Check, Video, Sparkles } from 'lucide-react';
import { CAMERA_PRESETS } from '@/lib/catalog';
import { useStudioStore } from '@/lib/studio-store';

export default function CameraLabPage() {
  const [selected, setSelected] = useState(CAMERA_PRESETS[2]);
  const [speed, setSpeed] = useState(selected.speed);
  const [intensity, setIntensity] = useState(0.14);
  const [filterMode, setFilterMode] = useState<'all' | 'real_3d' | '2d_simulated'>('all');
  const [copied, setCopied] = useState(false);
  const { project, setProject } = useStudioStore();

  const filtered = CAMERA_PRESETS.filter((c) => filterMode === 'all' || c.mode === filterMode);

  const codeSnippet =
    selected.mode === 'real_3d'
      ? `// Three.js Real 3D Camera Rig (${selected.name})\ncamera.position.z = 5 - ease(progress) * ${(intensity * 10).toFixed(1)};\ncamera.lookAt(0, 0, 0);`
      : `// 2D Simulated Flat-Footage Crop (${selected.name})\nffmpeg -vf "zoompan=z='1+${intensity.toFixed(2)}*on/${Math.round(60 / speed)}':d=1" out.mp4`;

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Cinematic Camera Lab · 30 Presets
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">Real 3D Camera Rigs vs. 2D Simulated Movement.</h1>
          <p className="text-sm text-slate-300 mt-2 max-w-2xl">
            Every camera preset explicitly separates true Three.js 3D space translation from 2D crop/scale simulation applied to flat footage.
          </p>
        </div>
        <div className="flex gap-1.5">
          {(['all', 'real_3d', '2d_simulated'] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setFilterMode(m)}
              className={`px-3 py-1.5 rounded-lg text-xs border ${filterMode === m ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'}`}
            >
              {m === 'all' ? 'All (30)' : m === 'real_3d' ? 'Real 3D Camera' : '2D Flat Footage Sim'}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 surface-graphite rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <span className={`px-2.5 py-1 rounded text-[11px] font-mono-tech ${selected.mode === 'real_3d' ? 'bg-[#38BDF8]/15 text-[#38BDF8]' : 'bg-amber-500/15 text-amber-300'}`}>
              {selected.mode === 'real_3d' ? 'REAL 3D CAMERA' : '2D SIMULATED ON FLAT FOOTAGE'}
            </span>
            <span className="text-xs font-mono-tech text-slate-400">#{selected.index}</span>
          </div>

          <h2 className="text-2xl font-semibold text-white">{selected.name}</h2>
          <p className="text-sm text-slate-300">{selected.desc}</p>
          <p className="text-xs text-slate-400">Use Case: <strong className="text-slate-200">{selected.useCase}</strong></p>

          <div className="h-40 rounded-xl bg-[#07080D] border border-white/10 flex items-center justify-center overflow-hidden">
            <div
              style={{
                transform:
                  selected.id.includes('pan_left')
                    ? `translateX(-${intensity * 100}px)`
                    : selected.id.includes('dutch') || selected.id.includes('roll')
                    ? `rotate(${intensity * 45}deg) scale(1.12)`
                    : `scale(${1 + intensity})`,
              }}
              className="px-6 py-4 rounded-xl bg-[#11131B] border border-[#8B5CF6]/50 text-xs font-mono-tech text-white transition-transform duration-500"
            >
              <Video className="w-4 h-4 text-[#38BDF8] mx-auto mb-1" />
              {selected.name} Live Frame
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Speed ({speed.toFixed(2)}x)</label>
              <input type="range" min={0.2} max={2.5} step={0.1} value={speed} onChange={(e) => setSpeed(Number(e.target.value))} className="w-full accent-[#8B5CF6]" />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Intensity ({intensity.toFixed(2)})</label>
              <input type="range" min={0.04} max={0.35} step={0.02} value={intensity} onChange={(e) => setIntensity(Number(e.target.value))} className="w-full accent-[#38BDF8]" />
            </div>
          </div>

          <pre className="p-3 rounded-xl bg-[#07080D] border border-white/10 text-[11px] font-mono-tech text-slate-300 overflow-x-auto">{codeSnippet}</pre>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                navigator.clipboard?.writeText(codeSnippet);
                setCopied(true);
                setTimeout(() => setCopied(false), 1500);
              }}
              className="px-3.5 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 inline-flex items-center gap-1.5"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />} Copy Code
            </button>
            <button
              type="button"
              onClick={() =>
                setProject({
                  ...project,
                  tracks: {
                    ...project.tracks,
                    camera_events: [
                      ...project.tracks.camera_events,
                      { preset: selected.id, mode: selected.mode, start: 0.5, end: 3.5, intensity, easing: selected.easing },
                    ],
                  },
                })
              }
              className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5"
            >
              <Sparkles className="w-3.5 h-3.5" /> Apply to Project
            </button>
          </div>
        </div>

        <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 content-start">
          {filtered.map((cam) => (
            <button
              key={cam.id}
              type="button"
              onClick={() => {
                setSelected(cam);
                setSpeed(cam.speed);
              }}
              className={`p-3 rounded-xl border text-left ${
                selected.id === cam.id ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300 hover:border-white/25'
              }`}
            >
              <span className="text-[10px] font-mono-tech block text-slate-400">
                #{String(cam.index).padStart(2, '0')} · {cam.mode === 'real_3d' ? '3D' : '2D SIM'}
              </span>
              <span className="text-xs font-semibold block mt-0.5">{cam.name}</span>
            </button>
          ))}
        </div>
      </div>
    </main>
  );
}
