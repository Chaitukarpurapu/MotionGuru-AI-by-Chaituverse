'use client';

import React, { useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import * as THREE from 'three';
import { Layers, Play, RotateCcw, Code2, ArrowUpRight } from 'lucide-react';

export interface ProductionLayerInfo {
  id: string;
  name: string;
  zIndex: number;
  color: string;
  howItWorks: string;
  assets: string;
  applyHint: string;
  route: string;
}

export const HERO_LAYERS: ProductionLayerInfo[] = [
  { id: 'footage', name: 'Original Footage', zIndex: -1.6, color: '#475569', howItWorks: 'Base 9:16 or 16:9 camera recording probed via FFprobe without destructive re-encoding.', assets: 'Raw camera MP4 / MOV', applyHint: 'Import in Studio Media tab', route: '/studio' },
  { id: 'background', name: 'Background', zIndex: -1.3, color: '#1E293B', howItWorks: 'Graphite atmospheric backdrop or depth-graded studio wall behind separated subject.', assets: 'Procedural gradient / grade curve', applyHint: 'Studio Color & Backdrop panel', route: '/studio' },
  { id: 'cutout', name: 'Presenter Cutout', zIndex: -0.9, color: '#38BDF8', howItWorks: 'MediaPipe Selfie Segmenter or OpenCV GrabCut mask with automatic safe side-panel fallback when confidence < 0.65.', assets: 'Segmentation alpha mask', applyHint: 'motionguru edit-nl "Na face venakala..."', route: '/decode' },
  { id: 'grading', name: 'Colour Grading', zIndex: -0.6, color: '#F59E0B', howItWorks: 'FFmpeg curves + colorbalance filmic LUT emulation keeping skin tones accurate.', assets: 'Cinematic / Clean / Archival LUT curve', applyHint: '/color-grade or Studio Inspector', route: '/studio' },
  { id: 'particles', name: 'Particles', zIndex: -0.3, color: '#A78BFA', howItWorks: 'Deterministic frame-seeded orbital data points rendered via Three.js Points or Pillow CPU fallback.', assets: 'Orbital particle field', applyHint: '3D Library -> Low-Spec toggle', route: '/3d' },
  { id: 'motion', name: 'Motion Graphics', zIndex: 0.1, color: '#38BDF8', howItWorks: 'Rotating 3D Globe, neural connections, and workflow diagram synced to spoken keywords.', assets: 'RotatingGlobe + WorkflowDiagram', applyHint: 'Apply from Motion Library', route: '/motion' },
  { id: 'typography', name: 'Typography', zIndex: 0.45, color: '#ECEEF4', howItWorks: 'Active-word Tinglish/English captions positioned inside safe zones using readability scoring.', assets: '30 ASS/RGBA Caption Styles', applyHint: 'Preview & export in Caption Lab', route: '/captions' },
  { id: 'camera', name: 'Camera Movement', zIndex: 0.8, color: '#8B5CF6', howItWorks: '2D simulated push-in (1.0 -> 1.12 ease-in-out) on flat footage vs real 3D orbit rig on WebGL scenes.', assets: '30 Camera Lab presets', applyHint: 'Configure in Camera Lab', route: '/camera' },
  { id: 'waveform', name: 'Sound Waveform', zIndex: 1.15, color: '#10B981', howItWorks: '48kHz procedural WAV SFX synced to animation peaks + sidechain ducked music mastered at -14 LUFS.', assets: '28 SFX Synth categories', applyHint: 'Audition in Sound Vault', route: '/sound' },
  { id: 'timeline', name: 'Editing Timeline', zIndex: 1.45, color: '#38BDF8', howItWorks: 'Schema 2.0 multitrack JSON with non-destructive undo/redo, scene locking, and frame math.', assets: 'TIMELINE.json (schema 2.0)', applyHint: 'Inspect in Studio Timeline', route: '/studio' },
  { id: 'code', name: 'Source Code', zIndex: 1.8, color: '#8B5CF6', howItWorks: 'Inspectable Python, Three.js, GSAP, and VIDEO.md blueprints allowing complete reproduction.', assets: 'VIDEO.md + packages/threejs', applyHint: 'Decode any reference video', route: '/decode' },
];

export function HeroExplodedLayers() {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const [exploded, setExploded] = useState(true);
  const explodedRef = useRef(true);
  const [selected, setSelected] = useState<ProductionLayerInfo>(HERO_LAYERS[5]);

  useEffect(() => {
    explodedRef.current = exploded;
  }, [exploded]);

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    let renderer: THREE.WebGLRenderer | null = null;
    let rafId = 0;

    try {
      const width = container.clientWidth || 560;
      const height = container.clientHeight || 440;
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100);
      camera.position.set(3.4, 1.5, 4.6);
      camera.lookAt(0, 0, 0);

      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      renderer.setSize(width, height);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      container.innerHTML = '';
      container.appendChild(renderer.domElement);

      const group = new THREE.Group();
      scene.add(group);

      // Build floating exploded layer planes + wireframe 3D globe core
      const planes: Array<{ mesh: THREE.Mesh; baseZ: number }> = [];
      HERO_LAYERS.forEach((layer, idx) => {
        const geo = new THREE.PlaneGeometry(2.1, 3.0);
        const mat = new THREE.MeshBasicMaterial({
          color: new THREE.Color(layer.color),
          transparent: true,
          opacity: idx === 5 ? 0.24 : 0.13,
          side: THREE.DoubleSide,
        });
        const mesh = new THREE.Mesh(geo, mat);
        const border = new THREE.LineSegments(
          new THREE.EdgesGeometry(geo),
          new THREE.LineBasicMaterial({ color: new THREE.Color(layer.color), transparent: true, opacity: 0.65 })
        );
        mesh.add(border);
        mesh.position.z = explodedRef.current ? layer.zIndex : layer.zIndex * 0.06;
        group.add(mesh);
        planes.push({ mesh, baseZ: layer.zIndex });
      });

      const globe = new THREE.Mesh(
        new THREE.SphereGeometry(0.65, 18, 14),
        new THREE.MeshBasicMaterial({ color: '#38BDF8', wireframe: true, transparent: true, opacity: 0.72 })
      );
      group.add(globe);

      const animate = () => {
        rafId = requestAnimationFrame(animate);
        const t = performance.now() * 0.0005;
        globe.rotation.y = t * 1.4;
        group.rotation.y = Math.sin(t * 0.6) * 0.22 - 0.35;
        group.rotation.x = Math.cos(t * 0.5) * 0.06 + 0.08;
        planes.forEach((p, idx) => {
          const targetZ = explodedRef.current ? p.baseZ : idx * 0.02;
          p.mesh.position.z += (targetZ - p.mesh.position.z) * 0.08;
        });
        renderer?.render(scene, camera);
      };
      animate();
    } catch {
      container.innerHTML =
        '<div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center;color:#94a3b8;font-size:12px;">CPU LAYER STACK FALLBACK (WebGL unavailable)</div>';
    }

    return () => {
      cancelAnimationFrame(rafId);
      if (renderer) renderer.dispose();
    };
  }, []);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
      {/* Interactive 3D Workspace Stage */}
      <div className="lg:col-span-7 surface-graphite rounded-2xl p-4 sm:p-5 relative overflow-hidden">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
          <div className="flex items-center gap-2 text-xs font-mono-tech text-slate-400">
            <Layers className="w-3.5 h-3.5 text-[#38BDF8]" />
            <span>{exploded ? '11 SEPARATED PRODUCTION LAYERS' : 'ASSEMBLED CINEMATIC FRAME'}</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setExploded((v) => !v)}
              className="h-8 px-3 rounded-lg bg-[#8B5CF6]/20 border border-[#8B5CF6]/45 text-xs font-medium text-white hover:bg-[#8B5CF6]/30 inline-flex items-center gap-1.5"
            >
              {exploded ? <Play className="w-3 h-3" /> : <RotateCcw className="w-3 h-3" />}
              {exploded ? 'Reassemble Frame' : 'Explode 11 Layers'}
            </button>
          </div>
        </div>

        <div className="relative h-[340px] sm:h-[420px] rounded-xl bg-[#07080D] border border-white/10 overflow-hidden">
          <div ref={mountRef} className="w-full h-full" />
          <div className="absolute bottom-3 left-3 right-3 flex flex-wrap gap-1.5 pointer-events-auto">
            {HERO_LAYERS.map((layer) => (
              <button
                key={layer.id}
                type="button"
                onClick={() => setSelected(layer)}
                className={`px-2 py-1 rounded text-[11px] font-mono-tech border transition-colors ${
                  selected.id === layer.id
                    ? 'bg-[#8B5CF6] border-[#8B5CF6] text-white'
                    : 'bg-[#090A0F]/85 border-white/15 text-slate-300 hover:text-white'
                }`}
              >
                {layer.name}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Selected Layer Inspector */}
      <div className="lg:col-span-5 surface-graphite rounded-2xl p-5 sm:p-6 space-y-4">
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-mono-tech uppercase tracking-wider text-[#38BDF8]">
            Layer Blueprint Inspector
          </span>
          <span className="text-[11px] font-mono-tech text-slate-400">
            Z-Depth {selected.zIndex.toFixed(2)}
          </span>
        </div>
        <h3 className="text-2xl font-semibold text-white">{selected.name}</h3>
        <p className="text-sm text-slate-300 leading-relaxed">{selected.howItWorks}</p>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
          <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10">
            <span className="text-[10px] font-mono-tech uppercase text-slate-500 block mb-1">Assets Used</span>
            <span className="text-xs text-slate-200">{selected.assets}</span>
          </div>
          <div className="p-3 rounded-xl bg-[#090A0F] border border-white/10">
            <span className="text-[10px] font-mono-tech uppercase text-slate-500 block mb-1">Apply Method</span>
            <span className="text-xs text-[#38BDF8] font-mono-tech">{selected.applyHint}</span>
          </div>
        </div>

        <div className="pt-2 flex flex-wrap gap-2.5">
          <Link
            href={selected.route}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#ECEEF4] text-[#090A0F] text-xs font-semibold hover:bg-white transition-colors"
          >
            Inspect & Apply <ArrowUpRight className="w-3.5 h-3.5" />
          </Link>
          <Link
            href="/decode"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-white/15 text-xs font-medium text-slate-200 hover:border-white/35"
          >
            <Code2 className="w-3.5 h-3.5" /> View VIDEO.md Spec
          </Link>
        </div>
      </div>
    </div>
  );
}
