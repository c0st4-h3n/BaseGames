// node game/dev/world-shots.mjs <zona> <saida-dir> "nome:x,z,yaw[,pitch[,dist]]" ... [--q low] [--w 1280 --h 720] [--extra "&col=1"] — várias capturas numa só carga
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const a = process.argv.slice(2), opt = (n, d) => { const i = a.indexOf('--' + n); return i > -1 ? a.splice(i, 2)[1] : d; };
const q = opt('q', 'medium'), w = +opt('w', 1120), h = +opt('h', 630), extra = opt('extra', ''), wait = +opt('wait', 2600); const [zone, dir, ...shots] = a;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: w, height: h } }); const errs = new Set(); p.on('pageerror', (e) => errs.add(e.message)); p.on('console', (m) => { if (m.type() === 'error') errs.add(m.text().slice(0, 1500)); });
await p.goto(`http://localhost:8080/dev/world-test.html?zone=${zone}&q=${q}${extra}`); await p.waitForFunction('window.__goto', null, { timeout: 60000 }); await p.waitForTimeout(2500);
for (const s of shots) { const [n, v] = s.split(':'), c = v.split(',').map(Number); await p.evaluate((c) => { window.__goto(...c); }, c); await p.waitForTimeout(wait); await p.screenshot({ path: `${dir}/${n}.png` }); const st = await p.evaluate('__stats()'); console.log(n, 'calls', st.calls, 'tris', st.triangles, 'props', st.propCalls, st.instances, st.propTris, st.look, 'f', st.frames); if (s === shots.at(-1)) console.log('faltando:', st.missing.join(' ')); }
await b.close(); if (errs.size) { console.error([...errs].join('\n---\n').slice(0, 5000)); process.exit(1); }
