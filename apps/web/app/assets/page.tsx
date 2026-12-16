'use client';

import React, { useState } from 'react';
import { Sparkles } from 'lucide-react';
import { API_BASE } from '@/lib/catalog';

const SAMPLE_CARDS = [
  { term: 'Claude AI tool', resolved: 'Claude Feature Card (Anthropic AI)', style: 'Professional', disambig: 'Distinguished from weather cloud via AI sentence context' },
  { term: 'weather cloud', resolved: 'Atmospheric Cloud Vector', style: 'Minimal', disambig: 'Weather/atmosphere context' },
  { term: 'money and rupee growth', resolved: 'Rupee Symbol + Rising Chart', style: 'Professional', disambig: 'Financial metaphor mapping' },
  { term: 'evolve and global AI', resolved: 'Rotating 3D Globe + Neural Arcs', style: 'Professional', disambig: '3D metaphor mapping' },
  { term: 'success trophy', resolved: 'Celebration Trophy Lottie Badge', style: 'Playful', disambig: 'Milestone metaphor' },
  { term: 'career resume laptop', resolved: 'Laptop Workspace & Resume Card', style: 'Minimal', disambig: 'Career education context' },
];

export default function AssetHubPage() {
  const [query, setQuery] = useState('Claude AI automation tool');
  const [styleFilter, setStyleFilter] = useState<'all' | 'Professional' | 'Playful' | 'Minimal'>('all');
  const [resolved, setResolved] = useState<{ resolved: string; kind: string; disambiguation: string } | null>(null);

  const testContextualResolver = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/assets/metaphor?q=${encodeURIComponent(query)}`);
      if (res.ok) {
        setResolved(await res.json());
        return;
      }
    } catch {
      // client fallback
    }
    const low = query.toLowerCase();
    if (low.includes('claude') && (low.includes('ai') || low.includes('tool') || low.includes('auto'))) {
      setResolved({ resolved: 'Claude AI Feature Card', kind: 'brand_card', disambiguation: 'AI assistant context (not weather cloud)' });
    } else if (low.includes('money') || low.includes('rupee')) {
      setResolved({ resolved: 'Rupee Symbol, Coins & Spark', kind: 'sticker', disambiguation: 'Finance context' });
    } else {
      setResolved({ resolved: `Editorial Vector Badge (${query})`, kind: 'svg_icon', disambiguation: 'General visual metaphor' });
    }
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Emoji, Sticker, SVG, Lottie &amp; Metaphor Engine
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Context-aware visual asset resolution.</h1>
      </div>

      <form onSubmit={testContextualResolver} className="surface-graphite rounded-2xl p-6 space-y-3 max-w-3xl">
        <label className="text-xs font-mono-tech text-[#38BDF8] block">
          TEST CONTEXT DISAMBIGUATION (E.G. &quot;CLAUDE AI TOOL&quot; VS &quot;RAIN CLOUD&quot;)
        </label>
        <div className="flex flex-col sm:flex-row gap-2">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="flex-1 h-11 px-3.5 rounded-xl bg-[#090A0F] border border-white/15 text-sm text-white"
          />
          <button type="submit" className="h-11 px-5 rounded-xl bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5" /> Resolve Context
          </button>
        </div>
        {resolved && (
          <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10 text-xs space-y-1">
            <p className="text-white font-semibold">{resolved.resolved} <span className="text-[#38BDF8] font-mono-tech">({resolved.kind})</span></p>
            <p className="text-slate-400">{resolved.disambiguation}</p>
          </div>
        )}
      </form>

      <div className="flex gap-1.5">
        {(['all', 'Professional', 'Playful', 'Minimal'] as const).map((st) => (
          <button
            key={st}
            type="button"
            onClick={() => setStyleFilter(st)}
            className={`px-3 py-1.5 rounded-lg text-xs border ${styleFilter === st ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'}`}
          >
            {st}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {SAMPLE_CARDS.filter((c) => styleFilter === 'all' || c.style === styleFilter).map((c) => (
          <div key={c.term} className="surface-graphite rounded-xl p-5 space-y-2">
            <span className="text-[10px] font-mono-tech text-[#38BDF8] uppercase">{c.style}</span>
            <h2 className="text-base font-semibold text-white">{c.resolved}</h2>
            <p className="text-xs text-slate-400">Trigger: &quot;{c.term}&quot; — {c.disambig}</p>
          </div>
        ))}
      </div>
    </main>
  );
}
