'use client';

import React, { useState } from 'react';
import { FileCode2, Download, Sparkles, HelpCircle, Film, Upload } from 'lucide-react';
import { API_BASE } from '@/lib/catalog';

const SAMPLE_VIDEO_MD = `# VIDEO.md — Open Production Blueprint

> Properties marked [MEASURED] come directly from FFprobe, pixel histograms, and audio DSP.
> Properties marked [ESTIMATED] are inferred creative/technical production hypotheses.

# Video Overview
- [MEASURED] Resolution & Aspect: 720x1280 (9:16 portrait)
- [MEASURED] Frame Rate & Duration: 24 fps, 8.5s
- [ESTIMATED] Main Subject: AI Video Editing Evolution (ChatGPT, Claude, Antigravity)

# Shot-by-Shot Breakdown
- scene_01 (0.0s -> 3.3s): Talking-head hook with ChatGPT card + 3D RotatingGlobe on "evolve"
- scene_02 (3.3s -> 8.5s): Claude & Antigravity cards in safe negative space + WorkflowDiagram

# Remake Instructions
1. Traditional NLE: Keyframe 1.00 -> 1.12 push-in on emphasis; keep face unobstructed.
2. Code-Based (Three.js / Pillow): Deterministic RotatingGlobe wireframe + neural arcs.
3. MotionGuru CLI: motionguru autoedit input.mp4 --language tinglish --style cinematic --output out.mp4
`;

const SAMPLE_DNA = {
  measured: {
    duration_seconds: 8.5,
    resolution: '720x1280',
    aspect_ratio: '9:16',
    scene_count: 2,
    average_shot_duration_sec: 4.25,
    dominant_colors: ['#0C0D14', '#38BDF8', '#8B5CF6', '#D6A888'],
  },
  estimated: {
    editing_rhythm: 'balanced_creator',
    camera_language: '2D simulated push-in on emphasis',
    motion_intensity: 'restrained_purposeful',
    sound_design_pattern: 'UI transient pops + soft whoosh + ducked bed (-14 LUFS)',
  },
};

