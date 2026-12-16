'use client';

import React from 'react';
import Link from 'next/link';
import { Heart, Trash2, ArrowUpRight } from 'lucide-react';
import { useStudioStore } from '@/lib/studio-store';

export default function FavoritesPage() {
  const { favorites, toggleFavorite } = useStudioStore();

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Saved Items Across Ecosystem
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Favorites ({favorites.length})</h1>
      </div>

      {favorites.length === 0 ? (
        <div className="surface-graphite rounded-2xl p-8 text-center space-y-3">
          <Heart className="w-6 h-6 text-slate-500 mx-auto" />
          <p className="text-sm text-slate-300">No favorites saved yet. Bookmark sounds, captions, or effects anywhere in MotionGuru.</p>
          <Link href="/sound" className="text-xs text-[#38BDF8] hover:underline">Browse Sound Vault →</Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {favorites.map((item) => (
            <div key={item.key} className="surface-graphite rounded-xl p-4 flex items-center justify-between gap-3">
              <div>
                <span className="text-[10px] font-mono-tech uppercase text-[#38BDF8] block">{item.kind}</span>
                <Link href={item.route} className="text-sm font-semibold text-white hover:underline inline-flex items-center gap-1">
                  {item.title} <ArrowUpRight className="w-3.5 h-3.5" />
                </Link>
              </div>
              <button
                type="button"
                onClick={() => toggleFavorite(item)}
                aria-label={`Remove ${item.title} from favorites`}
                className="p-2 rounded-lg bg-[#090A0F] border border-white/10 text-slate-400 hover:text-red-400"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}
    </main>
  );
}
