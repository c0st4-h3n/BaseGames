// Toca efeitos do banco: posicionamento, limite de vozes com prioridade, variação e anti-repetição.
import { SFX } from './sfxgen.js';

const MAX_DIST = 48;

export class SfxPlayer {
  constructor(mixer, bank, { low = false, listener } = {}) {
    this.m = mixer; this.bank = bank; this.max = low ? 14 : 30; this.voices = []; this.last = new Map(); this.lastVar = new Map(); this.listener = listener; this.pos = { gain: 1, pan: 0, far: 0 };
  }
  /** Ganho/pan em relação ao ouvinte (jogador) e à direita da câmera. */
  locate(x, z) {
    const p = this.pos, L = this.listener?.(); p.gain = 1; p.pan = 0; p.far = 0; if (x === undefined || z === undefined || !L) return p;
    const dx = x - L.x, dz = z - L.z, d = Math.hypot(dx, dz); if (!(d < 1e6)) return p; if (d > MAX_DIST) { p.gain = 0; return p; }
    const e = Math.max(0, d - 2.5) / 9; p.gain = (1 / (1 + e * e * 0.9 + e * 0.5)) * Math.min(1, (MAX_DIST - d) / 10); p.far = Math.min(1, d / 34); p.pan = d < 0.05 ? 0 : Math.max(-0.85, Math.min(0.85, ((dx * L.rx + dz * L.rz) / (d + 3)) * 0.95)); return p;
  }
  /**
   * @param {string} name id em SFX
   * @param {{x?:number,z?:number,vol?:number,pitch?:number,delay?:number,gap?:number,bus?:'sfx'|'amb',wet?:number,prio?:number}} [o] delay em s; gap = intervalo mínimo (ms) entre repetições
   * @returns {{stop:(fade?:number)=>void}|null}
   */
  play(name, o = {}) {
    const d = SFX[name], bufs = this.bank.sfx.get(name), ac = this.m.ac; if (!d || !bufs || ac.state === 'suspended' && !ac.startRendering) return null;
    const delay = o.delay || 0, now = ac.currentTime, when = now + Math.max(0, delay), gap = (o.gap ?? 45) / 1000; const lt = this.last.get(name); if (lt !== undefined && Math.abs(when - lt) < gap) return null;
    const P = this.locate(o.x, o.z), vol = d.vol * (o.vol ?? 1) * P.gain; if (vol < 0.004) return null; this.last.set(name, when);
    const prio = o.prio ?? d.prio; if (this.voices.length >= this.max && !this._steal(prio, vol)) return null;
    let k = (Math.random() * bufs.length) | 0; if (bufs.length > 1 && k === this.lastVar.get(name)) k = (k + 1) % bufs.length; this.lastVar.set(name, k); // nunca a mesma variação em seguida
    const src = ac.createBufferSource(); src.buffer = bufs[k]; src.playbackRate.value = (o.pitch ?? 1) * (o.exact ? 1 : 0.94 + Math.random() * 0.12);
    const g = ac.createGain(); g.gain.value = vol * (o.exact ? 1 : 0.9 + Math.random() * 0.2); let node = src, lp = null; if (P.far > 0.35) { lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 9000 - 7000 * P.far; src.connect(lp); node = lp; }
    const pan = ac.createStereoPanner(); pan.pan.value = P.pan; node.connect(g); g.connect(pan); pan.connect(o.bus === 'amb' ? this.m.amb : this.m.sfx); let w = null; const wet = (o.wet ?? d.wet) * (1 + P.far); if (wet > 0.02) { w = ac.createGain(); w.gain.value = wet; pan.connect(w); w.connect(this.m.revSfxIn); }
    const v = { src, g, prio, vol, end: 0, dead: false, stop: (fade = 0.05) => { if (v.dead) return; v.dead = true; const t = ac.currentTime; g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, fade / 4); try { src.stop(Math.max(t, when) + fade * 1.5); } catch { /* já parou */ } this._drop(v); } };
    src.onended = () => { this._drop(v); src.disconnect(); lp?.disconnect(); g.disconnect(); pan.disconnect(); w?.disconnect(); }; src.start(when); this.voices.push(v); return v;
  }
  _drop(v) { const i = this.voices.indexOf(v); if (i > -1) this.voices.splice(i, 1); }
  _steal(prio, vol) { let w = null; for (const v of this.voices) if (v.prio < prio || (v.prio === prio && v.prio < 3 && v.vol < vol)) if (!w || v.prio < w.prio || (v.prio === w.prio && v.vol < w.vol)) w = v; if (!w) return false; w.stop(0.03); return true; }
}
