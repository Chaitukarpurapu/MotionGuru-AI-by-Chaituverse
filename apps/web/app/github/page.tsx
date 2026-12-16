import React from 'react';
import { REPO_AUDITS } from '@/lib/catalog';

export default function GithubHubPage() {
  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-8">
      <div>
        <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
          Open-Source Research &amp; License Audit (Verified 2026-12-14)
        </p>
        <h1 className="text-3xl sm:text-4xl font-semibold text-white">Audited Repositories &amp; Free Alternative Finder.</h1>
        <p className="text-sm text-slate-300 mt-2 max-w-2xl">
          Every repository evaluated for MotionGuru AI is tracked with exact SPDX license, commercial usage rules, CPU compatibility, and free alternatives.
        </p>
      </div>

      <div className="surface-graphite rounded-2xl overflow-x-auto">
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="border-b border-white/10 text-slate-400 font-mono-tech">
              <th className="p-3.5">Repository</th>
              <th className="p-3.5">Category</th>
              <th className="p-3.5">License</th>
              <th className="p-3.5">Commercial Use</th>
              <th className="p-3.5">CPU</th>
              <th className="p-3.5">Role / Free Alternative To</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {REPO_AUDITS.map((r) => (
              <tr key={r.repo} className="hover:bg-white/[0.02]">
                <td className="p-3.5 font-mono-tech text-[#38BDF8]">{r.repo}</td>
                <td className="p-3.5 text-slate-300">{r.category}</td>
                <td className="p-3.5 text-slate-200">{r.license}</td>
                <td className="p-3.5 text-emerald-400">{r.commercial}</td>
                <td className="p-3.5">{r.cpuFriendly ? 'Yes' : 'GPU Recommended'}</td>
                <td className="p-3.5 text-slate-300">{r.role} · <span className="text-slate-400">Replaces: {r.freeAlternativeTo}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}
