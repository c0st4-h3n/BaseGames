// Worker que sintetiza o banco sonoro sem travar o jogo. Recebe {id, job, low}; responde {id, x, root, sr} | {id, ir} | {id, err}.
import { runJob } from './bank-jobs.js';
onmessage = (ev) => {
  const { id, job, low } = ev.data;
  try { const r = runJob(job, low); r.id = id; postMessage(r, r.ir ? r.ir.map((c) => c.buffer) : [r.x.buffer]); } catch (e) { postMessage({ id, err: String(e && e.message) }); }
};
postMessage({ ready: true });
