export const API_BASE = process.env.NEXT_PUBLIC_MOTIONGURU_API_URL || 'http://127.0.0.1:8000';

export interface CaptionStyleItem {
  id: string;
  index: number;
  name: string;
  font: string;
  size: number;
  primary: string;
  accent: string;
  outline: string;
  wordsPerLine: number;
  mode?: string;
  uppercase?: boolean;
  italic?: boolean;
  stacked?: boolean;
  boxBg?: string;
}

export const CAPTION_STYLES: CaptionStyleItem[] = [
  { id: 'word_kinetic', index: 1, name: 'Word-by-Word Kinetic', font: 'Arial', size: 78, primary: '#FFFFFF', accent: '#8B5CF6', outline: '#000000', wordsPerLine: 3, mode: 'active_word' },
  { id: 'active_word', index: 2, name: 'Active-Word Highlighting', font: 'Arial', size: 74, primary: '#E5E7EB', accent: '#38BDF8', outline: '#090A0F', wordsPerLine: 4, mode: 'active_word' },
  { id: 'karaoke', index: 3, name: 'Karaoke Captions', font: 'Arial', size: 68, primary: '#FFFFFF', accent: '#FACC15', outline: '#000000', wordsPerLine: 5, mode: 'karaoke' },
  { id: 'bold_podcast', index: 4, name: 'Bold Podcast Captions', font: 'Arial', size: 86, primary: '#FFFFFF', accent: '#F97316', outline: '#111115', wordsPerLine: 3, uppercase: true },
  { id: 'cinematic', index: 5, name: 'Cinematic Subtitles', font: 'Georgia', size: 52, primary: '#F3E9D2', accent: '#E5C17A', outline: '#000000', wordsPerLine: 8 },
  { id: 'editorial', index: 6, name: 'Editorial Typography', font: 'Georgia', size: 64, primary: '#F5F5F7', accent: '#A78BFA', outline: '#090A0F', wordsPerLine: 5 },
  { id: 'oversized_masked', index: 7, name: 'Oversized Masked Typography', font: 'Arial', size: 108, primary: '#FFFFFF', accent: '#38BDF8', outline: '#090A0F', wordsPerLine: 2, uppercase: true },
  { id: 'extruded_3d', index: 8, name: '3D Extruded Text', font: 'Arial', size: 82, primary: '#FFFFFF', accent: '#8B5CF6', outline: '#312E81', wordsPerLine: 3 },
  { id: 'behind_presenter', index: 9, name: 'Text Behind Presenter', font: 'Arial', size: 112, primary: '#E2E8F0', accent: '#38BDF8', outline: '#090A0F', wordsPerLine: 2 },
  { id: 'typewriter', index: 10, name: 'Typewriter Captions', font: 'monospace', size: 56, primary: '#E5E7EB', accent: '#34D399', outline: '#090A0F', wordsPerLine: 6, mode: 'typewriter' },
  { id: 'handwritten', index: 11, name: 'Handwritten Captions', font: 'cursive', size: 64, primary: '#FEF3C7', accent: '#F59E0B', outline: '#111827', wordsPerLine: 4, italic: true },
  { id: 'gradient', index: 12, name: 'Gradient Captions', font: 'Arial', size: 74, primary: '#A78BFA', accent: '#38BDF8', outline: '#090A0F', wordsPerLine: 4 },
  { id: 'minimal_mono', index: 13, name: 'Minimal Monochrome', font: 'Arial', size: 50, primary: '#E4E4E7', accent: '#FFFFFF', outline: '#09090B', wordsPerLine: 7 },
  { id: 'animated_outline', index: 14, name: 'Animated Outlined', font: 'Arial', size: 80, primary: '#090A0F', accent: '#38BDF8', outline: '#38BDF8', wordsPerLine: 3 },
  { id: 'glassmorphism', index: 15, name: 'Glassmorphism Captions', font: 'Arial', size: 60, primary: '#F8FAFC', accent: '#8B5CF6', outline: '#0F172A', wordsPerLine: 5, boxBg: 'rgba(15, 23, 42, 0.72)' },
  { id: 'meme', index: 16, name: 'Meme Captions', font: 'Impact, Arial', size: 84, primary: '#FFFFFF', accent: '#FACC15', outline: '#000000', wordsPerLine: 4, uppercase: true },
  { id: 'documentary', index: 17, name: 'Documentary Captions', font: 'Georgia', size: 56, primary: '#E7E5E4', accent: '#D6D3D1', outline: '#0C0A09', wordsPerLine: 7, boxBg: 'rgba(12, 10, 9, 0.78)' },
  { id: 'luxury_fashion', index: 18, name: 'Luxury Fashion Captions', font: 'Georgia', size: 58, primary: '#F7E7CE', accent: '#D4AF37', outline: '#09090B', wordsPerLine: 5, uppercase: true },
  { id: 'finance', index: 19, name: 'Finance Captions', font: 'Arial', size: 66, primary: '#FFFFFF', accent: '#10B981', outline: '#090A0F', wordsPerLine: 4 },
  { id: 'emotional_story', index: 20, name: 'Emotional Storytelling', font: 'Georgia', size: 58, primary: '#F8FAFC', accent: '#F472B6', outline: '#090A0F', wordsPerLine: 6, italic: true },
  { id: 'vertical_stacked', index: 21, name: 'Vertical Stacked', font: 'Arial', size: 76, primary: '#FFFFFF', accent: '#8B5CF6', outline: '#090A0F', wordsPerLine: 2, stacked: true },
  { id: 'dynamic_scale', index: 22, name: 'Dynamic Text Scaling', font: 'Arial', size: 78, primary: '#FFFFFF', accent: '#38BDF8', outline: '#000000', wordsPerLine: 3, mode: 'active_word' },
  { id: 'letter_stagger', index: 23, name: 'Letter-by-Letter Animation', font: 'monospace', size: 62, primary: '#F8FAFC', accent: '#A78BFA', outline: '#090A0F', wordsPerLine: 4, mode: 'letter' },
  { id: 'emoji_enhanced', index: 24, name: 'Emoji-Enhanced Captions', font: 'Arial', size: 68, primary: '#FFFFFF', accent: '#FACC15', outline: '#000000', wordsPerLine: 4 },
  { id: 'native_telugu', index: 25, name: 'Native Telugu Typography', font: 'Nirmala UI, sans-serif', size: 66, primary: '#FFFFFF', accent: '#F59E0B', outline: '#090A0F', wordsPerLine: 4 },
  { id: 'newspaper_headline', index: 26, name: 'Newspaper Headline', font: 'Georgia', size: 64, primary: '#111827', accent: '#DC2626', outline: '#F5F2EB', wordsPerLine: 4, boxBg: 'rgba(245, 242, 235, 0.94)' },
  { id: 'cutout_collage', index: 27, name: 'Cutout Collage', font: 'Arial', size: 72, primary: '#111827', accent: '#8B5CF6', outline: '#FFFFFF', wordsPerLine: 3, boxBg: 'rgba(250, 250, 249, 0.95)' },
  { id: 'number_counter', index: 28, name: 'Number Counter Captions', font: 'Arial', size: 78, primary: '#FFFFFF', accent: '#10B981', outline: '#090A0F', wordsPerLine: 4 },
  { id: 'marker_highlight', index: 29, name: 'Animated Marker Highlights', font: 'Arial', size: 68, primary: '#FFFFFF', accent: '#FDE047', outline: '#090A0F', wordsPerLine: 4, mode: 'pill' },
  { id: 'minimal_pro', index: 30, name: 'Minimal Professional', font: 'Arial', size: 52, primary: '#F4F4F5', accent: '#38BDF8', outline: '#090A0F', wordsPerLine: 6 },
];

