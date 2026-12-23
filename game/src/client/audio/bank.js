// Banco de amostras sintetizadas sob demanda. `setNeeds` diz o que o momento atual exige (em ordem de prioridade);
// o que falta é sintetizado (worker ou thread principal), o que sobra é liberado depois de uma folga.
import { jobsOf, runJob } from './bank-jobs.js';
import { INSTRUMENTS } from './instruments.js';
import { SFX } from './sfxgen.js';

const MIN_SR = 22050; // navegadores antigos recusam AudioBuffer abaixo disto: declaramos 22050 e compensamos na velocidade (`k`)
const EVICT_MS = 5000;

export class Bank {
  constructor({ low = false } = {}) {
    this.low = low; this.mode = ''; this.inst = new Map(); this.drums = new Map(); this.sfx = new Map(); // nome → [{buf, k, root}]
    this.keys = new Map(); // chave → {left, bytes, used, wait:[fn]}
    this.need = new Set(); this.queue = []; this.busy = new Map(); this.nextId = 1; this.bytes = 0; this.peak = 0; this.made = 0; this.irs = new Map(); this.idleWait = []; this.evictT = 0; this.ms = 0;
  }
  start() {
    if (this.mode) return this; let alive = false;
    const fallback = (why) => { if (this.mode === 'main') return; this.mode = 'main'; try { this.worker?.terminate(); } catch { /* ok */ } this.worker = null; if (why) console.warn('[audio] síntese na thread principal:', why); this.queue.unshift(...this.busy.values()); this.busy.clear(); this._pump(); };
    try {
      this.mode = 'boot'; const w = this.worker = new Worker(new URL('./bank-worker.js', import.meta.url), { type: 'module' });
      const to = setTimeout(() => { if (!alive) fallback('worker não respondeu'); }, 8000); w.onerror = (e) => { e.preventDefault?.(); clearTimeout(to); fallback(e.message || 'erro no worker'); };
      w.onmessage = (ev) => { const m = ev.data; if (m.ready) { alive = true; clearTimeout(to); if (this.mode === 'boot') { this.mode = 'worker'; this._pump(); } return; } const j = this.busy.get(m.id); if (!j) return; this.busy.delete(m.id); this._done(j, m); this._pump(); };
    } catch (e) { this.mode = ''; fallback(e.message); }
    return this;
  }
  /** Define o conjunto protegido (ordem = prioridade), enfileira o que falta e agenda a liberação do resto. */
  setNeeds(list) {
    this.need = new Set(list); const urgent = this.queue.filter((q) => q.job.kind === 'ir' || q.now); this.queue = this.queue.filter((q) => !urgent.includes(q)); const byKey = new Map(); for (const q of this.queue) { if (!byKey.has(q.key)) byKey.set(q.key, []); byKey.get(q.key).push(q); }
    this.queue = urgent; for (const k of list) { if (!this.keys.has(k)) this._enqueue(k, false); else if (byKey.has(k)) this.queue.push(...byKey.get(k)); }
    for (const [k, qs] of byKey) if (!this.need.has(k)) { const e = this.keys.get(k); if (e) { this._free(k); for (const f of e.wait) f(false); } void qs; } // ainda nem começou: cancela
    clearTimeout(this.evictT); this.evictT = setTimeout(() => this.evict(), EVICT_MS); this._pump(); return this;
  }
  _enqueue(key, now) { const jobs = jobsOf(key, this.low); if (!jobs.length) return null; const e = { left: jobs.length, bytes: 0, used: performance.now(), wait: [], dead: false }; this.keys.set(key, e); const q = jobs.map((job) => ({ key, job, now, e })); if (now) this.queue.unshift(...q); else this.queue.push(...q); return e; }
  /** Pede uma chave já. Resolve true quando tocável (1ª amostra de efeito, ou instrumento inteiro). */
  request(key) {
    if (this.has(key)) return Promise.resolve(true); let e = this.keys.get(key); if (!e) e = this._enqueue(key, true); else { const mine = this.queue.filter((q) => q.key === key); if (mine.length) { this.queue = mine.concat(this.queue.filter((q) => q.key !== key)); for (const q of mine) q.now = true; } }
    if (!e) return Promise.resolve(false); this._pump(); return new Promise((r) => e.wait.push(r));
  }
  has(key) { const e = this.keys.get(key); return !!e && (e.left === 0 || (key[0] === 's' && this.sfx.has(key.slice(2)))); }
  /** Resposta ao impulso [L, R] em `sr`. */
  ir(name, sr) { const id = name + sr, c = this.irs.get(id); if (c) return c; const p = new Promise((res) => { this.queue.splice(Math.min(3, this.queue.length), 0, { job: { kind: 'ir', name, k: sr }, res }); this._pump(); }); this.irs.set(id, p); p.then(() => this.irs.delete(id)); return p; }
  _pump() {
    if (this.mode === 'worker') { while (this.busy.size < 2 && this.queue.length) { const q = this.queue.shift(), id = this.nextId++; this.busy.set(id, q); this.worker.postMessage({ id, job: q.job, low: this.low }); } } else if (this.mode === 'main' && !this.ticking) { this.ticking = true; const step = () => { const t = performance.now(); while (this.queue.length && performance.now() - t < 9) { const q = this.queue.shift(); let r; try { r = runJob(q.job, this.low); } catch (e) { r = { err: e.message }; } this._done(q, r); } if (this.queue.length) setTimeout(step, 14); else { this.ticking = false; this._idle(); } }; setTimeout(step, 0); }
    this._idle();
  }
  _idle() { if (!this.queue.length && !this.busy.size && this.idleWait.length) { const w = this.idleWait; this.idleWait = []; for (const f of w) f(this); } }
  /** Resolve quando a fila esvazia. */
  idle() { return new Promise((r) => { this.idleWait.push(r); this._idle(); }); }
  _done(q, r) {
    if (q.job.kind === 'ir') { q.res(r.ir || null); return; } const e = q.e, j = q.job; if (e.dead || this.keys.get(q.key) !== e) return;
    if (r.err) { console.warn('[audio] falha ao sintetizar', q.key, r.err); } else {
      const d = j.kind === 'i' ? INSTRUMENTS[j.name] : j.kind === 's' ? SFX[j.name] : null, wide = !!d?.loop && !d.mono && !this.low, n = r.x.length, sr = Math.max(MIN_SR, r.sr); // no perfil leve tudo é mono: o reverb abre o estéreo
      const b = new AudioBuffer({ length: n, numberOfChannels: wide ? 2 : 1, sampleRate: sr }); b.copyToChannel(r.x, 0); if (wide) { const h = n >> 1; b.copyToChannel(r.x.subarray(h), 1, 0); b.copyToChannel(r.x.subarray(0, h), 1, n - h); } // R = laço deslocado meia volta
      const m = j.kind === 'i' ? this.inst : j.kind === 'd' ? this.drums : this.sfx; let a = m.get(j.name); if (!a) m.set(j.name, (a = [])); a.push({ buf: b, k: r.sr / sr, root: r.root }); if (j.kind === 'i') a.sort((p, s) => p.root - s.root); const by = n * (wide ? 2 : 1) * 4; e.bytes += by; this.bytes += by; if (this.bytes > this.peak) this.peak = this.bytes; this.made++;
    }
    e.left--; if (e.wait.length && this.has(q.key)) { const w = e.wait; e.wait = []; for (const f of w) f(true); }
    if (this.low && !this.need.has(q.key)) this._trim();
  }
  _free(key) { const e = this.keys.get(key); if (!e) return; e.dead = true; this.keys.delete(key); this.bytes -= e.bytes; (key[0] === 'i' ? this.inst : key[0] === 'd' ? this.drums : this.sfx).delete(key.slice(2)); this.queue = this.queue.filter((q) => q.key !== key); }
  /** Libera tudo que o momento atual não pede (notas em curso mantêm o próprio buffer até acabar). */
  evict() { for (const k of [...this.keys.keys()]) if (!this.need.has(k) && !this.keys.get(k).wait.length && performance.now() - this.keys.get(k).used > 4000) this._free(k); }
  /** Perfil leve: no máximo ~3 MB de sons avulsos; os menos usados saem primeiro. */
  _trim() { let sum = 0; const x = []; for (const [k, e] of this.keys) if (!this.need.has(k) && !e.left) { sum += e.bytes; x.push([k, e]); } x.sort((a, b) => a[1].used - b[1].used); while (sum > 3e6 && x.length > 1) { const [k, e] = x.shift(); sum -= e.bytes; this._free(k); } }
  complete(name) { return this.keys.get('i:' + name)?.left === 0; }
  touch(key) { const e = this.keys.get(key); if (e) e.used = performance.now(); }
  /** Amostra mais próxima da nota. */
  zone(name, midi) { const a = this.inst.get(name); if (!a) return null; let best = a[0], d = 1e9; for (let i = 0; i < a.length; i++) { const q = Math.abs(a[i].root - midi); if (q < d) { d = q; best = a[i]; } } return d > 7 && !this.complete(name) ? null : best; }
  drum(name) { const a = this.drums.get(name); return a ? a[(Math.random() * a.length) | 0] : null; }
}
