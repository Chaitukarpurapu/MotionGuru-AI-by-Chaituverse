'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { ArrowRight, GitBranch, Search, ShieldCheck, Cpu, Film, Sparkles } from 'lucide-react';
import { HeroExplodedLayers } from '@/components/HeroExplodedLayers';
import { ClickAnyEffectShowcase } from '@/components/ClickAnyEffectShowcase';

export default function HomePage() {
  const [searchInput, setSearchInput] = useState('');
  const router = useRouter();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = searchInput.trim();
    router.push(q ? `/discover?q=${encodeURIComponent(q)}` : '/discover');
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 sm:py-14 space-y-20">
      {/* Editorial Hero Section */}
      <section className="space-y-10">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-end">
          <div className="lg:col-span-8 space-y-5">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#11131B] border border-white/15 text-[11px] font-mono-tech text-slate-300">
              <span className="w-1.5 h-1.5 rounded-full bg-[#38BDF8]" />
              MOTIONGURU AI BY CHAITUVERSE · IMAGINE IT. DIRECT IT. RENDER IT.
            </div>
            <h1 className="text-4xl sm:text-6xl font-semibold tracking-tight leading-[1.03] text-white">
              Every frame has a blueprint.{' '}
              <span className="font-editorial font-normal italic text-[#C4B5FD]">
                Your AI video editing studio.
              </span>
            </h1>
            <p className="text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
              Take any video apart, understand how it works, and build something of your own. Turn raw footage into cinematic stories with intelligent editing, motion graphics, and sound design—running locally on Windows CPUs.
            </p>
          </div>

          <div className="lg:col-span-4 flex flex-col gap-3">
            <div className="flex flex-wrap gap-2.5">
              <Link
                href="/studio"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-[#8B5CF6] hover:bg-[#7C3AED] text-white text-sm font-semibold transition-colors"
              >
                <Sparkles className="w-4 h-4" /> Start Editing
              </Link>
              <Link
                href="/decode"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-[#ECEEF4] hover:bg-white text-[#090A0F] text-sm font-semibold transition-colors"
              >
                Decode a video <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="flex flex-wrap gap-3 text-xs">
              <Link href="/discover" className="text-[#38BDF8] hover:underline font-medium">
                Explore Effects & Library
              </Link>
              <span className="text-slate-600">·</span>
              <a
                href="https://github.com/Chaitukarpurapu/MotionGuru-AI-by-Chaituverse"
                target="_blank"
                rel="noreferrer"
                className="text-slate-300 hover:text-white inline-flex items-center gap-1"
              >
                <GitBranch className="w-3.5 h-3.5" /> View on GitHub
              </a>
            </div>
          </div>
        </div>

        {/* Interactive 3D Exploded Layer Workspace */}
        <HeroExplodedLayers />
      </section>

      {/* Natural Language Creative Search Entry */}
      <section className="surface-graphite rounded-2xl p-6 sm:p-8">
        <div className="max-w-3xl space-y-4">
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#8B5CF6]">
            Unified Creative Search Engine
          </p>
          <h2 className="text-2xl font-semibold text-white">
            Describe the sound, camera move, caption, or 3D object you need.
          </h2>
          <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-2.5">
            <div className="flex-1 flex items-center bg-[#090A0F] border border-white/15 rounded-xl px-3.5 h-12 focus-within:border-[#38BDF8]">
              <Search className="w-4 h-4 text-slate-400 mr-2.5 shrink-0" />
              <input
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                placeholder="Try: 'rotating Earth animation', 'text behind my head', 'premium product reveal sound'..."
                className="bg-transparent text-sm text-white placeholder:text-slate-500 outline-none w-full"
              />
            </div>
            <button
              type="submit"
              className="h-12 px-6 rounded-xl bg-[#ECEEF4] text-[#090A0F] text-sm font-semibold hover:bg-white transition-colors shrink-0"
            >
              Search Ecosystem
            </button>
          </form>
          <div className="flex flex-wrap gap-2 pt-1">
            {[
              'rotating Earth animation',
              'captions behind my head',
              'money counting sound',
              'stock market chart',
              'camera fast push-in',
            ].map((chip) => (
              <Link
                key={chip}
                href={`/discover?q=${encodeURIComponent(chip)}`}
                className="px-3 py-1 rounded-lg bg-[#090A0F] border border-white/10 text-xs text-slate-300 hover:text-white hover:border-[#38BDF8]/50"
              >
                {chip}
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Signature Feature: Before/After & Click Any Effect */}
      <ClickAnyEffectShowcase />

      {/* Architectural Pillars (Asymmetric 3-column strip, non-generic copy) */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="surface-graphite rounded-2xl p-6 space-y-3">
          <Cpu className="w-5 h-5 text-[#38BDF8]" />
          <h3 className="text-lg font-semibold text-white">CPU-First Windows Execution</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            Built to run cleanly on ordinary Windows laptops without a dedicated GPU. Uses low-spec proxies, deterministic Pillow+FFmpeg compositing, and INT8 Whisper when installed.
          </p>
          <Link href="/settings" className="text-xs text-[#38BDF8] hover:underline inline-block">
            Inspect Hardware & Performance Modes →
          </Link>
        </div>

        <div className="surface-graphite rounded-2xl p-6 space-y-3">
          <Film className="w-5 h-5 text-[#8B5CF6]" />
          <h3 className="text-lg font-semibold text-white">Open VIDEO.md Blueprints</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            Every decoded video generates a 17-section VIDEO.md guide and 8 companion JSON specs separating verified measurements from creative estimates.
          </p>
          <Link href="/decode" className="text-xs text-[#C4B5FD] hover:underline inline-block">
            Open Reference Decoder →
          </Link>
        </div>

        <div className="surface-graphite rounded-2xl p-6 space-y-3">
          <ShieldCheck className="w-5 h-5 text-emerald-400" />
          <h3 className="text-lg font-semibold text-white">Free-First & License Audited</h3>
          <p className="text-sm text-slate-300 leading-relaxed">
            Zero mandatory subscriptions. Paid tools like Remotion remain optional while HyperFrames (Apache 2.0), FFmpeg, Three.js, and 28 synthesized SFX power core rendering.
          </p>
          <Link href="/github" className="text-xs text-emerald-400 hover:underline inline-block">
            Review Repository & License Audit →
          </Link>
        </div>
      </section>
    </main>
  );
}