export interface SignatureCaptionPreset {
  id: string;
  name: string;
  badge?: 'NEW' | 'POPULAR';
  layout:
    | 'vertical_lyric'
    | 'dual_script'
    | 'script_overlay'
    | 'hand_wiggle'
    | 'hand_underline'
    | 'red_signature'
    | 'glow_caps'
    | 'italic_glow'
    | 'mint_pop'
    | 'paper_tags'
    | 'kinetic_stack'
    | 'script_duo'
    | 'ekdam'
    | 'zyada'
    | 'ink_flow'
    | 'magazine';
  glowColor: string;
  primary: string;
  accent: string;
  sampleLines: [string, string, string];
  desc: string;
}

export const SIGNATURE_CAPTION_PRESETS: SignatureCaptionPreset[] = [
  { id: 'lyrical_pop', name: 'Lyrical Pop', badge: 'NEW', layout: 'vertical_lyric', glowColor: 'rgba(67,56,202,0.45)', primary: '#F8FAFC', accent: '#38BDF8', sampleLines: ['zaroorat', 'hi nahi', 'hai.'], desc: 'Crisp stacked lyric beat with clean vertical timing.' },
  { id: 'center_script', name: 'Center Script', badge: 'NEW', layout: 'dual_script', glowColor: 'rgba(13,148,136,0.42)', primary: '#FFFFFF', accent: '#EF4444', sampleLines: ['tum ek', 'video', 'banao'], desc: 'Minimal sans lead paired with vivid tilted brush script.' },
  { id: 'script_lessons', name: 'Script Lessons', badge: 'NEW', layout: 'script_overlay', glowColor: 'rgba(148,163,184,0.34)', primary: '#FFFFFF', accent: '#EF4444', sampleLines: ['Are', 'THE REAL LESSONS', 'now'], desc: 'Delicate script whisper layered over bold red caps.' },
  { id: 'hand_wiggle', name: 'Hand Wiggle', badge: 'NEW', layout: 'hand_wiggle', glowColor: 'rgba(15,118,110,0.42)', primary: '#FFFFFF', accent: '#38BDF8', sampleLines: ['eclipses', 'algorithm', 'views'], desc: 'Expressive handwritten flow with playful curve tilt.' },
  { id: 'hand_underline', name: 'Hand Underline', badge: 'NEW', layout: 'hand_underline', glowColor: 'rgba(49,46,129,0.48)', primary: '#FFFFFF', accent: '#F97316', sampleLines: ['beats', 'algorithm', 'views'], desc: 'Casual marker script accented with glowing brush underline.' },
  { id: 'red_signature', name: 'Red Signature', badge: 'NEW', layout: 'red_signature', glowColor: 'rgba(136,19,55,0.48)', primary: '#EF4444', accent: '#FFFFFF', sampleLines: ['BUT YOU NEED TO', 'Love Hard', ''], desc: 'Bold condensed red headline with white script overlay.' },
  { id: 'glow_caps', name: 'Glow Caps', badge: 'NEW', layout: 'glow_caps', glowColor: 'rgba(15,118,110,0.45)', primary: '#FFFFFF', accent: '#A7F3D0', sampleLines: ['WHAT DO', 'YOU ALL', 'THINK'], desc: 'Wide-tracked uppercase lockup with soft ethereal glow.' },
  { id: 'italic_glow', name: 'Italic Glow', badge: 'NEW', layout: 'italic_glow', glowColor: 'rgba(6,95,70,0.44)', primary: '#E2E8F0', accent: '#FFFFFF', sampleLines: ['has', 'enough', 'power'], desc: 'Editorial italic whisper contrasted against bold glow.' },
  { id: 'mint_pop', name: 'Mint Pop', badge: 'NEW', layout: 'mint_pop', glowColor: 'rgba(4,120,87,0.48)', primary: '#FFFFFF', accent: '#34D399', sampleLines: ['apne', 'SCHOOL', 'me'], desc: 'Giant mint-emerald hero word popping between tight tags.' },
  { id: 'paper_tags', name: 'Paper Tags', badge: 'NEW', layout: 'paper_tags', glowColor: 'rgba(55,48,163,0.45)', primary: '#FFFFFF', accent: '#EA580C', sampleLines: ["i'm", 'back', 'with'], desc: 'Tilted warm-kraft taped paper blocks per spoken word.' },
  { id: 'kinetic_stack', name: 'Kinetic Stack', badge: 'POPULAR', layout: 'kinetic_stack', glowColor: 'rgba(20,83,45,0.48)', primary: '#FFFFFF', accent: '#A3E635', sampleLines: ['PURE', 'KINETIC', 'ENERGY'], desc: 'Full-width condensed slam with acid-lime keyword hit.' },
  { id: 'script_duo', name: 'Script Duo', badge: 'POPULAR', layout: 'script_duo', glowColor: 'rgba(88,28,135,0.50)', primary: '#FDE047', accent: '#F43F5E', sampleLines: ["I'M BACK", 'With', 'AI'], desc: 'Yellow condensed power block crossed by coral script.' },
  { id: 'ekdam', name: 'Ekdam', badge: 'NEW', layout: 'ekdam', glowColor: 'rgba(6,78,59,0.45)', primary: '#FFFFFF', accent: '#FB923C', sampleLines: ['So', 'Incredibly', 'Good'], desc: 'Crisp warm amber focal emphasis with delicate script sub.' },
  { id: 'zyada', name: 'Zyada', badge: 'NEW', layout: 'zyada', glowColor: 'rgba(120,53,15,0.45)', primary: '#FFFFFF', accent: '#34D399', sampleLines: ['KEEP IT', 'HYPER CLEAN', ''], desc: 'Cyber-clean wide uppercase punch with neon mint glow.' },
  { id: 'ink_flow', name: 'Ink Flow', badge: 'NEW', layout: 'ink_flow', glowColor: 'rgba(51,65,85,0.48)', primary: '#E2E8F0', accent: '#FFFFFF', sampleLines: ['felt', 'Forever', 'in a moment'], desc: 'Flowing calligraphic centerpiece with light clean flanking.' },
  { id: 'magazine', name: 'Magazine', badge: 'POPULAR', layout: 'magazine', glowColor: 'rgba(20,83,45,0.42)', primary: '#FFFFFF', accent: '#34D399', sampleLines: ['That', 'EVERYTHING', 'you make sense'], desc: 'Luxury print serif paired with tracked geometric sans.' },
];

