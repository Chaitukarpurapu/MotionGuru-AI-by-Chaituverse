'use client';

import React, { useState } from 'react';
import { Copy, Check, Download, Sparkles } from 'lucide-react';
import { API_BASE, PROMPT_CATEGORIES } from '@/lib/catalog';

export default function PromptsPage() {
  const [category, setCategory] = useState(PROMPT_CATEGORIES[0]);
  const [goal, setGoal] = useState('Make my Tinglish AI talking-head video look like a restrained cinematic tech ad');
  const [compiled, setCompiled] = useState<Record<string, unknown>>({
    role: 'Senior Creative Director, Motion Designer, Cinematographer, and Sound Designer',
    objective: 'Make my Tinglish AI talking-head video look like a restrained cinematic tech ad',
    creative_direction: 'Obsidian dark cards, clean visual hierarchy, graphics only on key ideas.',
    scene_structure: '0-3s Pattern-interrupt Hook -> 3-12s Context -> 12-30s Proof -> Seamless Loop.',
    camera_instructions: '2D simulated push-in (1.00 -> 1.10 ease-in-out); reserve 3D orbit for WebGL scenes.',
    lighting: 'Cool cyan/violet rim separation keeping presenter legible.',
    motion_instructions: 'RotatingGlobe + WorkflowDiagram placed in upper negative space.',
    sound_design: 'Pop/digital_interface on cards, airy whoosh on globe, -14 LUFS loudness.',
    caption_instructions: 'Active-word Tinglish captions at y=0.78 with brand dictionary.',
    technical_constraints: 'CPU-compatible H.264 MP4.',
    negative_instructions: 'Avoid constant zooming, neon clutter, or overwriting raw footage.',
    expected_output: 'Playable MP4 + editable schema-2.0 JSON + VIDEO.md.',
  });
  const [copied, setCopied] = useState(false);

  const compilePrompt = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE}/api/prompts/compile`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ goal, category }),
      });
      if (res.ok) {
        setCompiled(await res.json());
        return;
      }
    } catch {
      // client fallback
    }
    setCompiled((prev) => ({ ...prev, category, objective: goal }));
  };

  const mdText = `# ${category} Production Prompt\n\n` + Object.entries(compiled).map(([k, v]) => `## ${k}\n${typeof v === 'string' ? v : JSON.stringify(v, null, 2)}`).join('\n\n');

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Prompt Hub &amp; Production Compiler · 25 Categories
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Turn simple creative intent into 14-section production briefs.</h1>
      </div>

      <form onSubmit={compilePrompt} className="surface-graphite rounded-2xl p-6 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
          <select value={category} onChange={(e) => setCategory(e.target.value)} className="h-11 px-3 rounded-xl bg-[#090A0F] border border-white/15 text-xs text-white">
            {PROMPT_CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          <input value={goal} onChange={(e) => setGoal(e.target.value)} className="md:col-span-2 h-11 px-3.5 rounded-xl bg-[#090A0F] border border-white/15 text-sm text-white" />
          <button type="submit" className="h-11 px-4 rounded-xl bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center justify-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5" /> Compile Prompt
          </button>
        </div>

        <pre className="p-4 rounded-xl bg-[#07080D] border border-white/10 text-xs font-mono-tech text-slate-200 whitespace-pre-wrap">{mdText}</pre>

        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => {
              navigator.clipboard?.writeText(mdText);
              setCopied(true);
              setTimeout(() => setCopied(false), 1500);
            }}
            className="px-4 py-2 rounded-lg bg-[#171A25] border border-white/15 text-xs text-slate-200 inline-flex items-center gap-1.5"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />} Copy Markdown
          </button>
          <button
            type="button"
            onClick={() => {
              const b = new Blob([mdText], { type: 'text/markdown' });
              const u = URL.createObjectURL(b);
              const a = document.createElement('a');
              a.href = u;
              a.download = `motionguru_prompt.md`;
              a.click();
              setTimeout(() => URL.revokeObjectURL(u), 500);
            }}
            className="px-4 py-2 rounded-lg bg-[#ECEEF4] text-[#090A0F] text-xs font-semibold inline-flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5" /> Download .md
          </button>
        </div>
      </form>
    </main>
  );
}
