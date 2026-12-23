// Transporte cliente <-> simulação. Hoje: Web Worker local (mundo com bots). Depois: WebSocket para o servidor Node
// (mesmo protocolo). Se o Worker de módulo não estiver disponível, roda a simulação na thread principal.
import { TICK_HZ } from '../shared/protocol.js';

/** @returns {Promise<{send:(msg:object)=>void, mode:string}>} */
export async function createNet({ onMessage, simOpts = {} }) {
  const deliver = (batch) => { for (const m of batch) if (m.t !== '_ready') onMessage(m); };
  try {
    const worker = new Worker(new URL('./sim-worker.js', import.meta.url), { type: 'module' });
    await new Promise((resolve, reject) => {
      const to = setTimeout(() => reject(new Error('worker timeout')), 8000);
      worker.onerror = (e) => { clearTimeout(to); reject(new Error(e.message || 'worker error')); };
      worker.onmessage = (ev) => { if (ev.data[0] && ev.data[0].t === '_ready') { clearTimeout(to); resolve(); } };
      worker.postMessage({ type: 'init', opts: simOpts });
    });
    worker.onerror = (e) => console.error('[sim-worker]', e.message);
    worker.onmessage = (ev) => deliver(ev.data);
    return { mode: 'worker', send: (msg) => worker.postMessage({ type: 'msg', msg }) };
  } catch (err) {
    console.warn('[net] Worker indisponível, simulação na thread principal:', err.message);
    const { createSim } = await import('../shared/sim/index.js');
    const sim = createSim(simOpts);
    let out = [];
    const conn = sim.connect((m) => out.push(m));
    const flush = () => { if (out.length) { const b = out; out = []; deliver(b); } };
    let last = performance.now();
    setInterval(() => { const now = performance.now(); const dt = Math.min(250, now - last); last = now; sim.tick(dt); flush(); }, 1000 / TICK_HZ);
    return { mode: 'main', send: (msg) => { conn.receive(msg); flush(); } };
  }
}
