'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { Menu, Search, X, GitBranch, Sparkles } from 'lucide-react';

const PRIMARY_LINKS = [
  { href: '/studio', label: 'Studio' },
  { href: '/decode', label: 'Decode' },
  { href: '/discover', label: 'Discover' },
  { href: '/motion', label: 'Motion' },
  { href: '/captions', label: 'Captions' },
  { href: '/camera', label: 'Camera' },
  { href: '/sound', label: 'Sound Vault' },
  { href: '/3d', label: '3D Library' },
  { href: '/prompts', label: 'Prompts' },
];

const ALL_21_ROUTES = [
  { href: '/', label: 'Home' },
  { href: '/discover', label: 'Discover' },
  { href: '/studio', label: 'AI Editing Studio' },
  { href: '/motion', label: 'Motion Library' },
  { href: '/captions', label: 'Caption Lab' },
  { href: '/camera', label: 'Camera Lab' },
  { href: '/sound', label: 'Sound Vault' },
  { href: '/transitions', label: 'Transition Library' },
  { href: '/assets', label: 'Asset Hub' },
  { href: '/3d', label: '3D Library' },
  { href: '/prompts', label: 'Prompt Hub' },
  { href: '/decode', label: 'Reference Decoder' },
  { href: '/github', label: 'GitHub Hub' },
  { href: '/templates', label: 'Templates' },
  { href: '/brand-kit', label: 'Brand Kit' },
  { href: '/projects', label: 'My Projects' },
  { href: '/favorites', label: 'Favorites' },
  { href: '/collections', label: 'Collections' },
  { href: '/learn', label: 'Learn' },
  { href: '/docs', label: 'Documentation' },
  { href: '/settings', label: 'Settings' },
];

export function SiteNav() {
  const pathname = usePathname();
  const router = useRouter();
  const [menuOpen, setMenuOpen] = useState(false);
  const [query, setQuery] = useState('');

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = query.trim();
    router.push(q ? `/discover?q=${encodeURIComponent(q)}` : '/discover');
  };

  return (
    <header className="sticky top-0 z-50 border-b border-white/10 bg-[#090A0F]/92 backdrop-blur-md">
      <div className="max-w-[1440px] mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <div className="flex items-center gap-6 min-w-0">
          <Link href="/" className="flex items-center gap-2.5 shrink-0 group">
            <span className="w-7 h-7 rounded-md bg-gradient-to-br from-[#8B5CF6] to-[#38BDF8] flex items-center justify-center text-xs font-bold text-white shadow-sm">
              MG
            </span>
            <div className="leading-tight">
              <span className="text-sm font-semibold tracking-tight text-[#ECEEF4] block">
                MotionGuru AI
              </span>
              <span className="text-[10px] font-mono-tech tracking-widest uppercase text-slate-400 block">
                by Chaituverse
              </span>
            </div>
          </Link>

          <nav aria-label="Main navigation" className="hidden lg:flex items-center gap-1">
            {PRIMARY_LINKS.map((item) => {
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`px-2.5 py-1.5 rounded-md text-xs font-medium transition-colors ${
                    active
                      ? 'bg-[#8B5CF6]/20 text-white border border-[#8B5CF6]/40'
                      : 'text-slate-300 hover:text-white hover:bg-white/5'
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="flex items-center gap-2.5">
          <form onSubmit={handleSearch} className="hidden md:flex items-center bg-[#11131B] border border-white/10 rounded-lg px-2.5 h-9 w-56 focus-within:border-[#38BDF8]/60">
            <Search className="w-3.5 h-3.5 text-slate-400 mr-2 shrink-0" />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search effects, sounds..."
              aria-label="Search effects, sounds, or cameras"
              className="bg-transparent text-xs text-[#ECEEF4] placeholder:text-slate-500 outline-none w-full"
            />
          </form>

          <Link
            href="/studio"
            className="hidden sm:inline-flex items-center gap-1.5 h-9 px-3.5 rounded-lg bg-[#8B5CF6] hover:bg-[#7C3AED] text-white text-xs font-semibold transition-colors"
          >
            <Sparkles className="w-3.5 h-3.5" />
            Start Editing
          </Link>

          <a
            href="https://github.com/Chaitukarpurapu/MotionGuru-AI-by-Chaituverse"
            target="_blank"
            rel="noreferrer"
            aria-label="View GitHub Repository"
            className="hidden sm:inline-flex items-center justify-center w-9 h-9 rounded-lg border border-white/10 text-slate-300 hover:text-white hover:border-white/25 transition-colors"
          >
            <GitBranch className="w-4 h-4" />
          </a>

          <button
            type="button"
            onClick={() => setMenuOpen((v) => !v)}
            aria-label="Toggle full ecosystem menu"
            aria-expanded={menuOpen}
            className="inline-flex items-center gap-1.5 h-9 px-3 rounded-lg border border-white/10 bg-[#11131B] text-xs font-medium text-slate-200 hover:border-white/25"
          >
            {menuOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
            <span className="hidden sm:inline">All Pages</span>
          </button>
        </div>
      </div>

      {menuOpen && (
        <div className="border-t border-white/10 bg-[#0D0F16] px-4 sm:px-6 py-5">
          <div className="max-w-[1440px] mx-auto">
            <form onSubmit={handleSearch} className="md:hidden mb-4 flex items-center bg-[#11131B] border border-white/10 rounded-lg px-3 h-10">
              <Search className="w-4 h-4 text-slate-400 mr-2 shrink-0" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search effects, sounds, cameras..."
                className="bg-transparent text-sm text-[#ECEEF4] outline-none w-full"
              />
            </form>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-7 gap-2">
              {ALL_21_ROUTES.map((item) => {
                const active = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMenuOpen(false)}
                    className={`px-3 py-2 rounded-lg text-xs border transition-colors ${
                      active
                        ? 'bg-[#8B5CF6]/20 border-[#8B5CF6]/50 text-white font-semibold'
                        : 'bg-[#11131B] border-white/10 text-slate-300 hover:text-white hover:border-white/25'
                    }`}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
