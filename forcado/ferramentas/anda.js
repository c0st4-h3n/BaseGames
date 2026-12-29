// anda pelas estradas do mundo aberto, como um jogador segurando W, e confere: sem salto de posição ou altura, sem buraco no chão à vista, troca de área fora de vista, tempo de cada quadro.
// uso: anda.sh "canil:-1,coutada" [velocidade]   (nome da estrada; :-1 percorre ao contrário)
const { abre } = require('./pagina.js'); (async () => {
  const lista = (process.argv[2] || 'canil:-1').split(','), { p, fecha } = await abre({ w: 480, h: 270 });
  const r = await p.evaluate(async lista => {
    const out = []; const [n0, s0] = lista[0].split(':'), e0 = MAPA.ESTRADAS.find(q => q.id === n0); await J.vaiPara('vila', { x: 0, z: 0, yaw: 0 }); J.S.flags.treino_feito = J.S.flags.falou_dita = J.S.flags.montaria_morta = 1;
    for (const it of lista) {
      const [nome, sent] = it.split(':'), e = MAPA.ESTRADAS.find(q => q.id === nome), rev = sent === '-1', N = e.n, P = J.P; let i = rev ? N - 1 : 0; const pt = k => [e.x[k], e.z[k]]; const q = MUNDO.doMundo(...pt(i)); P.x = q.x; P.z = q.z; P._fx = undefined; for (let k = 0; k < 20; k++) { n(1); await new Promise(r => setTimeout(r, 0)); }
      const res = { nome, trocas: [], maxPasso: 0, maxDy: 0, buraco: 0, parado: 0, pior: 0, soma: 0, k: 0, lento: 0, sitios: new Set() }; let ant = MUNDO.noMundo(P.x, P.z), ay = P.y + MUNDO.off.y, az = J.z.id, trava = 0; const L = J.inimigos;
      for (let k = 0; k < 9000; k++) {
        const w = MUNDO.noMundo(P.x, P.z); let al = pt(i); while (Math.hypot(al[0] - w.x, al[1] - w.z) < 2.5) { i += rev ? -1 : 1; if (i < 0 || i >= N) break; al = pt(i); } if (i < 0 || i >= N) { res.fim = true; break; }
        P.yaw = Math.atan2(-(al[0] - w.x), -(al[1] - w.z)); P.vida = P.vidaMax; P.fol = P.folMax; P.inv = 1; J.inimigos.forEach(e => { if (e.d < 6) { e.vivo = false; e.fora = true; e.remove(); } }); J.I.on.frente = 1; J.I.on.corre = 1; if (J.modo !== 'jogo') { J.modo = 'jogo'; }
        const t = performance.now(); n(1); const ms = performance.now() - t; res.pior = Math.max(res.pior, ms); res.soma += ms; res.k++; if (ms > 16) res.lento++; if (k % 5 === 0) await new Promise(r => setTimeout(r, 0));
        const v = MUNDO.noMundo(P.x, P.z), y = P.y + MUNDO.off.y, d = Math.hypot(v.x - ant.x, v.z - ant.z); res.maxPasso = Math.max(res.maxPasso, d); res.maxDy = Math.max(res.maxDy, Math.abs(y - ay)); trava = d < .02 ? trava + 1 : 0; if (trava > 90) { res.preso = [v.x | 0, v.z | 0, J.P.est]; break; } ant = v; ay = y; if (J.z.id !== az) { res.trocas.push(az + '>' + J.z.id + ' em ' + (v.x | 0) + ',' + (v.z | 0)); az = J.z.id; }
        if (k % 15 === 0) { const fim = ENG.U.uFog.value.y; for (let a = 0; a < 12; a++) for (const rr of [10, 30, fim * .7, fim * .95]) { const x = v.x + Math.sin(a * .524) * rr, z = v.z + Math.cos(a * .524) * rr, c = MUNDO.pedacos.get(Math.floor(x / 24) * 100003 + Math.floor(z / 24)); if (!c?.m) { res.buraco++; (res.onde ??= {})[(v.x|0)+','+(v.z|0)+' fila '+MUNDO.fila+' ped '+MUNDO.pedacos.size+' fog '+(fim|0)+' r '+(rr|0)] = 1; } } }
      }
      res.media = +(res.soma / res.k).toFixed(2); res.pior |= 0; res.maxPasso = +res.maxPasso.toFixed(2); res.maxDy = +res.maxDy.toFixed(2); delete res.soma; res.estat = MUNDO.estat(); res.inim = J.inimigos.length; out.push(res);
    } return out;
  }, lista); for (const q of r) console.log(JSON.stringify(q)); await fecha();
})().catch(e => { console.log('ERRO', e.message); process.exit(1); });
