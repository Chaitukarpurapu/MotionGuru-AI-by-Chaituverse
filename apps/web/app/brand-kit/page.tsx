'use client';

import React, { useState } from 'react';
import { Check, Palette } from 'lucide-react';
import { useStudioStore, BrandProfile } from '@/lib/studio-store';
import { CAPTION_STYLES } from '@/lib/catalog';

export default function BrandKitPage() {
  const { brands, activeBrandId, setActiveBrand, updateBrand, project, setProject } = useStudioStore();
  const [selectedId, setSelectedId] = useState(activeBrandId);
  const current: BrandProfile = brands.find((b) => b.id === selectedId) || brands[0];
  const [savedToast, setSavedToast] = useState(false);

  const applyToStudio = () => {
    setActiveBrand(current.id);
    setProject({
      ...project,
      tracks: {
        ...project.tracks,
        captions: { ...project.tracks.captions, style: current.caption_style, language: current.language },
      },
    });
    setSavedToast(true);
    setTimeout(() => setSavedToast(false), 1800);
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Personal Brand Memory · 6 Editable Creator Profiles
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Store colors, fonts, caption rules &amp; creative guidelines.</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-4 space-y-2.5">
          {brands.map((b) => (
            <button
              key={b.id}
              type="button"
              onClick={() => setSelectedId(b.id)}
              className={`w-full p-4 rounded-xl border text-left transition-colors ${
                selectedId === b.id ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'
              }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-semibold">{b.name}</span>
                <div className="flex gap-1">
                  <span style={{ background: b.primary_color }} className="w-3 h-3 rounded-full border border-white/20" />
                  <span style={{ background: b.secondary_color }} className="w-3 h-3 rounded-full border border-white/20" />
                </div>
              </div>
              <span className="text-xs text-slate-400 block">{b.category}</span>
            </button>
          ))}
        </div>

        <div className="lg:col-span-8 surface-graphite rounded-2xl p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold text-white flex items-center gap-2">
              <Palette className="w-5 h-5 text-[#8B5CF6]" /> {current.name}
            </h2>
            <span className="text-xs font-mono-tech text-slate-400">
              {activeBrandId === current.id ? 'ACTIVE PROFILE' : 'EDITABLE PROFILE'}
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Brand Name</label>
              <input
                value={current.name}
                onChange={(e) => updateBrand({ ...current, name: e.target.value })}
                className="w-full h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-white"
              />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Category</label>
              <input
                value={current.category}
                onChange={(e) => updateBrand({ ...current, category: e.target.value })}
                className="w-full h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-white"
              />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Primary Color</label>
              <input
                type="color"
                value={current.primary_color}
                onChange={(e) => updateBrand({ ...current, primary_color: e.target.value })}
                className="w-full h-9 rounded-lg bg-[#090A0F] border border-white/15"
              />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Secondary Color</label>
              <input
                type="color"
                value={current.secondary_color}
                onChange={(e) => updateBrand({ ...current, secondary_color: e.target.value })}
                className="w-full h-9 rounded-lg bg-[#090A0F] border border-white/15"
              />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Caption Style</label>
              <select
                value={current.caption_style}
                onChange={(e) => updateBrand({ ...current, caption_style: e.target.value })}
                className="w-full h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-white"
              >
                {CAPTION_STYLES.map((st) => (
                  <option key={st.id} value={st.id}>{st.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Default Aspect Ratio</label>
              <select
                value={current.aspect_ratio}
                onChange={(e) => updateBrand({ ...current, aspect_ratio: e.target.value })}
                className="w-full h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-white"
              >
                <option value="9:16">9:16 Vertical (Reels / Shorts)</option>
                <option value="16:9">16:9 Landscape (YouTube)</option>
                <option value="1:1">1:1 Square</option>
                <option value="4:5">4:5 Portrait</option>
              </select>
            </div>
          </div>

          <div className="text-xs">
            <label className="text-slate-400 block mb-1">Custom Creative Instructions</label>
            <textarea
              rows={3}
              value={current.custom_instructions}
              onChange={(e) => updateBrand({ ...current, custom_instructions: e.target.value })}
              className="w-full p-3 rounded-lg bg-[#090A0F] border border-white/15 text-white"
            />
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={applyToStudio}
              className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5"
            >
              {savedToast ? <Check className="w-3.5 h-3.5" /> : null}
              {savedToast ? 'Applied to Active Studio Project' : 'Activate Profile in Studio'}
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
