'use client';

import React, { useState } from 'react';
import { Copy, Check, Cpu, Sparkles, Plus } from 'lucide-react';
import { ThreeSceneViewer, ThreeSceneKind } from '@/components/ThreeSceneViewer';
import { THREE_D_EMOJIS, THREE_D_SKILLS } from '@/lib/catalog';
import { useStudioStore } from '@/lib/studio-store';

const SCENES: Array<{ id: ThreeSceneKind; name: string; desc: string }> = [
  { id: 'rotating_globe', name: 'Rotating Earth / Globe', desc: 'Wireframe meridians + orbital rings synced to global/evolve keywords.' },
  { id: 'neural_network', name: 'AI Neural Network', desc: 'Connected 3D polyhedral nodes representing AI reasoning & automation.' },
  { id: 'market_bars', name: 'Financial Market 3D Bars', desc: 'Swingdom blue-red extruded bar visualization for finance reels.' },
  { id: 'device_mockup', name: 'Animated Smartphone Mockup', desc: 'Metallic 9:16 chassis for app demonstrations & UI callouts.' },
  { id: 'holographic_ui', name: 'Holographic Torus Core', desc: 'Geometric sci-fi centerpiece for futuristic storytelling.' },
];

export default function Library3DPage() {
  const [selected, setSelected] = useState(SCENES[0]);
  const [selectedEmoji, setSelectedEmoji] = useState(THREE_D_EMOJIS[0]);
  const [selectedSkill, setSelectedSkill] = useState(THREE_D_SKILLS[0]);
  const [lowSpec, setLowSpec] = useState(true);
  const [progress, setProgress] = useState(0.35);
  const [accent, setAccent] = useState('#38BDF8');
  const [copied, setCopied] = useState(false);
  const [addedMsg, setAddedMsg] = useState<string | null>(null);
  const { addLayer } = useStudioStore();

  const code = `// MotionGuru Three.js Deterministic Frame Rig\n// Low-Resource LOD: ${lowSpec ? '12 segments (CPU safe)' : '28 segments (High)'}\nroot.rotation.y = progress * Math.PI * 2;`;

  const pushFeedback = (msg: string) => {
    setAddedMsg(msg);
    setTimeout(() => setAddedMsg(null), 1600);
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-10">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Advanced 3D Engine · WebGL + CPU 3D Emojis + 3D Video Skills
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">Deterministic 3D scenes, glossy emojis &amp; skills.</h1>
        </div>
        <div className="flex items-center gap-3 self-start">
          {addedMsg && <span className="text-xs font-mono-tech text-emerald-400">{addedMsg}</span>}
          <button
            type="button"
            onClick={() => setLowSpec((v) => !v)}
            className="px-3.5 py-2 rounded-xl bg-[#11131B] border border-white/15 text-xs text-slate-200 inline-flex items-center gap-1.5"
          >
            <Cpu className="w-3.5 h-3.5 text-[#38BDF8]" />
            Mode: {lowSpec ? 'Low-Spec CPU Friendly' : 'High Detail WebGL'}
          </button>
        </div>
      </div>

      {/* WebGL Three.js Scene Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 surface-graphite rounded-2xl p-6 space-y-4">
          <ThreeSceneViewer kind={selected.id} lowSpec={lowSpec} progress={progress} accent={accent} />
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Deterministic Frame Phase ({Math.round(progress * 100)}%)</label>
              <input type="range" min={0} max={1} step={0.02} value={progress} onChange={(e) => setProgress(Number(e.target.value))} className="w-full accent-[#8B5CF6]" />
            </div>
            <div>
              <label className="text-slate-400 block mb-1">Material Accent</label>
              <input type="color" value={accent} onChange={(e) => setAccent(e.target.value)} className="w-full h-8 rounded bg-[#090A0F] border border-white/10" />
            </div>
          </div>
          <pre className="p-3 rounded-xl bg-[#07080D] border border-white/10 text-[11px] font-mono-tech text-slate-300 overflow-x-auto">{code}</pre>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                navigator.clipboard?.writeText(code);
                setCopied(true);
                setTimeout(() => setCopied(false), 1500);
              }}
              className="px-3.5 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 inline-flex items-center gap-1"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />} Copy Three.js Code
            </button>
            <button
              type="button"
              onClick={() => {
                addLayer({
                  type: 'threejs',
                  component: selected.id === 'rotating_globe' ? 'RotatingGlobe' : selected.id === 'device_mockup' ? 'Phone3D' : 'SkillCard3D',
                  title: selected.name,
                  start: 1.5,
                  end: 4.8,
                  position: { x: 0.72, y: 0.34 },
                  scale: 0.85,
                  depth: 'behind_presenter',
                  accent,
                  animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                  sound: { asset: 'whoosh', offset: 0 },
                });
                pushFeedback(`Added ${selected.name} to timeline`);
              }}
              className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold"
            >
              Send to Studio Timeline
            </button>
          </div>
        </div>

        <div className="lg:col-span-5 space-y-2.5">
          {SCENES.map((sc) => (
            <button
              key={sc.id}
              type="button"
              onClick={() => setSelected(sc)}
              className={`w-full p-4 rounded-xl border text-left transition-colors ${
                selected.id === sc.id ? 'bg-[#8B5CF6]/15 border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'
              }`}
            >
              <div className="text-sm font-semibold">{sc.name}</div>
              <p className="text-xs text-slate-400 mt-1">{sc.desc}</p>
            </button>
          ))}
        </div>
      </div>

      {/* 3D Glossy Emoji Pop Studio */}
      <section className="surface-graphite rounded-2xl p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div>
            <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-1 inline-flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5" /> 3D Glossy Emojis (Rendered in MP4)
            </p>
            <h2 className="text-xl font-semibold text-white">Specular clay-sphere 3D emojis with synced pop &amp; orbital sparkles.</h2>
          </div>
          <button
            type="button"
            onClick={() => {
              addLayer({
                type: 'emoji',
                component: 'ThreeDEmoji',
                title: `${selectedEmoji.emoji} ${selectedEmoji.name}`,
                start: 1.2,
                end: 3.8,
                position: { x: 0.76, y: 0.25 },
                scale: 1.0,
                depth: 'safe_side_panel',
                accent: selectedEmoji.glow,
                animation: { entry: 'spring', exit: 'fade_out', easing: 'ease-out' },
                sound: { asset: selectedEmoji.sfx, offset: 0 },
              });
              pushFeedback(`Added 3D ${selectedEmoji.emoji} to timeline`);
            }}
            className="px-4 py-2 rounded-lg bg-[#38BDF8] text-[#090A0F] text-xs font-bold inline-flex items-center gap-1.5 self-start"
          >
            <Plus className="w-3.5 h-3.5" /> Add {selectedEmoji.emoji} 3D Emoji to Studio
          </button>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-5 lg:grid-cols-10 gap-2.5">
          {THREE_D_EMOJIS.map((item) => {
            const active = selectedEmoji.id === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setSelectedEmoji(item)}
                style={{
                  background: `radial-gradient(circle at 30% 25%, ${item.glow}40, #090A0F 80%)`,
                  boxShadow: active ? `0 0 24px ${item.glow}55` : undefined,
                }}
                className={`p-3 rounded-2xl border text-center transition-transform hover:-translate-y-0.5 ${
                  active ? 'border-white/70 scale-[1.03]' : 'border-white/10'
                }`}
              >
                <div className="text-4xl drop-shadow-[0_8px_12px_rgba(0,0,0,0.65)]">{item.emoji}</div>
                <div className="text-[11px] font-semibold text-white mt-2 truncate">{item.name.replace('3D ', '')}</div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Reusable 3D Video Skills */}
      <section className="surface-graphite rounded-2xl p-6 space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div>
            <p className="text-xs font-mono-tech uppercase tracking-widest text-[#8B5CF6] mb-1">
              MotionGuru 3D Video Skills · CPU + Chromium HTML5
            </p>
            <h2 className="text-xl font-semibold text-white">Drop-in 3D skill modules rendered deterministically into H.264 video.</h2>
          </div>
          <button
            type="button"
            onClick={() => {
              addLayer({
                type: 'threejs',
                component: selectedSkill.id,
                title: selectedSkill.name,
                start: 2.0,
                end: 5.5,
                position: { x: 0.72, y: 0.28 },
                scale: 0.9,
                depth: 'safe_side_panel',
                accent,
                animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                sound: { asset: 'whoosh', offset: 0 },
              });
              pushFeedback(`Added 3D Skill ${selectedSkill.id}`);
            }}
            className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5 self-start"
          >
            <Plus className="w-3.5 h-3.5" /> Add {selectedSkill.id} Skill
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {THREE_D_SKILLS.map((sk) => (
            <button
              key={sk.id}
              type="button"
              onClick={() => setSelectedSkill(sk)}
              className={`p-4 rounded-xl border text-left transition-colors ${
                selectedSkill.id === sk.id ? 'bg-[#8B5CF6]/15 border-[#8B5CF6] text-white' : 'bg-[#090A0F] border-white/10 text-slate-300'
              }`}
            >
              <div className="flex items-center justify-between text-[10px] font-mono-tech text-[#38BDF8] mb-1">
                <span>{sk.category}</span>
                <span>{sk.id}</span>
              </div>
              <div className="text-sm font-semibold">{sk.name}</div>
              <p className="text-xs text-slate-400 mt-1">{sk.desc}</p>
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}
