'use client';

import React, { useState } from 'react';
import { FolderPlus, Folder } from 'lucide-react';
import { useStudioStore } from '@/lib/studio-store';

export default function CollectionsPage() {
  const { collections, createCollection, addToCollection } = useStudioStore();
  const [name, setName] = useState('');
  const [newItem, setNewItem] = useState('push_in');

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Folder-Based Asset Organization
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Collections</h1>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!name.trim()) return;
          createCollection(name.trim());
          setName('');
        }}
        className="flex gap-2 max-w-md"
      >
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="New collection folder name..."
          className="flex-1 h-10 px-3 rounded-xl bg-[#11131B] border border-white/15 text-xs text-white"
        />
        <button type="submit" className="h-10 px-4 rounded-xl bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1.5">
          <FolderPlus className="w-3.5 h-3.5" /> Create Folder
        </button>
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {collections.map((col) => (
          <div key={col.id} className="surface-graphite rounded-2xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-white flex items-center gap-2">
                <Folder className="w-4 h-4 text-[#8B5CF6]" /> {col.name}
              </h2>
              <span className="text-xs font-mono-tech text-slate-400">{col.items.length} items</span>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {col.items.map((it) => (
                <span key={it} className="px-2.5 py-1 rounded bg-[#090A0F] border border-white/10 text-xs font-mono-tech text-slate-300">
                  {it}
                </span>
              ))}
            </div>
            <div className="flex gap-2 pt-1">
              <select value={newItem} onChange={(e) => setNewItem(e.target.value)} className="h-8 px-2 rounded bg-[#090A0F] border border-white/15 text-xs text-white">
                <option value="push_in">Camera: push_in</option>
                <option value="RotatingGlobe">3D: RotatingGlobe</option>
                <option value="cinematic_hit">SFX: cinematic_hit</option>
                <option value="editorial">Caption: editorial</option>
              </select>
              <button
                type="button"
                onClick={() => addToCollection(col.id, newItem)}
                className="px-3 h-8 rounded bg-[#171A25] border border-white/15 text-xs text-slate-200"
              >
                + Add Item
              </button>
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}
