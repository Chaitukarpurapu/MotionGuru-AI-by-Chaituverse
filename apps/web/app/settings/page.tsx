'use client';

import React, { useEffect, useState } from 'react';
import { Cpu, RotateCcw, Shield, BookText } from 'lucide-react';
import { API_BASE } from '@/lib/catalog';
import { useStudioStore } from '@/lib/studio-store';

export default function SettingsPage() {
  const { performanceMode, setPerformanceMode, pronunciationDict, setDictEntry, resetCreativeMemory } = useStudioStore();
  const [doctor, setDoctor] = useState<Record<string, unknown> | null>(null);
  const [wrong, setWrong] = useState('');
  const [right, setRight] = useState('');

  useEffect(() => {
    fetch(`${API_BASE}/api/doctor`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setDoctor(d))
      .catch(() => setDoctor(null));
  }, []);

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Performance, Privacy, Dictionaries &amp; System Diagnostics
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Studio Settings &amp; Low-Spec Optimization</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <section className="surface-graphite rounded-2xl p-6 space-y-4">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <Cpu className="w-4 h-4 text-[#38BDF8]" /> Hardware Performance Mode
          </h2>
          <div className="space-y-2 text-xs">
            {[
              ['low_spec', 'Low Spec (Windows CPU Default — 720p proxy, 10 globe rings, ultrafast preset)'],
              ['balanced', 'Balanced CPU (1080p, moderate particles, veryfast preset)'],
              ['high_quality', 'High Quality Master (Full resolution, CRF 16)'],
            ].map(([mode, label]) => (
              <button
                key={mode}
                type="button"
                onClick={() => setPerformanceMode(mode as 'low_spec' | 'balanced' | 'high_quality')}
                className={`w-full p-3 rounded-xl border text-left ${
                  performanceMode === mode ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white' : 'bg-[#090A0F] border-white/10 text-slate-300'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
          <p className="text-xs text-slate-400">
            Hardware truth: CPU rendering runs cleanly offline with zero cloud fees; complex 3D frames scale down automatically in Low Spec mode.
          </p>
        </section>

        <section className="surface-graphite rounded-2xl p-6 space-y-4">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <BookText className="w-4 h-4 text-[#8B5CF6]" /> Brand Pronunciation &amp; Spelling Dictionary
          </h2>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!wrong.trim() || !right.trim()) return;
              setDictEntry(wrong.trim(), right.trim());
              setWrong('');
              setRight('');
            }}
            className="flex gap-2 text-xs"
          >
            <input value={wrong} onChange={(e) => setWrong(e.target.value)} placeholder="ASR phrase (e.g. chat gpt)" className="flex-1 h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-white" />
            <input value={right} onChange={(e) => setRight(e.target.value)} placeholder="Correct spelling (ChatGPT)" className="flex-1 h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-white" />
            <button type="submit" className="h-9 px-3 rounded-lg bg-[#ECEEF4] text-[#090A0F] font-semibold">Add</button>
          </form>
          <div className="flex flex-wrap gap-1.5">
            {Object.entries(pronunciationDict).map(([k, v]) => (
              <span key={k} className="px-2.5 py-1 rounded bg-[#090A0F] border border-white/10 text-xs font-mono-tech text-slate-300">
                {k} → <strong className="text-[#38BDF8]">{v}</strong>
              </span>
            ))}
          </div>
        </section>

        <section className="surface-graphite rounded-2xl p-6 space-y-3">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <Shield className="w-4 h-4 text-emerald-400" /> Creative Memory &amp; Privacy Controls
          </h2>
          <p className="text-xs text-slate-300 leading-relaxed">
            All projects, brand profiles, and sound favorites stay locally in browser storage and your local SQLite database (`data/motionguru.db`). No raw footage is uploaded to third-party servers.
          </p>
          <button
            type="button"
            onClick={resetCreativeMemory}
            className="px-4 py-2 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-200 hover:border-red-400 inline-flex items-center gap-1.5"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Reset Creative Memory
          </button>
        </section>

        <section className="surface-graphite rounded-2xl p-6 space-y-3">
          <h2 className="text-lg font-semibold text-white">Live System Doctor (`GET /api/doctor`)</h2>
          <pre className="p-3 rounded-xl bg-[#07080D] border border-white/10 text-[11px] font-mono-tech text-slate-300 overflow-x-auto max-h-56">
            {doctor ? JSON.stringify(doctor, null, 2) : 'Start FastAPI backend (`motionguru api`) to view live Python/FFmpeg probe telemetry.'}
          </pre>
        </section>
      </div>
    </main>
  );
}
