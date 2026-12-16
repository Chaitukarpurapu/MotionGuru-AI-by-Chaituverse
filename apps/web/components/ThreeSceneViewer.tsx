'use client';

import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';

export type ThreeSceneKind =
  | 'rotating_globe'
  | 'neural_network'
  | 'floating_icons'
  | 'holographic_ui'
  | 'market_bars'
  | 'device_mockup';

interface Props {
  kind: ThreeSceneKind;
  lowSpec?: boolean;
  progress?: number;
  accent?: string;
}

export function ThreeSceneViewer({ kind, lowSpec = false, progress = 0.5, accent = '#38BDF8' }: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    let renderer: THREE.WebGLRenderer | null = null;
    let raf = 0;
    try {
      const w = el.clientWidth || 420;
      const h = el.clientHeight || 280;
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 100);
      camera.position.set(0, 0.6, 4.4);
      camera.lookAt(0, 0, 0);

      renderer = new THREE.WebGLRenderer({ antialias: !lowSpec, alpha: true });
      renderer.setSize(w, h);
      renderer.setPixelRatio(lowSpec ? 1 : Math.min(window.devicePixelRatio || 1, 2));
      el.innerHTML = '';
      el.appendChild(renderer.domElement);

      const light = new THREE.DirectionalLight('#ffffff', 1.4);
      light.position.set(3, 4, 5);
      scene.add(light);
      scene.add(new THREE.AmbientLight('#8B5CF6', 0.45));

      const root = new THREE.Group();
      scene.add(root);

      const segs = lowSpec ? 12 : 28;
      if (kind === 'rotating_globe') {
        const sphere = new THREE.Mesh(
          new THREE.SphereGeometry(1.2, segs, segs),
          new THREE.MeshStandardMaterial({ color: accent, wireframe: true, roughness: 0.35 })
        );
        const ring = new THREE.Mesh(
          new THREE.TorusGeometry(1.65, 0.02, 8, lowSpec ? 24 : 48),
          new THREE.MeshBasicMaterial({ color: '#8B5CF6', transparent: true, opacity: 0.7 })
        );
        ring.rotation.x = Math.PI / 2.6;
        root.add(sphere, ring);
      } else if (kind === 'neural_network') {
        for (let i = 0; i < (lowSpec ? 8 : 16); i++) {
          const node = new THREE.Mesh(
            new THREE.IcosahedronGeometry(0.16, 1),
            new THREE.MeshStandardMaterial({ color: i % 2 ? '#8B5CF6' : accent, metalness: 0.4, roughness: 0.3 })
          );
          const angle = (i / (lowSpec ? 8 : 16)) * Math.PI * 2;
          node.position.set(Math.cos(angle) * 1.3, Math.sin(angle * 2) * 0.6, Math.sin(angle) * 1.1);
          root.add(node);
        }
      } else if (kind === 'market_bars') {
        for (let i = 0; i < 6; i++) {
          const val = 0.6 + ((i * 37) % 10) * 0.18;
          const bar = new THREE.Mesh(
            new THREE.BoxGeometry(0.28, val, 0.28),
            new THREE.MeshStandardMaterial({ color: i % 2 ? '#2563EB' : '#EF4444', roughness: 0.3 })
          );
          bar.position.set(-1.1 + i * 0.45, val / 2 - 0.8, 0);
          root.add(bar);
        }
      } else if (kind === 'device_mockup') {
        const phone = new THREE.Mesh(
          new THREE.BoxGeometry(1.25, 2.25, 0.12),
          new THREE.MeshStandardMaterial({ color: '#18181B', metalness: 0.7, roughness: 0.25 })
        );
        const screen = new THREE.Mesh(
          new THREE.PlaneGeometry(1.12, 2.08),
          new THREE.MeshBasicMaterial({ color: accent, transparent: true, opacity: 0.28 })
        );
        screen.position.z = 0.065;
        root.add(phone, screen);
      } else {
        const core = new THREE.Mesh(
          new THREE.OctahedronGeometry(1.1, 1),
          new THREE.MeshStandardMaterial({ color: accent, wireframe: true, metalness: 0.5 })
        );
        const frame = new THREE.Mesh(
          new THREE.TorusKnotGeometry(0.55, 0.08, lowSpec ? 32 : 72, 8),
          new THREE.MeshStandardMaterial({ color: '#8B5CF6', metalness: 0.6, roughness: 0.2 })
        );
        root.add(core, frame);
      }

      const tick = () => {
        raf = requestAnimationFrame(tick);
        const t = performance.now() * 0.0008 + progress * Math.PI * 2;
        root.rotation.y = t;
        root.rotation.x = Math.sin(t * 0.5) * 0.15;
        renderer?.render(scene, camera);
      };
      tick();
    } catch {
      el.innerHTML = `<div style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:16px;text-align:center;color:#94a3b8;font-size:12px;">2D CPU WIREFRAME FALLBACK (${kind})</div>`;
    }

    return () => {
      cancelAnimationFrame(raf);
      if (renderer) renderer.dispose();
    };
  }, [kind, lowSpec, progress, accent]);

  return <div ref={containerRef} className="w-full h-64 rounded-xl bg-[#07080D] border border-white/10 overflow-hidden" />;
}
