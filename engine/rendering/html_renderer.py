"""HTML5 / CSS / Canvas Chromium-to-MP4 Deterministic Render Backend (Apache-2.0 compatible, zero seat fees)."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from engine.audio import mix_timeline_audio
from engine.rendering.font_geometry import text_to_svg_markup
from engine.timeline import validate_project

REPO_ROOT = Path(__file__).resolve().parents[2]
CAPTURE_SCRIPT = REPO_ROOT / "scripts" / "capture_html_frames.mjs"
PIPE_SCRIPT = REPO_ROOT / "scripts" / "stream_canvas_frames.mjs"


def compile_project_to_html(project: dict[str, Any], *, transparent_bg: bool = False) -> str:
    """Compile a Schema 2.0 MotionGuru timeline into a deterministic self-contained HTML5 animation page."""
    validate_project(project)
    meta = project["metadata"]
    width = int(meta.get("width", 720))
    height = int(meta.get("height", 1280))
    proj_json = json.dumps(project, ensure_ascii=False).replace("</script>", "<\\/script>")
    bg_css = "transparent" if transparent_bg else "#090A0F"
    svg_map: dict[str, str] = {}
    for layer in project.get("tracks", {}).get("motion_layers", []):
        if layer.get("component") in ("Studio3DStage", "MetalType3D"):
            title_txt = str(layer.get("title") or "MOTIONGURU").strip()
            if title_txt and title_txt not in svg_map:
                svg_map[title_txt] = text_to_svg_markup(title_txt)
    svg_json = json.dumps(svg_map, ensure_ascii=False).replace("</script>", "<\\/script>")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    background: {bg_css};
    font-family: Inter, system-ui, -apple-system, Segoe UI, Arial, sans-serif;
    color: #ECEEF4;
  }}
  #stage {{
    position: relative;
    width: {width}px;
    height: {height}px;
    overflow: hidden;
  }}
  #backdrop {{
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 35%, rgba(56,189,248,0.14), rgba(139,92,246,0.08) 45%, #090A0F 85%);
    display: {"none" if transparent_bg else "block"};
  }}
  #behindLayer, #fgRoot {{
    position: absolute;
    inset: 0;
    width: {width}px;
    height: {height}px;
  }}
  #fgRoot {{
    /* Preserve a 2px corner alpha cutout so Chromium never strips RGBA into RGB24 on full-bleed WebGL scenes */
    clip-path: polygon(2px 0, 100% 0, 100% 100%, 0 100%, 0 2px);
  }}
  #webgl3d, #globeCanvas, #fxOverlay, #behindCanvas {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }}
  #cardsLayer {{
    position: absolute;
    inset: 0;
  }}
  .mg-paper {{
    position: absolute;
    transform: translate(-50%, -50%);
    width: 245px;
    border-radius: 6px;
    background: linear-gradient(160deg, #F8F3EA 0%, #EAE0D0 100%);
    color: #18181B;
    border: 1px solid rgba(28, 25, 23, 0.25);
    padding: 16px 18px 14px;
    box-shadow: 0 22px 48px rgba(0, 0, 0, 0.62), 0 2px 0 rgba(255,255,255,0.6) inset;
  }}
  .mg-paper .tape {{
    position: absolute;
    top: -10px;
    left: 50%;
    transform: translateX(-50%) rotate(-2deg);
    width: 72px;
    height: 18px;
    background: rgba(245, 158, 11, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.3);
  }}
  .mg-paper .ring {{
    display: inline-block;
    border: 2.5px solid #DC2626;
    border-radius: 999px;
    padding: 2px 10px;
    color: #DC2626;
    font-weight: 900;
    transform: rotate(-3deg);
  }}
  .mg-rackfocus {{
    position: absolute;
    transform: translate(-50%, -50%);
    text-align: center;
    padding: 12px 22px;
    border-radius: 16px;
    background: rgba(8, 10, 16, 0.56);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.14);
  }}
  .mg-edge-rail {{
    position: absolute;
    font-family: Consolas, monospace;
    font-size: 9px;
    letter-spacing: 0.24em;
    text-transform: uppercase;
    color: rgba(226, 232, 240, 0.56);
    white-space: nowrap;
    pointer-events: none;
  }}
  .mg-card {{
    position: absolute;
    transform: translate(-50%, -50%);
    background: rgba(13, 15, 22, 0.90);
    border: 1.5px solid rgba(56, 189, 248, 0.7);
    border-radius: 18px;
    padding: 14px 20px;
    min-width: 240px;
    box-shadow: 0 20px 45px rgba(0, 0, 0, 0.55);
  }}
  .mg-card .kicker {{
    font-family: Consolas, monospace;
    font-size: 11px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 4px;
  }}
  .mg-card .title {{
    font-size: 22px;
    font-weight: 700;
    color: #F8FAFC;
  }}
  .mg-card .sub {{
    font-size: 12px;
    color: #94A3B8;
    margin-top: 2px;
  }}
  .mg-pill {{
    position: absolute;
    transform: translate(-50%, -50%);
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: rgba(9, 10, 15, 0.84);
    border: 1px solid rgba(56, 189, 248, 0.55);
    border-radius: 999px;
    padding: 9px 16px;
    white-space: nowrap;
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.50);
  }}
  .mg-dot {{
    width: 8px;
    height: 8px;
    border-radius: 999px;
    flex-shrink: 0;
  }}
  .mg-pill .kicker {{
    font-family: Consolas, monospace;
    font-size: 11px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    opacity: 0.92;
  }}
  .mg-pill .title {{
    font-size: 17px;
    font-weight: 700;
    color: #F8FAFC;
  }}
  .mg-counter {{
    position: absolute;
    transform: translate(-50%, -50%);
    background: rgba(11, 13, 20, 0.86);
    border: 1px solid rgba(139, 92, 246, 0.6);
    border-radius: 16px;
    padding: 10px 16px;
    min-width: 190px;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.55);
  }}
  .mg-counter .kicker {{
    font-family: Consolas, monospace;
    font-size: 10px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }}
  .mg-counter .val {{
    font-family: Consolas, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 24px;
    font-weight: 800;
    color: #FFFFFF;
    margin: 2px 0 6px;
  }}
  .mg-counter .track {{
    width: 100%;
    height: 4px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.12);
    overflow: hidden;
  }}
  .mg-counter .fill {{
    height: 100%;
    border-radius: 999px;
  }}
  #captionBar {{
    position: absolute;
    left: 6%;
    right: 6%;
    bottom: 16%;
    text-align: center;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px 14px;
    line-height: 1.28;
    padding: 12px 18px;
    border-radius: 16px;
    background: rgba(9, 10, 15, 0.82);
    border: 1px solid rgba(255, 255, 255, 0.15);
    font-size: {max(22, int(height * 0.029))}px;
    font-weight: 800;
    letter-spacing: -0.01em;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.92);
  }}
  #captionBar span {{
    display: inline-block;
    padding: 0 3px;
  }}
  #captionBar span.hot {{
    transform: scale(1.04);
    text-shadow: 0 0 16px rgba(56, 189, 248, 0.55);
  }}
  #captionBar.fluxo {{
    background: radial-gradient(ellipse at center, rgba(7, 8, 13, 0.62) 0%, rgba(7, 8, 13, 0) 78%);
    border: none;
    padding: 8px 12px;
    gap: 12px 22px;
    line-height: 1.38;
    text-shadow: 0 6px 22px rgba(0, 0, 0, 0.96), 0 2px 6px rgba(0, 0, 0, 0.95);
  }}
  #captionBar.fluxo span {{
    padding: 2px 6px;
  }}
  .mg-phone3d {{
    position: absolute;
    width: 158px;
    height: 280px;
    border-radius: 26px;
    background: linear-gradient(145deg, #1f2433 0%, #0b0d14 60%, #161b28 100%);
    border: 2px solid rgba(255, 255, 255, 0.25);
    padding: 9px;
    box-shadow: -14px 22px 45px rgba(0, 0, 0, 0.72), 0 0 28px rgba(56, 189, 248, 0.28);
    transform-style: preserve-3d;
  }}
  .mg-phone3d .screen {{
    width: 100%;
    height: 100%;
    border-radius: 18px;
    background: radial-gradient(circle at 30% 20%, rgba(56, 189, 248, 0.28), #08090f 75%);
    border: 1px solid rgba(255, 255, 255, 0.14);
    padding: 14px 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
  }}
  .mg-phone3d .notch {{
    width: 48px;
    height: 11px;
    border-radius: 999px;
    background: #040507;
    margin: 0 auto;
  }}
  .mg-skill3d {{
    position: absolute;
    width: 215px;
    border-radius: 18px;
    background: linear-gradient(135deg, rgba(22, 26, 39, 0.94), rgba(9, 10, 15, 0.96));
    border: 1.5px solid rgba(139, 92, 246, 0.65);
    padding: 12px 15px;
    box-shadow: -10px 18px 40px rgba(0, 0, 0, 0.65), 0 0 22px rgba(139, 92, 246, 0.30);
    color: #F8FAFC;
  }}
</style>
</head>
<body>
<div id="stage">
  <div id="backdrop"></div>
  <div id="behindLayer">
    <canvas id="behindCanvas" width="{width}" height="{height}"></canvas>
  </div>
  <div id="fgRoot">
    <canvas id="webgl3d" width="{width}" height="{height}"></canvas>
    <canvas id="globeCanvas" width="{width}" height="{height}"></canvas>
    <div id="cardsLayer"></div>
    <canvas id="fxOverlay" width="{width}" height="{height}"></canvas>
    <div id="captionBar"></div>
  </div>
</div>
<script type="importmap">
{{
  "imports": {{
    "three": "/three/build/three.module.js",
    "three/addons/": "/three/examples/jsm/"
  }}
}}
</script>
<script type="module">
const SVG_CACHE = new Map();
let threeCtx = null;
window.__READY = false;
window.__READY_PROMISE = (async () => {{
  try {{
    const THREE = await import('three');
    const {{ SVGLoader }} = await import('three/addons/loaders/SVGLoader.js');
    const {{ Reflector }} = await import('three/addons/objects/Reflector.js');
    const glCanvas = document.getElementById('webgl3d');
    const renderer = new THREE.WebGLRenderer({{ canvas: glCanvas, alpha: true, antialias: true, preserveDrawingBuffer: true }});
    renderer.setSize({width}, {height}, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;

    const svgLoader = new SVGLoader();
    const buildTextGroup = (svgMarkup, finish, accentHex) => {{
      const key = `${{svgMarkup}}|${{finish}}|${{accentHex}}`;
      if (SVG_CACHE.has(key)) return SVG_CACHE.get(key);
      const parsed = svgLoader.parse(svgMarkup);
      const grp = new THREE.Group();
      const accentCol = new THREE.Color(accentHex || '#38BDF8');
      const mat = finish === 'concrete'
        ? new THREE.MeshStandardMaterial({{ color: 0xe7e1d8, metalness: 0.08, roughness: 0.84, side: THREE.DoubleSide }})
        : new THREE.MeshStandardMaterial({{ color: 0xf8fafc, metalness: 0.94, roughness: 0.12, emissive: accentCol, emissiveIntensity: 0.24, side: THREE.DoubleSide }});
      for (const path of parsed.paths) {{
        const shapes = SVGLoader.createShapes(path);
        for (const s of shapes) {{
          const geo = new THREE.ExtrudeGeometry(s, {{
            depth: 18,
            bevelEnabled: true,
            bevelThickness: 2.2,
            bevelSize: 1.5,
            bevelSegments: 2,
            curveSegments: 6,
          }});
          const mesh = new THREE.Mesh(geo, mat);
          grp.add(mesh);
        }}
      }}
      grp.scale.set(1, -1, 1);
      const box = new THREE.Box3().setFromObject(grp);
      const size = new THREE.Vector3();
      const center = new THREE.Vector3();
      box.getSize(size);
      box.getCenter(center);
      const isPortrait = {width} < {height};
      const targetSpan = isPortrait ? 2.85 : 4.6;
      const sc = size.x > 0 ? targetSpan / size.x : 0.02;
      const wrapper = new THREE.Group();
      grp.position.set(-center.x, -center.y, -center.z);
      wrapper.add(grp);
      wrapper.scale.setScalar(sc);
      const out = {{ mesh: wrapper, baseScale: sc, halfH: (size.y * sc) * 0.5 }};
      SVG_CACHE.set(key, out);
      return out;
    }};

    const mirrorGeo = new THREE.PlaneGeometry(40, 40);
    const mirror = new Reflector(mirrorGeo, {{ clipBias: 0.003, textureWidth: {width}, textureHeight: {height}, color: 0x3b4252 }});
    mirror.rotation.x = -Math.PI / 2;
    mirror.position.y = -0.95;

    threeCtx = {{ THREE, Reflector, renderer, buildTextGroup, mirror }};
  }} catch (err) {{
    // Fallback cleanly to 2D Canvas when loaded over file:// without HTTP importmap server
    console.warn('Three.js WebGL fallback active:', err && err.message);
  }}
  window.__READY = true;
}})();

window.__THREE_RENDER = function(layers3d, tSec) {{
  const glCanvas = document.getElementById('webgl3d');
  if (!threeCtx || !glCanvas) return false;
  if (!layers3d || !layers3d.length) {{
    threeCtx.renderer.setClearColor(0x000000, 0);
    threeCtx.renderer.clear();
    return true;
  }}
  const {{ THREE, renderer, buildTextGroup, mirror }} = threeCtx;
  const stageLayer = layers3d.find((l) => l.component === 'Studio3DStage') || layers3d[0];
  const isStage = stageLayer.component === 'Studio3DStage';
  const scene = new THREE.Scene();
  const accentHex = stageLayer.accent || '#38BDF8';
  const accent = new THREE.Color(accentHex);

  const camera = new THREE.PerspectiveCamera(40, {width} / {height}, 0.1, 100);
  const dur = Math.max(0.1, stageLayer.end - stageLayer.start);
  const p = Math.max(0, Math.min(1, (tSec - stageLayer.start) / dur));
  const springP = p >= 1 ? 1 : 1 - Math.exp(-7 * p) * Math.cos(10 * p);

  if (isStage) {{
    const bgHex = stageLayer.theme === 'crimson' ? 0x180307 : (stageLayer.theme === 'emerald' ? 0x03180b : 0x05070e);
    renderer.setClearColor(bgHex, stageLayer.bg_alpha ?? 0.96);
    scene.fog = new THREE.FogExp2(bgHex, 0.115);
    camera.position.set(Math.sin((p - 0.45) * 0.72) * 0.95, 0.42 + (1 - springP) * 0.85, 8.8 - p * 1.15);
    camera.lookAt(0, -0.35, 0);

    // Cached wet mirror studio floor
    scene.add(mirror);

    // Overhead descending spotlight cones (apex well above frame ceiling so beams widen gracefully downward)
    for (const cfg of [{{ x: -0.95, rz: -0.14 }}, {{ x: 0.95, rz: 0.14 }}]) {{
      const coneGeo = new THREE.ConeGeometry(2.6, 12.0, 28, 1, true);
      const coneMat = new THREE.MeshBasicMaterial({{ color: accent, transparent: true, opacity: 0.055, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }});
      const cone = new THREE.Mesh(coneGeo, coneMat);
      cone.position.set(cfg.x, 4.2, -0.6);
      cone.rotation.z = cfg.rz;
      scene.add(cone);
    }}

    // Sculptural floor debris rocks + micro impact embers staying near reflective plane
    const rockGeo = new THREE.DodecahedronGeometry(0.055, 0);
    const rockMat = new THREE.MeshStandardMaterial({{ color: 0x334155, roughness: 0.9, metalness: 0.2 }});
    const sparkGeo = new THREE.BoxGeometry(0.032, 0.032, 0.032);
    const sparkMat = new THREE.MeshStandardMaterial({{ color: accent, emissive: accent, emissiveIntensity: 2.2, roughness: 0.25 }});
    for (let k = 0; k < 24; k++) {{
      const isSpark = k % 3 === 0;
      const m = new THREE.Mesh(isSpark ? sparkGeo : rockGeo, isSpark ? sparkMat : rockMat);
      const ang = k * 2.399 + (isSpark ? tSec * 0.65 : 0);
      const rad = 0.55 + ((k * 0.29 + (isSpark ? p * 1.6 : 0)) % 2.1);
      const hy = isSpark ? (Math.abs(Math.sin(p * 6 + k)) * 0.95 - 0.88) : (-0.90 + (k % 4) * 0.02);
      m.position.set(Math.cos(ang) * rad, hy, Math.sin(ang) * rad * 0.45 + 0.4);
      m.rotation.set(tSec * (isSpark ? 2.4 : 0.4) + k, k * 1.1, 0);
      scene.add(m);
    }}
  }} else {{
    renderer.setClearColor(0x000000, 0);
    camera.position.set(0, 0, 8.2);
    camera.lookAt(0, 0, 0);
  }}

  scene.add(new THREE.AmbientLight(0xffffff, 1.15));
  const keyLight = new THREE.DirectionalLight(0xffffff, 3.6);
  keyLight.position.set(2.8, 6.5, 6.0);
  scene.add(keyLight);
  const rimLight = new THREE.PointLight(accent, 22.0, 24);
  rimLight.position.set(-2.2, 2.8, 4.0);
  scene.add(rimLight);
  const bounceLight = new THREE.PointLight(0xffffff, 9.0, 18);
  bounceLight.position.set(0, -1.5, 3.5);
  scene.add(bounceLight);

  for (const l of layers3d) {{
    const svg = PROJECT_SVGS[l.title || 'MOTIONGURU'];
    if (!svg) continue;
    const {{ mesh, baseScale, halfH }} = buildTextGroup(svg, l.finish || 'chrome', l.accent || '#38BDF8');
    const lDur = Math.max(0.1, l.end - l.start);
    const lp = Math.max(0, Math.min(1, (tSec - l.start) / lDur));
    const pop = lp >= 1 ? 1 : 1 - Math.exp(-7 * lp) * Math.cos(10 * lp);
    const worldY = l.component === 'Studio3DStage' ? (-0.84 + halfH + (1 - pop) * 2.5) : ((0.5 - (l.position?.y ?? 0.14)) * 5.2);
    const worldX = ((l.position?.x ?? 0.5) - 0.5) * 4.2;
    mesh.position.set(worldX, worldY, 0);
    const scMul = l.scale || 1.0;
    mesh.scale.setScalar(baseScale * scMul);
    if (l.component !== 'Studio3DStage') {{
      mesh.rotation.y = Math.sin(tSec * 2.1) * 0.20;
      mesh.rotation.x = Math.cos(tSec * 1.7) * 0.08;
    }} else {{
      mesh.rotation.y = Math.sin(tSec * 1.1) * 0.08;
    }}
    scene.add(mesh);
  }}

  renderer.render(scene, camera);
  return true;
}};
</script>
<script>
const PROJECT = {proj_json};
const PROJECT_SVGS = {svg_json};
const W = {width}, H = {height};
const backdropEl = document.getElementById('backdrop');
const behindEl = document.getElementById('behindLayer');
const behindCanvas = document.getElementById('behindCanvas');
const bctx = behindCanvas.getContext('2d');
const fgRoot = document.getElementById('fgRoot');
const canvas = document.getElementById('globeCanvas');
const ctx = canvas.getContext('2d');
const fxCanvas = document.getElementById('fxOverlay');
const fxctx = fxCanvas.getContext('2d');
const cardsEl = document.getElementById('cardsLayer');
const capEl = document.getElementById('captionBar');
let PLANE_MODE = 'all';

window.__setPlaneMode = function(mode) {{
  PLANE_MODE = mode;
  if (mode === 'none') {{
    backdropEl.style.display = 'none';
    behindEl.style.display = 'none';
    fgRoot.style.display = 'none';
  }} else if (mode === 'behind') {{
    backdropEl.style.display = 'none';
    behindEl.style.display = 'block';
    fgRoot.style.display = 'none';
  }} else if (mode === 'fg') {{
    backdropEl.style.display = {"'none'" if transparent_bg else "'block'"};
    behindEl.style.display = 'none';
    fgRoot.style.display = 'block';
  }} else {{
    backdropEl.style.display = {"'none'" if transparent_bg else "'block'"};
    behindEl.style.display = 'block';
    fgRoot.style.display = 'block';
  }}
}};

window.__hasBehindAt = function(tSec) {{
  const layers = (PROJECT.tracks && PROJECT.tracks.motion_layers) || [];
  return layers.some((l) => tSec >= l.start && tSec <= l.end && (l.depth === 'behind_presenter' || l.component === 'BehindTypeMask'));
}};

function easeOut(t) {{ const c = Math.max(0, Math.min(1, t)); return 1 - Math.pow(1 - c, 3); }}
function springPop(t) {{
  const c = Math.max(0, Math.min(1, t));
  if (c >= 1) return 1;
  return 1 - Math.exp(-7 * c) * Math.cos(10 * c);
}}

function draw3DEmoji(cx, cy, size, popP, tSec, emojiChar, glowHex) {{
  ctx.save();
  const s = size * (0.45 + 0.55 * springPop(popP));
  const bob = Math.sin(tSec * 3.8) * 6;
  const x = cx, y = cy + bob;
  const r = s * 0.68;

  // Volumetric drop shadow
  ctx.fillStyle = 'rgba(0, 0, 0, 0.45)';
  ctx.beginPath();
  ctx.ellipse(x, y + r * 1.15, r * 0.72, r * 0.16, 0, 0, Math.PI * 2);
  ctx.fill();

  // Ambient aura halo
  const halo = ctx.createRadialGradient(x, y, r * 0.2, x, y, r * 1.55);
  halo.addColorStop(0, glowHex + '66');
  halo.addColorStop(0.6, glowHex + '22');
  halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
  ctx.fillStyle = halo;
  ctx.beginPath(); ctx.arc(x, y, r * 1.55, 0, Math.PI * 2); ctx.fill();

  // Clay 3D lit sphere enclosure
  const orb = ctx.createRadialGradient(x - r * 0.34, y - r * 0.34, r * 0.08, x, y, r);
  orb.addColorStop(0, 'rgba(255, 255, 255, 0.28)');
  orb.addColorStop(0.55, 'rgba(20, 24, 38, 0.72)');
  orb.addColorStop(1, glowHex + '88');
  ctx.fillStyle = orb;
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.35)';
  ctx.lineWidth = 2;
  ctx.stroke();

  // Crisp tilted color emoji
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(Math.sin(tSec * 2.6) * 0.09);
  ctx.font = `${{Math.round(s * 0.78)}}px "Segoe UI Emoji", "Apple Color Emoji", sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(0, 0, 0, 0.55)';
  ctx.shadowBlur = 12;
  ctx.shadowOffsetY = 5;
  ctx.fillText(emojiChar, 0, 4);
  ctx.restore();

  // Top-left glossy clay specular highlight crescent
  ctx.fillStyle = 'rgba(255, 255, 255, 0.32)';
  ctx.beginPath();
  ctx.ellipse(x - r * 0.34, y - r * 0.38, r * 0.28, r * 0.12, -0.55, 0, Math.PI * 2);
  ctx.fill();

  // 6 orbiting sparkle specks
  for (let i = 0; i < 6; i++) {{
    const ang = tSec * 2.1 + (i * Math.PI * 2) / 6;
    const ox = x + Math.cos(ang) * r * 1.18;
    const oy = y + Math.sin(ang) * r * 0.42;
    const rad = 2.2 + 1.4 * Math.sin(ang);
    ctx.fillStyle = i % 2 === 0 ? '#FFFFFF' : glowHex;
    ctx.beginPath(); ctx.arc(ox, oy, Math.max(1, rad), 0, Math.PI * 2); ctx.fill();
  }}
  ctx.restore();
}}

function drawExtrudedText3D(cx, cy, text, scale, p, tSec, accent) {{
  ctx.save();
  const fSize = Math.round(W * 0.12 * (scale || 1));
  ctx.font = `900 ${{fSize}}px Impact, "Arial Black", sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const shiftX = Math.sin(tSec * 2.0) * 6;
  const shiftY = Math.cos(tSec * 1.6) * 3;
  const depth = 11;
  for (let d = depth; d >= 1; d--) {{
    const frac = d / depth;
    ctx.fillStyle = d > depth * 0.5 ? `rgba(17, 24, 39, ${{0.95 - frac * 0.35}})` : accent + 'aa';
    ctx.fillText(text, cx + shiftX * 0.2 + d * 1.4, cy + shiftY * 0.2 + d * 1.6);
  }}
  const grad = ctx.createLinearGradient(cx, cy - fSize * 0.5, cx, cy + fSize * 0.5);
  grad.addColorStop(0, '#FFFFFF');
  grad.addColorStop(0.55, '#E2E8F0');
  grad.addColorStop(1, accent);
  ctx.fillStyle = grad;
  ctx.shadowColor = accent + '88';
  ctx.shadowBlur = 18;
  ctx.fillText(text, cx + shiftX * 0.2, cy + shiftY * 0.2);
  ctx.restore();
}}

function drawParticleVortex3D(cx, cy, rad, p, tSec, accent) {{
  ctx.save();
  for (let i = 0; i < 28; i++) {{
    const z = ((i * 0.17 + tSec * 0.35) % 1.0);
    const angle = i * 1.618 + tSec * (0.9 + (i % 3) * 0.25);
    const spread = (1.15 - z) * rad;
    const x = cx + Math.cos(angle) * spread;
    const y = cy + Math.sin(angle) * spread * 0.55;
    const size = Math.max(1.2, (1 - z) * 5.2);
    ctx.globalAlpha = Math.sin(z * Math.PI) * 0.85;
    ctx.fillStyle = i % 3 === 0 ? accent : (i % 3 === 1 ? '#8B5CF6' : '#F8FAFC');
    ctx.beginPath(); ctx.arc(x, y, size, 0, Math.PI * 2); ctx.fill();
  }}
  ctx.restore();
}}

function drawGridFloor3D(cx, cy, scale, tSec, accent) {{
  ctx.save();
  const horizonY = cy - H * 0.08;
  const bottomY = cy + H * 0.22;
  ctx.strokeStyle = accent + '66';
  ctx.lineWidth = 1.4;
  for (let c = -6; c <= 6; c++) {{
    ctx.beginPath();
    ctx.moveTo(cx + c * 22, horizonY);
    ctx.lineTo(cx + c * 108, bottomY);
    ctx.stroke();
  }}
  for (let r = 0; r < 8; r++) {{
    const z = ((r / 8) + (tSec * 0.55)) % 1.0;
    const ry = horizonY + Math.pow(z, 1.8) * (bottomY - horizonY);
    ctx.beginPath();
    ctx.moveTo(cx - W * 0.48, ry);
    ctx.lineTo(cx + W * 0.48, ry);
    ctx.stroke();
  }}
  ctx.restore();
}}

function drawGlobe(cx, cy, radius, progress, accent) {{
  ctx.save();
  const yaw = progress * Math.PI * 2;
  const pitch = 0.32;
  const proj = (x, y, z) => {{
    const x1 = x * Math.cos(yaw) + z * Math.sin(yaw);
    const z1 = -x * Math.sin(yaw) + z * Math.cos(yaw);
    const y2 = y * Math.cos(pitch) - z1 * Math.sin(pitch);
    const z2 = y * Math.sin(pitch) + z1 * Math.cos(pitch);
    const p = 2.6 / Math.max(0.8, 2.6 - z2 * 0.65);
    return [cx + x1 * radius * p, cy + y2 * radius * p, z2];
  }};

  const grad = ctx.createRadialGradient(cx, cy, radius * 0.1, cx, cy, radius * 1.25);
  grad.addColorStop(0, 'rgba(56, 189, 248, 0.22)');
  grad.addColorStop(1, 'rgba(9, 10, 15, 0)');
  ctx.fillStyle = grad;
  ctx.beginPath(); ctx.arc(cx, cy, radius * 1.25, 0, Math.PI * 2); ctx.fill();

  for (let m = 0; m < 12; m++) {{
    const lon = (m / 12) * Math.PI;
    ctx.beginPath();
    for (let s = 0; s <= 28; s++) {{
      const lat = -Math.PI / 2 + (s / 28) * Math.PI;
      const [px, py] = proj(Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon));
      s === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
    }}
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.45)';
    ctx.lineWidth = 1.6;
    ctx.stroke();
  }}
  ctx.beginPath();
  for (let s = 0; s <= 32; s++) {{
    const lon = (s / 32) * Math.PI * 2;
    const [px, py] = proj(Math.cos(lon), 0, Math.sin(lon));
    s === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
  }}
  ctx.strokeStyle = '#8B5CF6';
  ctx.lineWidth = 2.2;
  ctx.stroke();
  ctx.restore();
}}

function drawBehindType(c, px, py, p, tSec, l, alpha) {{
  c.save();
  c.globalAlpha = alpha;
  const txt = String(l.title || 'ELURU').toUpperCase();
  const sz = Math.round(W * 0.23 * (l.scale || 1.0));
  c.font = `900 ${{sz}}px Impact, "Arial Black", sans-serif`;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  const ySlide = py + (1 - easeOut(Math.min(1, p * 3.0))) * 28;
  c.fillStyle = 'rgba(248, 250, 252, 0.28)';
  c.fillText(txt, px, ySlide);
  c.lineWidth = 2.5;
  c.strokeStyle = (l.accent || '#38BDF8') + 'cc';
  c.strokeText(txt, px, ySlide);
  c.restore();
}}

function drawBehindGeoMap(c, px, py, p, tSec, l, alpha) {{
  c.save();
  c.globalAlpha = alpha;
  const mw = Math.round(W * (l.width_frac || 0.88));
  const mh = Math.round(H * (l.height_frac || 0.41));
  const x0 = Math.round(px - mw * 0.5);
  const y0 = Math.round(py - mh * 0.5);
  const rad = 22;

  // Rounded dark obsidian cartography frame
  c.beginPath();
  c.roundRect(x0, y0, mw, mh, rad);
  c.save();
  c.clip();

  const bg = c.createLinearGradient(x0, y0, x0 + mw, y0 + mh);
  bg.addColorStop(0, 'rgba(9, 13, 24, 0.90)');
  bg.addColorStop(1, 'rgba(13, 22, 38, 0.92)');
  c.fillStyle = bg;
  c.fillRect(x0, y0, mw, mh);

  // Camera zoom centered onto Eluru coordinate focal anchor (x: 72%, y: 48%)
  const pinRelX = l.pin_x ?? 0.72;
  const pinRelY = l.pin_y ?? 0.48;
  const zoomP = easeOut(Math.min(1, p * 2.8));
  const zoom = 0.72 + 0.58 * zoomP;
  const anchorX = x0 + mw * pinRelX;
  const anchorY = y0 + mh * pinRelY;

  c.save();
  c.translate(anchorX, anchorY);
  c.scale(zoom, zoom);
  c.translate(-anchorX, -anchorY);

  // Latitude / Longitude radar grid
  c.strokeStyle = 'rgba(56, 189, 248, 0.14)';
  c.lineWidth = 1;
  for (let gx = x0 - mw; gx <= x0 + mw * 2; gx += 46) {{
    c.beginPath(); c.moveTo(gx, y0 - mh); c.lineTo(gx, y0 + mh * 2); c.stroke();
  }}
  for (let gy = y0 - mh; gy <= y0 + mh * 2; gy += 46) {{
    c.beginPath(); c.moveTo(x0 - mw, gy); c.lineTo(x0 + mw * 2, gy); c.stroke();
  }}

  // Bay of Bengal east coastal sea fill (right & bottom-east)
  c.fillStyle = 'rgba(14, 116, 144, 0.22)';
  c.beginPath();
  c.moveTo(x0 + mw * 0.98, y0 - mh * 0.2);
  c.lineTo(x0 + mw * 1.35, y0 - mh * 0.2);
  c.lineTo(x0 + mw * 1.35, y0 + mh * 1.25);
  c.lineTo(x0 + mw * 0.55, y0 + mh * 1.25);
  c.bezierCurveTo(x0 + mw * 0.72, y0 + mh * 0.85, x0 + mw * 0.84, y0 + mh * 0.48, x0 + mw * 0.98, y0 - mh * 0.2);
  c.closePath();
  c.fill();
  c.strokeStyle = 'rgba(56, 189, 248, 0.55)';
  c.lineWidth = 2;
  c.stroke();

  // Krishna & Godavari river splines + Kolleru Lake basin
  c.strokeStyle = 'rgba(56, 189, 248, 0.42)';
  c.lineWidth = 2.5;
  c.beginPath();
  c.moveTo(x0 - mw * 0.1, y0 + mh * 0.55);
  c.quadraticCurveTo(anchorX - 170, anchorY + 75, anchorX - 60, y0 + mh * 0.98);
  c.stroke();
  c.beginPath();
  c.moveTo(anchorX + 20, y0 - mh * 0.1);
  c.quadraticCurveTo(anchorX + 95, anchorY - 40, x0 + mw * 0.96, anchorY - 10);
  c.stroke();

  // Kolleru Lake southeast of Eluru
  c.fillStyle = 'rgba(56, 189, 248, 0.28)';
  c.beginPath();
  c.ellipse(anchorX + 26, anchorY + 38, 22, 13, -0.35, 0, Math.PI * 2);
  c.fill();

  // NH-16 corridor line: Vijayawada -> Eluru -> Rajahmundry
  c.setLineDash([7, 5]);
  c.strokeStyle = 'rgba(250, 204, 21, 0.72)';
  c.lineWidth = 2.4;
  c.beginPath();
  c.moveTo(anchorX - 185, anchorY + 62);
  c.quadraticCurveTo(anchorX - 85, anchorY + 28, anchorX, anchorY);
  c.quadraticCurveTo(anchorX + 80, anchorY - 38, anchorX + 145, anchorY - 78);
  c.stroke();
  c.setLineDash([]);

  // Secondary region node labels
  c.font = '700 10px Consolas, monospace';
  c.fillStyle = 'rgba(148, 163, 184, 0.85)';
  c.fillText('VIJAYAWADA', anchorX - 210, anchorY + 78);
  c.fillText('KOLLERU', anchorX + 12, anchorY + 60);
  c.fillText('BAY OF BENGAL', x0 + mw * 0.82, y0 + mh * 0.85);
  c.restore();

  // Concentric radar sonar waves pulsing around Eluru pin
  for (let r = 0; r < 3; r++) {{
    const rp = ((tSec * 0.95 + r * 0.33) % 1.0);
    c.beginPath();
    c.arc(anchorX, anchorY, 12 + rp * 88, 0, Math.PI * 2);
    c.strokeStyle = `rgba(244, 63, 94, ${{(1 - rp) * 0.75}})`;
    c.lineWidth = 2.2;
    c.stroke();
  }}

  // Sky-launch trajectory arc after t > 35% of window
  if (p > 0.32) {{
    const skyP = easeOut(Math.min(1, (p - 0.32) / 0.45));
    const endX = x0 + mw * 0.88;
    const endY = y0 + 26;
    const midX = (anchorX + endX) * 0.5 - 18;
    const midY = Math.min(anchorY, endY) - 64;
    c.beginPath();
    c.moveTo(anchorX, anchorY);
    for (let s = 1; s <= 24; s++) {{
      const u = (s / 24) * skyP;
      const bx = (1 - u) * (1 - u) * anchorX + 2 * (1 - u) * u * midX + u * u * endX;
      const by = (1 - u) * (1 - u) * anchorY + 2 * (1 - u) * u * midY + u * u * endY;
      c.lineTo(bx, by);
    }}
    c.strokeStyle = '#38BDF8';
    c.lineWidth = 3.2;
    c.stroke();
  }}

  // Glowing 3D-style Teardrop Pin Marker
  const pinDrop = Math.max(0, 1 - springPop(Math.min(1, p * 4.0)));
  const pyOff = anchorY - pinDrop * 44;
  c.fillStyle = 'rgba(0,0,0,0.45)';
  c.beginPath(); c.ellipse(anchorX, anchorY + 2, 10, 4, 0, 0, Math.PI * 2); c.fill();
  c.fillStyle = '#F43F5E';
  c.beginPath();
  c.arc(anchorX, pyOff - 16, 12, Math.PI, 0);
  c.lineTo(anchorX, pyOff);
  c.closePath();
  c.fill();
  c.strokeStyle = '#FFFFFF';
  c.lineWidth = 2;
  c.stroke();
  c.fillStyle = '#FFFFFF';
  c.beginPath(); c.arc(anchorX, pyOff - 16, 4.5, 0, Math.PI * 2); c.fill();

  // Crisp telemetry header badge on top-left & Eluru label beside pin
  c.fillStyle = 'rgba(9, 10, 15, 0.82)';
  c.beginPath(); c.roundRect(anchorX - 82, anchorY + 14, 164, 42, 10); c.fill();
  c.strokeStyle = '#F43F5E'; c.lineWidth = 1.2; c.stroke();
  c.font = '800 13px Arial, sans-serif';
  c.fillStyle = '#FFFFFF';
  c.textAlign = 'center';
  c.fillText(String(l.title || 'ELURU, AP'), anchorX, anchorY + 31);
  c.font = '700 10px Consolas, monospace';
  c.fillStyle = '#38BDF8';
  c.fillText(String(l.coords || '16.71°N  81.09°E'), anchorX, anchorY + 47);

  c.font = '700 11px Consolas, monospace';
  c.textAlign = 'left';
  c.fillStyle = '#F59E0B';
  c.fillText('GEO RADAR // ANDHRA PRADESH', x0 + 18, y0 + 26);

  c.restore();

  // Outer glowing border around map card
  c.beginPath();
  c.roundRect(x0, y0, mw, mh, rad);
  c.strokeStyle = 'rgba(56, 189, 248, 0.58)';
  c.lineWidth = 1.6;
  c.stroke();
  c.restore();
}}

function drawRewindOverlay(fc, p, tSec, l) {{
  fc.save();
  // Darkened VHS noise veil
  fc.fillStyle = 'rgba(15, 23, 42, 0.28)';
  fc.fillRect(0, 0, W, H);
  // Horizontal static scanlines + RGB chromatic jitter bands
  for (let b = 0; b < 9; b++) {{
    const by = ((Math.sin(tSec * 47 + b * 2.1) * 0.5 + 0.5) * H);
    const bh = 4 + (b % 3) * 6;
    fc.fillStyle = b % 3 === 0 ? 'rgba(239, 68, 68, 0.34)' : (b % 3 === 1 ? 'rgba(56, 189, 248, 0.34)' : 'rgba(255, 255, 255, 0.22)');
    fc.fillRect(0, by, W, bh);
  }}
  // Top & bottom tape film sprockets
  fc.fillStyle = 'rgba(248, 250, 252, 0.85)';
  for (let sx = 12; sx < W; sx += 44) {{
    fc.fillRect(sx, 14, 24, 14);
    fc.fillRect(sx, H - 28, 24, 14);
  }}
  // << REWIND HUD pill
  const label = String(l.title || '<< REWIND');
  fc.fillStyle = 'rgba(9, 10, 15, 0.88)';
  fc.beginPath(); fc.roundRect(W * 0.5 - 125, H * 0.14 - 22, 250, 44, 8); fc.fill();
  fc.strokeStyle = '#EF4444'; fc.lineWidth = 2; fc.stroke();
  fc.font = '900 22px Consolas, monospace';
  fc.fillStyle = '#FFFFFF';
  fc.textAlign = 'center';
  fc.textBaseline = 'middle';
  fc.fillText(label, W * 0.5, H * 0.14);
  fc.restore();
}}

window.__seekTo = function(tSec) {{
  bctx.clearRect(0, 0, W, H);
  ctx.clearRect(0, 0, W, H);
  fxctx.clearRect(0, 0, W, H);
  cardsEl.innerHTML = '';

  const layers = (PROJECT.tracks && PROJECT.tracks.motion_layers) || [];
  const threeLayers = [];
  for (const l of layers) {{
    if (tSec < l.start || tSec > l.end) continue;
    const dur = Math.max(0.1, l.end - l.start);
    const p = Math.max(0, Math.min(1, (tSec - l.start) / dur));
    const entry = easeOut((tSec - l.start) / 0.35);
    const exit = easeOut((l.end - tSec) / 0.25);
    const alpha = Math.min(entry, exit);
    const px = (l.position?.x ?? 0.5) * W;
    const py = (l.position?.y ?? 0.3) * H;
    const accent = l.accent || '#38BDF8';

    if (l.component === 'GeoMapPin') {{
      const tgtCtx = l.depth === 'behind_presenter' ? bctx : ctx;
      drawBehindGeoMap(tgtCtx, px, py, p, tSec, l, alpha);
    }} else if (l.component === 'BehindTypeMask') {{
      drawBehindType(bctx, px, py, p, tSec, l, alpha);
    }} else if (l.component === 'Studio3DStage' || l.component === 'MetalType3D') {{
      threeLayers.push(l);
    }} else if (l.component === 'RewindGlitchCut') {{
      drawRewindOverlay(fxctx, p, tSec, l);
    }} else if (l.component === 'PhysicalInsert') {{
      const pp = document.createElement('div');
      pp.className = 'mg-paper';
      const sc = (l.scale || 0.94) * (0.85 + 0.15 * springPop((tSec - l.start) / 0.42));
      const tilt = l.tilt ?? -3.5;
      pp.style.left = px + 'px';
      pp.style.top = py + 'px';
      pp.style.opacity = String(alpha);
      pp.style.transform = `translate(-50%, -50%) rotate(${{tilt}}deg) scale(${{sc.toFixed(3)}})`;
      pp.innerHTML = `<div class="tape"></div><div style="font-family:Consolas,monospace;font-size:10px;letter-spacing:0.14em;color:#78716C">${{l.kicker || 'WORKFLOW AUDIT'}}</div><div style="font-size:21px;font-weight:900;margin:6px 0"><span class="ring">${{l.title || '4 HOURS'}}</span></div><div style="font-size:12px;color:#44403C;font-weight:600">${{l.subtitle || 'Manual cuts + SFX + captions'}}</div>`;
      cardsEl.appendChild(pp);
    }} else if (l.component === 'RackFocusCard') {{
      const rf = document.createElement('div');
      rf.className = 'mg-rackfocus';
      const focusP = easeOut(Math.min(1, p * 2.4));
      const backBlur = (4.5 * focusP).toFixed(1);
      const frontBlur = (5.0 * (1 - focusP)).toFixed(1);
      rf.style.left = px + 'px';
      rf.style.top = py + 'px';
      rf.style.opacity = String(alpha);
      rf.innerHTML = `<div style="font-size:13px;color:#94A3B8;filter:blur(${{backBlur}}px);transition:none">${{l.kicker || 'MANUAL WORKFLOW'}}</div><div style="font-size:24px;font-weight:900;color:${{accent}};filter:blur(${{frontBlur}}px);letter-spacing:0.02em;margin-top:2px">${{l.title || 'AUTO-DIRECTED'}}</div>`;
      cardsEl.appendChild(rf);
    }} else if (l.component === 'EdgeMicroCredit') {{
      const leftRail = document.createElement('div');
      leftRail.className = 'mg-edge-rail';
      leftRail.style.left = '14px';
      leftRail.style.top = '50%';
      leftRail.style.transform = 'translateY(-50%) rotate(-90deg)';
      leftRail.style.transformOrigin = 'left center';
      leftRail.style.opacity = String(alpha * 0.72);
      leftRail.textContent = l.title || 'CHAITUVERSE • MOTIONGURU AI';
      const rightRail = document.createElement('div');
      rightRail.className = 'mg-edge-rail';
      rightRail.style.right = '14px';
      rightRail.style.top = '50%';
      rightRail.style.transform = 'translateY(-50%) rotate(90deg)';
      rightRail.style.transformOrigin = 'right center';
      rightRail.style.opacity = String(alpha * 0.72);
      rightRail.textContent = l.subtitle || 'CAPCUT + SHOTCRAFTS + HYPERFRAMES';
      cardsEl.appendChild(leftRail);
      cardsEl.appendChild(rightRail);
    }} else if (l.component === 'RotatingGlobe') {{
      ctx.globalAlpha = alpha;
      drawGlobe(px, py, Math.min(W, H) * 0.19 * (l.scale || 0.9), p, accent);
      ctx.globalAlpha = 1;
    }} else if (l.component === 'ThreeDEmoji') {{
      ctx.globalAlpha = alpha;
      draw3DEmoji(px, py, Math.min(W, H) * 0.135 * (l.scale || 1.0), (tSec - l.start) / 0.45, tSec, l.emoji || '🤯', accent);
      ctx.globalAlpha = 1;
    }} else if (l.component === 'ExtrudedText3D') {{
      ctx.globalAlpha = alpha;
      drawExtrudedText3D(px, py, l.title || '3D SKILLS', l.scale || 1.0, p, tSec, accent);
      ctx.globalAlpha = 1;
    }} else if (l.component === 'ParticleVortex3D') {{
      ctx.globalAlpha = alpha;
      drawParticleVortex3D(px, py, Math.min(W, H) * 0.28 * (l.scale || 1.0), p, tSec, accent);
      ctx.globalAlpha = 1;
    }} else if (l.component === 'GridFloor3D') {{
      ctx.globalAlpha = alpha;
      drawGridFloor3D(px, py, l.scale || 1.0, tSec, accent);
      ctx.globalAlpha = 1;
    }} else if (l.component === 'Phone3D') {{
      const phone = document.createElement('div');
      phone.className = 'mg-phone3d';
      const ry = Math.sin(tSec * 2.2) * 18 - 8;
      const rx = Math.cos(tSec * 1.8) * 6 + 6;
      const sc = (l.scale || 0.85) * (0.88 + 0.12 * springPop((tSec - l.start) / 0.45));
      phone.style.left = px + 'px';
      phone.style.top = py + 'px';
      phone.style.opacity = String(alpha);
      phone.style.transform = `translate(-50%, -50%) perspective(950px) rotateY(${{ry.toFixed(1)}}deg) rotateX(${{rx.toFixed(1)}}deg) scale(${{sc.toFixed(3)}})`;
      phone.innerHTML = `<div class="screen"><div class="notch"></div><div><div style="font-family:Consolas,monospace;font-size:9px;color:${{accent}};letter-spacing:0.12em">MOTIONGURU 3D</div><div style="font-size:16px;font-weight:800;color:#fff;margin-top:4px">${{l.title || 'AI STUDIO'}}</div><div style="font-size:10px;color:#94a3b8;margin-top:2px">${{l.subtitle || 'Auto Edit Active'}}</div></div><div style="height:5px;border-radius:999px;background:rgba(255,255,255,0.12);overflow:hidden"><div style="width:${{Math.round(easeOut(p)*100)}}%;height:100%;background:${{accent}}"></div></div></div>`;
      cardsEl.appendChild(phone);
    }} else if (l.component === 'SkillCard3D') {{
      const sk = document.createElement('div');
      sk.className = 'mg-skill3d';
      const ry = Math.sin(tSec * 2.6) * 12;
      const rx = Math.cos(tSec * 2.0) * 5;
      const sc = (l.scale || 0.95) * (0.86 + 0.14 * springPop((tSec - l.start) / 0.45));
      sk.style.left = px + 'px';
      sk.style.top = py + 'px';
      sk.style.opacity = String(alpha);
      sk.style.borderColor = accent;
      sk.style.transform = `translate(-50%, -50%) perspective(900px) rotateY(${{ry.toFixed(1)}}deg) rotateX(${{rx.toFixed(1)}}deg) scale(${{sc.toFixed(3)}})`;
      sk.innerHTML = `<div style="font-family:Consolas,monospace;font-size:10px;letter-spacing:0.14em;color:${{accent}}">${{l.kicker || '3D SKILL ACTIVE'}}</div><div style="font-size:18px;font-weight:800;margin:3px 0">${{l.title || 'AI Auto-Director'}}</div><div style="font-size:11px;color:#94a3b8">${{l.subtitle || 'Depth + SFX + Captions'}}</div>`;
      cardsEl.appendChild(sk);
    }} else if (l.component === 'AudioWaveformBar') {{
      ctx.save();
      ctx.globalAlpha = alpha;
      const bars = 24;
      const barW = 4;
      const gap = 4;
      const totalW = bars * barW + (bars - 1) * gap;
      const sx = px - totalW / 2;
      ctx.fillStyle = accent;
      for (let b = 0; b < bars; b++) {{
        const wave = 0.28 + 0.72 * Math.abs(Math.sin(tSec * 9.5 + b * 0.58) * Math.cos(tSec * 4.2 + b * 0.31));
        const bh = 6 + wave * 24;
        ctx.fillRect(sx + b * (barW + gap), py - bh / 2, barW, bh);
      }}
      ctx.restore();
    }} else if (l.component === 'HudBadge' || l.component === 'LocationPinCard') {{
      const pill = document.createElement('div');
      pill.className = 'mg-pill';
      pill.style.left = px + 'px';
      pill.style.top = (py + (1 - entry) * 12) + 'px';
      pill.style.opacity = String(alpha);
      pill.style.borderColor = accent;
      const pulse = 0.55 + 0.45 * Math.sin(tSec * 7.5);
      pill.innerHTML = `<span class="mg-dot" style="background:${{accent}};opacity:${{pulse.toFixed(2)}}"></span><div><div class="kicker" style="color:${{accent}}">${{l.kicker || (l.component === 'LocationPinCard' ? 'LOCATION' : 'LIVE TELEMETRY')}}</div><div class="title">${{l.title || l.component}}</div></div>`;
      cardsEl.appendChild(pill);
    }} else if (l.component === 'AltitudeCounter') {{
      const fromVal = Number(l.from_val ?? 0);
      const toVal = Number(l.to_val ?? 12400);
      const unit = l.unit || 'FT';
      const cur = Math.round(fromVal + (toVal - fromVal) * easeOut(p));
      const box = document.createElement('div');
      box.className = 'mg-counter';
      box.style.left = px + 'px';
      box.style.top = (py + (1 - entry) * 14) + 'px';
      box.style.opacity = String(alpha);
      box.style.borderColor = accent;
      box.innerHTML = `<div class="kicker" style="color:${{accent}}">${{l.title || 'ALTITUDE'}}</div><div class="val">${{cur.toLocaleString('en-US')}} ${{unit}}</div><div class="track"><div class="fill" style="width:${{Math.round(easeOut(p) * 100)}}%;background:${{accent}}"></div></div>`;
      cardsEl.appendChild(box);
    }} else {{
      const card = document.createElement('div');
      card.className = 'mg-card';
      card.style.left = px + 'px';
      card.style.top = (py + (1 - entry) * 18) + 'px';
      card.style.opacity = String(alpha);
      card.style.borderColor = accent;
      card.innerHTML = `<div class="kicker" style="color:${{accent}}">${{l.component}}</div><div class="title">${{l.title || l.component}}</div><div class="sub">${{l.subtitle || 'MotionGuru Layer'}}</div>`;
      cardsEl.appendChild(card);
    }}
  }}

  const rendered3d = typeof window.__THREE_RENDER === 'function' ? window.__THREE_RENDER(threeLayers, tSec) : false;
  if (!rendered3d && threeLayers.length) {{
    for (const l of threeLayers) {{
      const lDur = Math.max(0.1, l.end - l.start);
      const lp = Math.max(0, Math.min(1, (tSec - l.start) / lDur));
      drawExtrudedText3D((l.position?.x ?? 0.5) * W, (l.position?.y ?? 0.25) * H, l.title || 'MOTIONGURU', l.scale || 1.0, lp, tSec, l.accent || '#38BDF8');
    }}
  }}

  const capCfg = (PROJECT.tracks && PROJECT.tracks.captions) || {{}};
  let capStyle = capCfg.style || 'active_word';
  const segs = capCfg.segments || [];
  let activeChunk = [];
  if (segs.length) {{
    for (const seg of segs) {{
      if (tSec >= seg.start && tSec <= seg.end + 0.10 && Array.isArray(seg.words) && seg.words.length) {{
        activeChunk = seg.words;
        if (seg.style) capStyle = seg.style;
        break;
      }}
    }}
  }} else {{
    const words = (PROJECT.transcript && PROJECT.transcript.words) || [];
    for (let i = 0; i < words.length; i += 4) {{
      const ch = words.slice(i, i + 4);
      if (ch.length && tSec >= ch[0].s && tSec <= ch[ch.length - 1].e + 0.3) {{
        activeChunk = ch;
        break;
      }}
    }}
  }}

  const FLUXO_STYLES = new Set([
    'lyrical_pop', 'center_script', 'script_lessons', 'hand_wiggle', 'hand_underline',
    'red_signature', 'glow_caps', 'italic_glow', 'mint_pop', 'paper_tags',
    'kinetic_stack', 'script_duo', 'ekdam', 'zyada', 'ink_flow', 'magazine'
  ]);

  if (activeChunk.length) {{
    capEl.style.display = 'flex';
    if (FLUXO_STYLES.has(capStyle)) {{
      capEl.className = 'fluxo';
      const focalIdx = Math.min(activeChunk.length - 1, Math.max(0, Math.floor(activeChunk.length / 2)));
      capEl.innerHTML = activeChunk.map((w, idx) => {{
        const hot = tSec >= w.s && tSec <= w.e + 0.14;
        const isFocal = idx === focalIdx;
        if (capStyle === 'paper_tags') {{
          const rot = idx % 2 === 0 ? -3 : 2.5;
          const bg = hot ? '#EA580C' : (isFocal ? '#C2410C' : '#292524');
          return `<span style="font-family:Georgia,serif;background:${{bg}};color:#fff;padding:4px 10px;border-radius:3px;transform:rotate(${{rot}}deg) scale(${{hot ? 1.07 : 1}});box-shadow:0 6px 14px rgba(0,0,0,0.65)">${{w.w}}</span>`;
        }}
        if (capStyle === 'script_duo' || capStyle === 'red_signature' || capStyle === 'center_script') {{
          const primaryCol = capStyle === 'script_duo' ? '#FDE047' : (capStyle === 'red_signature' ? '#EF4444' : '#FFFFFF');
          const scriptCol = capStyle === 'red_signature' ? '#FFFFFF' : '#F43F5E';
          if (isFocal || hot) {{
            return `<span style="font-family:'Brush Script MT','Segoe Script',Georgia,cursive;font-style:italic;font-size:${{Math.round(H * 0.044)}}px;color:${{scriptCol}};transform:rotate(-5deg) scale(${{hot ? 1.08 : 1.02}});text-shadow:0 4px 16px rgba(0,0,0,0.95)">${{w.w}}</span>`;
          }}
          return `<span style="font-family:Impact,'Arial Black',sans-serif;text-transform:uppercase;font-size:${{Math.round(H * 0.036)}}px;color:${{primaryCol}};letter-spacing:0.01em">${{w.w}}</span>`;
        }}
        if (capStyle === 'mint_pop' || capStyle === 'kinetic_stack' || capStyle === 'zyada') {{
          const accent = capStyle === 'kinetic_stack' ? '#A3E635' : '#34D399';
          const col = (hot || isFocal) ? accent : '#FFFFFF';
          return `<span style="font-family:Impact,'Arial Black',sans-serif;text-transform:uppercase;font-size:${{Math.round(H * (hot ? 0.040 : 0.033))}}px;color:${{col}};text-shadow:0 0 18px ${{hot ? accent + '99' : 'rgba(0,0,0,0.9)'}}">${{w.w}}</span>`;
        }}
        if (capStyle === 'hand_underline' || capStyle === 'hand_wiggle') {{
          const tilt = capStyle === 'hand_wiggle' ? Math.sin(tSec * 12 + idx) * 2.5 : 0;
          const border = (capStyle === 'hand_underline' && (hot || isFocal)) ? 'border-bottom:4px solid #F97316;padding-bottom:2px;' : '';
          return `<span style="font-family:'Segoe Print','Comic Sans MS',cursive;font-size:${{Math.round(H * 0.031)}}px;color:${{hot ? '#38BDF8' : '#FFFFFF'}};transform:rotate(${{tilt.toFixed(1)}}deg);${{border}}">${{w.w}}</span>`;
        }}
        // lyrical_pop / ekdam / magazine / ink_flow / italic_glow / glow_caps / script_lessons
        const col = hot ? '#38BDF8' : (isFocal ? '#FBBF24' : '#F8FAFC');
        return `<span style="font-family:Georgia,serif;font-style:${{isFocal ? 'italic' : 'normal'}};font-size:${{Math.round(H * (hot ? 0.036 : 0.030))}}px;color:${{col}}">${{w.w}}</span>`;
      }}).join('');
    }} else {{
      capEl.className = '';
      capEl.innerHTML = activeChunk.map((w) => {{
        const hot = tSec >= w.s && tSec <= w.e + 0.14;
        return `<span class="${{hot ? 'hot' : ''}}" style="color:${{hot ? '#38BDF8' : '#FFFFFF'}}">${{w.w}}</span>`;
      }}).join('');
    }}
  }} else {{
    capEl.style.display = 'none';
  }}
}};

window.__seekTo(0);
</script>
</body>
</html>
"""


