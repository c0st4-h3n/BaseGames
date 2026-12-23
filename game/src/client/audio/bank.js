// Banco de amostras sintetizadas: gera (worker ou thread principal) e guarda como AudioBuffer.
import { planJobs, runJob } from './bank-jobs.js';
import { INSTRUMENTS } from './instruments.js';
import { SFX } from './sfxgen.js';

export class Bank {
  constructor({ low = false } = {}) {
    this.low = low; this.jobs = planJobs(low); this.got = new Uint8Array(this.jobs.length); this.count = 0;
    this.inst = new Map();  // nome → [{root, buf}] ordenado
    this.drums = new Map(); // nome → [buf]
    this.sfx = new Map();   // nome → [buf]
    this.left = new Map(); for (const j of this.jobs) this.left.set(j.name, (this.left.get(j.name) || 0) + 1); // trabalhos restantes por som
    this.onProgress = null; this.mode = '';
    this.done = new Promise((r) => { this._done = r; });
  }
  start() {
    let alive = false;
    const fallback = (why) => { if (this.mode === 'main') return; this.mode = 'main'; try { this.worker?.terminate(); } catch { /* ok */ } this.worker = null; if (why) console.warn('[audio] síntese na thread principal:', why); this._mainLoop(); };
    try {
      const w = this.worker = new Worker(new URL('./bank-worker.js', import.meta.url), { type: 'module' }); this.mode = 'worker';
      const to = setTimeout(() => { if (!alive) fallback('worker não respondeu'); }, 8000);
      w.onerror = (e) => { e.preventDefault?.(); clearTimeout(to); fallback(e.message || 'erro no worker'); };
      w.onmessage = (ev) => {
        const m = ev.data; if (m.ready) { alive = true; clearTimeout(to); w.postMessage({ low: this.low }); return; }
        if (m.done) { w.terminate(); this.worker = null; this._finish(); return; }
        if (m.err) { console.warn('[audio] falha ao sintetizar', this.jobs[m.i], m.err); return; }
        this._store(m.i, m);
      };
    } catch (e) { fallback(e.message); }
    return this.done;
  }
  _mainLoop() {
    let i = 0; const step = () => {
      const t = performance.now();
      while (i < this.jobs.length && performance.now() - t < 10) { if (!this.got[i]) { try { this._store(i, runJob(this.jobs[i], this.low)); } catch (e) { console.warn('[audio]', this.jobs[i], e.message); } } i++; }
      if (i < this.jobs.length) setTimeout(step, 12); else this._finish();
    }; step();
  }
  _finish() { this.ended = true; this._done(this); }
  _store(i, r) {
    const j = this.jobs[i]; if (this.got[i]) return; this.got[i] = 1; this.count++; this.left.set(j.name, this.left.get(j.name) - 1);
    const loop = j.kind === 'inst' ? !!INSTRUMENTS[j.name].loop : j.kind === 'sfx' && !!SFX[j.name].loop;
    const wide = loop && !(j.kind === 'inst' && INSTRUMENTS[j.name].mono); // solistas e baixo ficam no centro
    const n = r.x.length, b = new AudioBuffer({ length: n, numberOfChannels: wide ? 2 : 1, sampleRate: r.sr });
    b.copyToChannel(r.x, 0);
    // laços: o canal direito é o mesmo laço deslocado meia volta → estéreo largo sem custo extra
    if (wide) { const h = n >> 1; b.copyToChannel(r.x.subarray(h), 1, 0); b.copyToChannel(r.x.subarray(0, h), 1, n - h); }
    if (j.kind === 'inst') { let a = this.inst.get(j.name); if (!a) this.inst.set(j.name, (a = [])); a.push({ root: r.root, buf: b }); a.sort((p, q) => p.root - q.root); } else { const m = j.kind === 'drum' ? this.drums : this.sfx; let a = m.get(j.name); if (!a) m.set(j.name, (a = [])); a.push(b); }
    this.onProgress?.(j);
  }
  /** Instrumento com todas as amostras prontas? */
  complete(name) { return this.left.get(name) === 0 || (this.ended && this.inst.has(name)); }
  /** Amostra mais próxima da nota. */
  zone(name, midi) { const a = this.inst.get(name); if (!a) return null; let best = a[0], d = 1e9; for (let i = 0; i < a.length; i++) { const e = Math.abs(a[i].root - midi); if (e < d) { d = e; best = a[i]; } } return d > 9 && this.count < this.jobs.length ? null : best; }
  drum(name) { const a = this.drums.get(name); return a ? a[(Math.random() * a.length) | 0] : null; }
}
