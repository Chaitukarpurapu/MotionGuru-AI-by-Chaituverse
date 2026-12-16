'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { Copy, Check, Sparkles, Layers } from 'lucide-react';
import { MOTION_COMPONENTS, SHOT_RECIPES, type ShotRecipeItem } from '@/lib/catalog';
import { useStudioStore } from '@/lib/studio-store';

export default function MotionLibraryPage() {
  const [group, setGroup] = useState('All');
  const [selected, setSelected] = useState(MOTION_COMPONENTS[0]);
  const [duration, setDuration] = useState(2.2);
  const [accent, setAccent] = useState('#38BDF8');
  const [copied, setCopied] = useState(false);
  const [recipeCat, setRecipeCat] = useState('All');
  const [selectedRecipes, setSelectedRecipes] = useState<string[]>([]);
  const [copiedBundle, setCopiedBundle] = useState(false);
  const { addLayer } = useStudioStore();

  const toggleRecipe = (id: string) => {
    setSelectedRecipes((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const recipeCats = ['All', '3D Stage', 'Behind Presenter', 'HyperFrames', 'CapCut Transitions', 'UI & Device'];
  const visibleRecipes: ShotRecipeItem[] = SHOT_RECIPES.filter((r) => recipeCat === 'All' || r.category === recipeCat);

  const groups = ['All', 'Typography', 'Business Graphics', 'UI Animations', 'Editorial Motion'];
  const list = MOTION_COMPONENTS.filter((m) => group === 'All' || m.group === group);

  const layerJson = JSON.stringify({
    type: 'motion',
    component: selected.id,
    title: selected.name,
    start: 1.0,
    end: Number((1.0 + duration).toFixed(2)),
    position: { x: 0.72, y: 0.28 },
    scale: 0.88,
    accent,
    animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
    sound: { asset: 'pop', offset: 0 },
  }, null, 2);

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Motion Graphics Engine · 43 Parameterized Components
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">Typography, Business Graphics, UI &amp; Editorial Motion.</h1>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {groups.map((g) => (
            <button
              key={g}
              type="button"
              onClick={() => setGroup(g)}
              className={`px-3 py-1.5 rounded-lg text-xs border ${group === g ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'}`}
            >
              {g}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 surface-graphite rounded-2xl p-6 space-y-4">
          <span className="text-xs font-mono-tech text-[#38BDF8]">{selected.group}</span>
          <h2 className="text-2xl font-semibold text-white">{selected.name}</h2>
          <p className="text-sm text-slate-300">{selected.desc}</p>

          <div className="h-44 rounded-xl bg-[#07080D] border border-white/10 flex items-center justify-center p-4">
            <div style={{ borderColor: accent }} className="px-5 py-3 rounded-xl border bg-[#11131B] text-center space-y-1">
              <span style={{ color: accent }} className="text-[10px] font-mono-tech uppercase block">{selected.group}</span>
              <span className="text-base font-semibold text-white block">{selected.name}</span>
              <span className="text-[11px] text-slate-400 block">Duration: {duration}s · Ease-Out</span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Duration ({duration}s)</label>
              <input type="range" min={0.6} max={6.0} step={0.2} value={duration} onChange={(e) => setDuration(Number(e.target.value))} className="w-full accent-[#8B5CF6]" />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Accent Color</label>
              <input type="color" value={accent} onChange={(e) => setAccent(e.target.value)} className="w-full h-8 rounded bg-[#090A0F] border border-white/10" />
            </div>
          </div>

          <pre className="p-3 rounded-xl bg-[#07080D] border border-white/10 text-[11px] font-mono-tech text-slate-300 overflow-x-auto">{layerJson}</pre>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                navigator.clipboard?.writeText(layerJson);
                setCopied(true);
                setTimeout(() => setCopied(false), 1500);
              }}
              className="px-3.5 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 inline-flex items-center gap-1"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />} Copy Layer JSON
            </button>
            <Link
              href="/studio"
              onClick={() =>
                addLayer({
                  type: 'motion',
                  component: selected.id,
                  title: selected.name,
                  start: 1.0,
                  end: Number((1.0 + duration).toFixed(2)),
                  position: { x: 0.72, y: 0.28 },
                  scale: 0.88,
                  depth: 'safe_side_panel',
                  accent,
                  animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                  sound: { asset: 'pop', offset: 0 },
                })
              }
              className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5"
            >
              <Sparkles className="w-3.5 h-3.5" /> Add to Studio
            </Link>
          </div>
        </div>

        <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 content-start">
          {list.map((m) => (
            <button
              key={m.id}
              type="button"
              onClick={() => setSelected(m)}
              className={`p-3 rounded-xl border text-left ${selected.id === m.id ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300 hover:border-white/25'}`}
            >
              <span className="text-[10px] font-mono-tech text-[#38BDF8] block">{m.group}</span>
              <span className="text-xs font-semibold block mt-0.5">{m.name}</span>
            </button>
          ))}
        </div>
      </div>

      {/* ShotCraft + HyperFrames + 3D Free Open-Source Recipe Gallery */}
      <section className="surface-graphite rounded-2xl p-6 space-y-5">
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
          <div>
            <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-1 inline-flex items-center gap-1.5">
              <Layers className="w-3.5 h-3.5" /> Free MIT Shot Recipes (Three.js + MediaPipe + HyperFrames Style)
            </p>
            <h2 className="text-2xl font-semibold text-white">Production Shot Cookbook — Zero Paid APIs, Zero Seat Limits.</h2>
            <p className="text-xs text-slate-400 mt-1">
              Select multiple recipes to copy a combined JSON storyboard or load directly into the MotionGuru Studio timeline.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {recipeCats.map((c) => (
              <button
                key={c}
                type="button"
                onClick={() => setRecipeCat(c)}
                className={`px-3 py-1.5 rounded-lg text-xs border ${recipeCat === c ? 'bg-[#ECEEF4] text-[#090A0F] border-[#ECEEF4] font-semibold' : 'bg-[#090A0F] border-white/10 text-slate-300'}`}
              >
                {c}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3">
          {visibleRecipes.map((rec) => {
            const picked = selectedRecipes.includes(rec.id);
            return (
              <div
                key={rec.id}
                className={`p-4 rounded-xl border flex flex-col justify-between gap-3 ${picked ? 'bg-[#8B5CF6]/15 border-[#8B5CF6]' : 'bg-[#090A0F] border-white/10'}`}
              >
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2 text-[10px] font-mono-tech">
                    <span className="text-[#38BDF8]">{rec.category}</span>
                    <span className="text-slate-500">{rec.inspiredBy}</span>
                  </div>
                  <h3 className="text-sm font-semibold text-white">{rec.title}</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">{rec.desc}</p>
                  <p className="text-[10px] font-mono-tech text-emerald-400">{rec.licenseStack}</p>
                </div>
                <div className="flex flex-wrap gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => toggleRecipe(rec.id)}
                    className={`px-2.5 py-1.5 rounded-lg text-[11px] font-medium border ${picked ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white' : 'bg-[#141722] border-white/15 text-slate-200'}`}
                  >
                    {picked ? 'Selected' : 'Select'}
                  </button>
                  <Link
                    href="/studio"
                    onClick={() =>
                      addLayer({
                        type: rec.category === '3D Stage' || rec.category === 'UI & Device' ? 'threejs' : 'motion',
                        component: rec.component,
                        title: String(rec.layerPreset.title || rec.title),
                        start: Number(rec.layerPreset.start || 0.5),
                        end: Number(rec.layerPreset.end || 3.5),
                        position: (rec.layerPreset.position as { x: number; y: number }) || { x: 0.5, y: 0.35 },
                        scale: Number(rec.layerPreset.scale || 0.95),
                        depth: (rec.layerPreset.depth as 'behind_presenter' | 'safe_side_panel' | 'foreground') || 'safe_side_panel',
                        accent: String(rec.layerPreset.accent || '#38BDF8'),
                        animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                        sound: { asset: 'pop', offset: 0 },
                      })
                    }
                    className="px-2.5 py-1.5 rounded-lg bg-[#141722] border border-white/15 text-[11px] text-slate-200 hover:border-[#38BDF8]"
                  >
                    Apply to Studio
                  </Link>
                </div>
              </div>
            );
          })}
        </div>

        {selectedRecipes.length > 0 && (
          <div className="flex flex-wrap items-center justify-between gap-3 p-3.5 rounded-xl bg-[#141722] border border-[#8B5CF6]/60">
            <span className="text-xs text-white font-medium">
              {selectedRecipes.length} recipe(s) selected for storyboard export
            </span>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => {
                  const bundle = SHOT_RECIPES.filter((r) => selectedRecipes.includes(r.id)).map((r) => r.layerPreset);
                  navigator.clipboard?.writeText(JSON.stringify(bundle, null, 2));
                  setCopiedBundle(true);
                  setTimeout(() => setCopiedBundle(false), 1600);
                }}
                className="px-3 py-1.5 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1"
              >
                {copiedBundle ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />} Copy Selected JSON
              </button>
              <button
                type="button"
                onClick={() => setSelectedRecipes([])}
                className="px-3 py-1.5 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-300"
              >
                Clear
              </button>
            </div>
          </div>
        )}
      </section>
    </main>
  );
}
