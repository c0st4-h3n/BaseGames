// Worker que sintetiza o banco sonoro sem travar o jogo.
import { planJobs, runJob } from './bank-jobs.js';
onmessage = (ev) => {
  const { low } = ev.data; const jobs = planJobs(low); let i = 0;
  const step = () => {
    if (i >= jobs.length) { postMessage({ done: true }); return; }
    const j = jobs[i++];
    try { const r = runJob(j, low); postMessage({ i: i - 1, x: r.x, root: r.root, sr: r.sr }, [r.x.buffer]); } catch (e) { postMessage({ i: i - 1, err: String(e && e.message) }); }
    setTimeout(step, 0);
  };
  step();
};
postMessage({ ready: true });
