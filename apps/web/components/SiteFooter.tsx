import React from 'react';
import Link from 'next/link';

export function SiteFooter() {
  return (
    <footer className="border-t border-white/10 bg-[#08090D] py-10 px-4 sm:px-6 text-xs text-slate-400">
      <div className="max-w-[1440px] mx-auto grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="space-y-2">
          <p className="text-sm font-semibold text-[#ECEEF4]">MotionGuru AI by Chaituverse</p>
          <p className="text-slate-400 leading-relaxed">
            Imagine it. Direct it. Render it. Local-first open AI video editing ecosystem built for creators and developers.
          </p>
          <p className="font-mono-tech text-[11px] text-slate-500">MIT License · Copyright (c) 2026 Chaituverse</p>
        </div>
        <div className="space-y-1.5">
          <p className="text-[#ECEEF4] font-medium mb-2">Studio & Tools</p>
          <Link href="/studio" className="block hover:text-white">AI Editing Studio</Link>
          <Link href="/decode" className="block hover:text-white">Reference Decoder (VIDEO.md)</Link>
          <Link href="/captions" className="block hover:text-white">Caption Lab (30 Styles)</Link>
          <Link href="/sound" className="block hover:text-white">Sound Vault (28 SFX)</Link>
        </div>
        <div className="space-y-1.5">
          <p className="text-[#ECEEF4] font-medium mb-2">Libraries</p>
          <Link href="/motion" className="block hover:text-white">Motion Library</Link>
          <Link href="/camera" className="block hover:text-white">Cinematic Camera Lab</Link>
          <Link href="/3d" className="block hover:text-white">Three.js 3D Library</Link>
          <Link href="/transitions" className="block hover:text-white">Transition Library</Link>
        </div>
        <div className="space-y-1.5">
          <p className="text-[#ECEEF4] font-medium mb-2">Ecosystem</p>
          <Link href="/brand-kit" className="block hover:text-white">Brand Kit Memory</Link>
          <Link href="/github" className="block hover:text-white">GitHub Hub & License Audit</Link>
          <Link href="/docs" className="block hover:text-white">Documentation & CLI</Link>
          <Link href="/settings" className="block hover:text-white">Hardware & Settings</Link>
        </div>
      </div>
    </footer>
  );
}
