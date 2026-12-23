// Mesa de som: barramentos, um único reverb por espaço (IR gerada no worker), "véu" que abafa o mundo e limitador.
// Aceita qualquer BaseAudioContext (ao vivo ou OfflineAudioContext nos testes).
//   música ─┐                                        front (interface, coração) ─┐
//   efeitos ┼→ mundo → véu (passa-baixa) → master ←──────────────────────────────┘ → compressor → teto suave → saída
//   ambiente┘      ↑ reverb ← envios (já com volume e duck aplicados)
const sq = (v) => { v = Math.max(0, Math.min(1, Number.isFinite(+v) ? +v : 0.7)); return v * v; }; // curva perceptual

export class Mixer {
  /** @param {(name:string, sr:number)=>Promise<Float32Array[]>|Float32Array[]} getIR */
  constructor(ac, { low = false, getIR } = {}) {
    this.ac = ac; this.low = low; this.getIR = getIR; const g = (v, to) => { const n = ac.createGain(); n.gain.value = v; if (to) n.connect(to); return n; };
    const comp = this.comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; comp.knee.value = 10; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.22;
    this.post = g(0.78); const clip = ac.createWaveShaper(), n = 2049, cv = new Float32Array(n); for (let i = 0; i < n; i++) { const x = (i / (n - 1)) * 2 - 1, a = Math.abs(x); cv[i] = Math.sign(x) * (a < 0.7 ? a : 0.7 + 0.25 * Math.tanh((a - 0.7) / 0.25)); } clip.curve = cv;
    this.master = g(1, comp); comp.connect(this.post); this.post.connect(clip); clip.connect(ac.destination);
    this.veil = ac.createBiquadFilter(); this.veil.type = 'lowpass'; this.veil.frequency.value = 20000; this.veil.Q.value = 0.5; this.veil.connect(this.master); this.world = g(1, this.veil);
    this.music = g(0, this.world); this.duck = g(1, this.music); this.sfx = g(0, this.world); this.amb = g(0, this.world); this.front = g(0, this.master);
    this.revIn = g(1); this.revMusicIn = g(0, this.revIn); this.revDuck = g(1, this.revMusicIn); this.revSfxIn = g(0, this.revIn); this.revAmbIn = g(0, this.revIn); this.space = null; this.rev = null;
  }
  /** Troca o espaço acústico com crossfade; só o espaço em uso ocupa memória. */
  setSpace(name, fade = 2.5) {
    if (this.space === name) return; this.space = name; const got = this.getIR?.(name, this.ac.sampleRate); if (got?.then) got.then((ir) => { if (ir && this.space === name) this._swap(ir, fade); }); else if (got) this._swap(got, fade);
  }
  _swap(ir, fade) {
    const ac = this.ac, t = ac.currentTime, old = this.rev, b = ac.createBuffer(2, ir[0].length, ac.sampleRate); b.copyToChannel(ir[0], 0); b.copyToChannel(ir[1], 1); this.irBytes = ir[0].length * 8;
    const cv = ac.createConvolver(); cv.buffer = b; const inp = ac.createGain(); this.revIn.connect(inp); inp.connect(cv); cv.connect(this.world); this.rev = { inp, cv }; inp.gain.value = old ? 0 : 1; if (old) { inp.gain.setValueAtTime(0, t); inp.gain.linearRampToValueAtTime(1, t + fade); }
    if (old) { old.inp.gain.setValueAtTime(old.inp.gain.value, t); old.inp.gain.linearRampToValueAtTime(0, t + fade); setTimeout(() => { try { this.revIn.disconnect(old.inp); old.inp.disconnect(); old.cv.disconnect(); } catch { /* ok */ } }, (fade + 5) * 1000); }
  }
  setVolumes(music, sfx, ramp = 0.15) {
    const t = this.ac.currentTime, m = sq(music) * 2.2, s = sq(sfx); for (const [n, v] of [[this.music, m], [this.revMusicIn, m], [this.sfx, s * 2.5], [this.revSfxIn, s * 2.5], [this.front, s * 2.5], [this.amb, s * 1.7], [this.revAmbIn, s * 1.7]]) { n.gain.cancelScheduledValues(t); if (ramp) n.gain.setTargetAtTime(v, t, ramp / 3); else n.gain.value = v; }
  }
  /** Abaixa a música por `hold` segundos (vinhetas). */
  duckMusic(level, hold, back = 1.2) { const t = this.ac.currentTime; for (const p of [this.duck.gain, this.revDuck.gain]) { p.cancelScheduledValues(t); p.setTargetAtTime(level, t, 0.08); p.setTargetAtTime(1, t + hold, back / 3); } }
  /** Abafa o mundo: cai para `hz` já, e depois de `hold` s vai a `then` (20000 = aberto). */
  muffle(hz, hold = 0, then = 20000, back = 0.5) { const p = this.veil.frequency, t = this.ac.currentTime; p.cancelScheduledValues(t); p.setTargetAtTime(hz, t, hz < 5000 ? 0.035 : back / 3); if (hold) p.setTargetAtTime(then, t + hold, back / 3); }
}
