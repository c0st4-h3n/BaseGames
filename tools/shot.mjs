// Captura de tela de uma página do jogo com Chromium headless (WebGL por software).
// uso: node tools/shot.mjs <url> <saida.png> [--w 1280] [--h 720] [--wait 2500] [--mobile]
//      [--click "x,y"]... [--key "KeyW:800"]... [--eval "js"] [--log]
// Sai com código 1 se a página lançar erro de JS (os erros são impressos).
import { createRequire } from 'node:module';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const a = process.argv.slice(2);
const url = a[0], out = a[1];
const opt = (n, d) => { const i = a.indexOf('--' + n); return i > -1 ? a[i + 1] : d; };
const all = (n) => a.flatMap((v, i) => (v === '--' + n ? [a[i + 1]] : []));
const mobile = a.includes('--mobile');
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl', '--autoplay-policy=no-user-gesture-required'] });
const ctx = await browser.newContext(mobile
  ? { ...devices['Pixel 7'], ...(a.includes('--landscape') ? { viewport: { width: 915, height: 412 } } : {}) }
  : { viewport: { width: +opt('w', 1280), height: +opt('h', 720) }, deviceScaleFactor: 1 });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push('pageerror: ' + e.message));
page.on('console', (m) => { if (m.type() === 'error') errors.push('console.error: ' + m.text()); else if (a.includes('--log')) console.log('[page]', m.text()); });
page.on('requestfailed', (r) => errors.push('requestfailed: ' + r.url()));
await page.goto(url, { waitUntil: 'load' });
await page.waitForTimeout(+opt('wait', 2500));
for (const c of all('click')) { const [x, y] = c.split(',').map(Number); await page.mouse.click(x, y); await page.waitForTimeout(300); }
for (const k of all('key')) { const [key, ms] = k.split(':'); await page.keyboard.down(key); await page.waitForTimeout(+(ms || 100)); await page.keyboard.up(key); }
const ev = opt('eval'); if (ev) console.log('eval:', JSON.stringify(await page.evaluate(ev)));
if (all('click').length || all('key').length) await page.waitForTimeout(400);
await page.screenshot({ path: out });
await browser.close();
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log('ok', out);
