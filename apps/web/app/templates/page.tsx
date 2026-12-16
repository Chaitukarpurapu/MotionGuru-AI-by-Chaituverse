'use client';

import React from 'react';
import Link from 'next/link';
import { Download, Sparkles } from 'lucide-react';
import { makeDefaultDemoProject, useStudioStore } from '@/lib/studio-store';

const TEMPLATES = [
  { id: 'ai_tech_tinglish', name: 'AI Technology Explainer (Tinglish)', aspect: '9:16', style: 'active_word', desc: 'ChatGPT / Claude / Antigravity cards, 3D RotatingGlobe, push-in camera, workflow diagram.' },
  { id: 'swingdom_finance', name: 'Swingdom Market Breakdown', aspect: '9:16', style: 'finance', desc: 'Blue-red market duality, animated candlestick/line visuals, crisp numeric KPI counters.' },
  { id: 'vintage_dossier', name: 'Vintage Dossier Documentary', aspect: '16:9', style: 'documentary', desc: 'Paper tear transitions, redaction bars, camera shutter foley, deliberate pauses.' },
  { id: 'devotional_telugu', name: 'Devotional Stories (Telugu)', aspect: '9:16', style: 'native_telugu', desc: 'Warm miniature atmosphere, Native Telugu typography, emotional ambient score.' },
];

export default function TemplatesPage() {
  const { setProject } = useStudioStore();

  const loadTemplate = (tpl: (typeof TEMPLATES)[number]) => {
    const base = makeDefaultDemoProject();
    base.id = `proj_${tpl.id}`;
    base.name = tpl.name;
    base.metadata.aspect = tpl.aspect;
    base.metadata.width = tpl.aspect === '16:9' ? 1920 : 1080;
    base.metadata.height = tpl.aspect === '16:9' ? 1080 : 1920;
    base.tracks.captions.style = tpl.style;
    setProject(base);
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Creative Workflow Recipes &amp; Templates
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Load complete editing blueprints into your Studio.</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {TEMPLATES.map((tpl) => (
          <div key={tpl.id} className="surface-graphite rounded-2xl p-6 space-y-3">
            <div className="flex items-center justify-between text-xs font-mono-tech text-[#38BDF8]">
              <span>{tpl.aspect}</span>
              <span>Caption: {tpl.style}</span>
            </div>
            <h2 className="text-xl font-semibold text-white">{tpl.name}</h2>
            <p className="text-sm text-slate-300">{tpl.desc}</p>
            <div className="flex gap-2 pt-2">
              <Link
                href="/studio"
                onClick={() => loadTemplate(tpl)}
                className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5"
              >
                <Sparkles className="w-3.5 h-3.5" /> Open in Studio
              </Link>
              <button
                type="button"
                onClick={() => {
                  const blob = new Blob([JSON.stringify(tpl, null, 2)], { type: 'application/json' });
                  const u = URL.createObjectURL(blob);
                  const a = document.createElement('a');
                  a.href = u;
                  a.download = `${tpl.id}.json`;
                  a.click();
                  setTimeout(() => URL.revokeObjectURL(u), 500);
                }}
                className="px-3.5 py-2 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-200 inline-flex items-center gap-1"
              >
                <Download className="w-3.5 h-3.5" /> Export Recipe
              </button>
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}