export const THREE_D_EMOJIS = [
  { id: 'mindblown', emoji: '🤯', name: '3D Mind Blown', glow: '#F59E0B', sfx: 'cinematic_hit', desc: 'Clay glossy pop with amber sparkle burst.' },
  { id: 'rocket', emoji: '🚀', name: '3D Rocket Launch', glow: '#38BDF8', sfx: 'whoosh', desc: 'Diagonal upward launch tilt with cyan thrust halo.' },
  { id: 'fire', emoji: '🔥', name: '3D Viral Fire', glow: '#F97316', sfx: 'whoosh_impact', desc: 'Warm ember glow for high-energy hooks.' },
  { id: 'idea', emoji: '💡', name: '3D Big Idea', glow: '#FACC15', sfx: 'notification', desc: 'Radiant insight bulb with golden chime.' },
  { id: 'bolt', emoji: '⚡', name: '3D Automation Bolt', glow: '#A855F7', sfx: 'glitch', desc: 'Fast electric pulse for workflow beats.' },
  { id: 'money', emoji: '💰', name: '3D Rupee / Bag', glow: '#10B981', sfx: 'money', desc: 'Crisp finance reward pop in green specular lighting.' },
  { id: 'sparkles', emoji: '✨', name: '3D Magic Gloss', glow: '#38BDF8', sfx: 'pop', desc: 'Orbital star shimmer for reveal moments.' },
  { id: 'target', emoji: '🎯', name: '3D Bullseye Hook', glow: '#EF4444', sfx: 'click', desc: 'Crisp focus lock badge for CTA lines.' },
  { id: 'mic', emoji: '🎙️', name: '3D Studio Mic', glow: '#8B5CF6', sfx: 'pop', desc: 'Podcast & creator narration opener.' },
  { id: 'robot', emoji: '🤖', name: '3D AI Agent', glow: '#38BDF8', sfx: 'digital_interface', desc: 'Floating autonomous helper mark.' },
];

export const THREE_D_SKILLS = [
  { id: 'Studio3DStage', name: '3D Wet Mirror Studio Monolith', category: 'Three.js WebGL', desc: 'Real extruded SVGLoader TTF typography on a Reflector wet studio floor with overhead spotlight cones and impact debris.' },
  { id: 'MetalType3D', name: 'Floating Chrome 3D Typography', category: 'Three.js WebGL', desc: 'Offline TTF-to-3D beveled chrome headlines oscillating in 3D space over live footage.' },
  { id: 'GeoMapPin', name: 'Behind-Presenter Geo Radar Map', category: 'Behind-Presenter Depth', desc: 'Zooming dark obsidian regional vector map + sonar pin + parabolic flight path composited behind speaker matte.' },
  { id: 'BehindTypeMask', name: 'Behind-Head Parallax Type', category: 'Behind-Presenter Depth', desc: 'Oversized condensed headline occluded cleanly behind MediaPipe/GrabCut presenter foreground cutout.' },
  { id: 'PhysicalInsert', name: 'Editorial Paper Insert Card', category: 'HyperFrames Style', desc: 'Tactile kraft paper card with masking tape and red marker ring synced to contrast beats.' },
  { id: 'RackFocusCard', name: 'Depth-of-Field Rack Focus', category: 'HyperFrames Style', desc: 'Two-plane depth blur rack shifting softly from background context onto sharp keyword title.' },
  { id: 'RewindGlitchCut', name: 'VHS Rewind & RGB Glitch Cut', category: 'CapCut Transition', desc: 'Film sprockets, chromatic static bands, and << AUTO-EDIT HUD transition bridge.' },
  { id: 'EdgeMicroCredit', name: 'Vertical Telemetry Edge Rails', category: 'HyperFrames Style', desc: 'Subtle rotated 9px monospace project credits pinned cleanly to left/right 9:16 margins.' },
  { id: 'ThreeDEmoji', name: '3D Glossy Emoji Pop', category: '3D Emoji', desc: 'Lit clay orb frame + specular rim light + orbital sparkles + spring bounce.' },
  { id: 'ExtrudedText3D', name: '3D Extruded Typography', category: '3D Type', desc: '10-slice Z-depth metallic extrusion behind or above the speaker.' },
  { id: 'Phone3D', name: '3D Isometric Phone Showcase', category: '3D Device', desc: 'Animated perspective titanium smartphone rotating gently with live UI card.' },
  { id: 'SkillCard3D', name: '3D Holographic Skill Card', category: '3D Motion', desc: 'Perspective tilted obsidian badge with progress ring & glass sweep.' },
  { id: 'ParticleVortex3D', name: '3D Depth Particle Vortex', category: '3D Depth', desc: 'Deterministic Z-sorted bokeh field creating spatial depth on CPU.' },
  { id: 'GridFloor3D', name: '3D Perspective Cyber Grid', category: '3D Scene', desc: 'Vanishing-point luminous horizon plane beneath UI/subject cutouts.' },
];

export interface ShotRecipeItem {
  id: string;
  title: string;
  category: '3D Stage' | 'Behind Presenter' | 'HyperFrames' | 'CapCut Transitions' | 'UI & Device';
  inspiredBy: string;
  licenseStack: string;
  desc: string;
  component: string;
  layerPreset: Record<string, unknown>;
}

