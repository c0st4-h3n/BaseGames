// node tools/trailer/capture.mjs <tomada|all> [--still 0.5,1.5] [--scale 0.5] [--q high] [--from s --to s]
// Vídeo: .shots/trailer/<tomada>.mp4 + <tomada>.sfx.json. --still grava só quadros soltos (rápido, para marcar a cena).
import { writeFile, mkdir } from 'node:fs/promises';
import { open, encoder, WORK, FPS } from './lib.mjs';
import { SHOTS, saveFor } from './shots.mjs';
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const names = process.argv[2] === 'all' ? Object.keys(SHOTS) : process.argv[2].split(','), still = arg('still')?.split(',').map(Number), scale = +arg('scale', still ? 0.5 : 1), q = arg('q', 'high');
await mkdir(WORK, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)), DT = 1000 / FPS;
// espera do lado do Node: os temporizadores da página podem estar parados
const until = async (page, fn, arg) => { while (!(await page.evaluate(fn, arg))) await sleep(100); };

for (const name of names) {
  const S = SHOTS[name]; if (!S) throw new Error('tomada? ' + name); const t0 = Date.now(), title = S.kind === 'title', dom = title || S.hud || S.dom;
  const url = title ? `/index.html?fresh&q=low&bots=0` : `/index.html?autostart&q=${q}&bots=${S.bots ?? 0}`;
  const { browser, page, cdp } = await open({ w: 1920 * scale, h: 1080 * scale, url, save: title ? null : saveFor(S.cls || 'knight', S.save), settings: { dmgNumbers: !!S.hud, showNames: true } });
  const step = (n = 1) => page.evaluate(([n, dt]) => { for (let i = 0; i < n; i++) __clk.step(dt); }, [n, DT]);
  if (title) { await page.evaluate(() => __clk.holdWhen(() => !!document.querySelector('.ld.done,.st-acts') && document.fonts.status === 'loaded')); await until(page, () => window.__held); }
  else {
    await until(page, () => window.__game?.state?.me?.() && __game.world?.zoneId === __game.state.zone && !__game.entities.loading);
    await page.evaluate(async () => { __clk.hold(); await __T.mods(); __T.install(); });
    if ((S.zone || 'bastiao') !== 'bastiao') { await page.evaluate((z) => { const T = __T; T.toZone(z.zone, z.at[0], z.at[1], z.at[2] || 0); }, { zone: S.zone, at: S.at }); await page.evaluate(() => __clk.free()); await until(page, (z) => __game.state.zone === z && __game.world.zoneId === z && !__game.entities.loading, S.zone); await page.evaluate(() => __clk.hold()); }
    else if (S.at) await page.evaluate((a) => __T.place(...a), S.at);
  }
  await page.addStyleTag({ content: '/**/' + (S.css || '') + (title || S.hud ? '' : '#ui-root{display:none!important}') });
  await page.evaluate(([src, hud, title]) => { const f = (s) => s ? (0, eval)('(' + s + ')') : null; window.BB = 240 / 104; window.BT = 180 / 62; __T.fn = { setup: f(src.setup), frame: f(src.frame) }; if (!title) __T.plates(!!hud); }, [{ setup: S.setup?.toString(), frame: S.frame?.toString() }, S.hud, title]);
  await page.evaluate(async () => { await __T.fn.setup?.(__T, window.__game); });
  if (!title) { await page.evaluate(() => __skipRender(true)); const n = Math.round((S.pre ?? 1.5) * FPS); for (let i = 0; i < n; i += 15) { await step(Math.min(15, n - i)); await sleep(5); }
    if (S.stage) { await page.evaluate(async (src) => { await (0, eval)('(' + src + ')')(__T, window.__game); }, S.stage.toString()); await step(Math.round((S.pre2 ?? 0.5) * FPS)); } await page.evaluate(() => { __skipRender(false); }); }
  // dois quadros de aquecimento (compila shaders) com a câmera já no lugar
  await page.evaluate(async (dt) => { await __T.fn.ready?.(); __clk.step(dt); __clk.step(dt); __T.cues = {}; __T.once = (k, at, fn) => { if (__T.t >= at - 1e-4 && !__T.cues[k]) { __T.cues[k] = 1; fn(); } }; __T.rec = true; }, DT);
  console.log(name, 'pronto em', ((Date.now() - t0) / 1000).toFixed(1), 's'); const t1 = Date.now();
  const total = Math.round(S.dur * FPS), list = still ? new Set(still.map((s) => Math.round(s * FPS))) : null, enc = list ? null : encoder(`${WORK}/${name}.mp4`), last = list ? Math.max(...list) : total - 1;
  for (let i = 0; i <= last; i++) {
    const want = !list || list.has(i);
    const data = await page.evaluate(([i, dt, want, dom]) => { const T = __T; T.t = i * dt / 1000; __skipRender(!want); T.fn.frame?.(T.t, T, window.__game); __clk.step(dt); return want && !dom ? document.getElementById('game').toDataURL('image/jpeg', 0.97).slice(23) : null; }, [i, DT, want, dom]);
    if (!want) continue;
    const buf = Buffer.from(dom ? (await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 97, optimizeForSpeed: true })).data : data, 'base64');
    if (list) await writeFile(`${WORK}/still_${name}_${(i / FPS).toFixed(2)}.jpg`, buf); else { await enc.write(buf); if (i % 30 === 0) console.log(name, i, '/', total, ((Date.now() - t1) / 1000 / (i + 1)).toFixed(2), 's/quadro'); }
  }
  if (enc) await enc.end();
  const log = await page.evaluate(() => ({ sfx: __T.sfx, info: __T.info || null, stats: window.__game?.core?.stats?.() })); if (!list) await writeFile(`${WORK}/${name}.sfx.json`, JSON.stringify(log.sfx)); console.log(name, 'ok', JSON.stringify(log.info), 'sfx', log.sfx.length, JSON.stringify(log.stats || {}));
  await browser.close();
}
