// Sequenciador: agenda notas à frente no relógio do AudioContext, com camada base, camada de combate e vinhetas.
import { PIECES, STINGERS } from './scores.js';
import { makeRng } from './dsp.js';

// ataque/soltura padrão por instrumento sustentado (s)
const ENV = { strings: [0.2, 0.5], warm: [0.4, 0.8], choir: [0.15, 0.5], oo: [0.3, 0.7], glass: [1.2, 1.8], bass: [0.08, 0.3], horn: [0.05, 0.2], cello: [0.09, 0.22], flute: [0.07, 0.2] };
const LOOPED = new Set(Object.keys(ENV));

/** Canal com tiras por instrumento (ganho → filtro → pan → seco/reverb). */
class Desk {
  constructor(mixer, bank, strips, out, low) {
    this.m = mixer; this.bank = bank; this.def = strips; this.low = low; this.strips = new Map(); const ac = mixer.ac;
    this.dry = ac.createGain(); this.wet = ac.createGain(); this.dry.connect(out); this.wet.connect(mixer.revMusicIn); this.active = 0;
  }
  strip(name) {
    let s = this.strips.get(name); if (s) return s; const d = this.def[name] || { g: 0.2, send: 0.4, pan: 0, lp: 6000 }, ac = this.m.ac;
    s = ac.createGain(); s.gain.value = d.g; const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = d.lp; f.Q.value = 0.4; const p = ac.createStereoPanner(); p.pan.value = d.pan; const w = ac.createGain(); w.gain.value = d.send;
    s.connect(f); f.connect(p); p.connect(this.dry); p.connect(w); w.connect(this.wet); this.strips.set(name, s); return s;
  }
  /** Toca uma nota. Retorna false se a amostra ainda não existe. */
  note(inst, midi, t, dur, vel, o) {
    const ac = this.m.ac; let b, rate = 1, looped = false, sname = inst;
    if (inst.charCodeAt(1) === 58) { b = this.bank.drum(inst.slice(2)); if (!b) return false; rate = Math.pow(2, (midi - 60) / 12); sname = 'drums'; }
    else { const z = this.bank.zone(inst, midi); if (!z) return false; b = z.buf; rate = Math.pow(2, (midi - z.root) / 12); looped = LOOPED.has(inst); }
    if (t < ac.currentTime) t = ac.currentTime + 0.002;
    const src = ac.createBufferSource(); src.buffer = b; const g = ac.createGain(), p = g.gain; const v = Math.max(0.0001, vel * vel * 0.35 + vel * 0.65);
    if (looped) {
      const e = ENV[inst], a = Math.min(o?.a ?? e[0], dur * 0.8), r = o?.r ?? e[1]; src.loop = true; const off = Math.random() * b.duration * 0.98;
      if (o?.sl && inst !== 'warm') { src.playbackRate.setValueAtTime(rate * 0.978, t); src.playbackRate.exponentialRampToValueAtTime(rate, t + 0.075); } else src.playbackRate.value = rate * (1 + (Math.random() - 0.5) * 0.0016);
      p.setValueAtTime(0, t); p.linearRampToValueAtTime(v, t + a); if (dur > 1.6 && a < 0.3) p.linearRampToValueAtTime(v * 0.86, t + dur); else p.setValueAtTime(v, t + Math.max(a, dur)); // sustentação com leve decrescendo
      const end = t + Math.max(a, dur); p.setTargetAtTime(0, end, r / 4.5); src.start(t, off); src.stop(end + r * 1.5);
    } else { src.playbackRate.value = rate; p.value = v; src.start(t); }
    src.connect(g); g.connect(this.strip(sname)); this.active++; src.onended = () => { this.active--; src.disconnect(); g.disconnect(); }; return true;
  }
  free() { this.dry.disconnect(); this.wet.disconnect(); }
}