export const SHOT_RECIPES: ShotRecipeItem[] = [
  {
    id: 'wet_mirror_monolith',
    title: 'Wet Mirror Floor 3D Monolith Slam',
    category: '3D Stage',
    inspiredBy: '3d-type-v1.mp4',
    licenseStack: 'Three.js MIT + FontTools MIT (0 seat limit)',
    desc: 'Extrudes any Windows/Linux TTF headline via SVGLoader into beveled chrome monoliths landing onto a Reflector wet studio floor with overhead volumetric spotlight beams.',
    component: 'Studio3DStage',
    layerPreset: { type: 'threejs', component: 'Studio3DStage', title: 'GURU', finish: 'chrome', theme: 'emerald', start: 0.0, end: 3.3, position: { x: 0.5, y: 0.45 }, accent: '#34D399' },
  },
  {
    id: 'eluru_geo_behind',
    title: 'Behind-Speaker Zooming Geo Pin Map',
    category: 'Behind Presenter',
    inspiredBy: 'CapCut Depth + Geo Map Edits',
    licenseStack: 'MediaPipe Tasks Apache-2.0 + Canvas 2D',
    desc: 'Extracts temporal presenter alpha matte via selfie_segmenter.tflite and composites an animated regional vector radar map + glowing city pin + sky arc behind the speaker silhouette.',
    component: 'GeoMapPin',
    layerPreset: { type: 'motion', component: 'GeoMapPin', title: 'ELURU, AP', coords: '16.71°N  81.09°E', depth: 'behind_presenter', start: 2.65, end: 7.05, position: { x: 0.5, y: 0.44 }, pin_x: 0.77, pin_y: 0.34, accent: '#F43F5E' },
  },
  {
    id: 'behind_head_title',
    title: 'Oversized Typography Behind Presenter',
    category: 'Behind Presenter',
    inspiredBy: '@liu8in HyperFrames',
    licenseStack: 'MediaPipe Apache-2.0 + Dual-Plane FFmpeg Pipe',
    desc: 'Slides high-contrast tracked display typography across the horizon behind the subject neck/shoulders while keeping hair and hand gestures crisp in front.',
    component: 'BehindTypeMask',
    layerPreset: { type: 'motion', component: 'BehindTypeMask', title: 'ELURU', depth: 'behind_presenter', start: 2.65, end: 7.05, position: { x: 0.5, y: 0.175 }, scale: 1.05, accent: '#38BDF8' },
  },
  {
    id: 'paper_insert_mark',
    title: 'Physical Paper Calendar / Note Insert',
    category: 'HyperFrames',
    inspiredBy: '@liu8in 00:18 Analog Insert',
    licenseStack: 'Pure HTML5/CSS MIT (0 external assets)',
    desc: 'Warm kraft paper sheet with masking tape corner and tilted red hand-drawn circle callout to contrast manual 4-hour edits against AI automation.',
    component: 'PhysicalInsert',
    layerPreset: { type: 'editorial', component: 'PhysicalInsert', kicker: 'MANUAL TIMELINE', title: '4 HRS / REEL', subtitle: 'Keyframes + captions + SFX', start: 7.45, end: 11.0, position: { x: 0.22, y: 0.2 }, tilt: -4.0 },
  },
  {
    id: 'rack_focus_clouds',
    title: 'Two-Plane Rack Focus Keyword Snap',
    category: 'HyperFrames',
    inspiredBy: '@liu8in 00:38 Rack Focus',
    licenseStack: 'HTML5 Glassmorphism + Motion Engine MIT',
    desc: 'Smoothly blurs background phrase depth while pulling razor-sharp focus onto the hero brand keyword.',
    component: 'RackFocusCard',
    layerPreset: { type: 'motion', component: 'RackFocusCard', kicker: '1 PROMPT -> AUTOMATED', title: 'MOTIONGURU AI', start: 11.4, end: 16.5, position: { x: 0.73, y: 0.15 }, accent: '#34D399' },
  },
  {
    id: 'rewind_glitch_cut',
    title: 'VHS Sprocket Rewind & RGB Cut',
    category: 'CapCut Transitions',
    inspiredBy: '3d-type-v1.mp4 00:15 + CapCut',
    licenseStack: 'HTML5 Canvas + Sound Vault SFX MIT',
    desc: '0.36s high-energy rewind bridge with moving RGB chromatic static bars, film sprockets, and glitch flicker sound effect.',
    component: 'RewindGlitchCut',
    layerPreset: { type: 'transition', component: 'RewindGlitchCut', title: '<< AUTO-EDIT', start: 11.02, end: 11.38, position: { x: 0.5, y: 0.14 }, accent: '#EF4444' },
  },
  {
    id: 'floating_chrome_type',
    title: 'Chrome Bevel 3D Headline Over Footage',
    category: '3D Stage',
    inspiredBy: 'Three.js Motion Promos',
    licenseStack: 'Three.js MIT + FontTools MIT',
    desc: 'Transparent WebGL overlay casting angular rim light across custom TTF 3D letters hovering over talking-head hooks.',
    component: 'MetalType3D',
    layerPreset: { type: 'threejs', component: 'MetalType3D', title: 'AI EVOLVE', finish: 'chrome', start: 0.35, end: 2.45, position: { x: 0.5, y: 0.11 }, accent: '#38BDF8' },
  },
  {
    id: 'phone3d_orbit',
    title: 'Isometric 3D Phone UI Card Showcase',
    category: 'UI & Device',
    inspiredBy: 'video-shotcraft UI Entrance',
    licenseStack: 'CSS Perspective 3D MIT',
    desc: 'Self-contained rotating dark obsidian phone frame with dynamic progress fill synced directly to product explanation beats.',
    component: 'Phone3D',
    layerPreset: { type: 'threejs', component: 'Phone3D', title: 'MotionGuru 3D', subtitle: 'Script Duo + Pro FX', start: 19.35, end: 22.35, position: { x: 0.2, y: 0.22 }, scale: 0.72, accent: '#38BDF8' },
  },
];

