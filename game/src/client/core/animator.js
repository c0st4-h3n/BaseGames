// Máquina de animação. O herói é animado em DUAS camadas (pernas/quadril e tronco/braços), então dá para golpear
// correndo sem deslizar. Pesos sempre somam 1 em cada camada, qualquer que seja a interrupção.
import * as THREE from 'three';

const UPPER = /^(spine|chest|neck|head|shoulder|upper_arm|forearm|hand)/;
const cache = new WeakMap(); // clipe -> {full:[a,b], lower:[a,b], upper:[a,b]}

function variants(clip, layered) {
  let v = cache.get(clip); if (!v) cache.set(clip, (v = {}));
  const k = layered ? 'split' : 'full';
  if (!v[k]) {
    const dup = (n, tr) => [new THREE.AnimationClip(n, clip.duration, tr), new THREE.AnimationClip(n + '#b', clip.duration, tr)];
    v[k] = layered ? [dup(clip.name + ':l', clip.tracks.filter((t) => !UPPER.test(t.name))), dup(clip.name + ':u', clip.tracks.filter((t) => UPPER.test(t.name)))] : [dup(clip.name, clip.tracks)];
  }
  return v[k];
}
const FALLBACK = { run: ['walk'], walk: ['run'], special: ['attack', 'attack1'], special2: ['special', 'attack'], enrage: ['cast', 'special', 'attack'], cast: ['special', 'attack', 'attack1'], attack: ['attack1'], attack1: ['attack'], attack2: ['attack1'], charge: ['attack1'], whirl: ['attack2', 'attack1'], execute: ['attack1'], talk: ['idle'], cheer: ['wave'],
  idle_mage: ['idle'], run_mage: ['run', 'walk'], idle_assassin: ['idle'], run_assassin: ['run', 'walk'],
  cast_bolt: ['attack1'], cast_big: ['cast', 'attack2'], blink: ['cast_bolt', 'cast'], nova: ['cast'], ward: ['cast'], channel: ['cast'],
  stab1: ['attack1'], stab2: ['stab1', 'attack2'], twin: ['attack2'], shadowstep: ['charge', 'attack1'], throw: ['attack2'], vanish: ['cast'], flurry: ['whirl', 'attack2'] };

export class Animator {
  constructor(model, layered, cls) {
    this.m = model; this.clips = model.clips; this.proc = model.clips.size === 0; this.layered = layered;
    this.mixer = this.proc ? null : new THREE.AnimationMixer(model.scene);
    this.layers = Array.from({ length: layered ? 2 : 1 }, () => ({ acts: [], cur: null, name: '', loco: true }));
    this.loco = 'idle'; this.still = true; this.rate = 1; this.cls = cls && cls !== 'knight' ? '_' + cls : ''; // poses próprias da classe
    this.shot = null; this.dead = false; this.time = Math.random() * 10; this.phase = 0; this._shot = { name: '', t: 0, dur: 0, full: false, hold: false, released: false, prio: 0 };
    this.tmp = { stride: 0 };
  }
  resolve(name) {
    if (this.clips.has(name)) return name;
    for (const f of FALLBACK[name] || []) if (this.clips.has(f)) return f;
    return null;
  }
  _own(name) { return this.cls && this.clips.has(name + this.cls) ? name + this.cls : this.resolve(name); }
  has(name) { return this.clips.has(name); }
  duration(name) { const n = this.resolve(name); return n ? this.clips.get(n).duration : 0.6; }

