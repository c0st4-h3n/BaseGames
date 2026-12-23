// Hospeda a simulação num Web Worker (modo offline / artifact).
import { createSim } from '../shared/sim/index.js';
import { TICK_HZ } from '../shared/protocol.js';

let sim = null, conn = null, out = [];
const flush = () => { if (out.length) { postMessage(out); out = []; } };

onmessage = (ev) => {
  const d = ev.data;
  if (d.type === 'init') {
    sim = createSim(d.opts || {});
    conn = sim.connect((msg) => out.push(msg));
    let last = performance.now();
    setInterval(() => { const now = performance.now(); const dt = Math.min(250, now - last); last = now; sim.tick(dt); flush(); }, 1000 / TICK_HZ);
    postMessage([{ t: '_ready' }]);
  } else if (d.type === 'msg' && conn) {
    conn.receive(d.msg); flush();
  }
};