export const CAMERA_PRESETS = [
  { id: 'dolly_in', index: 1, name: 'Dolly In', mode: 'real_3d', desc: 'Physical camera translation along Z-axis toward 3D subject.', speed: 1.0, easing: 'ease-in-out', useCase: 'Product showcase & 3D scene immersion' },
  { id: 'dolly_out', index: 2, name: 'Dolly Out', mode: 'real_3d', desc: 'Physical backward camera translation revealing wider 3D environment.', speed: 0.9, easing: 'ease-out', useCase: 'Context reveal & ending pullback' },
  { id: 'push_in', index: 3, name: 'Push In', mode: '2d_simulated', desc: 'Smooth 1.00 -> 1.12 scale interpolation applied to flat footage.', speed: 0.8, easing: 'ease-in-out', useCase: 'Talking-head emphasis without cutting' },
  { id: 'pull_out', index: 4, name: 'Pull Out', mode: '2d_simulated', desc: 'Smooth 1.12 -> 1.00 scale release on flat video.', speed: 0.8, easing: 'ease-out', useCase: 'Transitioning out of intense point' },
  { id: 'punch_zoom', index: 5, name: 'Punch Zoom', mode: '2d_simulated', desc: 'Snappy 1.00 -> 1.18 crop punch synced to vocal transients.', speed: 1.8, easing: 'ease-out', useCase: 'Hook energy & keyword impact' },
  { id: 'crash_zoom', index: 6, name: 'Crash Zoom', mode: '2d_simulated', desc: 'Rapid exponential zoom burst (1.00 -> 1.38) with motion feel.', speed: 2.4, easing: 'ease-in', useCase: 'Comedy / shock beat' },
  { id: 'slow_cinematic_zoom', index: 7, name: 'Slow Cinematic Zoom', mode: '2d_simulated', desc: 'Imperceptible 1.00 -> 1.06 creep over 4–8 seconds.', speed: 0.35, easing: 'linear', useCase: 'Documentary & emotional monologue' },
  { id: 'orbit', index: 8, name: 'Orbit', mode: 'real_3d', desc: '360° azimuthal revolution around 3D focal target.', speed: 0.7, easing: 'linear', useCase: '3D Globe, hardware product, neural model' },
  { id: 'arc_shot', index: 9, name: 'Arc Shot', mode: 'real_3d', desc: 'Curved 45°–110° lateral sweep maintaining lookAt target.', speed: 0.85, easing: 'ease-in-out', useCase: 'Hero reveal in 3D space' },
  { id: 'tracking_shot', index: 10, name: 'Tracking Shot', mode: 'real_3d', desc: 'Camera translates parallel to moving 3D subject.', speed: 1.0, easing: 'linear', useCase: 'Walking character / animated timeline' },
  { id: 'pan_left', index: 11, name: 'Pan Left', mode: '2d_simulated', desc: 'Horizontal crop slide rightward-to-left across overscanned footage.', speed: 0.9, easing: 'ease-in-out', useCase: 'Revealing side UI card' },
  { id: 'pan_right', index: 12, name: 'Pan Right', mode: '2d_simulated', desc: 'Horizontal crop slide leftward-to-right.', speed: 0.9, easing: 'ease-in-out', useCase: 'Shifting focus across dual subjects' },
  { id: 'tilt_up', index: 13, name: 'Tilt Up', mode: '2d_simulated', desc: 'Vertical framing sweep upward.', speed: 0.75, easing: 'ease-out', useCase: 'Architectural or presenter reveal' },
  { id: 'tilt_down', index: 14, name: 'Tilt Down', mode: '2d_simulated', desc: 'Vertical framing sweep downward.', speed: 0.75, easing: 'ease-out', useCase: 'Desk / product workspace reveal' },
  { id: 'crane_shot', index: 15, name: 'Crane Shot', mode: 'real_3d', desc: 'Simultaneous elevation + backward pitch over 3D diorama.', speed: 0.6, easing: 'ease-in-out', useCase: 'Scene finale' },
  { id: 'drone_reveal', index: 16, name: 'Drone Reveal', mode: 'real_3d', desc: 'High-altitude glide rising above horizon.', speed: 0.65, easing: 'ease-out', useCase: 'Scale & world-building' },
  { id: 'top_down_reveal', index: 17, name: 'Top-Down Reveal', mode: 'real_3d', desc: '90° nadir bird-eye look down onto layout.', speed: 0.8, easing: 'ease-in-out', useCase: 'Workflow diagrams & flat-lays' },
  { id: 'dutch_angle', index: 18, name: 'Dutch Angle', mode: '2d_simulated', desc: '6°–14° Z-axis frame roll for tension.', speed: 1.0, easing: 'ease-out', useCase: 'Suspense, glitch, warning beats' },
  { id: 'dolly_zoom', index: 19, name: 'Dolly Zoom', mode: 'real_3d', desc: 'Opposite FOV widening while dollying in (Vertigo effect).', speed: 1.1, easing: 'ease-in-out', useCase: 'Plot twist or realization' },
  { id: 'whip_pan', index: 20, name: 'Whip Pan', mode: '2d_simulated', desc: 'High-velocity directional horizontal blur sweep.', speed: 2.5, easing: 'ease-in-out', useCase: 'Fast topic switch' },
  { id: 'rack_focus', index: 21, name: 'Rack Focus', mode: '2d_simulated', desc: 'Simulated foreground/background blur shift.', speed: 1.2, easing: 'ease-in-out', useCase: 'Shifting attention to floating card' },
  { id: 'handheld_sim', index: 22, name: 'Handheld Simulation', mode: '2d_simulated', desc: 'Low-amplitude organic micro-drift.', speed: 1.0, easing: 'linear', useCase: 'Authentic vlog & documentary energy' },
  { id: 'parallax_movement', index: 23, name: 'Parallax Movement', mode: 'real_3d', desc: 'Depth-layered foreground/midground/background offset.', speed: 0.8, easing: 'ease-in-out', useCase: 'Floating Antigravity UI & cutouts' },
  { id: 'object_follow', index: 24, name: 'Object-Follow Camera', mode: 'real_3d', desc: 'Camera locks smoothly to moving 3D node trajectory.', speed: 1.1, easing: 'ease-out', useCase: 'Data packet / timeline cursor' },
  { id: 'first_person', index: 25, name: 'First-Person Camera', mode: 'real_3d', desc: 'Eye-level forward traverse through 3D corridors.', speed: 1.0, easing: 'linear', useCase: 'Immersive tech walkthrough' },
  { id: 'camera_roll', index: 26, name: 'Camera Roll', mode: '2d_simulated', desc: 'Controlled rotational tilt transition around center.', speed: 1.3, easing: 'ease-in-out', useCase: 'Dynamic beat sync' },
  { id: 'speed_ramp', index: 27, name: 'Speed Ramp', mode: '2d_simulated', desc: 'Time-remapped ease between fast traverse and slow impact.', speed: 1.6, easing: 'ease-in-out', useCase: 'B-roll & action highlights' },
  { id: 'macro_push_in', index: 28, name: 'Macro Push-In', mode: 'real_3d', desc: 'Close-focal push toward micro chip/interface detail.', speed: 0.7, easing: 'ease-out', useCase: 'UI detail & hardware closeup' },
  { id: 'infinite_zoom', index: 29, name: 'Infinite Zoom', mode: 'real_3d', desc: 'Recursive nested scale cascade through portal frames.', speed: 1.2, easing: 'ease-in-out', useCase: 'Mind-bending concept transitions' },
  { id: 'cinematic_flythrough', index: 30, name: 'Cinematic Fly-Through', mode: 'real_3d', desc: 'Multi-waypoint spline camera path.', speed: 0.9, easing: 'ease-in-out', useCase: '3D architecture & ecosystem tour' },
];

export const TRANSITION_PRESETS = [
  { id: 'match_cut', name: 'Match Cut', duration: 0.0, context: 'Shared subject geometry across two scenes' },
  { id: 'whip_pan', name: 'Whip Pan', duration: 0.35, context: 'Fast energetic topic switch' },
  { id: 'mask_wipe', name: 'Mask Wipe', duration: 0.45, context: 'Subject or bar sweeps across frame' },
  { id: 'blur_transition', name: 'Blur Transition', duration: 0.4, context: 'Soft dreamy passage of time' },
  { id: 'zoom_transition', name: 'Zoom Transition', duration: 0.4, context: 'Diving deeper into concept or screen' },
  { id: 'paper_tear', name: 'Paper Tear', duration: 0.5, context: 'Editorial / documentary collage cut' },
  { id: 'film_burn', name: 'Film Burn', duration: 0.55, context: 'Analog storytelling & archival warmth' },
  { id: 'light_leak', name: 'Light Leak', duration: 0.5, context: 'Lifestyle, fashion, or emotional bridge' },
  { id: 'glitch', name: 'Glitch', duration: 0.25, context: 'AI/tech disruption or error emphasis' },
  { id: 'rgb_split', name: 'RGB Split', duration: 0.3, context: 'High-energy cyber/tech accent' },
  { id: 'shutter', name: 'Shutter', duration: 0.25, context: 'Photography or snapshot beat' },
  { id: 'object_occlusion', name: 'Object Occlusion', duration: 0.45, context: 'Foreground card passes camera to reveal next clip' },
  { id: 'luma_fade', name: 'Luma Fade', duration: 0.6, context: 'Moody highlight-to-shadow cinema dissolve' },
  { id: 'directional_wipe', name: 'Directional Wipe', duration: 0.4, context: 'Clean UI / comparison reveal' },
  { id: 'spin', name: 'Spin', duration: 0.35, context: 'Playful high-energy reel switch' },
  { id: 'camera_flash', name: 'Camera Flash', duration: 0.2, context: 'Punchy highlight / news snapshot' },
  { id: 'liquid_displacement', name: 'Liquid Displacement', duration: 0.5, context: 'Fluid creative or experimental motion' },
  { id: 'ink_reveal', name: 'Ink Reveal', duration: 0.6, context: 'Documentary & historical chapter title' },
  { id: 'page_flip', name: 'Page Flip', duration: 0.5, context: 'Dossier, book, or educational chapter' },
  { id: 'digital_scan', name: 'Digital Scan', duration: 0.45, context: 'AI analysis & telemetry reveal' },
  { id: 'portal_transition', name: 'Portal Transition', duration: 0.55, context: '3D fly-through into next world' },
  { id: 'cube_3d', name: '3D Cube', duration: 0.5, context: 'Spatial multi-face showcase' },
  { id: 'seamless_loop', name: 'Seamless Loop', duration: 0.4, context: 'Reels/Shorts end-to-start circular bridge' },
];

