'use client';

import React, { useState } from 'react';
import { TRANSITION_PRESETS } from '@/lib/catalog';
import { useStudioStore } from '@/lib/studio-store';

export default function TransitionsPage() {
  const [selected, setSelected] = useState(TRANSITION_PRESETS[1]);
  const [phase, setPhase] = useState(0);
  const { project, setProject } = useStudioStore();

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Transition Engine · 23 Context-Aware Transitions
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Restrained transitions driven by story context.</h1>
        <p className="text-sm text-slate-300 mt-2 max-w-2xl">
          MotionGuru avoids placing transitions on every cut. Reserve transitions for topic switches, visual metaphors, and scene shifts.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 surface-graphite rounded-2xl p-6 space-y-4">
          <h2 className="text-2xl font-semibold text-white">{selected.name}</h2>
          <p className="text-sm text-slate-300">Best Context: {selected.context}</p>
          <div className="relative h-48 rounded-xl bg-[#07080D] border border-white/10 overflow-hidden flex items-center justify-center">
            <div style={{ opacity: 1 - phase * 0.01 }} className="absolute inset-0 bg-[#11131B] flex items-center justify-center text-xs font-mono-tech text-slate-300">
              CLIP A (RAW TAKE)
            </div>
            <div style={{ opacity: phase * 0.01, transform: `translateX(${(100 - phase) * 0.6}px)` }} className="absolute inset-0 bg-[#1D1536] flex items-center justify-center text-xs font-mono-tech text-[#38BDF8]">
              CLIP B (NEXT SCENE)
            </div>
          </div>
          <div className="text-xs space-y-1">
            <label className="text-slate-400 block">Preview Scrub ({phase}%)</label>
            <input type="range" min={0} max={100} value={phase} onChange={(e) => setPhase(Number(e.target.value))} className="w-full accent-[#8B5CF6]" />
          </div>
          <button
            type="button"
            onClick={() =>
              setProject({
                ...project,
                tracks: {
                  ...project.tracks,
                  transitions: [...project.tracks.transitions, { preset: selected.id, at: 3.3, duration: selected.duration || 0.35 }],
                },
              })
            }
            className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold"
          >
            Apply {selected.name} to Studio
          </button>
        </div>

        <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 content-start">
          {TRANSITION_PRESETS.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setSelected(t)}
              className={`p-3 rounded-xl border text-left ${selected.id === t.id ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'}`}
            >
              <span className="text-xs font-semibold block">{t.name}</span>
              <span className="text-[11px] text-slate-400 block mt-0.5">{t.duration}s · {t.context}</span>
            </button>
          ))}
        </div>
      </div>
    </main>
  );
}
