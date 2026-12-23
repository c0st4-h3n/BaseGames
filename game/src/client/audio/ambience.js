// Ambiente do pesadelo: laços modulados (vento oco, vazio, fogo, preces) + eventos raros e distantes + truques de silêncio.
import { ZONES } from '../../shared/data/zones.js';
import { SFX } from './sfxgen.js';

const rnd = (a, b) => a + Math.random() * (b - a);
const hub = ZONES.bastiao, smith = hub.npcs.find((n) => n.npc === 'brann') || { x: -24, z: 6 }, camp = ZONES.bosque.areas.find((a) => a.id === 'acampamento') || { x: 4, z: -148 };
// laços por clima: [ganho base, frequência do filtro, amplitude da modulação]
const BEDS = {
  title: { loop_void: [0.3, 400, 0.3], loop_wind: [0.12, 420, 0.7] },
  bastion: { loop_wind: [0.2, 520, 0.6], loop_whistle: [0.04, 2000, 0.95], loop_fire: [0.42, 9000, 0], loop_prayer: [0.15, 1100, 0.6] },
  forest: { loop_wind: [0.24, 420, 0.7], loop_whistle: [0.05, 1600, 0.95], loop_void: [0.3, 500, 0.4], loop_fire: [0.38, 9000, 0] },
  boss: { loop_wind: [0.36, 340, 0.5], loop_whistle: [0.08, 1500, 0.8], loop_void: [0.45, 600, 0.3] },
};
// eventos: [nome, intervalo mín, máx (s), distância mín, máx, opções]
const SPOTS = {
  title: [['amb_bell', 26, 50, 0, 1, { vol: 0.35 }], ['amb_breath', 30, 60, 0, 1, { vol: 0.35 }]],
  bastion: [['amb_bell', 28, 64, 24, 38, { vol: 1.6 }], ['amb_chain', 20, 48, 12, 26], ['amb_whisper', 34, 80, 8, 18, { vol: 0.7 }], ['amb_door', 45, 110, 16, 28], ['amb_gust', 18, 42, 8, 18], ['amb_drip', 6, 17, 6, 18]],
  forest: [['amb_breath', 30, 66, 16, 28, { vol: 1.3 }], ['amb_whisper', 18, 44, 5, 16], ['amb_hum', 48, 110, 20, 32, { vol: 1.5 }], ['amb_chain', 24, 60, 14, 30], ['amb_bell', 40, 90, 30, 40, { vol: 1.6, pitch: 0.89 }], ['amb_gust', 14, 34, 5, 14], ['amb_groan', 55, 130, 26, 38, { vol: 1.5 }], ['amb_drip', 9, 26, 6, 16]],
  boss: [['amb_gust', 8, 18, 4, 14, { pitch: 0.8 }], ['amb_chain', 9, 20, 8, 22, { pitch: 0.7, vol: 1.3 }], ['amb_whisper', 12, 28, 5, 14, { pitch: 0.82 }], ['amb_groan', 26, 60, 18, 30, { vol: 1.3 }]],
};

