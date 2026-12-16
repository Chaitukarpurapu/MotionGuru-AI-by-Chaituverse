'use client';

import React, { useEffect, useRef, useState } from 'react';
import { Volume2, Download, Heart, FolderOpen, Sparkles, Plus, Check } from 'lucide-react';
import { API_BASE, SFX_CATEGORIES } from '@/lib/catalog';
import { playWebAudioSfx } from '@/lib/webaudio-sfx';
import { useStudioStore } from '@/lib/studio-store';

interface PackItem {
  name: string;
  rel: string;
  ext: string;
  duration: number | null;
  tags: string[];
  stream_url: string;
}

export default function SoundVaultPage() {
  const [groupFilter, setGroupFilter] = useState('All');
  const [query, setQuery] = useState('');
  const [localFolder, setLocalFolder] = useState('');
  const [scanResult, setScanResult] = useState<{ count?: number; duplicates?: unknown[] } | null>(null);
  const [packCount, setPackCount] = useState<number>(0);
  const [packCategory, setPackCategory] = useState('');
  const [packQuery, setPackQuery] = useState('');
  const [packItems, setPackItems] = useState<PackItem[]>([]);
  const [activeAudioUrl, setActiveAudioUrl] = useState<string | null>(null);
  const [addedRel, setAddedRel] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const { favorites, toggleFavorite, project, setProject } = useStudioStore();

  const groups = ['All', 'Transition', 'Impact', 'UI', 'Foley', 'Digital', 'Accent', 'Atmosphere', 'Build', 'Brand'];
  const items = SFX_CATEGORIES.filter(
    (s) => (groupFilter === 'All' || s.group === groupFilter) && `${s.id} ${s.desc}`.toLowerCase().includes(query.toLowerCase())
  );

  useEffect(() => {
    let active = true;
    const loadPack = async () => {
      try {
        const res = await fetch(
          `${API_BASE}/api/sfx/pack?q=${encodeURIComponent(packQuery)}&category=${encodeURIComponent(packCategory)}&limit=24`
        );
        if (!res.ok) return;
        const data = await res.json();
        if (!active) return;
        setPackCount(Number(data.count || 0));
        setPackItems(Array.isArray(data.items) ? data.items : []);
      } catch {
        // Offline standalone UI fallback
      }
    };
    loadPack();
    return () => {
      active = false;
    };
  }, [packQuery, packCategory]);

  const playStream = (url: string, fallbackKind?: string) => {
    setActiveAudioUrl(url);
    if (audioRef.current) {
      audioRef.current.src = url;
      audioRef.current.play().catch(() => {
        if (fallbackKind) playWebAudioSfx(fallbackKind);
      });
    } else if (fallbackKind) {
      playWebAudioSfx(fallbackKind);
    }
  };

  const addPackSfxToStudio = (item: PackItem) => {
    const next = {
      ...project,
      tracks: {
        ...project.tracks,
        sfx_events: [
          ...project.tracks.sfx_events,
          { time: Number((project.metadata.duration * 0.35).toFixed(2)), asset: item.rel, volume: 0.55 },
        ],
      },
    };
    setProject(next);
    setAddedRel(item.rel);
    setTimeout(() => setAddedRel(null), 1500);
  };

  const scanLocalSfx = async () => {
    if (!localFolder.trim()) return;
    try {
      const res = await fetch(`${API_BASE}/api/sfx?folder=${encodeURIComponent(localFolder)}`);
      if (res.ok) {
        const data = await res.json();
        setScanResult(data.local_folder);
      }
    } catch {
      setScanResult({ count: 0, duplicates: [] });
    }
  };

  const proCategories = ['', 'whoosh', 'whoosh_impact', 'riser', 'sub_drop', 'cinematic_hit', 'granular', 'glitch', 'camera_shutter', 'click', 'pop', 'money'];

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <audio ref={audioRef} controls src={activeAudioUrl || undefined} className="hidden" />

      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Intelligent Sound Vault · 28 Studio DSP + {packCount > 0 ? `${packCount.toLocaleString()} Pro Pack Files` : 'Private Local Pack Ready'}
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">Studio Cinema SFX &amp; Pro Sound Pack Browser.</h1>
          <p className="text-sm text-slate-300 mt-2 max-w-2xl">
            Audition layered 48 kHz stereo MotionGuru DSP sounds or search your private local SFX vault (kept local in gitignored folders and ducked automatically to -14 LUFS).
          </p>
        </div>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Filter DSP categories..."
          className="h-10 px-3.5 rounded-xl bg-[#11131B] border border-white/15 text-xs text-white outline-none w-full md:w-64"
        />
      </div>

      {/* Pro Sound Pack Vault */}
      {packCount > 0 && (
        <section className="surface-graphite rounded-2xl p-6 space-y-4 border border-[#8B5CF6]/30">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2 text-sm font-semibold text-white">
                <Sparkles className="w-4 h-4 text-[#38BDF8]" /> Pro Creator Pack ({packCount.toLocaleString()} Indexed Audio Files)
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Whoosh Impacts, Risers, Granular UI, Sub Drops, Glitch &amp; Camera Shutters — streamed privately from local disk.
              </p>
            </div>
            <input
              value={packQuery}
              onChange={(e) => setPackQuery(e.target.value)}
              placeholder="Search pro pack (e.g. granular, whoosh impact, riser)..."
              className="h-10 px-3.5 rounded-xl bg-[#090A0F] border border-white/15 text-xs text-white outline-none w-full md:w-80"
            />
          </div>

          <div className="flex flex-wrap gap-1.5">
            {proCategories.map((cat) => (
              <button
                key={cat || 'all'}
                type="button"
                onClick={() => setPackCategory(cat)}
                className={`px-2.5 py-1 rounded-lg text-[11px] font-mono-tech border ${
                  packCategory === cat ? 'bg-[#38BDF8] border-[#38BDF8] text-[#090A0F] font-semibold' : 'bg-[#090A0F] border-white/10 text-slate-300'
                }`}
              >
                {cat || 'all_curated'}
              </button>
            ))}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 max-h-[360px] overflow-y-auto pr-1">
            {packItems.map((item) => (
              <div key={item.rel} className="rounded-xl bg-[#090A0F] border border-white/10 p-3 flex items-center justify-between gap-2">
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-white truncate" title={item.rel}>{item.name}</p>
                  <p className="text-[10px] font-mono-tech text-slate-400 truncate">
                    {item.tags.slice(0, 2).join(' · ')} {item.duration ? `· ${item.duration}s` : ''}
                  </p>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => playStream(`${API_BASE}${item.stream_url}`)}
                    className="h-7 px-2.5 rounded-lg bg-[#11131B] border border-white/15 text-[11px] text-[#38BDF8] hover:border-[#38BDF8] inline-flex items-center gap-1"
                  >
                    <Volume2 className="w-3 h-3" /> Play
                  </button>
                  <button
                    type="button"
                    onClick={() => addPackSfxToStudio(item)}
                    className="h-7 px-2 rounded-lg bg-[#8B5CF6]/20 border border-[#8B5CF6]/40 text-[11px] text-[#C4B5FD] hover:bg-[#8B5CF6] hover:text-white inline-flex items-center gap-1"
                    title="Add SFX to Studio timeline"
                  >
                    {addedRel === item.rel ? <Check className="w-3 h-3" /> : <Plus className="w-3 h-3" />}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <div className="flex flex-wrap gap-1.5">
        {groups.map((g) => (
          <button
            key={g}
            type="button"
            onClick={() => setGroupFilter(g)}
            className={`px-3 py-1.5 rounded-lg text-xs border ${
              groupFilter === g ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white' : 'bg-[#11131B] border-white/10 text-slate-300'
            }`}
          >
            {g}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {items.map((sfx) => {
          const isFav = favorites.some((f) => f.key === sfx.id);
          return (
            <div key={sfx.id} className="surface-graphite rounded-xl p-4 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono-tech uppercase text-[#38BDF8]">{sfx.group} · {sfx.duration}s</span>
                <button
                  type="button"
                  onClick={() => toggleFavorite({ key: sfx.id, kind: 'SFX', title: sfx.id, route: '/sound' })}
                  aria-label={`Favorite ${sfx.id}`}
                  className={isFav ? 'text-[#8B5CF6]' : 'text-slate-500 hover:text-white'}
                >
                  <Heart className="w-4 h-4" />
                </button>
              </div>
              <div>
                <h2 className="text-sm font-semibold text-white">{sfx.id}</h2>
                <p className="text-xs text-slate-400 mt-0.5">{sfx.desc}</p>
              </div>
              <div className="flex items-center gap-2 pt-1">
                <button
                  type="button"
                  onClick={() => playStream(`${API_BASE}/api/sfx/${sfx.id}.wav`, sfx.id)}
                  className="flex-1 h-8 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-white hover:border-[#38BDF8] inline-flex items-center justify-center gap-1"
                >
                  <Volume2 className="w-3.5 h-3.5 text-[#38BDF8]" /> Preview
                </button>
                <a
                  href={`${API_BASE}/api/sfx/${sfx.id}.wav`}
                  download={`${sfx.id}.wav`}
                  className="h-8 px-2.5 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-300 hover:text-white inline-flex items-center"
                >
                  <Download className="w-3.5 h-3.5" />
                </a>
              </div>
            </div>
          );
        })}
      </div>

      {/* Private Local Folder / Google Drive Connector */}
      <section className="surface-graphite rounded-2xl p-6 space-y-3">
        <div className="flex items-center gap-2 text-sm font-semibold text-white">
          <FolderOpen className="w-4 h-4 text-[#8B5CF6]" /> Scan Authorized Local SFX Folder (Google Drive Sync Fallback)
        </div>
        <p className="text-xs text-slate-400">
          Recursively discovers WAV/MP3 files, detects SHA-256 duplicates, computes RMS loudness, and keeps private packs strictly local.
        </p>
        <div className="flex flex-col sm:flex-row gap-2">
          <input
            value={localFolder}
            onChange={(e) => setLocalFolder(e.target.value)}
            placeholder="e.g. E:\MySoundVault\Whooshes"
            className="flex-1 h-10 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-white"
          />
          <button type="button" onClick={scanLocalSfx} className="h-10 px-4 rounded-lg bg-[#ECEEF4] text-[#090A0F] text-xs font-semibold">
            Scan Folder
          </button>
        </div>
        {scanResult && (
          <p className="text-xs font-mono-tech text-[#38BDF8]">
            Indexed {scanResult.count ?? 0} audio files · Duplicates detected: {scanResult.duplicates?.length ?? 0}
          </p>
        )}
      </section>
    </main>
  );
}