export default function DecodePage() {
  const [tab, setTab] = useState<'dna' | 'videomd' | 'remake' | 'qa'>('dna');
  const [videoMd, setVideoMd] = useState(SAMPLE_VIDEO_MD);
  const [dna, setDna] = useState(SAMPLE_DNA);
  const [loading, setLoading] = useState(false);
  const [frameQuestion, setFrameQuestion] = useState('How was the rotating globe behind the speaker created?');
  const [frameAnswer, setFrameAnswer] = useState(
    'In MotionGuru, the RotatingGlobe renders via Three.js SphereGeometry (web) or deterministic Pillow+NumPy meridian projection (CPU fallback). When segmentation confidence >= 0.65, the presenter cutout layers above it; otherwise it shifts cleanly into the top-right safe side panel.'
  );

  const runLiveDecode = async (sourcePath?: string) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/decode`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ language: 'tinglish', source_path: sourcePath || null }),
      });
      if (res.ok) {
        const data = await res.json();
        setVideoMd(data.video_md);
        setDna(data.dna);
      }
    } catch {
      // Offline preset already active
    } finally {
      setLoading(false);
    }
  };

  const handleUploadDecode = async (file: File) => {
    setLoading(true);
    try {
      const form = new FormData();
      form.append('file', file);
      const up = await fetch(`${API_BASE}/api/upload`, { method: 'POST', body: form });
      if (up.ok) {
        const upData = await up.json();
        await runLiveDecode(upData.path);
        return;
      }
    } catch {
      // Keep sample blueprint when API offline
    } finally {
      setLoading(false);
    }
  };

  const askFrameQuestion = (q: string) => {
    setFrameQuestion(q);
    const low = q.toLowerCase();
    if (low.includes('free')) {
      setFrameAnswer('100% free locally using FFmpeg + Pillow/Three.js + HyperFrames (Apache 2.0) with zero subscription required.');
    } else if (low.includes('graphics card') || low.includes('gpu') || low.includes('cpu')) {
      setFrameAnswer('Yes — Low Spec mode runs completely on Windows CPU laptops without a GPU using NumPy/Pillow 3D projection and libx264.');
    } else if (low.includes('sound')) {
      setFrameAnswer('Use a soft whoosh (450ms bandpass sweep) as the globe enters and a crisp digital_interface blip when UI cards lock in.');
    } else if (low.includes('transition')) {
      setFrameAnswer('A 0.35s whip_pan or hard cut on sentence boundaries preserves pacing without transition fatigue.');
    } else {
      setFrameAnswer('Combine a 2D simulated push-in (1.0 -> 1.12 ease-in-out) with a RotatingGlobe in negative space and active-word captions.');
    }
  };

  const downloadMd = () => {
    const blob = new Blob([videoMd], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'VIDEO.md';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Reference Video Decoder · Open Blueprint Specification
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">Decode any video into VIDEO.md &amp; VIDEO DNA.</h1>
          <p className="text-sm text-slate-300 mt-2 max-w-2xl">
            Inspect measured FFprobe metrics, estimated camera/lighting techniques, 8 companion JSON schemas, and step-by-step remake instructions.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <label className="px-4 py-2.5 rounded-xl bg-[#11131B] border border-[#38BDF8]/50 hover:border-[#38BDF8] text-xs font-semibold text-white cursor-pointer inline-flex items-center gap-1.5">
            <Upload className="w-3.5 h-3.5 text-[#38BDF8]" /> Upload Video to Decode
            <input
              type="file"
              accept="video/*"
              className="hidden"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) handleUploadDecode(f);
              }}
            />
          </label>
          <button
            type="button"
            onClick={() => runLiveDecode()}
            disabled={loading}
            className="px-4 py-2.5 rounded-xl bg-[#8B5CF6] hover:bg-[#7C3AED] text-white text-xs font-semibold inline-flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" /> {loading ? 'Decoding...' : 'Run Live Decoder on Fixture'}
          </button>
          <button
            type="button"
            onClick={downloadMd}
            className="px-4 py-2.5 rounded-xl bg-[#11131B] border border-white/15 text-xs text-slate-200 hover:border-white/35 inline-flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5" /> Download VIDEO.md
          </button>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          ['dna', 'VIDEO DNA Fingerprint'],
          ['videomd', 'VIDEO.md Blueprint'],
          ['remake', 'Remake This Shot (4 Workflows)'],
          ['qa', 'Learn From Any Frame Q&A'],
        ].map(([k, label]) => (
          <button
            key={k}
            type="button"
            onClick={() => setTab(k as typeof tab)}
            className={`px-3.5 py-2 rounded-lg text-xs font-medium border ${
              tab === k ? 'bg-[#ECEEF4] text-[#090A0F] border-white' : 'bg-[#11131B] border-white/10 text-slate-300'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === 'dna' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="surface-graphite rounded-2xl p-6 space-y-3">
            <span className="text-xs font-mono-tech text-emerald-400">[MEASURED] FFPROBE &amp; PIXEL TELEMETRY</span>
            <pre className="p-4 rounded-xl bg-[#090A0F] border border-white/10 text-xs font-mono-tech text-slate-200 overflow-x-auto">
              {JSON.stringify(dna.measured, null, 2)}
            </pre>
          </div>
          <div className="surface-graphite rounded-2xl p-6 space-y-3">
            <span className="text-xs font-mono-tech text-amber-300">[ESTIMATED] CREATIVE DIRECTION FINGERPRINT</span>
            <pre className="p-4 rounded-xl bg-[#090A0F] border border-white/10 text-xs font-mono-tech text-slate-200 overflow-x-auto">
              {JSON.stringify(dna.estimated, null, 2)}
            </pre>
          </div>
        </div>
      )}

      {tab === 'videomd' && (
        <div className="surface-graphite rounded-2xl p-6 space-y-3">
          <div className="flex items-center justify-between text-xs text-slate-400">
            <span className="inline-flex items-center gap-1.5 font-mono-tech text-[#38BDF8]">
              <FileCode2 className="w-4 h-4" /> VIDEO.md (17-Section Standard)
            </span>
            <span>Pairs with VIDEO.json, TIMELINE.json, ASSETS.json, AUDIO.json, CAMERA.json, CAPTIONS.json, STYLE.json, RENDER.json</span>
          </div>
          <pre className="p-4 rounded-xl bg-[#07080D] border border-white/10 text-xs font-mono-tech text-slate-200 whitespace-pre-wrap leading-relaxed">
            {videoMd}
          </pre>
        </div>
      )}

      {tab === 'remake' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[
            { title: '1. Beginner & Low-Spec Laptop Workflow', body: 'Run `motionguru autoedit raw.mp4 --low-spec --aspect 9:16 --output out.mp4`. Automatically chooses safe side-panel placement so no GPU segmentation is required.' },
            { title: '2. Traditional NLE Workflow (DaVinci / Premiere)', body: 'Track 1: Talking head with 100% -> 112% smooth ease-in-out push-in. Track 2: Rotating globe overlay in upper negative space. Track 3: Active-word captions at 78% height.' },
            { title: '3. Code-Based Workflow (Three.js + Pillow + FFmpeg)', body: 'Mount `RotatingGlobe` (`SphereGeometry` wireframe + neural arcs) and synchronize frame index deterministically (`frame / fps`) with 48kHz WAV SFX.' },
            { title: '4. AI-Assisted Agent Workflow (Claude / Codex)', body: 'Pass `VIDEO.md` + `TIMELINE.json` to your coding agent and refine via `/director`, `/edit-nl`, and `/quality-check`.' },
          ].map((card) => (
            <div key={card.title} className="surface-graphite rounded-2xl p-5 space-y-2">
              <h3 className="text-base font-semibold text-white flex items-center gap-2"><Film className="w-4 h-4 text-[#8B5CF6]" /> {card.title}</h3>
              <p className="text-sm text-slate-300 leading-relaxed">{card.body}</p>
            </div>
          ))}
        </div>
      )}

      {tab === 'qa' && (
        <div className="surface-graphite rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap gap-2">
            {[
              'How was this created?',
              'How can I make this in Three.js?',
              'How can I create this for free?',
              'Which sound effect would work here?',
              'Can this run without a graphics card?',
            ].map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => askFrameQuestion(q)}
                className="px-3 py-1.5 rounded-lg bg-[#090A0F] border border-white/10 text-xs text-slate-200 hover:border-[#38BDF8]"
              >
                {q}
              </button>
            ))}
          </div>
          <div className="p-4 rounded-xl bg-[#090A0F] border border-white/10 space-y-2">
            <p className="text-xs font-mono-tech text-[#38BDF8] flex items-center gap-1.5">
              <HelpCircle className="w-3.5 h-3.5" /> {frameQuestion}
            </p>
            <p className="text-sm text-slate-200 leading-relaxed">{frameAnswer}</p>
          </div>
        </div>
      )}
    </main>
  );
}