export class Ambience {
  constructor(mixer, bank, sfx, listener) { this.m = mixer; this.bank = bank; this.sfx = sfx; this.listener = listener; this.beds = new Map(); this.mood = null; this.t = 0; this.modT = 0; this.next = {}; this.anvilAt = 6; this.combat = false; this.hushAt = 70; this.hushEnd = 0; this.px = 0; this.pz = 0; this.vx = 0; this.vz = 0; this.walk = 0; this.stepsAt = 25; }
  setMood(mood) { if (!BEDS[mood] || mood === this.mood) return; this.mood = mood; this.next = {}; for (const s of SPOTS[mood]) this.next[s[0]] = this.t + rnd(s[1] * 0.4, s[2] * 0.7); this.modT = 0; }
  _bed(name) {
    let b = this.beds.get(name); if (b) return b; const bf = this.bank.sfx.get(name)?.[0]; if (!bf) { this.bank.request('s:' + name); return null; } const ac = this.m.ac, src = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(), p = ac.createStereoPanner();
    src.buffer = bf.buf; src.playbackRate.value = bf.k; src.loop = true; f.type = 'lowpass'; f.frequency.value = 800; f.Q.value = 0.3; g.gain.value = 0; src.connect(f); f.connect(g); g.connect(p); p.connect(this.m.amb); src.start(0, Math.random() * bf.buf.duration); b = { src, f, g, p, idle: 0 }; this.beds.set(name, b); return b;
  }
  _place(name, L) { // ganho por posição dos laços localizados
    if (!L) return name === 'loop_fire' ? 0.25 : 1;
    if (name === 'loop_fire') { const o = this.mood === 'bastion' ? hub.shrine : camp, P = this.sfx.locate(o.x, o.z); this.beds.get(name)?.p.pan.setTargetAtTime(P.pan * 0.7, this.m.ac.currentTime, 0.25); return P.gain; }
    if (name === 'loop_prayer') return Math.max(0.1, 1 - Math.max(0, Math.hypot(L.x, L.z) - 14) / 45); return 1;
  }
  update(dt) {
    if (!this.mood) return; this.t += dt; this.modT -= dt; const L = this.listener(), now = this.m.ac.currentTime, defs = BEDS[this.mood];
    const hush = this.t < this.hushEnd;
    if (this.modT <= 0) { // o vento respira: novo alvo a cada 0,4 s
      this.modT = 0.4; const w = 0.5 + 0.28 * Math.sin(this.t * 0.31) + 0.22 * Math.sin(this.t * 0.83 + 1.7) * Math.sin(this.t * 0.17);
      for (const n in defs) { const b = this._bed(n); if (!b) continue; this.bank.touch('s:' + n); const [g, fr, mod] = defs[n], k = 1 - mod + mod * w * w * 1.6; b.g.gain.setTargetAtTime(hush ? 0 : g * k * SFX[n].vol * 2 * this._place(n, L) * (this.combat ? 0.55 : 1), now, hush ? 0.12 : 0.7); b.f.frequency.setTargetAtTime(fr * (0.7 + 0.9 * w * mod), now, 0.8); b.idle = 0; }
      for (const [n, b] of this.beds) if (!defs[n]) { b.g.gain.setTargetAtTime(0, now, 0.7); b.idle += 0.4; if (b.idle > 5) { b.src.stop(); b.src.disconnect(); b.p.disconnect(); this.beds.delete(n); } }
    }
    const lx = L?.x ?? 0, lz = L?.z ?? 0;
    if (!hush) for (const s of SPOTS[this.mood]) { if (this.t < this.next[s[0]]) continue; this.next[s[0]] = this.t + rnd(s[1], s[2]); if (this.combat && Math.random() < 0.7) continue; const a = rnd(0, 6.283), d = rnd(s[3], s[4]); this.sfx.play(s[0], { bus: 'amb', x: lx + Math.sin(a) * d, z: lz + Math.cos(a) * d, vol: 1.2, gap: 900, ...s[5] }); }
    if (!L) return;
    if (this.mood === 'forest' && !this.combat) this._dread(L, dt);
    if (this.mood === 'bastion' && this.t > this.anvilAt) { // Brann malha o ferro, devagar, como quem conta os mortos
      this.anvilAt = this.t + rnd(12, 26); if (Math.hypot(L.x - smith.x, L.z - smith.z) < 44) { const n = 3 + (Math.random() * 3 | 0), sp = rnd(0.95, 1.15); for (let i = 0; i < n; i++) this.sfx.play('amb_anvil', { bus: 'amb', x: smith.x, z: smith.z, vol: rnd(0.75, 1), pitch: 0.86, delay: i * sp, gap: 80 }); }
    }
  }
  /** Silêncio súbito seguido de uma respiração perto; e passos que continuam quando você para. */
  _dread(L, dt) {
    if (this.t > this.hushAt) { this.hushAt = this.t + rnd(75, 150); this.hushEnd = this.t + 5.5; this.modT = 0; const a = rnd(0, 6.283); this.sfx.play('amb_breath', { bus: 'amb', x: L.x + Math.sin(a) * 4, z: L.z + Math.cos(a) * 4, vol: 1.3, delay: 2.4, gap: 900 }); }
    if (!(dt > 0)) return; const vx = (L.x - this.px) / dt, vz = (L.z - this.pz) / dt, v = Math.hypot(vx, vz); this.px = L.x; this.pz = L.z;
    if (v > 1.5 && v < 15) { this.walk += dt; this.vx = vx / v; this.vz = vz / v; } else { if (this.walk > 5 && this.t > this.stepsAt && Math.random() < 0.4) { this.stepsAt = this.t + rnd(45, 100); this.sfx.play('amb_steps', { bus: 'amb', x: L.x - this.vx * 6, z: L.z - this.vz * 6, vol: 1.5, delay: 0.25, gap: 900 }); } if (v < 0.5) this.walk = 0; }
  }
}