export const SFX_CATEGORIES = [
  { id: 'whoosh', group: 'Transition', duration: 0.55, desc: 'Airy directional sweep' },
  { id: 'reverse_whoosh', group: 'Transition', duration: 0.65, desc: 'Inward suction transition sweep' },
  { id: 'bass_impact', group: 'Impact', duration: 0.9, desc: 'Deep low-end punch impact' },
  { id: 'cinematic_hit', group: 'Impact', duration: 1.1, desc: 'Sub + sharp transient trailer hit' },
  { id: 'sub_drop', group: 'Impact', duration: 1.3, desc: 'Pitch-diving 808 sub drop' },
  { id: 'pop', group: 'UI', duration: 0.14, desc: 'Crisp organic UI bubble pop' },
  { id: 'click', group: 'UI', duration: 0.08, desc: 'Clean tactile micro click' },
  { id: 'notification', group: 'UI', duration: 0.35, desc: 'Two-tone harmonic interface chime' },
  { id: 'keyboard', group: 'UI', duration: 0.22, desc: 'Rapid mechanical keystroke burst' },
  { id: 'mouse', group: 'UI', duration: 0.09, desc: 'Double-transient mouse snap' },
  { id: 'camera_shutter', group: 'Foley', duration: 0.18, desc: 'Mechanical shutter snap + curtain' },
  { id: 'paper_movement', group: 'Foley', duration: 0.45, desc: 'Filtered rustle for editorial cards' },
  { id: 'glitch', group: 'Digital', duration: 0.3, desc: 'Quantized digital buffer stutter' },
  { id: 'digital_interface', group: 'Digital', duration: 0.4, desc: 'Futuristic HUD lock-on blip' },
  { id: 'scifi', group: 'Digital', duration: 0.75, desc: 'Modulated sci-fi holographic shimmer' },
  { id: 'transition', group: 'Transition', duration: 0.6, desc: 'Dual-band kinetic scene bridge' },
  { id: 'mechanical', group: 'Foley', duration: 0.38, desc: 'Precision servo/ratchet lock' },
  { id: 'money', group: 'Accent', duration: 0.5, desc: 'Crisp metallic coin/chime cascade' },
  { id: 'comedy', group: 'Accent', duration: 0.3, desc: 'Playful upward pitch boing' },
  { id: 'suspense', group: 'Atmosphere', duration: 1.6, desc: 'Dark low-mid tension swell' },
  { id: 'emotional', group: 'Atmosphere', duration: 1.5, desc: 'Warm harmonic pad swell' },
  { id: 'nature', group: 'Atmosphere', duration: 1.5, desc: 'Soft filtered wind breeze' },
  { id: 'crowd', group: 'Atmosphere', duration: 1.2, desc: 'Distant filtered room murmur' },
  { id: 'footsteps', group: 'Foley', duration: 0.8, desc: 'Double rhythmic thud transient' },
  { id: 'ambient', group: 'Atmosphere', duration: 2.0, desc: 'Subtle studio room air tone' },
  { id: 'riser', group: 'Build', duration: 1.4, desc: 'Accelerating pitch + noise build' },
  { id: 'downlifter', group: 'Build', duration: 1.2, desc: 'Descending release tail' },
  { id: 'logo_reveal', group: 'Brand', duration: 1.0, desc: 'Sparkling harmonic chord + sub anchor' },
];

