// node tools/trailer/audio.mjs — trilha e efeitos pelo motor de áudio do próprio jogo num OfflineAudioContext → .shots/trailer/audio.wav
// Os efeitos vêm dos registros <tomada>.sfx.json (o que o jogo pediu para tocar em cada quadro, com ganho e pan).
import { createRequire } from 'node:module'; import { readFile, writeFile } from 'node:fs/promises';
import { WORK, BASE } from './lib.mjs'; import { SEGS, T1, T2, TOTAL, BB, BT } from './timeline.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const VOL = { titulo: 0, chama: 0.5, catedral: 0, costelas: 0, rosto: 0, olho: 0, fardo: 0, praca: 0.45, cacada: 0.55, cerco: 0.5, grupo: 0.55, logo: 0 }; // plano a plano, contra a música
const sfx = []; for (const s of SEGS) { const v = VOL[s.name] ?? 0.85; if (!v) continue; for (const e of JSON.parse(await readFile(`${WORK}/${s.name}.sfx.json`))) if (e.at < s.n / 30 - 0.03) sfx.push({ ...e, at: e.at + s.at, stop: e.stop ? e.stop + s.at : 0, vol: e.vol * v }); }
sfx.sort((a, b) => a.at - b.at);
const b = await chromium.launch(), p = await b.newPage(); p.setDefaultTimeout(0); p.on('console', (m) => console.log(m.text())); p.on('pageerror', (e) => console.log('erro', e.message));
await p.route('**/trailer-audio', (r) => r.fulfill({ contentType: 'text/html', body: '<!doctype html>' })); await p.goto(BASE + '/trailer-audio');
const out = await p.evaluate(async ({ sfx, T1, T2, TOTAL, BB, BT }) => {
  const M = '/src/client/audio/', [{ Bank }, { Mixer }, { PiecePlayer }, { SfxPlayer }, { pieceNeeds }] = await Promise.all(['bank.js', 'mixer.js', 'music.js', 'sfx.js', 'scores.js'].map((f) => import(M + f)));
  const bank = new Bank({ low: false }); const P = (a) => a.map((n) => (n[1] === ':' ? n : 'i:' + n)), need = new Set(['d:swell', 'd:crash', 'd:odaiko', 's:boom', 's:boss_enrage']);
  for (const n of ['title', 'boss']) { const q = pieceNeeds(n); P([...q.base, ...q.combat]).forEach((k) => need.add(k)); } sfx.forEach((e) => need.add('s:' + e.name)); bank.setNeeds([...need]); bank.start();
  const SR = 48000, ir = await bank.ir('cathedral', SR); await bank.idle(); bank.evict = () => {}; console.log('banco', bank.made, 'amostras');
  let seed = 7; Math.random = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
  const ac = new OfflineAudioContext(2, Math.ceil(TOTAL * SR), SR), mixer = new Mixer(ac, { getIR: () => ir }); mixer.setSpace('cathedral'); mixer.setVolumes(0.78, 0.72, 0);
  const fx = new SfxPlayer(mixer, bank, {}); let cur = null; fx.locate = () => cur; fx.max = 40; const live = [];
  const mk = (name, si, at, fade) => { const pl = new PiecePlayer(mixer, bank, name, { seed: 3 }); pl.si = si; pl.start(Math.max(0, at - 0.06), fade); pl.next = at; return pl; };
  const title = mk('title', 0, 0, 0.05), boss = mk('boss', 5, T1, 0.02); let coda = null; const E = boss.base; E.note('d:swell', 60, T1, 2, 0.85, { end: 1 }); E.note('toll', 36, T1, 6, 0.9);
  const DT = 0.1; let i = 0, comb = false, st = 0;
  const tick = (t) => {
    if (!title.stopped && t >= T1 - 0.05) title.stop(0.5); if (t < T1 + 0.6) title.update(0.6);
    if (t >= T1 - 3 && t < T2) { const L = T2 - 0.12 - t; if (L > 0) boss.update(Math.min(0.6, L)); }
    if (!comb && t >= T1 + BB * 1.5 - 0.05) { comb = true; boss.setCombat(true, 0.02); }
    if (!boss.stopped && t >= T2 - 0.02) { boss.stop(0.25); cur = { gain: 1, pan: 0, far: 0 }; fx.play('boom', { vol: 1.5, pitch: 0.75, exact: 1, prio: 3 }); coda = mk('title', 1, T2 + 0.95, 0.02); const D = coda.base; D.note('toll', 38, T2, 7, 1); D.note('d:odaiko', 54, T2, 3, 1); D.note('drone', 26, T2, 6, 1, { a: 0.05, r: 2 }); }
    if (coda) coda.update(0.6);
    for (; i < sfx.length && sfx[i].at < t + DT; i++) { const e = sfx[i]; cur = e; const v = fx.play(e.name, { x: 0, z: 0, vol: e.vol, pitch: e.pitch, exact: e.exact, gap: e.gap, bus: e.bus, wet: e.wet, prio: e.prio, delay: Math.max(0, e.at - ac.currentTime) }); if (v && e.stop) live.push([e.stop, v]); }
    for (; ;) { const k = live.findIndex((l) => l[0] <= t); if (k < 0) break; live[k][1].stop(0.08); live.splice(k, 1); }
  };
  tick(0); for (let t = DT; t < TOTAL - 0.05; t += DT) ac.suspend(t).then(() => { try { tick(ac.currentTime); } catch (e) { console.log('tick', e.message); } ac.resume(); });
  const r = await ac.startRendering(), L = r.getChannelData(0), R = r.getChannelData(1), o = new Float32Array(L.length * 2); for (let k = 0; k < L.length; k++) { o[k * 2] = L[k]; o[k * 2 + 1] = R[k]; }
  const u = new Uint8Array(o.buffer); let s = ''; for (let k = 0; k < u.length; k += 0x8000) s += String.fromCharCode.apply(null, u.subarray(k, k + 0x8000)); return btoa(s);
}, { sfx, T1, T2, TOTAL, BB, BT });
await b.close(); const raw = `${WORK}/audio.f32`; await writeFile(raw, Buffer.from(out, 'base64'));
const { execFileSync } = await import('node:child_process'); execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', raw, '-c:a', 'pcm_f32le', `${WORK}/audio.wav`]); console.log('audio.wav', TOTAL.toFixed(2), 's,', sfx.length, 'efeitos');
