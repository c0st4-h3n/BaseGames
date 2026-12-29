// Grava o som do trailer sem placa de som: musica.wav (trilha regida na grade de batidas) e efeitos.wav (os sons que o jogo tocou em cada plano).
// uso (por som.sh): som.js PASTA_DOS_PLANOS PASTA_DE_SAIDA [musica|efeitos]
const { abre } = require('../ferramentas/pagina.js'), fs = require('fs'), PL = require('./planos.js'), [, , de, para, so] = process.argv, B = PL.BATIDA;
const total = PL.planos.reduce((s, p) => s + p.batidas, 0) * B;
function wav(arq, b64) { const d = Buffer.from(b64, 'base64'), h = Buffer.alloc(44); h.write('RIFF', 0); h.writeUInt32LE(36 + d.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22); h.writeUInt32LE(48000, 24); h.writeUInt32LE(192000, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(d.length, 40); fs.writeFileSync(arq, Buffer.concat([h, d])); }

/* ---------- música: corre dentro da página ---------- */
async function musica([dur, B]) {
  /* cada trecho de 16 batidas é gravado sozinho, com a cauda, e somado no fim: com tudo num só, as notas todas pesam o tempo todo */
  let A, G, M, rb, T0; const fila = [], N = { C: 0, 'C#': 1, D: 2, Eb: 3, E: 4, F: 5, 'F#': 6, G: 7, 'G#': 8, A: 9, Bb: 10, B: 11 };
  const hz = s => { const m = /^([A-G][b#]?)(\d)$/.exec(s); return 440 * 2 ** ((N[m[1]] + 12 * (+m[2] + 1) - 69) / 12); };
  const LADO = { alaude: -.32, viola: .34, caixinha: .12, trompa: -.12, coro: 0, baixo: 0, bordao: 0, sino: .1 };
  /* toca de b0 a b1 (em batidas). o: { bpm, vol, off (batida da peça em que começa), sobe: [de, até] } */
  const toca = (b0, b1, vozes, bat, o) => fila.push([b0, b1, () => faz(b0, b1, vozes, bat, o)]), estrondo = (b, v, c = 1.8) => fila.push([b, b + c / B, () => bum(b, v, c)]), subida = (b0, b1, v) => fila.push([b0, b1, () => sobe(b0, b1, v)]), sopro = (b, v) => b * B > .3 && fila.push([b - .5, b + 1, () => sopra(b, v)]);
  const GANHO = [[2, 18, 2], [18, 26, 1.35], [26, 50, 1.45], [58, 66, 2.1], [66, 72, 1.15], [81, 86, 1.45], [89, 94, 1.4], [97, 102, 1.4], [102, 114, 1.3], [120, 134, 1.25], [154, 166, 1.2], [168, 178, 2.1]];      // iguala os trechos calmos e os cheios
  function faz(b0, b1, vozes, bat = {}, o = {}) {
    const bpm = o.bpm ?? 120, off = (o.off ?? 0) * B, vai = (p, lado) => {
      const f = TRILHA.faixa(), t0 = b0 * B - T0, t1 = b1 * B - T0, pn = A.createStereoPanner(), g = A.createGain(); pn.pan.value = lado; g.connect(pn); pn.connect(f.seco); const v = (o.vol ?? 1) * (GANHO.find(q => b0 >= q[0] && b0 < q[1])?.[2] ?? 1); g.gain.setValueAtTime(v * (o.sobe?.[0] ?? 1), t0); f.mol.gain.setValueAtTime(v * (o.sobe?.[0] ?? 1), t0);
      if (o.sobe) { g.gain.linearRampToValueAtTime(v * o.sobe[1], t1 - .02); f.mol.gain.linearRampToValueAtTime(v * o.sobe[1], t1 - .02); }
      if (o.seca) { g.gain.setValueAtTime(v * (o.sobe?.[1] ?? 1), t1 - .01); g.gain.linearRampToValueAtTime(0, t1 + .03); f.mol.gain.setValueAtTime(v, t1 - .01); f.mol.gain.linearRampToValueAtTime(0, t1 + .03); }
      TRILHA.agenda(p, t0 - off, off, off + t1 - t0 - .015, g, f.mol);
    };
    for (const [i, v, s, e] of vozes) { let c = 0; const ns = s.trim().split(/\s+/).map(x => { const [n, d] = x.split(':'), r = [c, n === '-' ? 0 : hz(n), +d]; c += +d; return r; }); vai({ bpm, v: [{ i, v, e, ns, len: c }], b: [] }, LADO[i] ?? 0); }
    if (Object.keys(bat).length) vai({ bpm, v: [], b: Object.entries(bat) }, 0);
  }
  /* golpes de trailer: estrondo grave, subida de ruído, sopro de corte */
  const curva = (t, l, dest) => { const g = A.createGain(); g.gain.setValueAtTime(l[0][1], t + l[0][0]); for (const [a, v, e] of l.slice(1)) e ? g.gain.exponentialRampToValueAtTime(Math.max(v, 1e-4), t + a) : g.gain.linearRampToValueAtTime(v, t + a); g.connect(dest); return g; };
  const ruido = (t, d, tp, f0, f1, q, g) => { const s = A.createBufferSource(), f = A.createBiquadFilter(); s.buffer = rb; f.type = tp; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + d); s.connect(f); f.connect(g); s.start(t, Math.random()); s.stop(t + d); };
  function bum(b, v = 1, cauda = 1.8) { const t = b * B - T0; for (const [d, k] of [[G, 1], [M, .5]]) { const g = curva(t, [[0, .0001], [.006, .85 * v * k], [cauda, .0001, 1]], d), o = A.createOscillator(); o.frequency.setValueAtTime(118, t); o.frequency.exponentialRampToValueAtTime(41, t + .22); o.frequency.linearRampToValueAtTime(32, t + cauda); o.connect(g); o.start(t); o.stop(t + cauda); ruido(t, .7, 'lowpass', 1600, 90, .7, curva(t, [[0, .0001], [.003, .34 * v * k], [.7, .0001, 1]], d)); } }
  function sobe(b0, b1, v = 1) { const t = b0 * B - T0, d = (b1 - b0) * B; ruido(t, d, 'bandpass', 220, 5200, 1.1, curva(t, [[0, .0001], [d * .5, .035 * v], [d - .02, .26 * v], [d, .0001]], G)); for (const [f, k] of [[73.4, 1], [110.3, .7], [146, .5]]) { const o = A.createOscillator(), lp = A.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 2, t + d); lp.type = 'lowpass'; lp.frequency.setValueAtTime(200, t); lp.frequency.exponentialRampToValueAtTime(2400, t + d); o.connect(lp); lp.connect(curva(t, [[0, .0001], [d - .02, .10 * v * k], [d, .0001]], G)); o.start(t); o.stop(t + d); } }
  function sopra(b, v = 1) { const t = b * B - .22 - T0; ruido(t, .5, 'bandpass', 500, 2600, .9, curva(t, [[0, .0001], [.2, .13 * v], [.5, .0001]], G)); }

  /* ATO 1 — a fome e os escudos (0 a 26): sino no escuro, a caixinha do canil bem devagar */
  toca(0, 8, [['sino', .75, 'D3:8', .9]], {}, { bpm: 60 }); estrondo(0, .5, 2.4);
  toca(2, 26, [['caixinha', .62, 'D5:2 F5:1 A5:3 G5:1 F5:1 E5:3 -:1 C5:2 E5:1 G5:3 F5:1 E5:1 D5:3 -:1', .7]], {}, { bpm: 60 });
  toca(2, 26, [['bordao', .62, 'D2:8 Bb1:8 A1:8', .4]], {}, { bpm: 60, sobe: [.5, 1.1] });
  toca(10, 26, [['coro', .30, 'D3:8 E3:8', .9], ['coro', .22, 'F3:4 D3:4 C#3:8', .9]], {}, { bpm: 60, sobe: [.5, 1.2] });
  toca(18, 24, [['trompa', .5, 'D2:3 A2:1 Bb2:2', .9]], { tambor: 'X.x.....' }, { bpm: 60 }); estrondo(18, .75);
  /* a vila (26 a 50): alaúde e viola, um acorde por morador */
  toca(26, 50, [['alaude', .56, 'D3:1 A3:1 D4:1 F4:1 E4:1 D4:1 A3:1 F3:1 F3:1 C4:1 F4:1 A4:1 G4:1 F4:1 C4:1 A3:1 C3:1 G3:1 C4:1 E4:1 D4:1 C4:1 G3:1 E3:1 Bb2:1 F3:1 Bb3:1 D4:1 C4:1 Bb3:1 F3:1 D3:1 G2:1 D3:1 G3:1 Bb3:1 A3:1 G3:1 D3:1 Bb2:1 A2:1 E3:1 A3:1 C#4:1 E4:1 C#4:1 A3:1 -:1', .5],
    ['viola', .26, '-:8 A4:6 G4:2 G4:4 E4:4 F4:6 D4:2 D4:4 Bb3:4 C#4:7 -:1', .8], ['bordao', .42, 'D2:8 F2:8 C2:8 Bb1:8 G1:8 A1:8', .3]], { aro: '....x.......x...', pele: 'x.......x..x....' });
  /* os batedores chegam, e a jaula de Jonas (50 a 58) */
  estrondo(50, .95); toca(50, 58, [['bordao', .8, 'D2:8 Eb2:8', .4], ['coro', .30, 'D3:8 Eb3:8', .9], ['trompa', .42, 'D3:1 D3:1 -:2 Eb3:4 -:8', .8]], { tambor: 'X..x....X..x....', corrente: '................................x...............' }, { seca: 1 });
  /* o duque (58 a 66): a mesma caixinha, agora com calor */
  toca(58, 66, [['caixinha', .66, 'D5:2 F5:2 A5:4 G5:2 F5:2 E5:4', .7], ['bordao', .5, 'F2:8 C2:8', .3], ['coro', .24, 'A3:8 G3:8', .8], ['coro', .18, 'F3:8 E3:8', .8]]);
  /* o treino e a porteira (66 a 78) */
  toca(66, 72, [['baixo', .46, 'D2:4 D2:4 D2:2 C2:2', .1], ['trompa', .34, 'D3:4 F3:4 E3:2 C3:2', .5]], { tambor: 'X.......x.......', pele: '....x.......x.xx' });
  toca(72, 77.5, [['baixo', .5, 'D2:1 D2:1 D2:1 D2:1 F2:1 F2:1 G2:1 G2:1 A2:1 A2:1 A2:1 -:1', .1], ['trompa', .5, 'D3:4 F3:2 G3:2 A3:3 -:1', .6], ['coro', .34, 'D3:4 F3:4 C#3:4', .7]], { tambor: 'X..x..x.X.x.x.x.X.xxxxxx', pele: '....x.......x...x.x.xxxx' }, { sobe: [.7, 1.25], seca: 1 }); subida(73, 77.6, 1.1);

  /* ATO 2 — os três caminhos do garfo (78 a 102): três batidas de forja, cinco de briga */
  const VIO = 'D4:1 D4:1 Eb4:1 D4:1 F4:1 Eb4:1 D4:1 C4:1 D4:1 D4:1 Eb4:1 D4:1 A3:2 C4:2 D4:1 D4:1 Eb4:1 D4:1 F4:1 G4:1 A4:2 Bb4:1 A4:1 G4:1 F4:1 Eb4:2 C4:2', BAI = 'D2:3 D2:3 D2:2 D2:3 C2:3 C2:2 D2:3 D2:3 D2:2 Bb1:4 C2:4', BAT = { tambor: 'X.....x...x.x...', pele: '....x..x....x.xx', guizo: 'x.x.x.x.x.x.x.x.' };
  for (const [k, b] of [78, 86, 94].entries()) {
    estrondo(b, k ? .7 : 1.1); estrondo(b + 1, .8, 1.2); subida(b, b + 1, .55); toca(b, b + 3, [['baixo', .5, 'D2:2 D2:4', .2], ['coro', .30, 'D3:6', .8], ['trompa', .36, '-:2 ' + ['A3:4', 'Bb3:4', 'D4:4'][k], .7]]);
    toca(b + 3, b + 8, [['viola', .46, VIO, .3], ['baixo', .46, BAI, .1], ...(k > 0 ? [['trompa', .28, '-:3 A3:1 G3:2 F3:2 Eb3:8 D3:8 F3:4 G3:4', .4]] : []), ...(k > 1 ? [['coro', .28, 'D3:8 Eb3:8 F3:8 C3:8', .6]] : [])], BAT, { off: 3 + k * 8 % 16 });
  }
  /* os bichos (102 a 114) */
  toca(102, 113.5, [['viola', .46, VIO, .3], ['baixo', .5, BAI, .1], ['trompa', .40, 'D3:4 F3:2 G3:2 A3:6 -:2 Bb3:4 A3:2 G3:2 F3:4 Eb3:4', .5], ['coro', .24, 'D3:8 Eb3:8 D3:8 C3:8', .6]], { ...BAT, tambor: 'X..x..x.X.x.x...' }, { seca: 1 }); subida(110, 113.6, .8);
  /* Montaria (114 a 130) */
  estrondo(114, .8); estrondo(115, 1.2, 2.4); toca(114, 120, [['bordao', .9, 'D2:12', .4], ['coro', .34, 'D3:6 Eb3:6', .8], ['trompa', .5, '-:4 D3:2 D3:1 D3:1 A3:4', .7]], { corrente: 'x.......x...x...', tambor: '........X...x..x' });
  toca(120, 124, [['baixo', .52, 'D2:1 D2:1 D2:1 D2:1 Eb2:1 Eb2:1 F2:1 F2:1', .1], ['trompa', .44, 'D3:2 Eb3:2 F3:2 G#3:2', .5]], { tambor: 'X.xxX.xxX.xxXxxx', pele: '....x.......x.xx' }, { sobe: [.7, 1.2] }); subida(121, 124, .8); estrondo(124, .8);
  toca(124, 130, [['trompa', .46, 'F3:2 F3:1 G3:1 A3:4 Bb3:2 A3:1 G3:1', .4], ['baixo', .5, 'F2:2 C2:2 F2:2 A2:2 Bb1:2 F2:2', .1], ['viola', .34, 'F4:4 C5:4 Bb4:4', .3], ['coro', .30, 'D3:8 Eb3:4', .6]], { tambor: 'X..x..x.X.x.x...', pele: '....x..x....x.xx', corrente: 'x.......x.......' }, { seca: 1 });
  /* o corredor e o Barão (130 a 144); a lança quebra e tudo cala (144) */
  toca(130, 134, [['bordao', .9, 'D2:8', .4], ['coro', .34, 'A2:8', .9]], { tambor: 'X..x....X..x....' }, { sobe: [.7, 1.1] }); subida(131.5, 134, .5); estrondo(134, 1);
  toca(134, 144, [['trompa', .56, 'D3:2 D3:1 D3:1 A3:4 F3:2 F3:1 G3:1 A3:4 Bb3:2 A3:1 G3:1', .45], ['baixo', .52, 'D2:2 A2:2 D2:2 A2:2 F2:2 C2:2 F2:2 A2:2 Bb1:2 F2:2', .1], ['viola', .32, 'D4:4 A4:4 F4:4 C5:4 Bb4:4', .3], ['coro', .26, 'D3:8 F3:8 G3:4', .6]], { tambor: 'X.......x.x.....', pele: '....x.......x..x', guizo: '..x...x...x...x.' }, { seca: 1 });
  estrondo(144, .75, 1.4); toca(144.5, 150, [['bordao', .8, 'D2:5 C#2:6', .4], ['coro', .30, '-:4 D3:3 C#3:4', .9]], { tambor: 'x.......x...x.x.x.x.xx' }, { sobe: [.5, 1.2], seca: 1 }); estrondo(147, 1.1, 1.6); subida(147, 149.9, 1);
  /* fúria (150 a 166) */
  estrondo(150, .9); estrondo(152, 1.1, 1.4); const FUR = [['baixo', .60, 'D2:1 D2:1 Eb2:1 D2:1 D2:1 D2:1 G#2:1 G2:1 D2:1 D2:1 Eb2:1 D2:1 F2:1 Eb2:1 C#2:2', .1], ['trompa', .50, 'D3:3 Eb3:3 D3:2 A3:3 G#3:3 A3:2 D4:3 C4:3 Bb3:2 A3:4 C#4:4', .4], ['coro', .46, 'D3:8 Eb3:8 F3:8 C#3:8', .6], ['viola', .40, 'A4:1 G#4:1 A4:1 D4:1 Bb4:1 A4:1 G#4:1 F4:1', .2]];
  toca(150, 154, FUR, { tambor: 'X..x..X.X..x..X.', pele: '....x..x....x.xx', corrente: 'x...............', guizo: 'x.x.x.x.x.x.x.x.' });
  toca(154, 166, [...FUR, ['coro', .34, 'A3:8 A3:8 Bb3:8 G#3:4 A3:4', .6]], { tambor: 'X.xxX.x.X.xxX.xx', pele: '....X..x....X.xx', corrente: 'x.......x.......', guizo: 'xxx.xxx.xxx.xxx.', aro: '..x...x...x...x.' }, { off: 4, seca: 1 });
  for (const b of [154, 156, 158, 160, 162]) estrondo(b, .6, .8); subida(162, 165.9, 1.2);
  /* silêncio, a caixinha sozinha, e o título (166 a 192) */
  estrondo(166, 1.3, 3.4); toca(166, 168, [['sino', .7, 'D3:2', 1]], {}, { bpm: 60 });
  toca(168, 178, [['caixinha', .74, 'D5:2 F5:1 A5:3 G5:1 F5:1 E5:2', .9]], {}, { bpm: 60 }); toca(168, 178, [['bordao', .34, 'D2:6 A1:4', .4]], {}, { bpm: 60 });
  estrondo(178, 1.4, 3.6); toca(178, 192, [['sino', .7, 'D3:14', .9], ['trompa', .52, 'D3:5 -:9', .8], ['trompa', .40, 'A3:5 -:9', .8], ['trompa', .32, 'F4:5 -:9', .8], ['coro', .42, 'D3:7 -:7', .9], ['coro', .36, 'A3:7 -:7', .9], ['coro', .26, 'F3:7 -:7', .9], ['bordao', .8, 'D2:10 -:4', .4], ['caixinha', .6, '-:6 A5:1 G5:1 F5:1 E5:1 D5:4', .9]], {}, { bpm: 60 });
  /* cortes que respiram */
  for (const b of [24, 30, 34, 38, 42, 46, 66, 72, 81, 89, 97, 105, 107, 110, 127, 140, 158, 160]) sopro(b, b < 78 ? .55 : .9);
  const e = new Float32Array(48000 * dur), d = new Float32Array(48000 * dur), grupos = new Map(); for (const q of fila) { const k = Math.floor(q[0] / 16); grupos.set(k, [...(grupos.get(k) ?? []), q]); }
  for (const l of grupos.values()) {
    const b0 = Math.max(0, Math.min(...l.map(q => q[0])) - .5), fim = Math.min(dur, Math.max(...l.map(q => q[1])) * B + 5); T0 = b0 * B; A = new OfflineAudioContext(2, Math.ceil(48000 * (fim - T0)), 48000); TRILHA.liga(A, A.destination); G = A.createGain(); G.gain.value = .8; G.connect(A.destination); M = TRILHA.faixa().mol; rb = A.createBuffer(1, 48000 * 4, 48000); { const x = rb.getChannelData(0); for (let i = 0; i < x.length; i++) x[i] = Math.random() * 2 - 1; }
    for (const q of l) q[2](); const r = await A.startRendering(), i0 = Math.round(T0 * 48000), a = r.getChannelData(0), b = r.getChannelData(1); for (let i = 0; i < a.length && i0 + i < e.length; i++) { e[i0 + i] += a[i]; d[i0 + i] += b[i]; }
  }
  return grava({ getChannelData: c => c ? d : e });
}
/* ---------- efeitos: os sons que o jogo tocou, no tempo e no lado em que tocaram ---------- */
async function efeitos([dur, sons, VOL]) {
  const A = new OfflineAudioContext(2, 48000 * dur, 48000), criados = [], ganhos = [], cg = A.createGain.bind(A), co = A.createOscillator.bind(A), st = window.setTimeout, vez = new Map(); let ligando = true;
  A.createOscillator = () => { const o = co(); if (ligando) criados.push(o); return o; }; A.createGain = () => { const g = cg(); if (ligando) ganhos.push(g); return g; }; window.AudioContext = function () { return A; };
  const em = (t, f) => { const q = Math.max(1, Math.round(t * 375)); if (q / 375 >= dur - .1) return; if (vez.has(q)) return void vez.get(q).push(f); const l = [f]; vez.set(q, l); A.suspend(q / 375).then(() => { vez.delete(q); for (const g of l) try { g(); } catch (e) { console.log(e.message); } A.resume(); }); };
  window.setTimeout = (f, ms = 0, ...a) => { if (ms < 2000) em(A.currentTime + ms / 1000, () => f(...a)); return 0; };
  SOM.on(); for (const o of criados) o.frequency.value *= 4 / 3; for (const g of ganhos) if (g.gain.value < .06) g.gain.value *= .35; ligando = false;          // o zumbido do jogo é em lá; a trilha do trailer é em ré, e o vento precisa dar lugar à caixinha
  Object.assign(J.P, { x: 0, z: 0, yaw: 0 });
  for (const s of sons) em(s.t, () => { SOM.volume = VOL[s.n] ?? 1; if (!s.d) SOM.toca(s.n); else { const k = Math.max(-1, Math.min(1, s.l / .75)); SOM.toca(s.n, s.d * k, -Math.sqrt(1 - k * k) * s.d); } });
  const r = await A.startRendering(); window.setTimeout = st; return grava(r);
}
const grava = b => { const e = b.getChannelData(0), d = b.getChannelData(1), i = new Int16Array(e.length * 2); let pico = 0; for (let k = 0; k < e.length; k++) pico = Math.max(pico, Math.abs(e[k]), Math.abs(d[k])); const g = pico > .98 ? .98 / pico : 1; for (let k = 0; k < e.length; k++) { i[2 * k] = e[k] * g * 32767; i[2 * k + 1] = d[k] * g * 32767; } const u = new Uint8Array(i.buffer), l = []; for (let k = 0; k < u.length; k += 24576) l.push(btoa(String.fromCharCode(...u.subarray(k, k + 24576)))); return { pico, b: l.join('') }; };

(async () => {
  fs.mkdirSync(para, { recursive: true }); const faz = async (nome, f, arg) => { if (so && so !== nome) return; const { p, fecha } = await abre({ w: 200, h: 120, busca: 'arena=' }), t = Date.now(), r = await p.evaluate(([f, g, a]) => { window.grava = new Function('return (' + g + ')')(); return new Function('return (' + f + ')')()(a); }, [f.toString(), grava.toString(), arg]); await fecha(); wav(`${para}/${nome}.wav`, r.b); console.log(nome, 'pico', r.pico.toFixed(2), ((Date.now() - t) / 1000).toFixed(0) + ' s'); };
  let b = 0; const sons = []; for (const p of PL.planos) { const a = `${de}/${p.id}.json`; if (fs.existsSync(a)) for (const s of JSON.parse(fs.readFileSync(a))) sons.push({ ...s, t: s.t + b * B }); else console.log('sem sons ainda:', p.id); b += p.batidas; }
  await Promise.all([faz('musica', musica, [total, B]), faz('efeitos', efeitos, [total, sons, { estala: .5, matraca: .5, matraca_1: .6, chocalho: .45, passo_leve: .6, chal_toque: .6, npc_bigorna: .7, npc_bigorna2: .7 }])]);
})();