export const MOTION_COMPONENTS = [
  { id: 'kinetic_type', group: 'Typography', name: 'Kinetic Typography', desc: 'Staggered multi-weight words synchronized to speech rhythm.' },
  { id: 'mask_reveal', group: 'Typography', name: 'Mask Reveal', desc: 'Sharp horizontal/vertical clip-path reveal from baseline.' },
  { id: 'char_stagger', group: 'Typography', name: 'Character Stagger', desc: 'Per-glyph spring entrance with controlled overshoot.' },
  { id: 'text_morph', group: 'Typography', name: 'Text Morphing', desc: 'Cross-blur interpolation between key terms.' },
  { id: 'letter_rotation', group: 'Typography', name: 'Letter Rotation', desc: '3D Y/X axis flip per character.' },
  { id: 'text_tracking', group: 'Typography', name: 'Text Tracking', desc: 'Letter-spacing expansion during slow push-in.' },
  { id: 'text_displacement', group: 'Typography', name: 'Text Displacement', desc: 'Wave offset on kinetic headlines.' },
  { id: 'perspective_type', group: 'Typography', name: 'Perspective Typography', desc: 'Tilted 3D plane headlines with soft vignette.' },
  { id: 'depth_type', group: 'Typography', name: 'Depth Typography', desc: 'Layered foreground/behind-presenter depth separation.' },
  { id: 'liquid_text', group: 'Typography', name: 'Liquid Text', desc: 'Organic fluid edge reveal for expressive openers.' },
  { id: 'glitch_type', group: 'Typography', name: 'Glitch Typography', desc: 'Chromatic slice jitter for AI/tech emphasis.' },
  { id: 'paper_type', group: 'Typography', name: 'Paper Texture Typography', desc: 'Warm archival ink on textured paper card.' },
  { id: 'animated_chart', group: 'Business Graphics', name: 'Animated Charts', desc: 'Smooth spline draw with dynamic callout dot.' },
  { id: 'bar_graph', group: 'Business Graphics', name: 'Bar Graphs', desc: 'Staggered vertical/horizontal comparative bars.' },
  { id: 'line_graph', group: 'Business Graphics', name: 'Line Graphs', desc: 'Progressive trend line with gradient fill.' },
  { id: 'candlestick_chart', group: 'Business Graphics', name: 'Candlestick Charts', desc: 'OHLC financial bars in Swingdom blue-red palette.' },
  { id: 'progress_indicator', group: 'Business Graphics', name: 'Progress Indicators', desc: 'Circular & linear milestone progress meters.' },
  { id: 'number_counter', group: 'Business Graphics', name: 'Number Counters', desc: 'Animated KPI tally with prefix/suffix formatting.' },
  { id: 'comparison_card', group: 'Business Graphics', name: 'Comparison Cards', desc: 'Before vs After or Free vs Paid split cards.' },
  { id: 'timeline_anim', group: 'Business Graphics', name: 'Timeline Animations', desc: 'Chronological milestone nodes with animated beam.' },
  { id: 'workflow_diagram', group: 'Business Graphics', name: 'Workflow Diagrams', desc: 'Connected step-by-step pipeline nodes with pulse.' },
  { id: 'animated_map', group: 'Business Graphics', name: 'Animated Maps', desc: 'Coordinate pin drops & route arcs.' },
  { id: 'product_card', group: 'Business Graphics', name: 'Product Feature Cards', desc: 'Clean floating hardware/software callout card.' },
  { id: 'floating_browser', group: 'UI Animations', name: 'Floating Browser Windows', desc: 'Obsidian glass window with URL bar & depth shadow.' },
  { id: 'search_bar', group: 'UI Animations', name: 'Search Bar Animation', desc: 'Typewriter query + instant suggestion dropdown.' },
  { id: 'ai_chat_ui', group: 'UI Animations', name: 'AI Chat Interface', desc: 'Prompt bubble + streaming assistant card.' },
  { id: 'notification_card', group: 'UI Animations', name: 'Notification Cards', desc: 'Stacked alert pills sliding smoothly into negative space.' },
  { id: 'smartphone_mockup', group: 'UI Animations', name: 'Smartphone Mockups', desc: '9:16 angled frame with glare reflection.' },
  { id: 'desktop_ui', group: 'UI Animations', name: 'Desktop Interfaces', desc: 'Split-pane NLE / IDE demonstration frame.' },
  { id: 'social_post', group: 'UI Animations', name: 'Social Media Posts', desc: 'Verified card frame for quote/thread highlights.' },
  { id: 'code_editor', group: 'UI Animations', name: 'Code Editor Animations', desc: 'Syntax-colored terminal & Python/TS snippet reveal.' },
  { id: 'cursor_move', group: 'UI Animations', name: 'Cursor Movements', desc: 'Smooth cubic-bezier pointer click & drag ripple.' },
  { id: 'app_demo', group: 'UI Animations', name: 'App Interface Demos', desc: 'Zoomed feature spotlight on UI controls.' },
  { id: 'paper_tear', group: 'Editorial Motion', name: 'Paper Tear', desc: 'Deckled paper mask reveal for tactile edits.' },
  { id: 'photo_collage', group: 'Editorial Motion', name: 'Photo Collage', desc: 'Tilted polaroid cards fanning cleanly across frame.' },
  { id: 'newspaper_reveal', group: 'Editorial Motion', name: 'Newspaper Reveal', desc: 'Headline strip zoom with highlighter sweep.' },
  { id: 'sticky_notes', group: 'Editorial Motion', name: 'Sticky Notes', desc: 'Tactile note cards with hand-drawn emphasis.' },
  { id: 'document_drop', group: 'Editorial Motion', name: 'Document Drops', desc: 'Layered evidence sheets landing with soft thud.' },
  { id: 'redaction_bar', group: 'Editorial Motion', name: 'Redaction Bars', desc: 'Animated black censor/reveal strip over text.' },
  { id: 'marker_highlight', group: 'Editorial Motion', name: 'Marker Highlights', desc: 'Translucent highlighter stroke sweeping left-to-right.' },
  { id: 'magnifying_glass', group: 'Editorial Motion', name: 'Magnifying Glass', desc: 'Optical circular lens scaling key screenshot details.' },
  { id: 'evidence_board', group: 'Editorial Motion', name: 'Evidence Board', desc: 'Connected pins & string lines across clues.' },
  { id: 'archival_treatment', group: 'Editorial Motion', name: 'Archival Footage Treatment', desc: 'Subtle film grain, vignette, and warm sepia curve.' },
];

export const REPO_AUDITS = [
  { repo: 'heygen-com/hyperframes', category: 'HTML-to-Video', license: 'Apache-2.0', commercial: 'Unlimited Commercial', stars: '103.5k', cpuFriendly: true, role: 'HTML/CSS/GSAP to MP4 render bridge', freeAlternativeTo: 'Remotion Company License (4+ team)' },
  { repo: 'Vincentwei1021/video-shotcraft', category: 'Shot Recipes', license: 'Apache-2.0 (Remotion dep)', commercial: 'Skill free (Remotion <=3 team)', stars: '27.2k', cpuFriendly: true, role: 'Inspiration for MotionGuru Shot Recipe Gallery & Workbench', freeAlternativeTo: 'MotionGuru MIT Three.js + Chromium Pipe removes <=3 seat limit' },
  { repo: 'FFmpeg/FFmpeg', category: 'Media Core', license: 'LGPL/GPL CLI', commercial: 'Yes (via CLI)', stars: '69.5k', cpuFriendly: true, role: 'Probing, trimming, mixing, libass & H.264 export', freeAlternativeTo: 'Cloud encoding APIs' },
  { repo: 'SYSTRAN/faster-whisper', category: 'Speech AI', license: 'MIT', commercial: 'Yes', stars: '27.5k', cpuFriendly: true, role: 'INT8 local multilingual word-timestamp ASR', freeAlternativeTo: 'Paid cloud transcription' },
  { repo: 'm-bain/whisperX', category: 'Alignment', license: 'BSD-2-Clause', commercial: 'Yes (diarization gated)', stars: '26.8k', cpuFriendly: false, role: 'Wav2vec2 forced phoneme alignment', freeAlternativeTo: 'Descript alignment' },
  { repo: 'mrdoob/three.js', category: '3D WebGL', license: 'MIT', commercial: 'Yes', stars: '121.2k', cpuFriendly: true, role: 'Interactive 3D globes, neural nets & hero stage', freeAlternativeTo: 'Cinema 4D / Element 3D' },
  { repo: 'pmndrs/react-three-fiber', category: '3D React', license: 'MIT', commercial: 'Yes', stars: '34.4k', cpuFriendly: true, role: 'Declarative R3F 3D component architecture', freeAlternativeTo: 'Proprietary 3D plugins' },
  { repo: 'google-ai-edge/mediapipe', category: 'Segmentation', license: 'Apache-2.0', commercial: 'Yes', stars: '38.2k', cpuFriendly: true, role: 'Selfie presenter cutout for behind-head layers', freeAlternativeTo: 'After Effects Roto Brush' },
  { repo: 'opencv/opencv', category: 'Vision', license: 'Apache-2.0', commercial: 'Yes', stars: '92.0k', cpuFriendly: true, role: 'Face detection, optical flow & negative space', freeAlternativeTo: 'Cloud vision APIs' },
  { repo: 'Breakthrough/PySceneDetect', category: 'Scene Cuts', license: 'BSD-3-Clause', commercial: 'Yes', stars: '5.8k', cpuFriendly: true, role: 'Shot boundary detection & pacing analysis', freeAlternativeTo: 'Premiere Scene Edit Detection' },
  { repo: 'airbnb/lottie-web', category: 'Vector Motion', license: 'MIT', commercial: 'Yes', stars: '33.0k', cpuFriendly: true, role: 'Resolution-independent JSON vector motion', freeAlternativeTo: 'Heavy alpha video overlays' },
  { repo: 'remotion-dev/remotion', category: 'React Video', license: 'Custom (Free <=3 team)', commercial: 'License required 4+', stars: '79.5k', cpuFriendly: true, role: 'Optional React video export target', freeAlternativeTo: 'Use HyperFrames Apache-2.0 for larger teams' },
  { repo: 'greensock/GSAP', category: 'Animation', license: 'Webflow No-Charge', commercial: 'Yes (no competing builder)', stars: '32.3k', cpuFriendly: true, role: 'Exportable JS animation snippets', freeAlternativeTo: 'Motion (MIT) / MotionGuru MIT Timeline' },
  { repo: 'WyattBlue/auto-editor', category: 'Auto Cutting', license: 'Unlicense (OSS core)', commercial: 'OSS core yes', stars: '6.4k', cpuFriendly: true, role: 'Architectural reference; MotionGuru adds approval guard', freeAlternativeTo: 'TimeBolt / FireCut' },
  { repo: 'kkroening/ffmpeg-python', category: 'Python Wrapper', license: 'Apache-2.0', commercial: 'Yes', stars: '11.0k', cpuFriendly: true, role: 'Evaluated & avoided (unmaintained since 2024)', freeAlternativeTo: 'MotionGuru argument-array runner' },
];

