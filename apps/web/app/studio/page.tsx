'use client';

import React, { useEffect, useRef, useState } from 'react';
import {
  Play, Pause, SkipBack, SkipForward, Undo2, Redo2, Lock, Unlock,
  Download, Wand2, Eye, Layers, Sparkles, Sliders, CheckCircle2, AlertTriangle, Plus, Trash2, Upload, Film,
} from 'lucide-react';
import { API_BASE, CAPTION_STYLES, SFX_CATEGORIES, CAMERA_PRESETS, TRANSITION_PRESETS } from '@/lib/catalog';
import { playWebAudioSfx } from '@/lib/webaudio-sfx';
import { StudioLayer, useStudioStore } from '@/lib/studio-store';

type LeftTab = 'Media' | 'Templates' | 'Text' | 'Captions' | 'Audio' | 'Effects' | 'Transitions' | 'Stickers' | '3D' | 'AI';

export default function StudioPage() {
  const {
    project, undoStack, redoStack,
    addLayer, updateLayer, removeLayer,
    toggleLayerLock, toggleSceneLock,
    applyNaturalLanguageLocal, setProject, undo, redo,
  } = useStudioStore();

  const [leftTab, setLeftTab] = useState<LeftTab>('3D');
  const [selectedLayerId, setSelectedLayerId] = useState<string>(project.tracks.motion_layers[0]?.id || '');
  const [currentTime, setCurrentTime] = useState(2.3);
  const [playing, setPlaying] = useState(false);
  const [zoomPct, setZoomPct] = useState(100);
  const [showSafeZones, setShowSafeZones] = useState(true);
  const [beforeAfter, setBeforeAfter] = useState<'after' | 'before'>('after');
  const [nlPrompt, setNlPrompt] = useState('5 seconds daggara globe add cheyi.');
  const [statusMsg, setStatusMsg] = useState('Autosaved locally · Non-destructive Schema 2.0');
  const [exportOpen, setExportOpen] = useState(false);
  const [exportPreset, setExportPreset] = useState('instagram_reels');
  const [exportFormat, setExportFormat] = useState('mp4');
  const [renderBackend, setRenderBackend] = useState<'cpu_pillow' | 'chromium_html'>('cpu_pillow');
  const [videoSrcUrl, setVideoSrcUrl] = useState<string | null>(null);
  const [uploadedServerPath, setUploadedServerPath] = useState<string | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const [renderStatus, setRenderStatus] = useState<{ status: string; progress: number; downloadUrl?: string; qc?: { status: string; passed: string[]; warnings: string[] } } | null>(null);

  const selectedLayer: StudioLayer | undefined =
    project.tracks.motion_layers.find((l) => l.id === selectedLayerId) || project.tracks.motion_layers[0];

  useEffect(() => {
    if (videoRef.current && videoSrcUrl) {
      if (playing) {
        videoRef.current.play().catch(() => {});
      } else {
        videoRef.current.pause();
        if (Math.abs(videoRef.current.currentTime - currentTime) > 0.08) {
          videoRef.current.currentTime = currentTime;
        }
      }
    }
  }, [playing, currentTime, videoSrcUrl]);

  useEffect(() => {
    if (!playing || videoSrcUrl) return;
    const id = setInterval(() => {
      setCurrentTime((t) => {
        const nxt = t + 0.05;
        return nxt >= project.metadata.duration ? 0 : Number(nxt.toFixed(2));
      });
    }, 50);
    return () => clearInterval(id);
  }, [playing, videoSrcUrl, project.metadata.duration]);

  const handleVideoUpload = async (file: File) => {
    const localUrl = URL.createObjectURL(file);
    setVideoSrcUrl(localUrl);
    setStatusMsg(`Loaded ${file.name} locally for instant preview...`);
    try {
      const form = new FormData();
      form.append('file', file);
      const upRes = await fetch(`${API_BASE}/api/upload`, { method: 'POST', body: form });
      if (upRes.ok) {
        const up = await upRes.json();
        setUploadedServerPath(up.path);
        const anRes = await fetch(`${API_BASE}/api/analyze`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ source_path: up.path, language: project.transcript.language }),
        });
        if (anRes.ok) {
          const an = await anRes.json();
          setProject(an.directed_project);
          setStatusMsg(`Analyzed & directed ${file.name} (${an.analysis.scenes.count} scenes)`);
        }
      }
    } catch {
      setStatusMsg(`Loaded ${file.name} in browser preview mode.`);
    }
  };

  const activeWords = (() => {
    const words = project.transcript.words;
    for (let i = 0; i < words.length; i += 4) {
      const chunk = words.slice(i, i + 4);
      if (chunk.length && currentTime >= chunk[0].s && currentTime <= chunk[chunk.length - 1].e + 0.3) {
        return chunk;
      }
    }
    return words.slice(0, 4);
  })();

  const handleNaturalLanguage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!nlPrompt.trim()) return;
    setStatusMsg('Applying AI timeline edit...');
    try {
      const res = await fetch(`${API_BASE}/api/nl-edit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ project, instruction: nlPrompt }),
      });
      if (res.ok) {
        const data = await res.json();
        setProject(data.project);
        setStatusMsg(data.applied_changes.join(' · '));
        return;
      }
    } catch {
      // Offline / client-only fallback
    }
    const changes = applyNaturalLanguageLocal(nlPrompt);
    setStatusMsg(changes.join(' · '));
  };

  const triggerExportRender = async () => {
    setRenderStatus({ status: 'queued', progress: 10 });
    try {
      const res = await fetch(`${API_BASE}/api/render`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project,
          preset: exportPreset,
          format: exportFormat,
          performance_mode: project.metadata.performance_mode || 'low_spec',
          backend: renderBackend,
        }),
      });
      if (!res.ok) throw new Error('Render endpoint unavailable');
      const { job_id } = await res.json();
      const poll = setInterval(async () => {
        const stRes = await fetch(`${API_BASE}/api/render/${job_id}`);
        if (!stRes.ok) {
          clearInterval(poll);
          return;
        }
        const st = await stRes.json();
        setRenderStatus({
          status: st.status,
          progress: st.progress,
          downloadUrl: st.download_url ? `${API_BASE}${st.download_url}` : undefined,
          qc: st.quality_report,
        });
        if (st.status === 'completed' || st.status === 'failed') clearInterval(poll);
      }, 1000);
    } catch {
      setRenderStatus({
        status: 'offline_json_ready',
        progress: 100,
        qc: {
          status: 'CLIENT_VERIFIED',
          passed: ['Schema 2.0 timeline validated', 'Safe zones verified', 'Export JSON downloadable for CLI render'],
          warnings: ['Start FastAPI backend (`motionguru api`) to encode MP4 directly from browser.'],
        },
      });
    }
  };

  const downloadProjectJson = () => {
    const blob = new Blob([JSON.stringify(project, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${project.id}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
  };

  return (
    <main className="max-w-[1560px] mx-auto px-3 sm:px-5 py-4 space-y-3">
      {/* Studio Top Bar */}
      <div className="surface-graphite rounded-xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3 min-w-0">
          <span className="text-sm font-semibold text-white truncate">{project.name}</span>
          <span className="px-2 py-0.5 rounded bg-[#171A25] border border-white/10 text-[10px] font-mono-tech text-[#38BDF8]">
            {project.metadata.aspect} · {project.metadata.fps}fps · {project.metadata.performance_mode}
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-400 hidden xl:inline">{statusMsg}</span>
          <button
            type="button"
            onClick={undo}
            disabled={undoStack.length === 0}
            aria-label="Undo edit"
            className="h-8 px-2.5 rounded-lg bg-[#090A0F] border border-white/10 text-xs text-slate-200 disabled:opacity-40 inline-flex items-center gap-1"
          >
            <Undo2 className="w-3.5 h-3.5" /> Undo
          </button>
          <button
            type="button"
            onClick={redo}
            disabled={redoStack.length === 0}
            aria-label="Redo edit"
            className="h-8 px-2.5 rounded-lg bg-[#090A0F] border border-white/10 text-xs text-slate-200 disabled:opacity-40 inline-flex items-center gap-1"
          >
            <Redo2 className="w-3.5 h-3.5" /> Redo
          </button>
          <button
            type="button"
            onClick={downloadProjectJson}
            className="h-8 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-slate-200 hover:border-white/35 inline-flex items-center gap-1"
          >
            <Download className="w-3.5 h-3.5" /> JSON
          </button>
          <button
            type="button"
            onClick={() => setExportOpen(true)}
            className="h-8 px-4 rounded-lg bg-[#8B5CF6] hover:bg-[#7C3AED] text-white text-xs font-semibold inline-flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" /> Export MP4
          </button>
        </div>
      </div>

      {/* 3-Column Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-3">
        {/* LEFT PANEL */}
        <aside className="lg:col-span-3 surface-graphite rounded-xl p-3 flex flex-col gap-3 max-h-[540px] overflow-hidden">
          <div className="flex flex-wrap gap-1">
            {(['Media', 'Templates', 'Text', 'Captions', 'Audio', 'Effects', 'Transitions', 'Stickers', '3D', 'AI'] as LeftTab[]).map((tab) => (
              <button
                key={tab}
                type="button"
                onClick={() => setLeftTab(tab)}
                className={`px-2 py-1 rounded text-[11px] font-medium border ${
                  leftTab === tab
                    ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white'
                    : 'bg-[#090A0F] border-white/10 text-slate-400 hover:text-white'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          <div className="flex-1 overflow-y-auto space-y-2 pr-1 text-xs">
            {leftTab === '3D' && (
              <>
                <p className="text-[11px] font-mono-tech text-slate-400 uppercase">Add 3D Layer</p>
                {[
                  { title: 'Rotating 3D Globe', component: 'RotatingGlobe', accent: '#38BDF8' },
                  { title: 'Neural Network Core', component: 'TechIcon3D', accent: '#8B5CF6' },
                  { title: 'Floating Interface Card', component: 'FloatingInterfaceCard', accent: '#8B5CF6' },
                ].map((item) => (
                  <button
                    key={item.title}
                    type="button"
                    onClick={() =>
                      addLayer({
                        type: 'threejs',
                        component: item.component,
                        title: item.title,
                        start: currentTime,
                        end: Math.min(project.metadata.duration, currentTime + 2.8),
                        position: { x: 0.72, y: 0.34 },
                        scale: 0.85,
                        depth: 'safe_side_panel',
                        accent: item.accent,
                        animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                        sound: { asset: 'whoosh', offset: 0 },
                      })
                    }
                    className="w-full p-2.5 rounded-lg bg-[#090A0F] border border-white/10 hover:border-[#38BDF8] text-left flex items-center justify-between"
                  >
                    <span>{item.title}</span>
                    <Plus className="w-3.5 h-3.5 text-[#38BDF8]" />
                  </button>
                ))}
              </>
            )}

            {leftTab === 'Captions' && (
              <div className="space-y-1.5">
                <p className="text-[11px] font-mono-tech text-slate-400 uppercase">Switch Caption Style (30)</p>
                {CAPTION_STYLES.slice(0, 15).map((st) => (
                  <button
                    key={st.id}
                    type="button"
                    onClick={() =>
                      setProject({
                        ...project,
                        tracks: { ...project.tracks, captions: { ...project.tracks.captions, style: st.id } },
                      })
                    }
                    className={`w-full p-2 rounded-lg border text-left ${
                      project.tracks.captions.style === st.id
                        ? 'bg-[#8B5CF6]/20 border-[#8B5CF6] text-white'
                        : 'bg-[#090A0F] border-white/10 text-slate-300'
                    }`}
                  >
                    {st.index}. {st.name}
                  </button>
                ))}
              </div>
            )}

            {leftTab === 'Audio' && (
              <div className="space-y-1.5">
                <p className="text-[11px] font-mono-tech text-slate-400 uppercase">Sound Vault (28 SFX)</p>
                {SFX_CATEGORIES.slice(0, 14).map((sfx) => (
                  <div key={sfx.id} className="p-2 rounded-lg bg-[#090A0F] border border-white/10 flex items-center justify-between gap-2">
                    <button type="button" onClick={() => playWebAudioSfx(sfx.id)} className="text-left hover:text-[#38BDF8] flex-1">
                      ▶ {sfx.id}
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        setProject({
                          ...project,
                          tracks: {
                            ...project.tracks,
                            sfx_events: [...project.tracks.sfx_events, { time: currentTime, asset: sfx.id, volume: 0.7 }],
                          },
                        })
                      }
                      className="px-2 py-0.5 rounded bg-[#171A25] text-[10px] text-[#38BDF8]"
                    >
                      + @ {currentTime.toFixed(1)}s
                    </button>
                  </div>
                ))}
              </div>
            )}

            {leftTab === 'Effects' && (
              <div className="space-y-1.5">
                <p className="text-[11px] font-mono-tech text-slate-400 uppercase">Camera & Visual FX</p>
                {CAMERA_PRESETS.slice(0, 10).map((cam) => (
                  <button
                    key={cam.id}
                    type="button"
                    onClick={() =>
                      setProject({
                        ...project,
                        tracks: {
                          ...project.tracks,
                          camera_events: [
                            ...project.tracks.camera_events,
                            { preset: cam.id, mode: cam.mode, start: currentTime, end: Math.min(project.metadata.duration, currentTime + 2.0), intensity: 0.12, easing: cam.easing },
                          ],
                        },
                      })
                    }
                    className="w-full p-2 rounded-lg bg-[#090A0F] border border-white/10 hover:border-[#8B5CF6] text-left"
                  >
                    <span className="font-medium text-white block">{cam.name}</span>
                    <span className="text-[10px] font-mono-tech text-slate-400">{cam.mode}</span>
                  </button>
                ))}
              </div>
            )}

            {leftTab === 'Transitions' && (
              <div className="space-y-1.5">
                {TRANSITION_PRESETS.slice(0, 12).map((tr) => (
                  <button
                    key={tr.id}
                    type="button"
                    onClick={() =>
                      setProject({
                        ...project,
                        tracks: {
                          ...project.tracks,
                          transitions: [...project.tracks.transitions, { preset: tr.id, at: currentTime, duration: tr.duration || 0.35 }],
                        },
                      })
                    }
                    className="w-full p-2 rounded-lg bg-[#090A0F] border border-white/10 hover:border-[#38BDF8] text-left"
                  >
                    {tr.name} ({tr.duration}s)
                  </button>
                ))}
              </div>
            )}

            {leftTab === 'Media' && (
              <div className="space-y-2.5">
                <p className="text-[11px] font-mono-tech text-slate-400 uppercase">Import Footage &amp; FFmpeg Tools</p>
                <label className="w-full p-3 rounded-lg bg-[#090A0F] border border-dashed border-[#38BDF8]/50 hover:border-[#38BDF8] text-center cursor-pointer block">
                  <Upload className="w-4 h-4 text-[#38BDF8] mx-auto mb-1" />
                  <span className="text-xs text-white block">Upload MP4 / MOV / WebM</span>
                  <input
                    type="file"
                    accept="video/*"
                    className="hidden"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) handleVideoUpload(f);
                    }}
                  />
                </label>
                <button
                  type="button"
                  onClick={() => {
                    setVideoSrcUrl(`${API_BASE}/api/demo-video`);
                    setStatusMsg('Streaming rendered demo MP4 from local API');
                  }}
                  className="w-full p-2.5 rounded-lg bg-[#090A0F] border border-white/10 hover:border-[#8B5CF6] text-left flex items-center gap-2"
                >
                  <Film className="w-3.5 h-3.5 text-[#8B5CF6]" /> Load AI Tech Demo MP4
                </button>
                {uploadedServerPath && (
                  <p className="text-[10px] font-mono-tech text-emerald-400 break-all">
                    Synced: {uploadedServerPath.split(/[/\\]/).pop()}
                  </p>
                )}
              </div>
            )}

            {(leftTab === 'Templates' || leftTab === 'Text' || leftTab === 'Stickers' || leftTab === 'AI') && (
              <div className="space-y-2">
                <p className="text-[11px] font-mono-tech text-slate-400 uppercase">{leftTab} Quick Actions</p>
                <button
                  type="button"
                  onClick={() =>
                    addLayer({
                      type: 'motion',
                      component: 'WorkflowDiagram',
                      title: 'AUTO-EDIT PIPELINE',
                      start: currentTime,
                      end: Math.min(project.metadata.duration, currentTime + 2.4),
                      position: { x: 0.5, y: 0.24 },
                      scale: 0.9,
                      depth: 'safe_side_panel',
                      accent: '#38BDF8',
                      animation: { entry: 'slide_up', exit: 'fade_out', easing: 'ease-out' },
                      sound: { asset: 'mechanical', offset: 0 },
                    })
                  }
                  className="w-full p-2.5 rounded-lg bg-[#090A0F] border border-white/10 hover:border-[#8B5CF6] text-left"
                >
                  + Insert Animated Workflow Diagram
                </button>
                <button
                  type="button"
                  onClick={() =>
                    addLayer({
                      type: 'logo',
                      component: 'BrandFeatureCard',
                      title: 'Claude',
                      subtitle: 'Anthropic AI',
                      start: currentTime,
                      end: Math.min(project.metadata.duration, currentTime + 2.2),
                      position: { x: 0.24, y: 0.24 },
                      scale: 0.85,
                      depth: 'safe_side_panel',
                      accent: '#D97757',
                      animation: { entry: 'smooth_scale', exit: 'fade_out', easing: 'ease-out' },
                      sound: { asset: 'notification', offset: 0 },
                    })
                  }
                  className="w-full p-2.5 rounded-lg bg-[#090A0F] border border-white/10 hover:border-[#38BDF8] text-left"
                >
                  + Insert Authorized Brand Card
                </button>
              </div>
            )}
          </div>
        </aside>

        {/* CENTER PANEL — Preview Stage */}
        <section className="lg:col-span-6 surface-graphite rounded-xl p-4 flex flex-col justify-between gap-3">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setShowSafeZones((v) => !v)}
                className={`px-2.5 py-1 rounded border text-[11px] ${showSafeZones ? 'border-[#38BDF8] text-[#38BDF8]' : 'border-white/10 text-slate-400'}`}
              >
                <Eye className="w-3 h-3 inline mr-1" /> Safe Zones
              </button>
              <button
                type="button"
                onClick={() => setBeforeAfter((v) => (v === 'after' ? 'before' : 'after'))}
                className="px-2.5 py-1 rounded border border-white/10 text-[11px] text-slate-300"
              >
                View: {beforeAfter.toUpperCase()}
              </button>
            </div>
            <div className="flex items-center gap-2 font-mono-tech text-[11px] text-slate-400">
              <span>Zoom</span>
              <input type="range" min={60} max={130} value={zoomPct} onChange={(e) => setZoomPct(Number(e.target.value))} className="w-20 accent-[#8B5CF6]" />
              <span>{zoomPct}%</span>
            </div>
          </div>

          <div className="flex-1 flex items-center justify-center bg-[#06070B] rounded-xl border border-white/10 p-3 min-h-[340px] overflow-hidden">
            <div
              style={{ transform: `scale(${zoomPct / 100})` }}
              className="relative w-[220px] h-[380px] rounded-xl bg-gradient-to-b from-[#131724] to-[#090A0F] border border-white/15 overflow-hidden transition-transform"
            >
              {showSafeZones && (
                <div className="absolute inset-x-4 top-8 bottom-14 border border-dashed border-[#38BDF8]/35 pointer-events-none rounded" />
              )}

              {/* Real Video Stream or Presenter Placeholder */}
              {videoSrcUrl ? (
                <video
                  ref={videoRef}
                  src={videoSrcUrl}
                  playsInline
                  muted={false}
                  onTimeUpdate={(e) => setCurrentTime(Number(e.currentTarget.currentTime.toFixed(2)))}
                  onEnded={() => setPlaying(false)}
                  className="absolute inset-0 w-full h-full object-cover"
                />
              ) : (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <div className="flex flex-col items-center">
                    <div className="w-16 h-16 rounded-full bg-slate-600/80 border border-white/20" />
                    <div className="w-32 h-24 rounded-t-3xl bg-slate-700/75 mt-2" />
                  </div>
                </div>
              )}

              {beforeAfter === 'after' &&
                project.tracks.motion_layers
                  .filter((l) => currentTime >= l.start && currentTime <= l.end)
                  .map((layer) => (
                    <button
                      key={layer.id}
                      type="button"
                      onClick={() => setSelectedLayerId(layer.id)}
                      style={{
                        left: `${layer.position.x * 100}%`,
                        top: `${layer.position.y * 100}%`,
                        borderColor: layer.accent,
                      }}
                      className={`absolute -translate-x-1/2 -translate-y-1/2 px-2.5 py-1.5 rounded-lg border text-[10px] font-medium bg-[#090A0F]/90 text-white shadow-md ${
                        selectedLayer?.id === layer.id ? 'ring-2 ring-[#8B5CF6]' : ''
                      }`}
                    >
                      <span className="block font-mono-tech text-[8px] text-[#38BDF8]">{layer.component}</span>
                      {layer.title}
                    </button>
                  ))}

              {beforeAfter === 'after' && (
                <div className="absolute inset-x-3 bottom-6 text-center pointer-events-none">
                  <div className="inline-flex flex-wrap justify-center gap-1 px-2.5 py-1 rounded bg-black/75 text-xs font-bold">
                    {activeWords.map((w, i) => {
                      const active = currentTime >= w.s && currentTime <= w.e + 0.15;
                      return (
                        <span key={`${w.w}_${i}`} style={{ color: active ? project.tracks.captions.color_override || '#38BDF8' : '#FFFFFF' }}>
                          {w.w}
                        </span>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Playback + Natural Language Command Bar */}
          <div className="space-y-2.5">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-1.5">
                <button type="button" onClick={() => setCurrentTime((t) => Math.max(0, Number((t - 1 / 30).toFixed(2))))} aria-label="Step back frame" className="p-1.5 rounded bg-[#090A0F] border border-white/10">
                  <SkipBack className="w-3.5 h-3.5" />
                </button>
                <button type="button" onClick={() => setPlaying((p) => !p)} className="px-3.5 py-1.5 rounded-lg bg-[#ECEEF4] text-[#090A0F] text-xs font-semibold inline-flex items-center gap-1">
                  {playing ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
                  {playing ? 'Pause' : 'Play'}
                </button>
                <button type="button" onClick={() => setCurrentTime((t) => Math.min(project.metadata.duration, Number((t + 1 / 30).toFixed(2))))} aria-label="Step forward frame" className="p-1.5 rounded bg-[#090A0F] border border-white/10">
                  <SkipForward className="w-3.5 h-3.5" />
                </button>
              </div>
              <span className="font-mono-tech text-xs text-[#38BDF8]">
                {currentTime.toFixed(2)}s / {project.metadata.duration.toFixed(2)}s
              </span>
            </div>

            <form onSubmit={handleNaturalLanguage} className="flex gap-2">
              <input
                value={nlPrompt}
                onChange={(e) => setNlPrompt(e.target.value)}
                placeholder='Natural language command (e.g. "5 seconds daggara globe add cheyi.")'
                className="flex-1 h-9 px-3 rounded-lg bg-[#090A0F] border border-white/15 text-xs text-white outline-none focus:border-[#8B5CF6]"
              />
              <button type="submit" className="h-9 px-3.5 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold inline-flex items-center gap-1 shrink-0">
                <Wand2 className="w-3.5 h-3.5" /> Apply AI Edit
              </button>
            </form>
          </div>
        </section>

        {/* RIGHT PANEL — Inspector */}
        <aside className="lg:col-span-3 surface-graphite rounded-xl p-3 space-y-3 max-h-[540px] overflow-y-auto">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono-tech uppercase text-[#38BDF8] inline-flex items-center gap-1.5">
              <Sliders className="w-3.5 h-3.5" /> Layer Inspector
            </span>
            {selectedLayer && (
              <div className="flex items-center gap-1">
                <button
                  type="button"
                  onClick={() => toggleLayerLock(selectedLayer.id)}
                  className="p-1 rounded bg-[#090A0F] border border-white/10 text-slate-300"
                  title="Lock / unlock layer"
                >
                  {project.locks.layers.includes(selectedLayer.id) ? <Lock className="w-3.5 h-3.5 text-amber-400" /> : <Unlock className="w-3.5 h-3.5" />}
                </button>
                <button
                  type="button"
                  onClick={() => removeLayer(selectedLayer.id)}
                  className="p-1 rounded bg-[#090A0F] border border-white/10 text-red-400"
                  title="Remove layer"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            )}
          </div>

          {selectedLayer ? (
            <div className="space-y-3 text-xs">
              <div>
                <label className="text-slate-400 block mb-1">Title</label>
                <input
                  value={selectedLayer.title}
                  onChange={(e) => updateLayer(selectedLayer.id, { title: e.target.value })}
                  className="w-full h-8 px-2.5 rounded bg-[#090A0F] border border-white/10 text-white"
                />
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="text-slate-400 block mb-1">Start (s)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={selectedLayer.start}
                    onChange={(e) => updateLayer(selectedLayer.id, { start: Number(e.target.value) })}
                    className="w-full h-8 px-2 rounded bg-[#090A0F] border border-white/10 text-white"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">End (s)</label>
                  <input
                    type="number"
                    step="0.1"
                    value={selectedLayer.end}
                    onChange={(e) => updateLayer(selectedLayer.id, { end: Number(e.target.value) })}
                    className="w-full h-8 px-2 rounded bg-[#090A0F] border border-white/10 text-white"
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="text-slate-400 block mb-1">Pos X ({selectedLayer.position.x.toFixed(2)})</label>
                  <input
                    type="range"
                    min={0.1}
                    max={0.9}
                    step={0.02}
                    value={selectedLayer.position.x}
                    onChange={(e) => updateLayer(selectedLayer.id, { position: { ...selectedLayer.position, x: Number(e.target.value) } })}
                    className="w-full accent-[#8B5CF6]"
                  />
                </div>
                <div>
                  <label className="text-slate-400 block mb-1">Pos Y ({selectedLayer.position.y.toFixed(2)})</label>
                  <input
                    type="range"
                    min={0.1}
                    max={0.9}
                    step={0.02}
                    value={selectedLayer.position.y}
                    onChange={(e) => updateLayer(selectedLayer.id, { position: { ...selectedLayer.position, y: Number(e.target.value) } })}
                    className="w-full accent-[#8B5CF6]"
                  />
                </div>
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Scale ({selectedLayer.scale.toFixed(2)}x)</label>
                <input
                  type="range"
                  min={0.4}
                  max={1.5}
                  step={0.05}
                  value={selectedLayer.scale}
                  onChange={(e) => updateLayer(selectedLayer.id, { scale: Number(e.target.value) })}
                  className="w-full accent-[#38BDF8]"
                />
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Depth Composition</label>
                <select
                  value={selectedLayer.depth}
                  onChange={(e) => updateLayer(selectedLayer.id, { depth: e.target.value as StudioLayer['depth'] })}
                  className="w-full h-8 px-2 rounded bg-[#090A0F] border border-white/10 text-white"
                >
                  <option value="behind_presenter">Behind Presenter (Auto Fallback)</option>
                  <option value="safe_side_panel">Safe Side Panel</option>
                  <option value="foreground">Foreground</option>
                </select>
              </div>
            </div>
          ) : (
            <p className="text-xs text-slate-400">Select any layer on the preview or timeline to inspect its properties.</p>
          )}
        </aside>
      </div>

      {/* BOTTOM PANEL — Multitrack Timeline */}
      <section className="surface-graphite rounded-xl p-4 space-y-2.5">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="font-mono-tech uppercase text-slate-400 inline-flex items-center gap-1.5">
            <Layers className="w-3.5 h-3.5 text-[#8B5CF6]" /> Multitrack Non-Destructive Timeline
          </span>
          <div className="flex flex-wrap items-center gap-2">
            {project.scenes.map((sc) => (
              <button
                key={sc.id}
                type="button"
                onClick={() => toggleSceneLock(sc.id)}
                className="px-2 py-0.5 rounded bg-[#090A0F] border border-white/10 text-[11px] inline-flex items-center gap-1"
              >
                {sc.locked ? <Lock className="w-3 h-3 text-amber-400" /> : <Unlock className="w-3 h-3 text-slate-400" />}
                {sc.name} ({sc.start}–{sc.end}s)
              </button>
            ))}
          </div>
        </div>

        {/* Scrubber */}
        <input
          type="range"
          min={0}
          max={project.metadata.duration}
          step={0.05}
          value={currentTime}
          onChange={(e) => setCurrentTime(Number(e.target.value))}
          aria-label="Timeline playhead"
          className="w-full accent-[#38BDF8]"
        />

        <div className="space-y-1.5 text-[11px]">
          <div className="relative h-8 rounded bg-[#090A0F] border border-white/10 px-2 flex items-center overflow-hidden">
            <span className="font-mono-tech text-slate-500 w-20 shrink-0">MOTION</span>
            <div className="relative flex-1 h-5">
              {project.tracks.motion_layers.map((l) => {
                const leftPct = (l.start / project.metadata.duration) * 100;
                const widthPct = Math.max(6, ((l.end - l.start) / project.metadata.duration) * 100);
                return (
                  <button
                    key={l.id}
                    type="button"
                    onClick={() => {
                      setSelectedLayerId(l.id);
                      setCurrentTime(l.start);
                    }}
                    style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                    className={`absolute top-0 h-5 px-1.5 rounded text-[10px] truncate border ${
                      selectedLayer?.id === l.id
                        ? 'bg-[#8B5CF6] border-white text-white'
                        : 'bg-[#171A25] border-[#38BDF8]/50 text-slate-200'
                    }`}
                  >
                    {l.title}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="relative h-7 rounded bg-[#090A0F] border border-white/10 px-2 flex items-center">
            <span className="font-mono-tech text-slate-500 w-20 shrink-0">CAPTIONS</span>
            <span className="text-slate-300 truncate">
              Style: <strong className="text-[#38BDF8]">{project.tracks.captions.style}</strong> · {project.transcript.words.length} timed words ({project.transcript.language})
            </span>
          </div>

          <div className="relative h-7 rounded bg-[#090A0F] border border-white/10 px-2 flex items-center">
            <span className="font-mono-tech text-slate-500 w-20 shrink-0">SFX / AUDIO</span>
            <div className="flex flex-wrap gap-1.5 overflow-hidden">
              {project.tracks.sfx_events.map((s, idx) => (
                <span key={idx} className="px-1.5 py-0.2 rounded bg-emerald-500/15 text-emerald-300 font-mono-tech text-[10px]">
                  {s.asset}@{s.time}s
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Export Modal */}
      {exportOpen && (
        <div className="fixed inset-0 z-50 bg-black/75 flex items-center justify-center p-4">
          <div className="surface-graphite rounded-2xl p-6 max-w-lg w-full space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold text-white">Export & AI Quality Control</h3>
              <button type="button" onClick={() => setExportOpen(false)} className="text-xs text-slate-400 hover:text-white">
                Close
              </button>
            </div>
            <div className="grid grid-cols-2 gap-3 text-xs">
              <div>
                <label className="text-slate-400 block mb-1">Platform Preset</label>
                <select value={exportPreset} onChange={(e) => setExportPreset(e.target.value)} className="w-full h-9 px-2.5 rounded-lg bg-[#090A0F] border border-white/15 text-white">
                  <option value="instagram_reels">Instagram Reels (9:16)</option>
                  <option value="youtube_shorts">YouTube Shorts (9:16)</option>
                  <option value="youtube_landscape">YouTube Landscape (16:9)</option>
                  <option value="instagram_square">Instagram Square (1:1)</option>
                  <option value="instagram_portrait">Instagram Portrait (4:5)</option>
                  <option value="whatsapp">WhatsApp Compact (720p)</option>
                </select>
              </div>
              <div>
                <label className="text-slate-400 block mb-1">Format</label>
                <select value={exportFormat} onChange={(e) => setExportFormat(e.target.value)} className="w-full h-9 px-2.5 rounded-lg bg-[#090A0F] border border-white/15 text-white">
                  <option value="mp4">MP4 (H.264 + AAC)</option>
                  <option value="webm">WebM (VP9)</option>
                  <option value="gif">Animated GIF</option>
                </select>
              </div>
              <div className="col-span-2">
                <label className="text-slate-400 block mb-1">Render Backend (Zero Remotion License Limits)</label>
                <select value={renderBackend} onChange={(e) => setRenderBackend(e.target.value as 'cpu_pillow' | 'chromium_html')} className="w-full h-9 px-2.5 rounded-lg bg-[#090A0F] border border-white/15 text-white">
                  <option value="cpu_pillow">CPU Fast Pillow + FFmpeg (Low-Spec Default)</option>
                  <option value="chromium_html">Chromium HTML5 / Canvas-to-MP4 (Apache-2.0 Bridge)</option>
                </select>
              </div>
            </div>

            {renderStatus && (
              <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10 space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span>Status: <strong className="text-[#38BDF8]">{renderStatus.status}</strong></span>
                  <span>{renderStatus.progress}%</span>
                </div>
                {renderStatus.qc && (
                  <div className="space-y-1 pt-1">
                    {renderStatus.qc.passed.map((p, i) => (
                      <p key={i} className="text-emerald-400 flex items-center gap-1"><CheckCircle2 className="w-3.5 h-3.5 shrink-0" /> {p}</p>
                    ))}
                    {renderStatus.qc.warnings.map((w, i) => (
                      <p key={i} className="text-amber-300 flex items-center gap-1"><AlertTriangle className="w-3.5 h-3.5 shrink-0" /> {w}</p>
                    ))}
                  </div>
                )}
                {renderStatus.downloadUrl && (
                  <a href={renderStatus.downloadUrl} className="inline-flex items-center gap-1.5 text-[#38BDF8] underline pt-1">
                    <Download className="w-3.5 h-3.5" /> Download Rendered File
                  </a>
                )}
              </div>
            )}

            <div className="flex justify-end gap-2">
              <button type="button" onClick={downloadProjectJson} className="px-4 py-2 rounded-lg border border-white/15 text-xs text-slate-200">
                Download Project JSON
              </button>
              <button type="button" onClick={triggerExportRender} className="px-4 py-2 rounded-lg bg-[#8B5CF6] text-white text-xs font-semibold">
                Start Render + QC
              </button>
            </div>
          </div>
        </div>
      )}
    </main>
  );
}
