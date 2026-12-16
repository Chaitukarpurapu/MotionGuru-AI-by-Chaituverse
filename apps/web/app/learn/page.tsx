'use client';

import React, { useState } from 'react';
import { Terminal } from 'lucide-react';
import { SLASH_COMMANDS } from '@/lib/catalog';

export default function LearnPage() {
  const [filter, setFilter] = useState('');
  const cmds = SLASH_COMMANDS.filter((c) => `${c.cmd} ${c.desc} ${c.cli}`.toLowerCase().includes(filter.toLowerCase()));

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Creative Craft, Tutorials &amp; Agent Slash Commands
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Learn Motion Craft &amp; AI Command Workflows.</h1>
      </div>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { title: 'Visual Hierarchy & Negative Space', text: 'Keep the speaker unobstructed. Place floating brand cards and 3D globes inside open quadrants or behind a clean presenter mask.' },
          { title: 'Sound Bridges & -14 LUFS Ducking', text: 'Land soft whooshes and UI pops right on animation entrances, duck background music beneath speech, and normalize output loudness.' },
          { title: 'Restraint Beats Effects Spam', text: 'Reserve transitions for genuine topic changes and remove decorative clutter during quiet or emotional moments.' },
        ].map((lesson) => (
          <div key={lesson.title} className="surface-graphite rounded-2xl p-5 space-y-2">
            <h2 className="text-base font-semibold text-white">{lesson.title}</h2>
            <p className="text-sm text-slate-300 leading-relaxed">{lesson.text}</p>
          </div>
        ))}
      </section>

      <section className="surface-graphite rounded-2xl p-6 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <Terminal className="w-4 h-4 text-[#8B5CF6]" /> Slash Commands &amp; CLI Equivalents (53 Total in skills/COMMANDS.md)
          </h2>
          <input
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            placeholder="Search slash commands..."
            className="h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-white"
          />
        </div>
        <div className="space-y-2">
          {cmds.map((c) => (
            <div key={c.cmd} className="p-3 rounded-xl bg-[#090A0F] border border-white/10 flex flex-col md:flex-row md:items-center justify-between gap-2 text-xs">
              <div>
                <span className="font-mono-tech font-bold text-[#38BDF8] mr-3">{c.cmd}</span>
                <span className="text-slate-300">{c.desc}</span>
              </div>
              <code className="font-mono-tech text-[11px] text-slate-400 bg-[#11131B] px-2.5 py-1 rounded">{c.cli}</code>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