def render_project_html_chromium(
    project: dict[str, Any],
    output_path: Path,
    *,
    fps: int | None = None,
) -> dict[str, Any]:
    """Render Schema 2.0 timeline using Chromium HTML5/Canvas + FFmpeg (Apache-2.0 compatible path)."""
    validate_project(project)
    node_bin = shutil.which("node")
    if not node_bin or not CAPTURE_SCRIPT.is_file():
        raise RuntimeError("Node.js or scripts/capture_html_frames.mjs missing for chromium_html render backend")

    meta = project["metadata"]
    width = int(meta.get("width", 720))
    height = int(meta.get("height", 1280))
    use_fps = int(fps or meta.get("fps", 24))
    duration = float(meta.get("duration", 4.0))
    total_frames = max(1, int(math.ceil(duration * use_fps)))

    source_media = None
    if project.get("source_media"):
        cand = Path(project["source_media"][0].get("path", ""))
        if cand.is_file():
            source_media = cand

    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mguru-html-") as tmp:
        tmp_dir = Path(tmp)
        html_path = tmp_dir / "scene.html"
        frames_dir = tmp_dir / "frames"
        html_path.write_text(compile_project_to_html(project, transparent_bg=source_media is not None), encoding="utf-8")

        subprocess.run(
            [node_bin, str(CAPTURE_SCRIPT), str(html_path), str(frames_dir), str(width), str(height), str(use_fps), str(total_frames)],
            check=True,
        )

        raw_mp4 = tmp_dir / "html_comp.mp4"
        if source_media is not None:
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-i", str(source_media),
                "-framerate", str(use_fps), "-i", str(frames_dir / "frame_%05d.png"),
                "-filter_complex", f"[0:v]fps={use_fps},scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}[bg];[bg][1:v]overlay=0:0:shortest=1[vout]",
                "-map", "[vout]", "-map", "0:a?",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-t", f"{duration:.3f}", "-movflags", "+faststart", str(raw_mp4),
            ]
        else:
            cmd = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
                "-framerate", str(use_fps), "-i", str(frames_dir / "frame_%05d.png"),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                "-an", "-movflags", "+faststart", str(raw_mp4),
            ]
        subprocess.run(cmd, check=True)

        sfx_events = project.get("tracks", {}).get("sfx_events", [])
        music_cfg = project.get("tracks", {}).get("music")
        music_path = Path(music_cfg["path"]) if isinstance(music_cfg, dict) and music_cfg.get("path") else None
        mix_timeline_audio(
            raw_mp4,
            out,
            sfx_events=sfx_events,
            music_path=music_path,
            keep_original_voice=bool(project.get("export_settings", {}).get("keep_original_voice", True)),
            target_lufs=float(project.get("export_settings", {}).get("loudness_lufs", -14.0)),
        )

    return {
        "output": str(out),
        "backend": "chromium_html",
        "duration": duration,
        "frames": total_frames,
        "width": width,
        "height": height,
        "fps": use_fps,
    }