/** Execução contínua de uma peça. */
export class PiecePlayer {
  constructor(mixer, bank, name, { low = false, seed = 1, skipIntro = false, combat = false } = {}) {
    this.name = name; this.p = PIECES[name]; this.m = mixer; this.low = low; this.r = makeRng(seed); const ac = mixer.ac;
    this.out = ac.createGain(); this.out.gain.value = 0; this.out.connect(mixer.duck);
    this.base = new Desk(mixer, bank, this.p.strips, this.out, low); this.cmb = new Desk(mixer, bank, this.p.strips, this.out, low); this.cmb.dry.gain.value = this.cmb.wet.gain.value = 0;
    this.pass = skipIntro ? 1 : 0; this.form = this.p.form(this.pass); this.si = 0; this.bi = 0; this.next = 0; this.q = []; this.qi = 0; this.spb = 60 / this.p.bpm;
    this.combatOn = false; this.combatUntil = 0; this.look = 0.45; this.stopped = false; this.dropped = 0; if (combat) this.setCombat(true, 0.01);
    this.E = (inst, midi, beat, dur, vel, o) => { if (this.low && o?.x) return; const h = this.r.bi() * 0.007 * (o?.c ? 0.4 : 1); this.q.push({ inst, midi, t: Math.max(0, this.next + beat * this.spb + h), dur: dur * this.spb, vel: vel * (1 + this.r.bi() * 0.06), o }); };
  }
  start(t, fade = 2.5) { this.next = t + 0.06; const g = this.out.gain; g.setValueAtTime(0, t); g.linearRampToValueAtTime(1, t + fade); this.fadeSend(1, t, fade); }
  fadeSend(v, t, d) { const g = this.base.wet.gain; g.cancelScheduledValues(t); g.setValueAtTime(v ? 0 : g.value, t); g.linearRampToValueAtTime(v, t + d); }
  stop(fade = 2.5) { if (this.stopped) return; this.stopped = true; const t = this.m.ac.currentTime, g = this.out.gain; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + fade); this.fadeSend(0, t, fade); this.cmb.wet.gain.setTargetAtTime(0, t, fade / 4); this.endAt = t + fade + 0.1; }
  setCombat(on, tc = 0) {
    if (on === this.combatOn) return; this.combatOn = on; const t = this.m.ac.currentTime; const k = tc || (on ? 0.18 : 0.9);
    for (const n of [this.cmb.dry.gain, this.cmb.wet.gain]) { n.cancelScheduledValues(t); n.setTargetAtTime(on ? 1 : 0, t, k); } this.base.dry.gain.setTargetAtTime(on && this.name !== 'boss' ? 0.72 : 1, t, 0.5); if (!on) this.combatUntil = t + 4;
  }
  _bar() {
    const [s, o] = this.form[this.si]; this.q.splice(0, this.qi); this.qi = 0; this.p.bar(this.E, s, this.bi, o, this.r); this.q.sort((a, b) => a.t - b.t);
    this.next += this.p.bpb * this.spb; if (++this.bi >= s.n) { this.bi = 0; if (++this.si >= this.form.length) { this.si = 0; this.pass++; this.form = this.p.form(this.pass); } }
  }
  /** Agenda tudo até `horizon` segundos à frente. Retorna false quando terminou de sair. */
  update(horizon = this.look) {
    const now = this.m.ac.currentTime; if (this.stopped && now > this.endAt) { this.base.free(); this.cmb.free(); this.out.disconnect(); return false; }
    if (this.next < now - 0.5) this.next = now + 0.05; // a página travou: retoma sem despejar notas atrasadas
    const lim = now + horizon; while (this.next < lim + 0.25) this._bar();
    for (; this.qi < this.q.length; this.qi++) {
      const e = this.q[this.qi]; if (e.t > lim) break; if (e.t < now - 0.08) continue;
      if (e.o?.c) { if (this.combatOn || now < this.combatUntil) this.cmb.note(e.inst, e.midi, e.t, e.dur, e.vel, e.o); } else if (!this.stopped) this.base.note(e.inst, e.midi, e.t, e.dur, e.vel, e.o);
    }
    return true;
  }
}

const ST_STRIPS = { harp: { g: 0.58, send: 0.4, pan: 0.15, lp: 7000 }, horn: { g: 0.33, send: 0.4, pan: 0.1, lp: 4500 }, strings: { g: 0.19, send: 0.45, pan: -0.15, lp: 5000 }, choir: { g: 0.15, send: 0.6, pan: 0, lp: 5000 }, bass: { g: 0.3, send: 0.1, pan: 0, lp: 700 }, timp: { g: 0.36, send: 0.3, pan: 0, lp: 3500 }, drums: { g: 0.45, send: 0.3, pan: 0, lp: 9000 }, bell: { g: 0.26, send: 0.6, pan: 0.25, lp: 7500 }, toll: { g: 0.42, send: 0.6, pan: -0.1, lp: 2500 }, cello: { g: 0.55, send: 0.45, pan: 0, lp: 3800 }, oo: { g: 0.2, send: 0.6, pan: 0, lp: 3000 } };

/** Gerencia o clima musical, o crossfade entre peças e as vinhetas. */
export class Music {
  constructor(mixer, bank, opts) { this.m = mixer; this.bank = bank; this.opts = opts || {}; this.cur = null; this.old = []; this.mood = null; this.combat = false; this.st = new Desk(mixer, bank, ST_STRIPS, mixer.music, false); this.seen = new Set(); this.need = { bastion: ['harp', 'warm', 'cello', 'bass'], forest: ['warm', 'bass', 'glass', 'harp', 'box'], boss: ['stac', 'bass', 'timp', 'horn', 'choir'] }; }
  ready(mood) { return this.need[mood].every((n) => this.bank.complete(n)); }
  setMood(mood) { if (PIECES[mood]) this.mood = mood; }
  setCombat(on) { this.combat = on; this.cur?.setCombat(on); }
  stinger(name, delay = 0) { const s = STINGERS[name]; if (!s) return; const t0 = this.m.ac.currentTime + 0.05 + delay, k = this.cur ? this.cur.p.tonic : 62; s.play((i, m, t, d, v, o) => this.st.note(i, m, t0 + t, d, v, o), k); this.m.duckMusic(s.duck, delay + s.hold, 2.4); }
  update(horizon) {
    if (this.mood && this.cur?.name !== this.mood && this.ready(this.mood)) {
      const had = !!this.cur; if (this.cur) { this.cur.stop(2.6); this.old.push(this.cur); }
      this.cur = new PiecePlayer(this.m, this.bank, this.mood, { low: this.opts.low, seed: (Math.random() * 1e9) | 0, skipIntro: this.seen.has(this.mood) && this.mood !== 'forest' }); this.seen.add(this.mood);
      this.m.setSpace(this.cur.p.space, 2); this.cur.start(this.m.ac.currentTime + (had ? 0.5 : 0.05), had ? 2.5 : 1.2); if (this.combat) this.cur.setCombat(true);
    }
    this.cur?.update(horizon); for (let i = this.old.length - 1; i >= 0; i--) if (!this.old[i].update()) this.old.splice(i, 1);
  }
}
