// Filma os planos do trailer dentro do jogo, quadro a quadro. uso (por filma.sh): filma.js previa|final PASTA [id,id...]
// previa: 8 quadros pequenos por plano. final: um vídeo por plano (1920x816, QPS quadros por segundo) e a lista de sons com o tempo de cada um.
const { abre } = require('../ferramentas/pagina.js'), { spawn } = require('child_process'), fs = require('fs'), PL = require('./planos.js'), QPS = +(process.env.QPS || 30);
(async () => {
  const [, , modo, pasta, quais] = process.argv, final = modo === 'final', [w, h] = final ? [1920, 816] : [640, 272]; fs.mkdirSync(pasta, { recursive: true });
  const ids = quais?.split(',').filter(Boolean), lista = ids ? ids.map(i => PL.planos.find(p => p.id === i)).filter(Boolean) : PL.planos, { p, fecha } = await abre({ w, h, busca: 'arena=', fontes: true });
  await p.evaluate(`(${require('./estudio.js').toString()})()`); await p.evaluate(() => Promise.all(['700 40px "Grenze Gotisch"', '400 40px Grenze', 'italic 400 40px Grenze'].map(f => document.fonts.load(f, 'ãé')))).then(r => console.log('fontes', r));
  for (const pl of lista) {
    const N = Math.round(pl.batidas * PL.BATIDA * 60), t0 = Date.now();      // passos de 1/60 s; só alguns são desenhados
    const erro = await p.evaluate(async ([z, onde, antes, S, extra, par, txt]) => { try { window.PAR = par; window.FP = 56; J.semDesenho = true; await estudio(z, onde, S, extra); await (new Function('return (' + antes + ')')())(); n(2); LOG.length = 0; TQ = 0; textos(txt); return null; } catch (e) { return e.stack; } }, [pl.zona, pl.onde ?? null, pl.antes.toString(), pl.S ?? {}, pl.extra ?? [], pl.param ?? null, pl.textos ?? []]);
    if (erro) { console.log('ERRO', pl.id, erro.slice(0, 500)); continue; }
    await p.evaluate(q => { window.QUADRO = new Function('return (' + q + ')')(); }, pl.quadro.toString());
    /* roda os passos [a, b) e desenha só o último */
    const roda = (a, b) => p.evaluate(([a, b, veu]) => { for (let i = a; i < b; i++) { TQ = i / 60; const v = QUADRO(TQ, i) ?? 1; J.semDesenho = i < b - 1; J.passo(v / 60); } sobre((b - 1) / 60, veu); }, [a, b, pl.veu ?? null]);
    if (!final) { let a = 0; for (let k = 0; k < 8; k++) { const b = Math.max(1, Math.round((N - 1) * k / 7) + 1); await roda(a, b); a = b; await p.screenshot({ path: `${pasta}/${pl.id}_${k}.jpg`, type: 'jpeg', quality: 88 }); } }
    else {
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(QPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-crf', '10', `${pasta}/${pl.id}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] }), k = 60 / QPS;
      for (let i = 0; i < N; i += k) { await roda(i, i + k); if (!ff.stdin.write(await p.screenshot({ type: 'jpeg', quality: 96 }))) await new Promise(r => ff.stdin.once('drain', r)); } ff.stdin.end(); await new Promise(r => ff.on('close', r));
    }
    fs.writeFileSync(`${pasta}/${pl.id}.json`, JSON.stringify(await p.evaluate(() => LOG))); console.log('ok', pl.id, N / 60 + ' s', ((Date.now() - t0) / 1000).toFixed(1) + ' s para filmar');
  }
  await fecha();
})();
