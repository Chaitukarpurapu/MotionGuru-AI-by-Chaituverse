export interface ThreeGlobeConfig {
  radius: number;
  rings: number;
  particles: number;
  accent: string;
  secondary: string;
  neuralLines: boolean;
  lowSpec: boolean;
}

export const DEFAULT_GLOBE_CONFIG: ThreeGlobeConfig = {
  radius: 1.45,
  rings: 12,
  particles: 36,
  accent: '#38BDF8',
  secondary: '#8B5CF6',
  neuralLines: true,
  lowSpec: false,
};

export function globeSnippet(cfg: ThreeGlobeConfig = DEFAULT_GLOBE_CONFIG): string {
  return `// Three.js Deterministic Rotating Globe (MIT - MotionGuru AI)
const geo = new THREE.SphereGeometry(${cfg.radius}, ${cfg.lowSpec ? 16 : 32}, ${cfg.lowSpec ? 12 : 24});
const wire = new THREE.MeshBasicMaterial({ color: "${cfg.accent}", wireframe: true, transparent: true, opacity: 0.45 });
const globe = new THREE.Mesh(geo, wire);
globe.rotation.y = frameProgress * Math.PI * 2;`;
}
