// Navegador + ganchos de captura. Nada em game/src é alterado: os remendos são aplicados nas respostas HTTP (page.route).
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');
export const HERE = dirname(fileURLToPath(import.meta.url)), ROOT = join(HERE, '../..'), WORK = join(ROOT, '.shots/trailer'), BASE = process.env.BASE || 'http://localhost:8080';
export const FPS = 30;

const PATCH = {
  // expõe o mundo da simulação para marcar a cena
  '**/shared/sim/sim.js': (s) => s.replace('const zones = Object.values(W.zones);', 'const zones = Object.values(W.zones); globalThis.__SIM = W; globalThis.__AI = ai;'),
  // sem síntese ao vivo: os pedidos de efeito são registrados e renderizados depois, offline, pelo mesmo motor
  // apelidos de bots que citam personagens de TV ficam fora de um anúncio
  '**/shared/sim/botdata.js': (s) => s.replace("'Seu Madruga BR'", "'Velho Tobias'").replace("'Bruxa do 71'", "'Bruxa do Vale'"),
  '**/client/audio/index.js': (s) => s.replace('bank.start(); ctx.audio.ready = bank.idle();', 'globalThis.__TRSFX = new SfxPlayer({}, bank, { listener });').replace("sfx: () => (ac?.state === 'running' ? sfx : null)", 'sfx: () => globalThis.__TRSFX'),
  '**/client/audio/sfx.js': (s) => s.replace('play(name, o = {}) {', 'play(name, o = {}) { return globalThis.__T.log(name, o, this.locate(o.x, o.z));'),
  // chefe e elite sob 15 golpes por segundo ficariam brancos o tempo todo: no trailer o clarão de acerto deles respira
  '**/client/core/entities.js': (s) => s.replace('v.flash = big ? 0.13 : 0.085;', 'if (!(v.height > 3) || performance.now() - (v.flashAt || 0) > 420) { v.flash = big ? 0.13 : 0.085; v.flashAt = performance.now(); }'),
  // o céu do título é limitado a 420 mil pixels para celulares; no trailer vai em resolução cheia
  '**/client/ui/title.js': (s) => s.replace('420000 / px', '9e9 / px').replace('R, dim: 1 }', 'R: R * (globalThis.__TZ || 1), dim: 1 }')
    .replace('return {\n    el, setMode', 'globalThis.__TITLE = { open: (v, now) => { want = v; blink = 99; if (now) open = v; }, look: (a, b) => { tx = a; ty = b; idle = 99; }, pow: (v, now) => { powT = v; if (now) pow = v; }, blink: () => { blink = 0.32; } };\n  return {\n    el, setMode'),
};

export async function open({ w = 1920, h = 1080, url, save = null, settings = {} }) {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'] });
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 }); const page = await ctx.newPage(); page.setDefaultTimeout(600000);
  page.on('pageerror', (e) => console.log('pageerror', e.message)); page.on('console', (m) => { if (m.type() === 'error') console.log('console.error', m.text().slice(0, 300)); });
  for (const [glob, fn] of Object.entries(PATCH)) await page.route(glob, async (r) => { const res = await r.fetch(), a = await res.text(), b = fn(a); if (a === b) console.log('REMENDO NÃO APLICOU', glob); await r.fulfill({ response: res, body: b }); });
  await page.addInitScript(({ save, settings }) => { try { localStorage.setItem('vdc.settings.v1', JSON.stringify({ quality: 'high', music: 0.6, sfx: 0.8, grain: false, shake: true, dmgNumbers: true, showNames: true, ...settings })); if (save) localStorage.setItem('vdc.save.v1', JSON.stringify(save)); else localStorage.removeItem('vdc.save.v1'); } catch { /* ok */ } }, { save, settings });
  await page.addInitScript({ path: join(HERE, 'clock.js') }); await page.addInitScript({ path: join(HERE, 'director.js') });
  await page.goto(BASE + url, { waitUntil: 'load' });
  return { browser, page, cdp: await ctx.newCDPSession(page) };
}

/** Codificador: recebe JPEGs por stdin e grava um intermediário sem perdas visíveis. */
export function encoder(file) {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '11', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  return { async write(b) { if (!ff.stdin.write(b)) await once(ff.stdin, 'drain'); }, async end() { ff.stdin.end(); const [c] = await once(ff, 'close'); if (c) throw new Error('ffmpeg ' + c); } };
}
