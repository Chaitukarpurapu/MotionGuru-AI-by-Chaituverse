export function playWebAudioSfx(kind: string): void {
  if (typeof window === 'undefined') return;
  const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
  if (!AudioCtx) return;

  const ctx = new AudioCtx();
  const now = ctx.currentTime;
  const master = ctx.createGain();
  master.gain.value = 0.45;
  master.connect(ctx.destination);

  if (['whoosh', 'reverse_whoosh', 'paper_movement', 'transition', 'riser', 'downlifter'].includes(kind)) {
    const dur = kind === 'riser' ? 0.9 : 0.45;
    const bufferSize = Math.floor(ctx.sampleRate * dur);
    const buffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) data[i] = Math.random() * 2 - 1;
    const noise = ctx.createBufferSource();
    noise.buffer = buffer;

    const filter = ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.Q.value = 1.8;
    const fStart = kind === 'downlifter' ? 3600 : 240;
    const fEnd = kind === 'downlifter' ? 180 : 4200;
    filter.frequency.setValueAtTime(fStart, now);
    filter.frequency.exponentialRampToValueAtTime(fEnd, now + dur);

    const g = ctx.createGain();
    g.gain.setValueAtTime(0.01, now);
    g.gain.linearRampToValueAtTime(0.65, now + dur * (kind === 'reverse_whoosh' || kind === 'riser' ? 0.85 : 0.45));
    g.gain.exponentialRampToValueAtTime(0.001, now + dur);

    noise.connect(filter);
    filter.connect(g);
    g.connect(master);
    noise.start(now);
    noise.stop(now + dur);
  } else if (['bass_impact', 'cinematic_hit', 'sub_drop', 'footsteps', 'suspense'].includes(kind)) {
    const dur = kind === 'sub_drop' ? 0.9 : 0.6;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(kind === 'footsteps' ? 130 : 150, now);
    osc.frequency.exponentialRampToValueAtTime(34, now + dur);
    g.gain.setValueAtTime(0.9, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + dur);
    osc.connect(g);
    g.connect(master);
    osc.start(now);
    osc.stop(now + dur);
  } else {
    // UI / Notification / Money / Digital / Mechanical / Click / Pop
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = kind === 'glitch' ? 'sawtooth' : 'triangle';
    const base = kind === 'money' ? 1320 : kind === 'notification' ? 660 : kind === 'digital_interface' ? 880 : 460;
    osc.frequency.setValueAtTime(base, now);
    osc.frequency.exponentialRampToValueAtTime(kind === 'pop' ? 180 : base * 1.4, now + 0.16);
    g.gain.setValueAtTime(0.6, now);
    g.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
    osc.connect(g);
    g.connect(master);
    osc.start(now);
    osc.stop(now + 0.28);
  }
}