def render_project_pipe_chromium(
    project: dict[str, Any],
    output_path: Path,
    *,
    fps: int | None = None,
    matte_video: Path | None = None,
) -> dict[str, Any]:
    """Zero-disk image2pipe Chromium-to-FFmpeg stream renderer (supports optional presenter alpha matte compositing)."""
    validate_project(project)
    node_bin = shutil.which("node")
    if not node_bin or not PIPE_SCRIPT.is_file():
        raise RuntimeError("Node.js or scripts/stream_canvas_frames.mjs missing for chromium_pipe render backend")

    meta = project["metadata"]
    width = int(meta.get("width", 720))
    height = int(meta.get("height", 1280))
    use_fps = int(fps or meta.get("fps", 24))
    duration = float(meta.get("duration", 4.0))
    total_frames = max(1, int(math.ceil(duration * use_fps)))

    source_media = None
    if project.get("source_media"):
        cand = Path(project["source_media"][0].get("path", ""))
        if cand.is_file():
            source_media = cand

    matte_path = Path(matte_video).resolve() if matte_video and Path(matte_video).is_file() else None
    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mguru-pipe-") as tmp:
        tmp_dir = Path(tmp)
        html_path = tmp_dir / "scene.html"
        raw_mp4 = tmp_dir / "pipe_comp.mp4"
        html_path.write_text(compile_project_to_html(project, transparent_bg=source_media is not None), encoding="utf-8")

        cmd = [node_bin, str(PIPE_SCRIPT), str(html_path), str(raw_mp4), str(width), str(height), str(use_fps), str(total_frames)]
        if source_media is not None:
            cmd.append(str(source_media))
            if matte_path is not None:
                cmd.append(str(matte_path))
        subprocess.run(cmd, check=True)

        sfx_events = project.get("tracks", {}).get("sfx_events", [])
        music_cfg = project.get("tracks", {}).get("music")
        music_path = Path(music_cfg["path"]) if isinstance(music_cfg, dict) and music_cfg.get("path") else None
        mix_timeline_audio(
            raw_mp4,
            out,
            sfx_events=sfx_events,
            music_path=music_path,
            keep_original_voice=bool(project.get("export_settings", {}).get("keep_original_voice", True)),
            target_lufs=float(project.get("export_settings", {}).get("loudness_lufs", -14.0)),
        )

    return {
        "output": str(out),
        "backend": "chromium_pipe",
        "duration": duration,
        "frames": total_frames,
        "width": width,
        "height": height,
        "fps": use_fps,
    }


def render_project_still_chromium(
    project: dict[str, Any],
    output_png: Path,
    *,
    timestamp_sec: float = 0.0,
) -> dict[str, Any]:
    """Render a single deterministic PNG still frame at timestamp_sec for visual QA before full encode."""
    validate_project(project)
    node_bin = shutil.which("node")
    if not node_bin or not PIPE_SCRIPT.is_file():
        raise RuntimeError("Node.js or scripts/stream_canvas_frames.mjs missing")

    meta = project["metadata"]
    width = int(meta.get("width", 720))
    height = int(meta.get("height", 1280))
    use_fps = int(meta.get("fps", 24))
    out_png = Path(output_png).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="mguru-still-") as tmp:
        html_path = Path(tmp) / "scene.html"
        html_path.write_text(compile_project_to_html(project, transparent_bg=False), encoding="utf-8")
        subprocess.run(
            [node_bin, str(PIPE_SCRIPT), str(html_path), str(out_png), str(width), str(height), str(use_fps), "still", f"{float(timestamp_sec):.3f}"],
            check=True,
        )
    return {"still": str(out_png), "timestamp": timestamp_sec}
