// node tools/trailer/cards.mjs — textos com as fontes do jogo, renderizados com transparência em .shots/trailer/card_<id>.mov
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import { once } from 'node:events';
import { WORK, BASE } from './lib.mjs'; import { CARDS, FPS } from './timeline.mjs';
const { chromium } = createRequire(import.meta.url)('playwright'); const only = process.argv[2]?.split(',');
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await p.route('**/trailer-cards', (r) => r.fulfill({ contentType: 'text/html', body: `<!doctype html><meta charset=utf-8><link rel=stylesheet href="/css/fonts.css"><style>
html,body{margin:0;background:transparent;overflow:hidden}#v,#c{position:absolute;inset:0}
#c{color:#ecd59a;text-align:center;text-shadow:0 0 34px #000,0 2px 14px #000,0 0 70px #000}
#c b{display:block;text-shadow:none;font-weight:600;font-family:'VC Cinzel';background:linear-gradient(#fff3cf,#e2b659 55%,#a8762b);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 2px 10px #000) drop-shadow(0 0 26px #000)}
#c i{display:block;font-family:'VC Alegreya';font-style:italic}
.fala{font:italic 62px 'VC Alegreya';padding-top:918px}.vfala{background:linear-gradient(transparent 72%,#000d 92%)}
.titulo{font:600 92px 'VC Cinzel';padding-top:852px;color:#f3dca2!important}.vtitulo{background:linear-gradient(transparent 58%,#000c 88%)}
.classe b{font-size:66px}.classe{text-align:left!important;padding:838px 0 0 112px}.classe i{font-size:40px;margin-top:6px;color:#e9dcc0}.vclasse{background:radial-gradient(ellipse 60% 46% at 12% 92%,#000d,transparent)}
.fim{padding-top:918px}.fim b{font-size:46px;letter-spacing:.05em}.fim i{font-size:33px;margin-top:8px;color:#cbb58a}.vfim{background:linear-gradient(transparent 70%,#000e 90%)}
</style><div id=v></div><div id=c></div>` }));
await p.goto(BASE + '/trailer-cards'); await p.evaluate(() => Promise.all(["600 60px 'VC Cinzel'", "italic 60px 'VC Alegreya'"].map((f) => document.fonts.load(f, 'Áãê—'))));
for (const c of CARDS) {
  if (only && !only.includes(c.id)) continue;
  const n = Math.round(c.dur * FPS), ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-', '-c:v', 'qtrle', `${WORK}/card_${c.id}.mov`], { stdio: ['pipe', 'inherit', 'inherit'] });
  await p.evaluate((c) => { document.getElementById('v').className = 'v' + c.cls; const e = document.getElementById('c'); e.className = c.cls; e.innerHTML = c.html; }, c);
  for (let i = 0; i < n; i++) {
    await p.evaluate(([t, d, slow]) => { const s = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, IN = slow ? 0.8 : 0.3, OUT = slow ? 0.6 : 0.22, k = s(t / IN) * s((d - t) / OUT), e = document.getElementById('c'); e.style.opacity = k; document.getElementById('v').style.opacity = k; e.style.filter = `blur(${(1 - s(t / IN)) * 9}px)`; e.style.letterSpacing = (0.015 + 0.03 * t / d) + 'em'; const it = e.querySelector('i'); if (it) it.style.opacity = s((t - IN * 0.9) / (IN * 1.3)); }, [i / FPS, c.dur, c.cls === 'fala' || c.cls === 'fim']);
    const buf = await p.screenshot({ omitBackground: true, type: 'png' }); if (!ff.stdin.write(buf)) await once(ff.stdin, 'drain');
  }
  ff.stdin.end(); await once(ff, 'close'); console.log(c.id, n);
}
await b.close();