  _go(li, name, fade, rate, loop, from = 0) {
    const L = this.layers[li], clip = this.clips.get(name); if (!clip) return;
    const pair = variants(clip, this.layered)[li];
    let slot = 0; if (L.cur && L.cur.clip === pair[0]) slot = 1;
    const a = this.mixer.clipAction(pair[slot]);
    let e = null; for (const x of L.acts) if (x.act === a) e = x;
    if (!e) { e = { act: a, clip: pair[slot], w: 0, fade: 0 }; L.acts.push(e); }
    a.reset(); a.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, Infinity); a.clampWhenFinished = true; a.time = from; a.timeScale = rate; a.play();
    e.w = L.cur ? 0 : 1; e.fade = fade; L.cur = e; L.name = name; L.loco = loop;
  }
  setLoco(name, rate) {
    this.still = name !== 'walk' && name !== 'run'; this.rate = rate;
    if (this.proc) { this.loco = name; return; }
    this.loco = this._own(name) || 'idle';
  }
  /** Ação única. full: corpo inteiro mesmo em movimento. hold: segura a última pose. extra: segundos parado no último quadro. */
  play(name, { rate = 1, full = false, hold = false, fade = 0.08, prio = 1, extra = 0 } = {}) {
    if (this.dead) return false;
    if (this.shot && this.shot.prio > prio && this.shot.t < this.shot.dur * 0.8) return false;
    const s = this._shot;
    if (this.proc) { s.name = name; s.t = 0; s.dur = 0.6 / rate; s.full = full; s.hold = hold; s.prio = prio; s.released = false; this.shot = s; return true; }
    const n = this.resolve(name); if (!n) return false;
    const d = this.clips.get(n).duration;
    s.name = n; s.t = 0; s.dur = d / rate + extra; s.full = full; s.hold = hold; s.prio = prio; s.released = false; this.shot = s;
    const moving = !this.still;
    if (this.layered) { if (full || !moving) this._go(0, n, fade, rate, false); else s.released = true; this._go(1, n, fade, rate, false); } else this._go(0, n, fade, rate, false);
    return true;
  }
  stop() { this.shot = null; }
  get busy() { return !!this.shot && !this.shot.hold; }
  die(instant) {
    this.dead = true; this.shot = null; this.deadT = instant ? 9 : 0;
    if (this.proc) return;
    const n = this.clips.has('death') ? 'death' : null; if (!n) return;
    const d = this.clips.get(n).duration;
    for (let i = 0; i < this.layers.length; i++) this._go(i, n, instant ? 0 : 0.1, 1, false, instant ? d - 0.001 : 0);
  }
  revive() { if (!this.dead) return; this.dead = false; for (const L of this.layers) L.loco = false; if (this.mixer) for (let i = 0; i < this.layers.length; i++) this._go(i, this._own('idle') || [...this.clips.keys()][0], 0.2, 1, true); }

  update(dt) {
    this.time += dt; if (this.dead) this.deadT += dt;
    const s = this.shot;
    if (s) { s.t += dt; if (!s.hold && s.t >= s.dur - Math.min(0.16, s.dur * 0.3)) this.shot = null; if (s.hold && !this.still) this.shot = null; }
    if (this.proc) return this._procedural(dt);
    if (!this.dead) {
      const loco = this.loco, moving = !this.still, sh = this.shot;
      for (let i = 0; i < this.layers.length; i++) {
        const L = this.layers[i];
        if (sh) { if (i === 0 && this.layered && !sh.full && (moving || sh.released)) sh.released = true; else continue; }
        if (!L.loco || L.name !== loco) {
          const c = this.clips.get(loco); if (!c) continue;
          let from = 0; const o = this.layers[1 - i];
          if (this.layered && o && o.loco && o.name === loco && o.cur) from = o.cur.act.time; // pernas e braços no mesmo compasso
          else if (L.loco && L.cur && moving && L.moves) from = (L.cur.act.time / L.cur.clip.duration) * c.duration; // walk <-> run sem trocar de pé
          else if (!moving) from = (this.time * 0.77) % c.duration;
          this._go(i, loco, L.loco ? 0.14 : 0.18, this.rate, true, from % c.duration); L.moves = moving;
        } else L.cur.act.timeScale = this.rate;
      }
    }
    for (const L of this.layers) {
      const c = L.cur; if (!c) continue;
      c.w = c.fade > 0 ? Math.min(1, c.w + dt / c.fade) : 1;
      let rest = 0; for (const e of L.acts) if (e !== c) rest += e.w;
      const k = rest > 0 ? (1 - c.w) / rest : 0;
      for (let i = L.acts.length - 1; i >= 0; i--) {
        const e = L.acts[i];
        if (e !== c) { e.w *= k; if (e.w < 0.002) { e.act.stop(); L.acts.splice(i, 1); continue; } }
        e.act.weight = e.w; e.act._effectiveWeight = e.w; e.act.enabled = true;
      }
    }
    this.mixer.update(dt);
    const L = this.layers[0]; if (L.loco && L.cur) this.phase = L.cur.act.time / L.cur.clip.duration;
  }
  /** Sem clipes: pulinho ao andar, estocada ao atacar, tombo ao morrer. */
  _procedural(dt) {
    const o = this.m.scene, moving = !this.still, s = this.shot;
    if (moving) this.phase = (this.phase + dt * 1.7 * this.rate) % 1;
    const w = this.phase * Math.PI * 2;
    let y = moving ? Math.abs(Math.sin(w)) * 0.09 : Math.sin(this.time * 2.4) * 0.012, rx = moving ? 0.14 : 0, z = 0, ry = moving ? Math.sin(w) * 0.09 : 0, rz = 0;
    if (s) { const k = Math.min(1, s.t / s.dur), p = Math.sin(k * Math.PI); if (s.name === 'whirl') ry = k * Math.PI * 6; else if (s.name === 'hit') rx = -0.25 * p; else { rx = p * 0.5; z = p * 0.3; } }
    if (this.dead) { rx = 0; y = 0; rz = Math.min(1, this.deadT * 1.6) ** 2 * 1.45; }
    o.position.set(0, y, z); o.rotation.set(rx, ry, rz);
  }
  dispose() { if (this.mixer) { this.mixer.stopAllAction(); this.mixer.uncacheRoot(this.m.scene); } }
}