export const DEFAULT_BRANDS = [
  { id: 'chaituverse', name: 'CHAITUVERSE', category: 'Technology, AI & Personal Branding', primary_color: '#8B5CF6', secondary_color: '#38BDF8', surface_color: '#0C0C0D', font_head: 'Poppins', font_body: 'Inter', caption_style: 'active_word', language: 'tinglish', intensity: 'professional', aspect_ratio: '9:16', custom_instructions: 'Obsidian surfaces, electric violet/cyan highlights, keep presenter unobstructed.' },
  { id: 'swingdom', name: 'SWINGDOM', category: 'Professional Blue-Red Financial Education', primary_color: '#2563EB', secondary_color: '#EF4444', surface_color: '#090D16', font_head: 'Inter', font_body: 'Inter', caption_style: 'finance', language: 'tinglish', intensity: 'clean', aspect_ratio: '9:16', custom_instructions: 'Blue-red market duality, high-contrast candlestick/line visuals.' },
  { id: 'sriyaveda', name: 'SRIYAVEDA SOLAR ENERGIES', category: 'Clean Commercial Marketing', primary_color: '#10B981', secondary_color: '#F59E0B', surface_color: '#0B1410', font_head: 'Poppins', font_body: 'Inter', caption_style: 'minimal_pro', language: 'te', intensity: 'clean', aspect_ratio: '9:16', custom_instructions: 'Clean commercial clarity, bright emerald/solar gold accents.' },
  { id: 'triashva', name: 'त्रिASHVA ORIGINALS', category: 'Luxury Black-and-Gold Fashion Branding', primary_color: '#D4AF37', secondary_color: '#F7E7CE', surface_color: '#070709', font_head: 'Georgia', font_body: 'Inter', caption_style: 'luxury_fashion', language: 'en', intensity: 'cinematic', aspect_ratio: '9:16', custom_instructions: 'Black and gold editorial restraint, slow eased camera glides.' },
  { id: 'vintage_dossier', name: 'VINTAGE DOSSIER', category: 'Archival Documentary Storytelling', primary_color: '#DC2626', secondary_color: '#E7DEC8', surface_color: '#14110E', font_head: 'Georgia', font_body: 'Consolas', caption_style: 'documentary', language: 'mixed', intensity: 'cinematic', aspect_ratio: '16:9', custom_instructions: 'Paper textures, redaction bars, marker highlights, deliberate pacing.' },
  { id: 'devotional_stories', name: 'DEVOTIONAL STORIES', category: 'Cinematic Miniature Storytelling', primary_color: '#F59E0B', secondary_color: '#FDE68A', surface_color: '#120D08', font_head: 'Georgia', font_body: 'Nirmala UI', caption_style: 'native_telugu', language: 'te', intensity: 'cinematic', aspect_ratio: '9:16', custom_instructions: 'Warm miniature lighting, respectful pacing, clean Telugu typography.' },
];

export const PROMPT_CATEGORIES = [
  'AI video editing', 'Cinematic storytelling', '3D animation', 'Three.js', 'GSAP',
  'Remotion', 'Motion graphics', 'Sound design', 'Caption design', 'Instagram Reels',
  'YouTube Shorts', 'Documentary', 'Finance', 'Fashion', 'Product advertisements',
  'Business marketing', 'Educational content', 'Devotional storytelling', 'AI technology',
  'Personal branding', 'Thumbnail creation', 'Reference analysis', 'Scriptwriting',
  'Voice direction', 'Visual effects',
];

export const SLASH_COMMANDS = [
  { cmd: '/guru', cli: 'motionguru doctor', desc: 'Inspect local CPU/RAM, FFmpeg, and active modules.' },
  { cmd: '/analyze', cli: 'motionguru inspect-media input.mp4 --output analysis/', desc: 'Generate video, audio, transcript, scenes, tracking, and creative JSONs.' },
  { cmd: '/autoedit', cli: 'motionguru autoedit input.mp4 --language tinglish --style cinematic --captions active_word --sfx auto --aspect 9:16 --output out.mp4', desc: 'Complete local analyze -> direct -> render -> QC pipeline.' },
  { cmd: '/director', cli: 'motionguru director input.mp4 --intensity professional --output project.json', desc: '10-question creative direction planner.' },
  { cmd: '/decode', cli: 'motionguru decode ref.mp4 --output blueprint/', desc: 'Reverse-engineer any video into VIDEO.md + 8 companion JSONs.' },
  { cmd: '/captions', cli: 'motionguru captions style words.srt --style active_word --output cap.ass', desc: 'Style or burn any of 30 multilingual caption presets.' },
  { cmd: '/tinglish', cli: 'motionguru autoedit input.mp4 --language tinglish --output out.mp4', desc: 'Tinglish speech + brand dictionary captioning.' },
  { cmd: '/telugu', cli: 'motionguru captions style te.srt --style native_telugu --output te.ass', desc: 'Native Telugu Unicode typography.' },
  { cmd: '/3d', cli: 'motionguru edit-nl project.json "5 seconds daggara globe add cheyi"', desc: 'Insert deterministic 3D Globe or Tech Icon.' },
  { cmd: '/camera', cli: 'motionguru edit-nl project.json "Add a smooth camera push-in"', desc: 'Add 3D or 2D simulated camera movement.' },
  { cmd: '/behind-me', cli: 'motionguru edit-nl project.json "Na face venakala ChatGPT logo pettu"', desc: 'Place graphics behind presenter with safe side-panel fallback.' },
  { cmd: '/sfx', cli: 'motionguru sfx digital_interface --output ui.wav', desc: 'Synthesize 48kHz WAV across 28 SFX categories.' },
  { cmd: '/quality-check', cli: 'motionguru quality-check out.mp4 --project out.project.json', desc: 'Run black/freeze/clipping/safe-zone quality validator.' },
  { cmd: '/undo', cli: 'POST /api/timeline/undo', desc: 'Non-destructive timeline undo.' },
  { cmd: '/redo', cli: 'POST /api/timeline/redo', desc: 'Non-destructive timeline redo.' },
];
