'use client';

import React, { useMemo, useState } from 'react';
import Link from 'next/link';
import { Search, ArrowUpRight, ShieldCheck } from 'lucide-react';
import {
  CAMERA_PRESETS,
  CAPTION_STYLES,
  MOTION_COMPONENTS,
  REPO_AUDITS,
  SFX_CATEGORIES,
  TRANSITION_PRESETS,
} from '@/lib/catalog';

export default function DiscoverPage() {
  const [query, setQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState('all');

  const items = useMemo(() => {
    const all = [
      ...MOTION_COMPONENTS.map((m) => ({ id: m.id, type: 'motion', title: m.name, subtitle: m.group, desc: m.desc, route: '/motion', license: 'MIT Free' })),
      ...CAMERA_PRESETS.map((c) => ({ id: c.id, type: 'camera', title: `${c.name} (${c.mode})`, subtitle: 'Camera Lab', desc: c.desc, route: '/camera', license: 'MIT Free' })),
      ...TRANSITION_PRESETS.map((t) => ({ id: t.id, type: 'transition', title: t.name, subtitle: 'Transitions', desc: t.context, route: '/transitions', license: 'MIT Free' })),
      ...SFX_CATEGORIES.map((s) => ({ id: s.id, type: 'sfx', title: `SFX: ${s.id}`, subtitle: s.group, desc: s.desc, route: '/sound', license: 'MIT Free (48kHz)' })),
      ...CAPTION_STYLES.map((c) => ({ id: c.id, type: 'caption', title: c.name, subtitle: 'Caption Lab', desc: `Font ${c.font}, ${c.wordsPerLine} words/line`, route: '/captions', license: 'MIT Free' })),
      ...REPO_AUDITS.map((r) => ({ id: r.repo, type: 'github', title: r.repo, subtitle: r.category, desc: `${r.role} · Free alternative to: ${r.freeAlternativeTo}`, route: '/github', license: r.license })),
    ];
    const q = query.trim().toLowerCase();
    const tokens = q.split(/\s+/).filter(Boolean);
    return all.filter((item) => {
      if (typeFilter !== 'all' && item.type !== typeFilter) return false;
      if (!tokens.length) return true;
      const blob = `${item.title} ${item.subtitle} ${item.desc} ${item.id}`.toLowerCase();
      return tokens.some((tok) => blob.includes(tok));
    });
  }, [query, typeFilter]);

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="space-y-3 max-w-3xl">
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8]">
          Unified Creative Search &amp; Free Alternative Finder
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Search everything in natural language.</h1>
        <div className="flex items-center bg-[#11131B] border border-white/15 rounded-xl px-3.5 h-12">
          <Search className="w-4 h-4 text-slate-400 mr-2.5" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. rotating globe, captions behind head, money sound, stock market chart, push-in..."
            className="bg-transparent text-sm text-white outline-none w-full"
          />
        </div>
        <div className="flex flex-wrap gap-1.5">
          {['all', 'motion', 'camera', 'caption', 'sfx', 'transition', 'github'].map((t) => (
            <button
              key={t}
              type="button"
              onClick={() => setTypeFilter(t)}
              className={`px-3 py-1 rounded-lg text-xs border capitalize ${
                typeFilter === t ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      <p className="text-xs font-mono-tech text-slate-400">Showing {items.length} verified ecosystem results</p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.slice(0, 60).map((item) => (
          <Link
            key={`${item.type}_${item.id}`}
            href={item.route}
            className="surface-graphite rounded-xl p-4 hover:border-[#38BDF8]/50 transition-colors flex flex-col justify-between gap-3"
          >
            <div>
              <div className="flex items-center justify-between text-[10px] font-mono-tech text-slate-400 mb-1.5">
                <span className="uppercase text-[#38BDF8]">{item.type} · {item.subtitle}</span>
                <span className="inline-flex items-center gap-1 text-emerald-400"><ShieldCheck className="w-3 h-3" /> {item.license}</span>
              </div>
              <h2 className="text-sm font-semibold text-white">{item.title}</h2>
              <p className="text-xs text-slate-400 mt-1 leading-relaxed">{item.desc}</p>
            </div>
            <span className="text-xs text-[#C4B5FD] inline-flex items-center gap-1">
              Open in {item.subtitle} <ArrowUpRight className="w-3.5 h-3.5" />
            </span>
          </Link>
        ))}
      </div>
    </main>
  );
}
