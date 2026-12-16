'use client';

import React, { useState } from 'react';
import { Download, CheckCircle2, Sparkles, Check } from 'lucide-react';
import {
  CAPTION_STYLES,
  SIGNATURE_CAPTION_PRESETS,
  SignatureCaptionPreset,
} from '@/lib/catalog';
import { useStudioStore } from '@/lib/studio-store';

function SignatureTypographyPreview({
  preset,
  lines,
  large = false,
}: {
  preset: SignatureCaptionPreset;
  lines: [string, string, string];
  large?: boolean;
}) {
  const [l1, l2, l3] = lines;
  const sm = large ? 'text-base' : 'text-[11px]';
  const md = large ? 'text-3xl' : 'text-xl';
  const xl = large ? 'text-4xl' : 'text-2xl';
  const scriptFont = '"Brush Script MT", "Segoe Script", Georgia, cursive';
  const condensedFont = 'Impact, "Arial Black", sans-serif';
  const serifFont = 'Georgia, "Times New Roman", serif';
  const handFont = '"Segoe Print", "Comic Sans MS", cursive';

  switch (preset.layout) {
    case 'dual_script':
      return (
        <div className="text-center leading-tight select-none">
          <div className={`${sm} font-medium text-slate-200`}>{l1}</div>
          <div
            style={{ fontFamily: scriptFont, color: preset.accent, textShadow: `0 0 18px ${preset.accent}88` }}
            className={`${xl} italic -rotate-3 -my-1`}
          >
            {l2}
          </div>
          {l3 && <div className={`${sm} font-medium text-slate-200 ml-10`}>{l3}</div>}
        </div>
      );
    case 'script_overlay':
      return (
        <div className="text-center leading-none select-none relative">
          <div
            style={{ fontFamily: scriptFont }}
            className={`${md} italic text-white/95 -mb-2 relative z-10 -rotate-6`}
          >
            {l1}
          </div>
          <div
            style={{ fontFamily: condensedFont, color: preset.accent }}
            className={`${large ? 'text-2xl' : 'text-sm'} tracking-tight uppercase font-black`}
          >
            {l2}
          </div>
        </div>
      );
    case 'red_signature':
      return (
        <div className="text-center leading-none select-none relative">
          <div
            style={{ fontFamily: condensedFont, color: preset.primary }}
            className={`${large ? 'text-3xl' : 'text-lg'} uppercase tracking-tight font-black`}
          >
            {l1}
          </div>
          <div
            style={{ fontFamily: scriptFont, color: preset.accent, textShadow: '0 4px 12px rgba(0,0,0,0.9)' }}
            className={`${large ? 'text-3xl' : 'text-lg'} italic -mt-3 -rotate-6`}
          >
            {l2}
          </div>
        </div>
      );
    case 'hand_wiggle':
    case 'hand_underline':
      return (
        <div className="text-center select-none space-y-1">
          <div style={{ fontFamily: handFont }} className={`${large ? 'text-xl' : 'text-xs'} text-white`}>
            {l1}{' '}
            <span
              style={{
                color: preset.layout === 'hand_underline' ? '#FFFFFF' : preset.accent,
                textDecoration: preset.layout === 'hand_underline' ? 'underline wavy ' + preset.accent : 'none',
                textUnderlineOffset: '5px',
              }}
              className="font-bold"
            >
              {l2}
            </span>{' '}
            {l3}
          </div>
        </div>
      );
    case 'mint_pop':
      return (
        <div className="text-center leading-none select-none">
          <div className={`${sm} font-bold text-white`}>{l1}</div>
          <div
            style={{ fontFamily: condensedFont, color: preset.accent, textShadow: `0 0 20px ${preset.accent}55` }}
            className={`${xl} font-black tracking-tight -my-0.5`}
          >
            {l2}
          </div>
          {l3 && <div className={`${sm} font-bold text-slate-100 text-right pr-2`}>{l3}</div>}
        </div>
      );
    case 'paper_tags':
      return (
        <div className="flex flex-wrap items-center justify-center gap-1 select-none">
          {[l1, l2, l3].filter(Boolean).map((tok, idx) => (
            <span
              key={`${tok}_${idx}`}
              style={{
                fontFamily: serifFont,
                backgroundColor: idx === 1 ? '#C2410C' : '#EA580C',
                transform: `rotate(${idx % 2 === 0 ? -3 : 2}deg)`,
              }}
              className="px-2 py-0.5 text-white font-bold text-xs shadow-md rounded-[2px]"
            >
              {tok}
            </span>
          ))}
        </div>
      );
    case 'kinetic_stack':
      return (
        <div style={{ fontFamily: condensedFont }} className="text-center leading-[0.88] uppercase select-none">
          <div className={`${large ? 'text-3xl' : 'text-xl'} text-white font-black`}>{l1}</div>
          <div className={`${large ? 'text-3xl' : 'text-xl'} font-black`} style={{ color: preset.accent }}>{l2}</div>
          {l3 && <div className={`${large ? 'text-2xl' : 'text-lg'} text-white font-black`}>{l3}</div>}
        </div>
      );
    case 'script_duo':
      return (
        <div className="text-center leading-[0.9] select-none">
          <div style={{ fontFamily: condensedFont, color: preset.primary }} className={`${xl} uppercase font-black`}>
            {l1}
          </div>
          <div
            style={{ fontFamily: scriptFont, color: preset.accent, textShadow: '0 4px 14px rgba(0,0,0,0.85)' }}
            className={`${xl} italic -mt-2 -rotate-6`}
          >
            {l2}
          </div>
        </div>
      );
    case 'ekdam':
      return (
        <div className="text-center leading-tight select-none">
          <div style={{ fontFamily: serifFont }} className="text-[10px] italic text-slate-300">{l1}</div>
          <div style={{ color: preset.accent }} className={`${large ? 'text-2xl' : 'text-base'} font-extrabold tracking-tight`}>{l2}</div>
          <div style={{ fontFamily: scriptFont }} className="text-xs text-slate-200 italic">{l3}</div>
        </div>
      );
    case 'zyada':
    case 'glow_caps':
      return (
        <div className="text-center uppercase select-none">
          <div className="text-[9px] tracking-[0.22em] text-slate-300 font-semibold">{l1}</div>
          <div
            style={{ color: preset.accent, textShadow: `0 0 18px ${preset.accent}aa` }}
            className={`${large ? 'text-xl' : 'text-xs'} font-black tracking-[0.12em]`}
          >
            {l2}
          </div>
        </div>
      );
    case 'ink_flow':
    case 'magazine':
      return (
        <div className="text-center leading-tight select-none">
          <div style={{ fontFamily: serifFont }} className="text-[10px] italic text-slate-300">{l1}</div>
          <div
            style={{
              fontFamily: preset.layout === 'ink_flow' ? scriptFont : 'Inter, sans-serif',
              color: preset.primary,
            }}
            className={`${large ? 'text-3xl' : 'text-lg'} font-extrabold tracking-wide`}
          >
            {l2}
          </div>
          {l3 && <div style={{ fontFamily: serifFont }} className="text-[10px] text-slate-300">{l3}</div>}
        </div>
      );
    default:
      return (
        <div className="text-center leading-tight select-none">
          <div className="text-sm font-medium text-white">{l1}</div>
          <div className="text-base font-bold" style={{ color: preset.accent }}>{l2}</div>
          <div className="text-sm text-slate-200">{l3}</div>
        </div>
      );
  }
}

