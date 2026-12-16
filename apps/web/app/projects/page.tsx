'use client';

import React from 'react';
import Link from 'next/link';
import { FolderKanban, Plus, Download, ArrowUpRight } from 'lucide-react';
import { makeDefaultDemoProject, useStudioStore } from '@/lib/studio-store';

export default function ProjectsPage() {
  const { projects, setProject } = useStudioStore();

  const createBlank = () => {
    const p = makeDefaultDemoProject();
    p.id = `proj_${Date.now().toString().slice(-6)}`;
    p.name = `Custom Edit ${projects.length + 1}`;
    setProject(p);
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Autosaved Workspace &amp; Project Recovery
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">My Projects</h1>
        </div>
        <button
          type="button"
          onClick={createBlank}
          className="px-4 py-2.5 rounded-xl bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5 self-start"
        >
          <Plus className="w-4 h-4" /> New Project
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {projects.map((proj) => (
          <div key={proj.id} className="surface-graphite rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between text-xs font-mono-tech text-slate-400">
              <span className="inline-flex items-center gap-1.5 text-[#38BDF8]">
                <FolderKanban className="w-3.5 h-3.5" /> {proj.metadata.aspect}
              </span>
              <span>{proj.metadata.duration}s</span>
            </div>
            <h2 className="text-base font-semibold text-white">{proj.name}</h2>
            <p className="text-xs text-slate-400">
              {proj.tracks.motion_layers.length} layers · Caption: {proj.tracks.captions.style}
            </p>
            <div className="flex gap-2 pt-1">
              <Link
                href="/studio"
                onClick={() => setProject(proj, false)}
                className="px-3.5 py-2 rounded-lg bg-[#ECEEF4] text-[#090A0F] text-xs font-semibold inline-flex items-center gap-1"
              >
                Open Studio <ArrowUpRight className="w-3.5 h-3.5" />
              </Link>
              <button
                type="button"
                onClick={() => {
                  const b = new Blob([JSON.stringify(proj, null, 2)], { type: 'application/json' });
                  const u = URL.createObjectURL(b);
                  const a = document.createElement('a');
                  a.href = u;
                  a.download = `${proj.id}.json`;
                  a.click();
                  setTimeout(() => URL.revokeObjectURL(u), 500);
                }}
                className="px-3 py-2 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-300 inline-flex items-center gap-1"
              >
                <Download className="w-3.5 h-3.5" /> JSON
              </button>
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}
