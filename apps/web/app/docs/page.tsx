import React from 'react';

export default function DocsPage() {
  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Architecture &amp; Open Specifications
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">MotionGuru AI Documentation</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
        <section className="surface-graphite rounded-2xl p-6 space-y-3">
          <h2 className="text-lg font-semibold text-white">1. Quick Start (Windows PowerShell)</h2>
          <pre className="p-4 rounded-xl bg-[#07080D] border border-white/10 text-xs font-mono-tech text-slate-200 overflow-x-auto">
{`git clone https://github.com/Chaitukarpurapu/MotionGuru-AI-by-Chaituverse.git
cd MotionGuru-AI-by-Chaituverse
.\\setup.ps1
.\\start.ps1`}
          </pre>
        </section>

        <section className="surface-graphite rounded-2xl p-6 space-y-3">
          <h2 className="text-lg font-semibold text-white">2. Core CLI &amp; FastAPI Endpoints</h2>
          <pre className="p-4 rounded-xl bg-[#07080D] border border-white/10 text-xs font-mono-tech text-slate-200 overflow-x-auto">
{`motionguru doctor
motionguru inspect-media input.mp4 --output analysis/
motionguru decode input.mp4 --output blueprint/
motionguru autoedit input.mp4 --language tinglish --output out.mp4
motionguru quality-check out.mp4 --project out.project.json`}
          </pre>
        </section>

        <section className="surface-graphite rounded-2xl p-6 space-y-3 md:col-span-2">
          <h2 className="text-lg font-semibold text-white">3. Low-Spec CPU Architecture &amp; VIDEO.md Companion Bundle</h2>
          <p className="text-slate-300 leading-relaxed">
            Every project uses deterministic schema <code className="text-[#38BDF8]">2.0</code> (`TIMELINE.json`) alongside `VIDEO.md`, `VIDEO.json`, `ASSETS.json`, `AUDIO.json`, `CAMERA.json`, `CAPTIONS.json`, `STYLE.json`, and `RENDER.json`. When GPU acceleration or MediaPipe segmentation confidence is unavailable on a CPU-only laptop, MotionGuru transparently falls back to Pillow+NumPy 3D projection and clean side-panel composition.
          </p>
        </section>
      </div>
    </main>
  );
}