export default function CaptionsPage() {
  const [sampleText, setSampleText] = useState('ChatGPT ippudu chaala evolve ayindi — తెలుగు & English!');
  const [activeStyleId, setActiveStyleId] = useState('script_duo');
  const [language, setLanguage] = useState('tinglish');
  const [safeZone, setSafeZone] = useState(true);
  const [appliedFlash, setAppliedFlash] = useState(false);
  const { project, setProject } = useStudioStore();

  const sigStyle = SIGNATURE_CAPTION_PRESETS.find((s) => s.id === activeStyleId);
  const stdStyle = CAPTION_STYLES.find((s) => s.id === activeStyleId) || CAPTION_STYLES[0];
  const styleName = sigStyle ? sigStyle.name : stdStyle.name;

  const words = sampleText.trim().split(/\s+/).filter(Boolean);
  const previewLines: [string, string, string] = [
    words[0] || 'AI',
    words[1] || 'evolve',
    words.slice(2, 4).join(' ') || '',
  ];
  const cps = Math.round((sampleText.length / Math.max(1.5, words.length * 0.42)) * 10) / 10;
  const readability = Math.max(40, Math.min(100, Math.round(100 - Math.max(0, cps - 18) * 3)));

  const applyToStudio = (targetId: string) => {
    setActiveStyleId(targetId);
    setProject({
      ...project,
      tracks: { ...project.tracks, captions: { ...project.tracks.captions, style: targetId, language } },
    });
    setAppliedFlash(true);
    setTimeout(() => setAppliedFlash(false), 1500);
  };

  const exportSubtitles = (fmt: 'srt' | 'vtt' | 'ass' | 'json') => {
    let body = '';
    if (fmt === 'srt') {
      body = `1\n00:00:00,000 --> 00:00:03,200\n${sampleText}\n`;
    } else if (fmt === 'vtt') {
      body = `WEBVTT\n\n1\n00:00:00.000 --> 00:00:03.200\n${sampleText}\n`;
    } else if (fmt === 'json') {
      body = JSON.stringify({ style: activeStyleId, language, readability, text: sampleText }, null, 2);
    } else {
      body = `[Script Info]\nTitle: MotionGuru Caption Lab (${styleName})\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[Events]\nDialogue: 0,0:00:00.00,0:00:03.20,MotionGuru,,0,0,0,,${sampleText}\n`;
    }
    const blob = new Blob([body], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `captions_${activeStyleId}.${fmt}`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  };

  return (
    <main className="max-w-[1440px] mx-auto px-4 sm:px-6 py-10 space-y-10">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <p className="text-xs font-mono-tech uppercase tracking-widest text-[#38BDF8] mb-2">
            Caption Studio · 16 Dual-Font Creator Lockups + 30 Core Styles · Telugu / Tinglish / Hinglish / English
          </p>
          <h1 className="text-3xl sm:text-4xl font-semibold text-white">Creator-grade mixed typography, animated word by word.</h1>
        </div>
        <div className="flex flex-wrap gap-2">
          {(['srt', 'vtt', 'ass', 'json'] as const).map((fmt) => (
            <button
              key={fmt}
              type="button"
              onClick={() => exportSubtitles(fmt)}
              className="px-3 py-2 rounded-lg bg-[#11131B] border border-white/15 text-xs font-mono-tech text-slate-200 hover:border-[#38BDF8] inline-flex items-center gap-1"
            >
              <Download className="w-3.5 h-3.5" /> .{fmt.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {/* Live Preview + Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 surface-graphite rounded-2xl p-5 space-y-4">
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Language Profile</label>
              <select value={language} onChange={(e) => setLanguage(e.target.value)} className="w-full h-9 px-2.5 rounded-lg bg-[#090A0F] border border-white/15 text-white">
                <option value="tinglish">Tinglish (Telugu + English)</option>
                <option value="te">Telugu (తెలుగు)</option>
                <option value="te-latn">Roman Telugu</option>
                <option value="en">English</option>
                <option value="hi">Hindi (हिन्दी)</option>
                <option value="hinglish">Hinglish</option>
                <option value="mixed">Mixed Speech</option>
              </select>
            </div>
            <div className="flex items-end">
              <button
                type="button"
                onClick={() => setSafeZone((v) => !v)}
                className="w-full h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-200"
              >
                Safe Zones: {safeZone ? 'ON' : 'OFF'}
              </button>
            </div>
          </div>

          <textarea
            rows={2}
            value={sampleText}
            onChange={(e) => setSampleText(e.target.value)}
            aria-label="Custom caption preview text"
            className="w-full p-3 rounded-xl bg-[#090A0F] border border-white/15 text-sm text-white outline-none focus:border-[#8B5CF6]"
          />

          <div
            style={{
              background: sigStyle
                ? `radial-gradient(circle at 50% 24%, ${sigStyle.glowColor}, #07080D 76%)`
                : 'linear-gradient(to bottom, #151826, #08090D)',
            }}
            className="relative h-72 rounded-xl border border-white/10 flex flex-col items-center justify-center p-6 overflow-hidden"
          >
            {safeZone && <div className="absolute inset-5 border border-dashed border-[#38BDF8]/30 rounded pointer-events-none" />}
            {stdStyle.id === 'behind_presenter' && !sigStyle && (
              <div className="absolute inset-0 flex items-center justify-center pointer-events-none opacity-45">
                <div className="w-20 h-20 rounded-full bg-slate-600" />
              </div>
            )}

            {sigStyle ? (
              <div className="space-y-4 w-full text-center relative z-10">
                <SignatureTypographyPreview preset={sigStyle} lines={previewLines} large />
                <div className="flex flex-wrap justify-center gap-1.5 text-xs text-slate-300/90 pt-2">
                  {words.map((w, i) => (
                    <span key={`${w}_${i}`} className="px-1.5 py-0.5 rounded bg-black/35">
                      {w}
                    </span>
                  ))}
                </div>
              </div>
            ) : (
              <div
                style={{
                  backgroundColor: stdStyle.boxBg || 'transparent',
                  fontFamily: stdStyle.font,
                  fontStyle: stdStyle.italic ? 'italic' : 'normal',
                  textTransform: stdStyle.uppercase ? 'uppercase' : 'none',
                }}
                className={`relative z-10 px-4 py-2 rounded-lg text-center ${stdStyle.stacked ? 'flex flex-col' : 'flex flex-wrap justify-center gap-1.5'}`}
              >
                {words.map((w, i) => (
                  <span
                    key={`${w}_${i}`}
                    style={{
                      color: i === Math.min(2, words.length - 1) ? stdStyle.accent : stdStyle.primary,
                      fontWeight: 800,
                      fontSize: stdStyle.id === 'oversized_masked' ? '26px' : '20px',
                      textShadow: `0 2px 6px ${stdStyle.outline}`,
                    }}
                  >
                    {w}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="flex items-center justify-between text-xs">
            <span className="text-emerald-400 inline-flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" /> Readability: {readability}/100 ({cps} chars/s)
            </span>
            <button
              type="button"
              onClick={() => applyToStudio(activeStyleId)}
              className="px-3.5 py-1.5 rounded-lg bg-[#8B5CF6] text-white font-semibold inline-flex items-center gap-1.5"
            >
              {appliedFlash ? <Check className="w-3.5 h-3.5" /> : null}
              {appliedFlash ? 'Applied!' : `Apply ${styleName} to Studio`}
            </button>
          </div>
        </div>

        {/* 16 Dual-Font 9:16 Showcase Cards */}
        <div className="lg:col-span-7 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-white inline-flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-[#34D399]" /> Hinglish &amp; Tinglish Dual-Font Lockups (Rendered in MP4)
            </h2>
            <span className="text-xs font-mono-tech text-slate-400">{SIGNATURE_CAPTION_PRESETS.length} presets</span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {SIGNATURE_CAPTION_PRESETS.map((preset) => {
              const isSelected = activeStyleId === preset.id;
              return (
                <button
                  key={preset.id}
                  type="button"
                  onClick={() => applyToStudio(preset.id)}
                  style={{
                    background: `radial-gradient(circle at 50% 22%, ${preset.glowColor}, #07080C 78%)`,
                  }}
                  className={`group rounded-2xl border p-3 text-left transition-all flex flex-col justify-between aspect-[9/13] ${
                    isSelected
                      ? 'border-[#34D399] ring-1 ring-[#34D399]/60'
                      : 'border-white/10 hover:border-white/30'
                  }`}
                >
                  {/* Top 3-segment story indicator bar */}
                  <div className="grid grid-cols-3 gap-1 w-full">
                    <span className="h-0.5 rounded-full bg-white/80" />
                    <span className="h-0.5 rounded-full bg-white/25" />
                    <span className="h-0.5 rounded-full bg-white/25" />
                  </div>

                  {/* Center Dual-Font Lockup */}
                  <div className="my-auto py-2 flex items-center justify-center">
                    <SignatureTypographyPreview preset={preset} lines={preset.sampleLines} />
                  </div>

                  {/* Bottom Name & Badge */}
                  <div>
                    <div className="text-xs font-semibold text-white group-hover:text-[#34D399] transition-colors">
                      {preset.name}
                    </div>
                    <span
                      className={`inline-block mt-0.5 text-[9px] font-mono-tech uppercase tracking-wider ${
                        preset.badge === 'POPULAR' ? 'text-emerald-400' : 'text-[#38BDF8]'
                      }`}
                    >
                      {preset.badge || 'NEW'}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* All 30 Core Caption Styles */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-white">Core 30 Multilingual Caption Presets (SRT / VTT / ASS / JSON)</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 lg:grid-cols-6 gap-2.5">
          {CAPTION_STYLES.map((st) => (
            <button
              key={st.id}
              type="button"
              onClick={() => setActiveStyleId(st.id)}
              className={`p-3 rounded-xl border text-left transition-colors ${
                activeStyleId === st.id
                  ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white'
                  : 'bg-[#11131B] border-white/10 text-slate-300 hover:border-white/25'
              }`}
            >
              <div className="flex items-center justify-between text-[10px] font-mono-tech text-slate-400 mb-1">
                <span>#{String(st.index).padStart(2, '0')}</span>
                <span style={{ color: st.accent }}>{st.font.split(',')[0]}</span>
              </div>
              <span className="text-xs font-semibold block">{st.name}</span>
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}
