// Relógio virtual (addInitScript). Tudo que o jogo usa para medir tempo anda só quando __clk.step(ms) é chamado.
// free(): enquanto a página carrega, um temporizador real empurra o relógio; hold(): daí em diante só a captura avança.
(() => {
  const R = { si: setInterval.bind(window), ci: clearInterval.bind(window) };
  let now = 0, seq = 1, rafs = [], pump = 0; const timers = new Map(), T0 = 1767225600000 + 4242, seen = new WeakMap();
  performance.now = () => now; Date.now = () => T0 + Math.floor(now);
  const add = (fn, ms, args, every) => { const id = seq++; timers.set(id, { id, at: now + Math.max(every ? 1 : 0, +ms || 0), fn, args, every: every ? Math.max(1, +ms || 1) : 0 }); return id; };
  window.setTimeout = (fn, ms, ...a) => add(fn, ms, a, false); window.setInterval = (fn, ms, ...a) => add(fn, ms, a, true);
  window.clearTimeout = window.clearInterval = (id) => { timers.delete(id); };
  window.requestAnimationFrame = (fn) => { const id = seq++; rafs.push([id, fn]); return id; }; window.cancelAnimationFrame = (id) => { rafs = rafs.filter((r) => r[0] !== id); };
  // sequência fixa no lugar de Math.random: mesma tomada, mesmos quadros
  let s = 0x9e3779b9; Math.random = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const safe = (fn, ...a) => { try { typeof fn === 'function' && fn(...a); } catch (e) { console.error(e); } };
  function css(dt) { // animações e transições CSS + SMIL seguem o mesmo relógio
    for (const a of document.getAnimations()) {
      if (!seen.has(a)) { a.pause(); seen.set(a, 1); a.currentTime = a.currentTime ?? 0; continue; }
      const end = a.effect?.getComputedTiming().endTime ?? Infinity, t = (a.currentTime || 0) + dt; if (t >= end) { try { a.finish(); } catch { a.currentTime = t; } } else a.currentTime = t;
    }
    for (const v of document.querySelectorAll('svg')) if (v.ownerSVGElement === null && v.querySelector('animateTransform,animate')) { v.pauseAnimations(); v.setCurrentTime(now / 1000); }
  }
  const step = (ms) => {
    const end = now + ms; for (let guard = 0; guard < 5000; guard++) { let n = null; for (const t of timers.values()) if (t.at <= end && (!n || t.at < n.at || (t.at === n.at && t.id < n.id))) n = t; if (!n) break; now = Math.max(now, n.at); if (n.every) n.at = now + n.every; else timers.delete(n.id); safe(n.fn, ...(n.args || [])); }
    now = end; css(ms); const q = rafs; rafs = []; for (const [, fn] of q) safe(fn, now);
  };
  let until = null;
  window.__clk = {
    step, get now() { return now; },
    free(ms = 1000 / 30) { R.ci(pump); pump = R.si(() => { if (until && until()) { R.ci(pump); pump = 0; until = null; window.__held = true; return; } step(ms); }, 4); },
    holdWhen(fn) { until = fn; window.__held = false; }, hold() { R.ci(pump); pump = 0; },
  };
  // sem áudio ao vivo; a simulação cai no modo de thread principal (net.js) e segue este relógio
  delete window.AudioContext; delete window.webkitAudioContext; window.AudioContext = window.webkitAudioContext = undefined;
  window.Worker = class { constructor() { throw new Error('trailer: sem Worker'); } };
  let hid = false; Object.defineProperty(document, 'hidden', { get: () => hid }); window.__skipRender = (v) => { hid = v; }; // pipe.render() pula o desenho quando a página está oculta
  window.__clk.free();
})();
