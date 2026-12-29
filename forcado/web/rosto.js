/* Rosto vivo: boca que diz as letras da tela, olhos que pousam em você, pálpebra, sobrancelha, careta e susto.
   As caretas vêm do Blender (morfos no JSON, ver exporta_morfos em blender/kit.py) e são somadas aqui, na CPU, só nos vértices do rosto e só de perto; mandíbula, olhos e pálpebras são ossos.
     ROSTO.liga(char, 'duque', dono)     dá um rosto ao Char (NPCs e inimigos já ganham sozinhos); daí em diante fica em char.rosto
     ROSTO.diz(dono, 'texto', { e, s })  a boca diz um texto solto (legendas já passam por aqui); e = careta
     ROSTO.cara(dono, 'riso .8', s)      careta por s segundos
     ROSTO.cps(dono)                     letras por segundo em que esse personagem fala sem atropelar
   Caretas (o `e` das linhas de HIST): riso raiva triste medo nojo surpresa terno cansado ironia duvida frio orgulho seco dor; aceita força: 'triste .5'. */
'use strict';
const ROSTO = (() => {
  const { T, G, R, clamp, lerp, sm, PI, P } = J, Q = () => new T.Quaternion(), V = () => new T.Vector3(), eu = new T.Euler(), qc = Q(), va = V(), vb = V(), suave = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-dt * k));
  const PERTO = 9, PERTO_NPC = 14;

  /* ------------------------------------------------------------ morfos: soma esparsa sobre uma cópia da malha. As cópias são reaproveitadas entre personagens iguais. */
  const EPS = .006;
  function prepara(d, g0) {
    const l = {}, p0 = g0.attributes.position.array, n0 = g0.attributes.normal.array; let lo = 1e9, hi = 0;
    for (const [k, m] of Object.entries(d.morfos)) { const n = m.i.length, i = new Uint32Array(n); let a = 0; for (let x = 0; x < n; x++) { a += m.i[x]; i[x] = a * 3; } l[k] = { i, d: Float32Array.from(m.d, x => x * 1e-4), n: Float32Array.from(m.n, x => x * .02) }; lo = Math.min(lo, i[0] / 3); hi = Math.max(hi, i[n - 1] / 3 + 1); }
    return { l, nomes: Object.keys(l), lo: lo * 3, hi: hi * 3, p0: p0.slice(lo * 3, hi * 3), n0: n0.slice(lo * 3, hi * 3), copias: [] };
  }
  class Pele {
    constructor(c) {
      const g0 = c.mesh.geometry, m = this.m = c.d._morfos ??= prepara(c.d, g0); let q = m.copias.find(x => !x.dono.root.parent && x.dono !== c);
      if (!q) { const g = new T.BufferGeometry(); for (const [k, a] of Object.entries(g0.attributes)) g.setAttribute(k, a); g.setIndex(g0.index); for (const k of ['position', 'normal']) g.setAttribute(k, new T.BufferAttribute(g0.attributes[k].array.slice(), 3).setUsage(T.DynamicDrawUsage)); m.copias.push(q = { g }); }
      q.dono = c; c.mesh.geometry = q.g; this.p = q.g.attributes.position; this.n = q.g.attributes.normal; this.w = {}; this.a = {}; for (const k of m.nomes) this.w[k] = this.a[k] = 0; this.zera();
    }
    zera() { const m = this.m; this.p.array.set(m.p0, m.lo); this.n.array.set(m.n0, m.lo); this.sobe(); for (const k of m.nomes) this.a[k] = 0; }
    sobe() { const m = this.m; for (const a of [this.p, this.n]) { a.clearUpdateRanges(); a.addUpdateRange(m.lo, m.hi - m.lo); a.needsUpdate = true; } }
    aplica() {
      const { w, a, m } = this; let muda = false; for (const k of m.nomes) if (Math.abs(w[k] - a[k]) > EPS) { muda = true; break; } if (!muda) return false; const P = this.p.array, N = this.n.array; P.set(m.p0, m.lo); N.set(m.n0, m.lo);
      for (const k of m.nomes) { const s = a[k] = w[k]; if (Math.abs(s) < EPS) continue; const { i, d, n } = m.l[k]; for (let x = 0, y = 0; x < i.length; x++, y += 3) { const j = i[x]; P[j] += d[y] * s; P[j + 1] += d[y + 1] * s; P[j + 2] += d[y + 2] * s; N[j] += n[y] * s; N[j + 1] += n[y + 1] * s; N[j + 2] += n[y + 2] * s; } }
      this.sobe(); return true;
    }
  }

  /* ------------------------------------------------------------ fala: letras viram bocas. Canais: abre (mandíbula, 0 a 1), bico, largo, fecha, lab_s, lab_i, fv, lingua */
  const CF = ['abre', 'bico', 'largo', 'fecha', 'lab_s', 'lab_i', 'fv', 'lingua'], NF = CF.length, BOCA = {}, boca = (k, o) => { BOCA[k] = Float32Array.from(CF, c => o[c] ?? 0); };
  boca('A', { abre: 1, largo: .22, lab_s: .30, lab_i: .20 }); boca('É', { abre: .74, largo: .48, lab_s: .36, lab_i: .32 }); boca('E', { abre: .50, largo: .55, lab_s: .34, lab_i: .36 }); boca('I', { abre: .20, largo: .95, lab_s: .40, lab_i: .42 }); boca('Ó', { abre: .82, bico: .46, lab_i: .10 }); boca('O', { abre: .56, bico: .80 }); boca('U', { abre: .22, bico: 1.08 });
  boca('M', { abre: -.14, fecha: 1.3 }); boca('F', { abre: .16, fv: 1.1, lab_s: .42, largo: .1 }); boca('L', { abre: .36, lingua: 1, largo: .22, lab_s: .24, lab_i: .20 }); boca('S', { abre: .10, largo: .55, lab_s: .46, lab_i: .62 }); boca('X', { abre: .16, bico: .62, lab_s: .52, lab_i: .52 }); boca('R', { abre: .34, lingua: .55, largo: .1, lab_s: .1 }); boca('H', { abre: .55, lab_s: .1 }); boca('K', { abre: .34, largo: .12 }); boca('NH', { abre: .26, lingua: .8, largo: .5, lab_s: .25 }); boca('_', {});
  /* duração natural em s, peso na mistura com as vizinhas */
  const DUR = { M: .085, F: .08, S: .075, X: .08, L: .055, R: .045, H: .06, K: .055, NH: .07 }, PESO = { M: 6, F: 4, X: 1.3, S: 1.1, L: .85, NH: 1, R: .55, H: .45, K: .4, _: .9 };
  const VOG = /[aeiouáàâãéêíóôõúy]/, FRACA = new Set('a o e as os de do da dos das em no na um que se me te lhe com por ou ao é'.split(' '));
  /* devolve { f: [{ v boca, t início, d duração, s força, c letra }], T: tempo em que cada letra começa, fim }. É a leitura do texto em tempo natural. */
  function le(texto) {
    const s = texto.normalize('NFC'), b = s.toLowerCase(), N = b.length, f = [], TL = new Float32Array(N + 1); let t = 0, i = 0; const poe = (v, c, d, k = 1) => { f.push({ v, t, d, s: k, c }); t += d; };
    const alto = new Float32Array(N).fill(1); for (let a = 0, q = 0; q <= N; q++) if (q === N || /[.!?…]/.test(b[q])) { if (b[q] === '!') for (let x = a; x < q; x++) alto[x] = 1.24; a = q + 1; }
    while (i < N) {
      if (!/[a-zà-ú0-9]/.test(b[i])) { TL[i] = t; const c = b[i], p = /[.!?]/.test(c) ? (/[.!?…]/.test(b[i + 1] ?? '') ? .06 : .30) : c === '…' ? .5 : /[,;:]/.test(c) ? .17 : c === '—' ? .2 : 0; if (p) poe('_', i, p); else if (/\s/.test(c)) t += .012; i++; continue; }
      let j = i; while (j < N && /[a-zà-ú0-9]/.test(b[j])) j++; const w = b.slice(i, j), g = s.slice(i, j), grito = g.length > 2 && g === g.toUpperCase() ? 1.3 : 1;
      /* sílaba forte: acento, senão a penúltima vogal de quem acaba em a, e, o, em, am; senão a última */
      const vs = []; for (let x = 0; x < w.length; x++) if (VOG.test(w[x]) && !(w[x] === 'u' && /[qg]/.test(w[x - 1] ?? '') && /[eiéêí]/.test(w[x + 1] ?? ''))) vs.push(x); let forte = vs.findIndex(x => /[áâãéêíóôõú]/.test(w[x])); if (forte < 0) forte = vs.length > 1 && /(?:[aeo]s?|[ae]m|ens)$/.test(w) ? vs.length - 2 : vs.length - 1; forte = vs[forte] ?? -1; const fraca = FRACA.has(w);
      for (let x = 0; x < w.length;) {
        const c = w[x], n = w[x + 1] ?? '', n2 = w[x + 2] ?? '', k0 = i + x, k = alto[k0] * grito; let v = null, l = 1, d = 0, q = 1; TL[k0] = t;
        if (VOG.test(c)) {
          const fim = x >= w.length - 1 || x === w.length - 2 && n === 's', tonica = x === forte; q = (tonica ? fraca ? .72 : 1.12 : .74) * k; d = tonica && !fraca ? .135 : .088;
          v = 'aáàâã'.includes(c) ? 'A' : 'é' === c ? 'É' : 'eê'.includes(c) ? (fim && !tonica && w.length > 1 ? 'I' : tonica && c === 'e' ? 'É' : 'E') : 'iíy'.includes(c) ? 'I' : 'ó' === c ? 'Ó' : 'oôõ'.includes(c) ? (fim && !tonica && w.length > 1 ? 'U' : 'O') : 'U'; if (c === 'ã' || c === 'â') q *= .8;
        } else if (c === 'h') v = null; else if (n === 'h' && 'nl'.includes(c)) { v = 'NH'; l = 2; } else if (c === 'c' && n === 'h') { v = 'X'; l = 2; } else if (c === 'r') { const du = n === 'r'; v = du || x === 0 ? 'H' : 'R'; l = du ? 2 : 1; }
        else if ((c === 'q' || c === 'g') && n === 'u' && 'eiéêí'.includes(n2) && n2) { v = 'K'; l = 2; } else if (c === 'g' && 'eiéêí'.includes(n) && n || c === 'j' || c === 'x') v = 'X'; else if (c === 'c') v = 'eiéêí'.includes(n) && n ? 'S' : 'K'; else if ('sçz'.includes(c)) { v = 'S'; l = n === 's' || n === 'c' && 'ei'.includes(n2) && n2 ? 2 : 1; }
        else if (c === 'm' && x === w.length - 1) { v = 'M'; q = .55; } else if ('bpm'.includes(c)) v = 'M'; else if ('fv'.includes(c)) v = 'F'; else if (c === 'l' && !VOG.test(n)) { v = 'U'; d = .06; q = .7; } else if ('dt'.includes(c) && 'iíe'.includes(n) && n && (n !== 'e' || x + 2 >= w.length)) v = 'X'; else if ('dtnl'.includes(c)) v = 'L'; else if (/[0-9]/.test(c)) { v = 'E'; d = .2; } else v = c === 'w' ? 'U' : 'K';
        for (let y = 1; y < l; y++) TL[k0 + y] = t; if (v) poe(v, k0, d || DUR[v] || .06, q); x += l;
      }
      i = j;
    }
    TL[N] = t; return { f, T: TL, fim: t };
  }
  const lidos = new Map(), leitura = t => { let l = lidos.get(t); if (!l) { lidos.set(t, l = le(t)); if (lidos.size > 60) lidos.delete(lidos.keys().next().value); } return l; };
  /* mistura das bocas em volta do instante t: cada letra puxa as vizinhas (coarticulação) */
  function mistura(L, t, sai, i0) {
    const f = L.f; let i = i0, S = .10; while (i < f.length - 1 && f[i].t + f[i].d < t - .16) i++; sai.fill(0); const ini = i;
    for (; i < f.length; i++) { const q = f[i], m = q.t + q.d * .5, u = Math.abs(t - m), r = q.d * .5 + .024; if (q.t > t + .16) break; const p = (PESO[q.v] ?? 1) * Math.exp(-Math.pow(u / r, 1.7)); if (p < .002) continue; const b = BOCA[q.v], vog = q.v === 'A' || q.v === 'E' || q.v === 'É' || q.v === 'O' || q.v === 'Ó'; S += p; for (let c = 0; c < NF; c++) sai[c] += p * b[c] * (c === 0 && b[0] > 0 ? q.s : vog || q.v === 'I' || q.v === 'U' ? .55 + .45 * q.s : 1); }
    for (let c = 0; c < NF; c++) sai[c] /= S; return ini;
  }

  /* ------------------------------------------------------------ caretas. Sem lado vale para os dois; .R é a direita de quem fala. Ângulos em graus (cab*, olho*); palp fecha com + e arregala com - */
  const CX = ['sorri.R', 'sorri.L', 'triste.R', 'triste.L', 'nojo.R', 'nojo.L', 'sob_d.R', 'sob_d.L', 'sob_f.R', 'sob_f.L', 'palp.R', 'palp.L', 'palpi.R', 'palpi.L', 'franze', 'bochecha', 'queixinho', 'largo', 'abre', 'lab_s', 'lab_i', 'olhoX', 'olhoY', 'cabX', 'cabY', 'cabZ', 'orelha', 'vesgo', 'narina'], NX = CX.length, IX = Object.fromEntries(CX.map((k, i) => [k, i]));
  const cara = o => { const a = new Float32Array(NX); for (const [k, v] of Object.entries(o)) { if (k in IX) a[IX[k]] += v; else if (k + '.R' in IX) { a[IX[k + '.R']] += v; a[IX[k + '.L']] += v; } else console.warn('canal de rosto: ' + k); } return a; };
  const CARAS = {
    seco: {}, riso: { sorri: 1.15, largo: .35, lab_s: .45, abre: .10, palpi: .55, palp: .10, sob_f: .25, sob_d: .15, cabX: -3, cabZ: 3 }, terno: { sorri: .45, sob_d: .5, sob_f: -.1, palpi: .25, palp: .14, cabZ: 5, cabX: 2 }, ironia: { 'sorri.L': .8, 'sorri.R': .05, 'sob_f.R': .75, 'sob_d.R': .35, 'sob_d.L': -.35, palp: .2, palpi: .2, cabZ: -5, cabX: -2 },
    raiva: { orelha: -.8, sob_d: -1, sob_f: .15, franze: 1, palpi: .5, palp: .02, nojo: .45, triste: .30, lab_s: .15, lab_i: .45, largo: .2, cabX: 6 }, frio: { sob_d: -.35, franze: .25, palp: .18, palpi: .3, sorri: -.25, cabX: 5 }, triste: { sob_d: 1, sob_f: -.6, franze: .35, triste: .85, queixinho: .5, palp: .30, cabX: 8, cabZ: 3, olhoY: 5 }, cansado: { palp: .48, sob_d: .35, sob_f: -.35, triste: .35, cabX: 5, cabZ: -3 },
    medo: { orelha: -1, sob_d: 1, sob_f: .45, franze: .55, palp: -.7, palpi: .1, largo: .6, lab_i: .45, triste: .4, abre: .08, cabX: -4 }, surpresa: { orelha: 1, sob_d: 1, sob_f: 1, palp: -.9, abre: .12, cabX: -5 }, nojo: { nojo: 1, sob_d: -.6, franze: .6, palpi: .6, palp: .15, triste: .4, queixinho: .35, cabX: -4, cabY: 7 }, duvida: { 'sob_f.R': .9, 'sob_d.R': .5, 'sob_d.L': -.5, franze: .2, 'palpi.L': .4, 'palp.L': .15, triste: .2, cabZ: 6 }, orgulho: { sorri: .4, sob_f: .4, palp: .28, queixinho: .3, cabX: -7 },
    dor: { orelha: -1, palp: .8, palpi: .8, sob_d: -.7, franze: 1, nojo: .7, largo: .7, sorri: .2, cabX: 4 }, susto: { palp: 1, palpi: .9, sob_d: -.8, franze: .8, largo: .6, nojo: .3, cabX: -7 }, chama: { orelha: .8, sob_d: .7, sob_f: .8, palp: -.45 }, pensa: { sob_d: .25, 'sob_f.L': .5, franze: .3, queixinho: .35, olhoX: 14, olhoY: -8, cabY: 4 }, aperta: { queixinho: .5, triste: .2, sorri: .1 }, meio: { 'sorri.L': .45, 'palpi.L': .25 }, suspiro: { sob_d: .5, palp: .35, abre: .10, triste: .2, cabX: 4 }, treme: { queixinho: .8, triste: .5, sob_d: .5 }, mastiga: { queixinho: .4, 'bochecha': .5 }, bufa: { bochecha: 1, palp: .25, sob_d: .3 }, vesgo: { sob_d: .4, vesgo: 1, palp: -.2 }, berra: { abre: .9, nojo: 1, franze: .9, sob_d: -.7, palp: -.3, orelha: -1 }, tonto: { sob_d: .9, 'palp.R': .55, 'palp.L': .15, abre: .5, triste: .6, orelha: -.6, vesgo: 1 }, morto: { palp: .72, abre: .45, triste: .5, sob_d: .3, orelha: -.8 }, fareja: { nojo: .35, narina: 1, sob_f: .3, orelha: .6 }, cobica: { sorri: .7, palpi: .5, palp: .1, sob_f: .4, vesgo: .35 }
  };
  for (const k in CARAS) CARAS[k] = cara(CARAS[k]);
  /* sem etiqueta, adivinha pela pontuação e pelas palavras. Devolve [careta, força] */
  const PISTAS = [[/\b(mat[aeo]|morr|morde|sangue|raiva|berr)/, 'raiva', .35], [/\b(morreu|enterro|queim|saudade|sozinh|perd[ie]|nunca mais|não volt)/, 'triste', .5], [/\b(obrigad|bom gosto|que bom|coisa boa|contente|parabéns)/, 'terno', .7], [/\b(porco|fede|podre|nojo|ranç)/, 'nojo', .55], [/\b(medo|cuidado|corre|foge|socorro)/, 'medo', .5], [/\b(frio|cansad|velh|sono|dói)/, 'cansado', .5]];
  function adivinha(t) { const b = t.toLowerCase(), n = (t.match(/!/g) ?? []).length; for (const [r, e, k] of PISTAS) if (r.test(b)) return [e, k + (n ? .2 : 0)]; if (n) return ['surpresa', Math.min(.7, .3 + n * .15)]; if (/\?\s*$/.test(b)) return ['duvida', .55]; if (/…/.test(b)) return ['pensa', .6]; return ['seco', 1]; }
  const etiqueta = e => { if (Array.isArray(e)) return e; const [n, k] = String(e).trim().split(/\s+/); return [n, k === undefined ? 1 : +k]; };

  /* ------------------------------------------------------------ o jeito de cada um
     base: cara de sempre; boca: quanto a mandíbula abre (rad); amplo: ganho de cada canal da fala; ritmo: [mínimo, máximo] em relação à leitura natural; vel: rapidez das caretas; ganho: troca ou filtra canais de careta
     olhos: { vaga: desvios de olhar por minuto na conversa, alvo(): para onde foge }, pisca: [min, max, duração, chance de piscar dobrado], tiques: [[careta, força, duração]] */
  const JEITO = {
    padrao: { base: {}, boca: .36, fecha: 62, abreP: 16, sobeP: 30, amplo: {}, ritmo: [.95, 1.7], vel: 9, ganho: {}, vaga: 9, foge: [14, 6], pisca: [1.8, 5, .19, .16], tiques: [['aperta', .5, .7], ['meio', .5, .8]], cada: [3, 8], aceno: 1, susto: 1, lim: [26, 17], respira: 1, treme: 0 },
    /* sorriso fino que não chega aos olhos; pisca devagar, quase nunca desvia. Quando o garfo passa perto, não recua: acha graça. */
    duque: { base: { sorri: .22, palp: .10, sob_f: .08 }, boca: .33, ritmo: [.85, 1.35], vel: 5, ganho: { palpi: .12, sob_d: .7, queixinho: .5, cabZ: 1.2 }, vaga: 2.5, foge: [9, 7], pisca: [3.4, 8, .34, .04], tiques: [['meio', .7, 1.4], ['chama', .35, .9], ['frio', .8, 1.2]], cada: [5, 11], susto: 0, aoSusto: ['ironia', .6, 1.3], aceno: .7 },
    /* um olho só; a sobrancelha faz o serviço do outro */
    dita: { base: { 'sob_d.R': -.28, 'sob_f.R': .18, triste: .12, 'palpi.R': .12 }, boca: .35, ritmo: [1, 1.6], ganho: { 'sob_d.L': 0, 'sob_f.L': 0, 'palp.L': 0, 'palpi.L': 0, sorri: .75 }, vaga: 10, foge: [16, 10], pisca: [2.2, 5.5, .17, .10], tiques: [['duvida', .8, 1.1], ['nojo', .35, .6], ['aperta', .8, .9]], susto: .35, aoSusto: ['duvida', 1, 1.2] },
    quiteria: { base: { palp: .20, sob_d: .42, sob_f: -.35, triste: .28 }, boca: .31, fecha: 66, ritmo: [.85, 1.4], vel: 6, ganho: { palpi: .8 }, vaga: 12, foge: [12, 13], pisca: [1.6, 4.2, .24, .22], tiques: [['treme', .8, 1.2], ['mastiga', .9, 1.4], ['suspiro', .9, 1.3]], cada: [2.5, 6], treme: 1, susto: .8, reza: true },
    jonas: { base: { palp: -.12, sob_d: .30, sob_f: .15, sorri: .10 }, boca: .42, amplo: { largo: 1.15, bico: 1.1, abre: 1.05 }, ritmo: [1.1, 2.1], vel: 15, ganho: { sob_d: 1.15, sob_f: 1.2 }, vaga: 34, foge: [24, 10], pisca: [.7, 2.6, .13, .38], tiques: [['surpresa', .6, .5], ['bufa', 1, .7], ['medo', .5, .6], ['riso', .7, .8], ['pensa', .8, .7]], cada: [1.2, 3.4], aceno: 1.8, susto: 1.7, lim: [30, 18] },
    /* cera: tudo chega atrasado e escorre */
    monge: { base: { triste: .12, sob_d: .15 }, ritmo: [.8, 1.35], vel: 4, vaga: 5, foge: [9, 6], pisca: [3, 8, .62, .05], tiques: [['suspiro', 1, 1.8], ['chama', .8, 1.2], ['bufa', 1, 1.4], ['cansado', .8, 1.6]], cada: [3, 7], aceno: .6, susto: .7, lim: [11, 8], amplo: { abre: 1.05, bico: 1.05, largo: .9 } },
    /* a boca estala, os olhos na ponta das hastes contam a verdade */
    caranguejo: { ritmo: [1, 1.8], vel: 8, vaga: 16, foge: [18, 9], pisca: [1.6, 5, .2, .3], tiques: [['ironia', 1, 1], ['riso', .7, .9], ['duvida', 1, 1.1], ['vesgo', 1, .9], ['cobica', 1, 1.2]], cada: [2, 5], aceno: 0, susto: 1.2, lim: [24, 16] },
    chaleira: { base: { sob_d: -.1 }, ritmo: [.95, 1.6], vel: 11, vaga: 7, foge: [14, 8], pisca: [2, 6, .16, .15], tiques: [['raiva', .5, .8], ['duvida', .9, 1], ['orgulho', .9, 1.2]], aceno: 1.2, susto: .5, lim: [20, 14] },
    /* inimigos: `estados` diz a careta de cada estado; queixo = [osso, graus na fala, graus no golpe]; orelha = [graus para trás, graus em pé]; brilho = quanto os olhos piscam de luz; frente = [x, z] para onde olha o olho esquerdo de quem tem olho de lado */
    barao: { queixo: ['mandibula', 22, 5], ganho: { palpi: .5, palp: .8 }, orelha: [26, 12], base: { sorri: .25, 'sob_d.L': -.3 }, ritmo: [1, 1.7], vel: 12, vaga: 4, pisca: [2, 5, .2, .1], fecha: 66, abreP: 12, lim: [16, 11], brilho: .12, tiques: [['nojo', .8, .8], ['riso', .7, 1], ['fareja', 1, .7]], cada: [2.5, 6] },
    montaria: { frente: [.88, .42], queixo: ['jaw', 14, 6], orelha: [30, 14], tromba: 7, vel: 12, vaga: 5, pisca: [2, 6, .24, .1], fecha: 74, abreP: 6, lim: [14, 10], brilho: .2, tiques: [['fareja', 1, .9], ['nojo', .7, .7]], cada: [2, 5] },
    monteiro: { queixo: ['queixo', 14, 8], orelha: [0, 0], vel: 12, vaga: 6, pisca: [2, 5, .16, .15], fecha: 60, abreP: 14, lim: [16, 10], brilho: .15, tiques: [['nojo', .6, .8], ['duvida', .8, 1], ['aperta', .8, .8]], base: { franze: .15 } },
    sabujo: { frente: [.62, .76], queixo: ['jaw', 20, 5], orelha: [34, 16], vel: 16, vaga: 8, pisca: [1.6, 4, .15, .2], fecha: 74, abreP: 10, lim: [14, 10], brilho: .25, tiques: [['fareja', 1, .6], ['nojo', .7, .6], ['chama', .8, .6]], cada: [1.5, 4], base: { triste: .1 } },
    besteiro: { orelha: [18, 14], vel: 11, tiques: [['chama', .8, .6], ['duvida', 1, .9]], sopro: [2.0, .55], brilho: 0, cada: [1.5, 4] },
    batedor: { vel: 10, tiques: [['medo', .6, .8], ['triste', .8, 1.2]], sopro: [2.3, .75], brilho: .35, pisca: [1.4, 4, .2, .25], cada: [2, 5], base: { sob_d: .25 } }
  };
  /* careta de cada estado de luta: [nome, força]. mira = armando o golpe; solta = golpe saindo */
  const LUTA = { dorme: ['cansado', .5], alerta: ['surpresa', .9], caca: ['raiva', .45], mira: ['raiva', 1], solta: ['berra', 1], dor: ['dor', 1], aberto: ['tonto', 1], volta: ['seco', 1], morto: ['morto', 1], foge: ['medo', 1], rendido: ['cansado', .6] };
  const jeito = n => { const k = { ...JEITO.padrao, ...JEITO[n] }; k.base = cara(k.base); const g = new Float32Array(NX).fill(1); for (const [c, v] of Object.entries(k.ganho)) { if (c in IX) g[IX[c]] = v; else { g[IX[c + '.R']] = v; g[IX[c + '.L']] = v; } } k.ganho = g; k.amploV = Float32Array.from(CF, c => k.amplo[c] ?? 1); return k; };
  const prontos = {}, MONTA = {};      // MONTA[nome]: { liga(f), poe(f, dt) } de quem não tem rosto de gente

  /* ------------------------------------------------------------ */
  class Rosto {
    constructor(c, nome, dono) {
      this.c = c; this.nome = nome; this.dono = dono; this.k = prontos[nome] ??= jeito(nome); this.t = R(10); this.x = this.k.base.slice(); this.alvo = new Float32Array(NX); this.s = new Float32Array(NF); this.sv = new Float32Array(NF); this.sa = new Float32Array(NF);
      this.fala = null; this.emo = CARAS.seco; this.emoK = 0; this.emoA = 0; this.mic = null; this.reac = null; this.pi = { t: R(1, 4), k: 0, ate: 0 }; this.ol = { x: 0, y: 0, tx: 0, ty: 0, prox: 0, foge: 0 }; this.prox = R(2, 5); this.ac = { x: 0, v: 0, y: 0, vy: 0 }; this.som = 0; this.longe = true; this.pele = null; this.osso = {}; this.imp = 0;
      for (const n of ['queixo', 'olho.R', 'olho.L', 'palp.R', 'palp.L', 'palpi.R', 'palpi.L']) if (c.bones[n]) this.osso[n] = c.add[n] ??= Q(); this.m = MONTA[nome] ?? MONTA.gente; this.m.liga?.(this); c.rosto = this;
    }
    get falando() { return !!this.fala && !this.fala.fim; }
    /* o: { e careta, nar narração, tudo: o texto já está inteiro na tela } */
    diz(texto, o = {}) {
      const nar = !!o.nar; this.fala = { txt: texto, L: leitura(texto), t: 0, i: 0, k: o.tudo ? texto.length : 0, tudo: !!o.tudo, nar, fim: nar, sil: -1 }; let h = !o.e && !nar ? HIST.cara?.(texto) : null, [e, k] = o.e || h ? etiqueta(o.e || h) : nar ? ['seco', 1] : adivinha(texto); if (!CARAS[e]) { console.warn('careta desconhecida: ' + e); e = 'seco'; } this.emo = CARAS[e]; this.emoNome = e; this.emoA = k; this.fimEmo = null; if (!nar) { this.ol.prox = Math.min(this.ol.prox, .15); if (R() < .4) this.pisca(); }
    }
    calou() { const f = this.fala; if (f && !f.fim) { f.fim = true; this.aoCalar(); } }
    aoCalar() { this.fimEmo = this.t + 1.6; if (this.k.aceno && R() < .7) this.ac.v += .9 * this.k.aceno; if (R() < .6) this.pisca(); }
    cara(e, s = 1.2) { const [n, k] = etiqueta(e); if (CARAS[n]) this.reac = { x: CARAS[n], k, ate: this.t + s, vel: 16 }; }
    pisca(d) { if (this.pi.k <= 0) { this.pi.k = 1; this.pi.d = d ?? this.k.pisca[2] * R(.85, 1.2); } }
    susto(k = 1) {
      const q = this.k; if (q.susto > .05) { this.reac = { x: CARAS.susto, k: Math.min(1.2, k * q.susto), ate: this.t + .22 + .2 * k, vel: 34 }; this.ac.v -= 2.6 * k * q.susto; this.ac.vy += R(-1.5, 1.5) * k * q.susto; }
      if (q.aoSusto) { const [e, f, s] = q.aoSusto; if (q.susto > .05) this.depois = { t: this.t + .34, e, f, s }; else this.reac = { x: CARAS[e], k: f, ate: this.t + s, vel: 7 }; } this.m.susto?.(this, k);
    }
    /* chamado por Char.update, antes de o esqueleto ser posto */
    quadro(dt) {
      /* loja aberta no meio da frase: o mundo para, mas a boca termina a palavra e fecha (relógio de parede) */
      const ag = performance.now(); if (dt <= 0) { if (J.modo !== 'menu' || !this.falando && this.s[0] < .02) return; dt = clamp((ag - (this.rel ?? ag)) / 1000, 0, .05); this.rel = ag; if (dt <= 0) return; } else this.rel = ag;
      const c = this.c, d = Math.hypot(J.cam.position.x - c.root.position.x, J.cam.position.z - c.root.position.z); this.d = d; const longe = d > (this.dono?.k ? PERTO : PERTO_NPC) && !this.falando && (!this.dono || UI.conversa?.n !== this.dono) || !c.root.visible;
      if (longe) { if (!this.longe) { this.longe = true; if (this.pele) for (const k in this.pele.w) this.pele.w[k] = 0; this.pele?.aplica(); } return; } if (this.longe) { this.longe = false; if (c.d.morfos && !this.pele) this.pele = new Pele(c); }
      this.t += dt; if (this.dono?.k) this.luta(); else { this.acompanha(); this.convive(dt); } this.falar(dt); this.careta(dt); this.olhar(dt); this.m.poe(this, dt); this.pele?.aplica();
    }
    /* inimigo: o estado escolhe a careta. Só olha, nunca mexe em tempo, golpe ou clipe */
    luta() {
      const e = this.dono, g = e.est === 'golpe' ? e.g : null, t0 = g?.hits?.[0]?.t?.[0] ?? (g ? g.dur * .5 : 0), t1 = g?.hits?.at(-1)?.t?.[1] ?? t0 + .3; let q = !e.vivo ? 'morto' : g ? e.gt < t0 - .10 ? 'mira' : e.gt < t1 + .12 ? 'solta' : 'caca' : e.est; if (e.vivo && e.flash > .5 && q !== 'aberto') q = 'dor'; this.golpe = suave(this.golpe ?? 0, q === 'solta' ? 1 : q === 'mira' ? .3 + .2 * sm(0, t0, e.gt) : 0, 16, .033);
      if (q !== this.lq) { this.lq = q; const [n, k] = this.k.estados?.[q] ?? LUTA[q] ?? LUTA.caca; if (!this.falando || q === 'morto' || q === 'solta' || q === 'dor') { this.emo = CARAS[n]; this.emoA = k; this.fimEmo = null; } if (q === 'dor') this.pisca(.22); if (q === 'morto') this.calou(); }
    }
    /* NPC fora da conversa: reconhece quem chega, estranha quem passa correndo, acompanha quem vai embora */
    convive(dt) {
      const d = this.d, v = Math.hypot(P.vx, P.vz), da = (this.dAnt ?? d) - d; this.dAnt = d; if (UI.conversa) { this.viu = true; return; } if (d > 7.5) this.viu = false;
      if (d < 4.6 && !this.viu) { this.viu = true; this.cara(this.k.ola ?? 'chama', .9); this.ac.v -= 1.5 * this.k.aceno; this.ol.prox = 1.4; this.ol.livre = 0; this.ol.tx = this.ol.ty = 0; }
      if ((this.pressa = (this.pressa ?? 0) - dt) < 0 && d < 3.4 && v > 4.2 && da > 0) { this.pressa = 5; this.susto(.45); }
    }
    /* a conversa da tela manda: linha nova, letras reveladas, linha pulada */
    acompanha() {
      const cv = UI.conversa, f = this.fala; if (!cv || cv.n !== this.dono) { if (this.q) { this.q = null; if (f && !f.fim) { f.t = Math.max(f.t, f.L.fim - .25); f.tudo = true; } this.fimEmo = this.t + .8; } return; }
      if (cv.q !== this.q) { this.q = cv.q; this.diz(cv.txt, { e: cv.q.e, nar: cv.nar, tudo: J.calmo }); return; }
      if (f.tudo) return; const pulo = cv.k - f.k; f.k = cv.k; if (pulo > 9 && cv.k >= f.txt.length) { f.tudo = true; f.t = Math.max(f.t, this.palavra(f, f.L.fim - 1.15)); }       // pulou a linha: a boca ainda termina a última frase
    }
    /* começo da primeira palavra que vem depois do instante t */
    palavra(f, t) { const { T: TL } = f.L, s = f.txt; for (let i = 1; i < s.length; i++) if (TL[i] >= t && /\s/.test(s[i - 1])) return TL[i]; return Math.min(t, f.L.fim); }
    falar(dt) {
      const f = this.fala, k = this.k, s = this.s, a = this.sa; let ativo = f && !f.fim, cal = 0;
      if (ativo) {
        const L = f.L, lim = f.k >= f.txt.length ? L.fim + .2 : L.T[f.k], atraso = lim - f.t; let v = f.tudo ? lerp(k.ritmo[0], k.ritmo[1], .35) : clamp(k.ritmo[0] + atraso * 1.4, k.ritmo[0], k.ritmo[1]);
        /* a tela correu demais: em vez de tremer os lábios, a boca salta para a próxima palavra */
        if (!f.tudo && f.k < f.txt.length && atraso > 1 && L.fim - f.t > 1.9) f.t = Math.min(this.palavra(f, f.t + atraso - .4), lim); f.t = Math.min(f.t + dt * v, Math.max(f.t, lim)); f.i = mistura(L, f.t + .03, a, f.i);
        const q = L.f[f.i + 1] ?? L.f[f.i]; for (let i = f.i; i < L.f.length && L.f[i].t <= f.t; i++) if (i > f.sil) { f.sil = i; const u = L.f[i]; if (u.s >= .9 && BOCA[u.v][0] > .15 && u.v !== 'M') this.silaba(u); else if (u.v === '_') this.pausa(u); }
        if (f.t >= L.fim - .02 && f.k >= f.txt.length) { f.fim = true; this.aoCalar(); }
      } else a.fill(0);
      for (let c = 0; c < NF; c++) { const w = c === 3 || c === 6 ? 60 : c === 0 ? 38 : 44, g = a[c] * k.amploV[c]; s[c] = suave(s[c], g, ativo ? w : 13, dt); }
      this.som = suave(this.som, ativo ? clamp(a[0] * 1.2 + .15, 0, 1) : 0, 18, dt); this.imp = suave(this.imp, 0, 9, dt);
    }
    silaba(u) { const k = this.k, f = u.s; this.imp = Math.max(this.imp, f); this.ac.v += R(.35, 1.0) * f * k.aceno; this.ac.vy += R(-.7, .7) * k.aceno; if (R() < .16 * f) this.mic = { x: CARAS.chama, k: R(.3, .75), ate: this.t + R(.18, .4) }; this.m.silaba?.(this, f); }
    pausa(u) { if (u.d > .2) { if (R() < .45) this.pisca(); this.ol.prox = Math.min(this.ol.prox, R(.05, .4)); } this.m.pausa?.(this, u.d); }
    /* expressão = cara de sempre + a da linha + tique + reação */
    careta(dt) {
      const k = this.k, a = this.alvo, x = this.x, t = this.t; if (this.fimEmo && t > this.fimEmo) { this.emoA = 0; this.fimEmo = null; } this.emoK = suave(this.emoK, this.emoA, k.vel * .8, dt);
      if (this.emo !== this.emoAnt) { this.emoAnt = this.emo; this.emoK *= .35; } if (this.depois && t > this.depois.t) { const q = this.depois; this.depois = null; this.reac = { x: CARAS[q.e], k: q.f, ate: t + q.s, vel: 8 }; }
      if ((this.prox -= dt) < 0) { this.prox = R(...k.cada); if (!this.falando) { const [e, f, s] = k.tiques[R(k.tiques.length) | 0]; this.mic = { x: CARAS[e], k: f * R(.6, 1.1), ate: t + s * R(.7, 1.3) }; } }
      if (this.mic && t > this.mic.ate) this.mic = null; if (this.reac && t > this.reac.ate) this.reac = null; const m = this.mic, r = this.reac, cala = r ? 1 - .7 * Math.min(1, r.k) : 1, b = k.base, g = k.ganho;
      for (let i = 0; i < NX; i++) { let v = this.emo[i] * this.emoK * cala; if (m) v += m.x[i] * m.k * cala; if (r) v += r.x[i] * r.k; a[i] = b[i] + v * g[i]; x[i] = suave(x[i], a[i], r ? r.vel : k.vel, dt); }
      if (k.treme) { const n = (Math.sin(t * 31) + Math.sin(t * 23.7 + 1)) * .5, q = sm(.2, .8, Math.sin(t * .9) * .5 + .5); this.tremor = n * q * k.treme * (this.falando ? .6 : 1); } else this.tremor = 0;
      const c = this.ac; c.v += (-c.x * 95 - c.v * 13) * dt; c.x += c.v * dt; c.vy += (-c.y * 80 - c.vy * 11) * dt; c.y += c.vy * dt;
      /* piscar */
      const p = this.pi; if (p.k > 0) { p.k -= dt / p.d; if (p.k <= 0) { p.k = 0; p.t = R() < k.pisca[3] ? .09 : R(k.pisca[0], k.pisca[1]); } } else if ((p.t -= dt) < 0) this.pisca(); const u = 1 - p.k; this.fech = p.k > 0 ? (u < .36 ? sm(0, .36, u) : 1 - sm(.45, 1, u)) : 0;
    }
    /* olhos: pousam em você, dão pulinhos, fogem um instante e voltam. Guarda em graus, no espaço da cabeça */
    olhar(dt) {
      const o = this.ol, k = this.k, con = UI.conversa?.n === this.dono && !!this.dono, ve = this.ve = (this.ve ?? 0) + ((this.d < 7 ? 1 : 0) - (this.ve ?? 0)) * (1 - Math.exp(-dt * 4)); if ((o.prox -= dt) < 0) {
        const foge = R() < (con ? k.vaga / 60 : k.vaga / 28 + (ve < .5 ? 1 : 0)); if (foge) { const s = R() < .5 ? -1 : 1; o.tx = s * k.foge[0] * R(.5, 1.2); o.ty = k.foge[1] * R(-.4, 1.1); o.livre = 1; o.prox = R(.35, con ? .9 : 2.2); } else { o.livre = 0; const j = con ? 1 : 1.6; o.tx = R(-2.6, 2.6) * j; o.ty = R(-1.6, 2.2) * j; o.prox = R(.35, 1.7); }
        if (Math.hypot(o.tx - o.x, o.ty - o.y) > 9 && R() < .5) this.pisca(k.pisca[2] * .8);
      }
      o.x = suave(o.x, o.tx, 45, dt); o.y = suave(o.y, o.ty, 45, dt); o.v = ve * (o.livre ? .35 : 1);
    }
    /* aceno da fala e inclinação da careta, somados ao giro da cabeça (npcs.js) */
    cabeca(q) { const x = this.x, c = this.ac; q.multiply(qc.setFromEuler(eu.set((x[IX.cabX] + c.x * 3.2 + (this.tremor ?? 0) * .35) * G, (x[IX.cabY] + c.y * 2.6) * G, x[IX.cabZ] * G, 'YXZ'))); }
    /* ângulo (graus) para um osso de olho mirar o ponto p do mundo, com o desvio vivo por cima */
    mira(osso, p, repouso, lim) { const h = this.c.bones.head ?? osso.parent, o = this.ol, x = this.x; va.copy(p); h.worldToLocal(va); va.sub(osso.position); const yaw = Math.atan2(va.x, Math.max(.05, va.z)) / G, pit = -Math.atan2(va.y, Math.hypot(va.x, va.z)) / G; return [clamp(yaw * o.v + o.x + x[IX.olhoX] - repouso * o.v, -lim[0], lim[0]), clamp(pit * o.v + o.y + x[IX.olhoY], -lim[1], lim[1])]; }
  }

  /* ------------------------------------------------------------ rosto de gente */
  const gira = (q, x, y = 0, z = 0) => q.setFromEuler(eu.set(x * G, y * G, z * G, 'YXZ')), LADO = ['.R', '.L'];
  MONTA.gente = {
    poe(f, dt) {
      const { s, x, k, osso, c } = f, w = f.pele?.w, X = n => x[IX[n]], b = s[1], fala = Math.max(s[0], .3 * f.som), resp = Math.sin(f.t * 1.75) * .5 + .5;
      if (osso.queixo) gira(osso.queixo, clamp(s[0] * k.boca + X('abre') * .5 + .012 * resp * k.respira + (k.reza && !f.falando && c.cur === 'idle' ? Math.max(0, Math.sin(f.t * 17) * Math.sin(f.t * 2.3) * .035) : 0) + f.tremor * .012, -.035, .62) / G);
      if (w) {
        w.bico = s[1]; w.largo = s[2] + X('largo') * (1 - .8 * Math.min(1, b)); w.fecha = s[3]; w.lab_s = s[4] + X('lab_s') * (1 - .75 * f.som) * (1 - Math.min(1, 1.3 * s[3])); w.lab_i = s[5] + X('lab_i') * (1 - .75 * f.som) * (1 - Math.min(1, 1.3 * s[3])); w.fv = s[6]; w.lingua = s[7]; w.franze = X('franze'); w.bochecha = X('bochecha') + .25 * s[3] * f.som; w.queixinho = X('queixinho') + f.tremor * .45;
        for (const l of LADO) { const so = X('sorri' + l) * (1 - .85 * Math.min(1, b)); w['sorri' + l] = so; w['triste' + l] = X('triste' + l) * (1 - .4 * Math.min(1, b)); w['nojo' + l] = X('nojo' + l) + .05 * resp; w['sob_d' + l] = X('sob_d' + l); w['sob_f' + l] = X('sob_f' + l); }
      }
      let pit = 0; for (const [i, l] of LADO.entries()) { const e = c.bones['olho' + l]; if (!e) continue; const [yaw, p] = f.mira(e, f.alvoOlho ?? J.cam.position, (i ? 1 : -1) * (k.fora ?? 4), k.lim); gira(osso['olho' + l], p, yaw); pit = p; }
      for (const l of LADO) if (osso['palp' + l]) { const q = clamp(X('palp' + l) + clamp(pit * .022, -.12, .4), -1.2, 1), z = q < 0 ? q * k.abreP : q * k.fecha; gira(osso['palp' + l], lerp(z, k.fecha, f.fech)); const i = clamp(X('palpi' + l), 0, 1.1); gira(osso['palpi' + l], -(i * k.sobeP + f.fech * 7) - Math.min(0, pit) * -.3); }
    }
  };

  /* ------------------------------------------------------------ quem não tem rosto de gente. Osso extra: guarda o lugar de origem, porque aqui ele também anda e estica */
  const pega = (f, ...nomes) => { for (const n of nomes) { const b = f.c.bones[n]; if (b) { f.osso[n] = f.c.add[n] ??= Q(); b.userData.rosto0 = b.position.clone(); } } }, poe = (b, x, y, z) => { const p = b.userData.rosto0; b.position.set(p.x + x, p.y + y, p.z + z); };
  const sopra = (f, x, z) => { for (const m of f.c.molas ?? []) if (/^chama/.test(m.b.name)) { m.v.x += x; m.v.z += z; } };
  /* Monge: o buraco da boca estica e escorre, o olho fecha como cera quente, a chama obedece ao sopro da fala, e de vez em quando pinga do lábio */
  MONTA.monge = {
    liga(f) { pega(f, 'brasa.R', 'brasa.L', 'gota'); f.gota = { e: 0, t: R(2, 6), y: 0, v: 0 }; },
    silaba(f, k) { sopra(f, R(-.5, .5) * k, 1.3 * k); f.gota.t -= .12; }, susto(f, k) { sopra(f, R(-2, 2) * k, 3 * k); f.gota.t = 0; },
    poe(f, dt) {
      const { s, x, c } = f, w = f.pele?.w, X = n => x[IX[n]], som = f.som, lento = f.cera = suave(f.cera ?? 0, .06 + .22 * som + .28 * (X('triste.R') + X('palp.R')), 2.2, dt), esc = Math.sin(f.t * .7) * .5 + .5;
      if (w) {
        w.abre = clamp(s[0] * 1.05 + X('abre') * 2, -.4, 1.3); w.bico = s[1]; w.largo = s[2] * .8 + X('largo') + .35 * (X('sorri.R') + X('sorri.L')) * .5; w.fecha = clamp(s[3] + (1 - som) * (.42 + .10 * Math.sin(f.t * 1.1)) + s[6] * .6 - X('abre') * 3, 0, 1); w.cai = lento + .12 * esc; w.bochecha = X('bochecha') + .3 * s[3] * som; w.franze = X('franze');
        for (const l of LADO) { w['sorri' + l] = X('sorri' + l) * 1.1; w['triste' + l] = X('triste' + l); w['sob_d' + l] = X('sob_d' + l); w['sob_f' + l] = X('sob_f' + l); w['pisca' + l] = lerp(clamp(X('palp' + l) * .8 + X('palpi' + l) * .3, -.35, .9), 1, f.fech); }
      }
      for (const l of LADO) { const b = c.bones['brasa' + l]; if (!b) continue; const [yaw, p] = f.mira(b, J.cam.position, 0, f.k.lim); gira(f.osso['brasa' + l], p, yaw); }
      if (som > .1) sopra(f, 0, s[0] * dt * 16 + s[6] * dt * 22);
      const g = f.gota, b = c.bones.gota; if (b) { if ((g.t -= dt) < 0 && !g.v) { g.e = Math.min(1, g.e + dt * .55); if (g.e >= 1) g.v = .02; } if (g.v) { g.v += dt * 1.6; g.y += g.v * dt; if (g.y > .30) { g.y = g.v = g.e = 0; g.t = R(4, 11); } } const e = Math.max(.001, sm(0, 1, g.e)); b.scale.set(e, e * (1 + .5 * sm(.6, 1, g.e) - (g.v ? .4 : 0)), e); poe(b, 0, -g.y - .02 * s[0] - .03 * lento, .012 * sm(0, .05, g.y)); }
    }
  };
  /* Caranguejo-Torre: abas e dedos da boca batem a cada sílaba; hastes sobem, caem, cruzam */
  MONTA.caranguejo = {
    liga(f) { pega(f, 'olho.R', 'olho.L', 'globo.R', 'globo.L', 'antena.R', 'antena.L', 'aba.R', 'aba.L', 'boca0.R', 'boca0.L', 'boca1.R', 'boca1.L'); f.ch = 0; }, silaba(f, k) { f.bat = k; }, susto(f, k) { f.cai = 1.1 * k; },
    poe(f, dt) {
      const { s, x, c } = f, X = n => x[IX[n]], som = f.som, t = f.t, mastiga = (1 - som) * Math.max(0, Math.sin(t * .8)) * (.5 + .5 * Math.sin(t * 9)); f.bat = suave(f.bat ?? 0, 0, 10, dt); f.cai = suave(f.cai ?? 0, 0, 1.6, dt); const ab = clamp(s[0] * 58 + s[2] * 14 + s[1] * 8 + mastiga * 9 + X('abre') * 90 + (X('sorri.R') + X('sorri.L')) * 5, -2, 74) * (1 - .9 * Math.min(1, s[3]));
      for (const [i, l] of LADO.entries()) {
        const k = i ? 1 : -1, tr = Math.sin(t * 38 + i * 2) * som; gira(f.osso['aba' + l], -s[1] * 10, k * ab, k * s[1] * -8);
        gira(f.osso['boca0' + l], -s[0] * 26 - f.bat * 12 + tr * 7 + mastiga * 8, 0, k * (ab * .32 + s[2] * 14 - s[1] * 16 - s[3] * 8)); gira(f.osso['boca1' + l], -s[0] * 16 + Math.sin(t * 31 + i * 3) * som * 9 + mastiga * 6 * k, 0, k * (ab * .24 + f.bat * 14 - s[1] * 12));
        /* hastes: sobrancelha para cima = haste em pé e alta; triste = cai para fora; raiva = para dentro e para a frente */
        const sd = X('sob_d' + l), sf = X('sob_f' + l), tri = X('triste' + l), rai = Math.max(0, -sd), alto = clamp(.045 * (sd * .6 + sf) - .055 * tri - .03 * rai - .09 * f.cai + .012 * X('sorri' + l) - .10 * Math.max(0, X('palp' + l) - .5), -.12, .075); poe(c.bones['olho' + l], 0, alto + .006 * Math.sin(t * 2.1 + i * 1.4), 0);
        gira(f.osso['olho' + l], rai * 15 + tri * 9 + X('cabX') * .7 - 8 * f.cai, X('cabY') * .6, k * -(tri * 24 - rai * 13 - X('vesgo') * 9) + X('cabZ') * .9);
        gira(f.osso['antena' + l], -14 * sf + 16 * tri + Math.sin(t * 1.3 + i * 2) * 5 + f.bat * -10, k * (8 * Math.sin(t * .9 + i) + 14 * X('sorri' + l)), k * (-10 * tri + 6 * sd));
        const b = c.bones['globo' + l], h = c.bones['olho' + l]; va.copy(J.cam.position); h.worldToLocal(va); va.sub(b.position); const o = f.ol, ya = Math.atan2(va.x, Math.max(.05, va.z)) / G, pi = -Math.atan2(va.y, Math.hypot(va.x, va.z)) / G, L = f.k.lim, so = i && o.livre ? -.5 : 1, yaw = clamp(ya * o.v + o.x * so + X('olhoX') - k * (6 * o.v * -1 + X('vesgo') * 20), -L[0], L[0]), p = clamp(pi * o.v + o.y * so + X('olhoY'), -L[1], L[1]); gira(f.osso['globo' + l], p, yaw);
        const q = clamp(X('palp' + l) + p * .015, -1.2, 1); gira(f.osso['palp' + l] ?? qc, lerp(q < 0 ? q * 26 : q * 66, 74, f.fech)); gira(f.osso['palpi' + l] ?? qc, -clamp(X('palpi' + l), 0, 1.1) * 34 - f.fech * 20);
      }
    }
  };
  /* Cavaleiro Chaleira: o bocal bate como queixo, a tampa pula na sílaba forte e solta vapor, as brasas mudam de forma atrás das chapas */
  MONTA.chaleira = {
    liga(f) { pega(f, 'bocal', 'sobr.R', 'sobr.L', 'tampa'); f.tp = { x: 0, v: 0 }; }, silaba(f, k) { f.tp.v += 5.5 * k; if (f.d < 6 && k > .9) J.vaporChaleira?.(f.c, 1, 1); }, susto(f, k) { f.tp.v += 9 * k; J.vaporChaleira?.(f.c, 1, 1); },
    poe(f, dt) {
      const { s, x, c } = f, w = f.pele?.w, X = n => x[IX[n]], e = f.dono?.k ? f.dono : null, t = f.t, T_ = f.tp, q = clamp(s[0] * 15 + s[2] * 3 + s[1] * 5 + X('abre') * 14 + X('largo') * 4 + .5 * Math.sin(t * 1.7) + (f.golpe ?? 0) * 11, -.6, 17) * (1 - .92 * Math.min(1, s[3])); gira(f.osso.bocal, q, 0, Math.sin(t * 43) * s[4] * 1.6);
      T_.v += (-T_.x * 420 - T_.v * 16) * dt; T_.x += T_.v * dt; if (T_.x < 0) { T_.x = 0; T_.v *= -.45; } if (!e) gira(f.osso.tampa, -Math.min(24, T_.x * 95));
      for (const [i, l] of LADO.entries()) { const k = i ? 1 : -1, sd = X('sob_d' + l), sf = X('sob_f' + l), fe = X('palp' + l), b = c.bones['sobr' + l]; if (b) { poe(b, 0, clamp(.014 * (sd + sf) - .036 * Math.max(0, fe) - .012 * X('franze') - .034 * f.fech, -.04, .03), 0); gira(f.osso['sobr' + l], 0, 0, k * clamp(-sd * 11 + sf * 9 - X('triste' + l) * 5, -17, 17)); }
        if (w) { const ri = clamp(X('sorri' + l) * .9 + X('palpi' + l) * .3, 0, 1); w['fecha' + l] = clamp(Math.max(f.fech, Math.max(0, fe) * .75), 0, 1); w['abre' + l] = clamp(-fe * 1.1 + .12 * f.som * s[0] + .08 * f.imp + .04 * Math.sin(t * 9), -.2, 1.1) * (1 - f.fech); w['riso' + l] = ri; w['triste' + l] = clamp(X('triste' + l) * .8 + Math.max(0, sd) * .45, 0, 1); w['raiva' + l] = clamp(-sd + X('franze') * .3, 0, 1); } }
      if (w) { const [yaw, p] = f.mira(c.bones.bocal ?? c.bones.head, J.cam.position, 0, f.k.lim); w.olhaX = clamp(yaw / 20, -1, 1); w.olhaY = clamp(-p / 24, -.6, .8); }
    }
  };

  /* Bichos e encapuzados: queixo próprio, beiço que sobe, couro que enruga, orelha que deita, pano que sopra, brasa que treme. O clipe continua mandando; isto só soma. */
  MONTA.fera = {
    liga(f) { const k = f.k; f.osso.boca = k.queixo && f.c.bones[k.queixo[0]] ? f.c.add[k.queixo[0]] ??= Q() : null; for (const l of LADO) for (const n of ['orelha', 'ear']) if (f.c.bones[n + l] && k.orelha?.[0]) f.osso['ore' + l] = f.c.add[n + l] ??= Q(); f.osso.tromba = k.tromba && f.c.bones.snout ? f.c.add.snout ??= Q() : null; const u = f.c.mat?.uniforms?.uGlow; f.luz = u ? [u, u.value] : null; },
    silaba(f, k) { f.nariz = k; },
    poe(f, dt) {
      const { s, x, k, osso, c } = f, w = f.pele?.w, X = n => x[IX[n]], t = f.t, vivo = f.dono.vivo, cansa = f.dono.k ? 1 - f.dono.vida / f.dono.vidaMax : 0; f.nariz = suave(f.nariz ?? 0, 0, 9, dt); f.folego = (f.folego ?? 0) + dt * (k.sopro?.[0] ?? 1.7) * (1 + .9 * cansa + (f.lq === 'aberto' ? 1.2 : f.lq === 'mira' ? .4 : 0)) * (vivo ? 1 : 0); const ar = Math.sin(f.folego * PI);
      if (osso.boca) gira(osso.boca, clamp(s[0] * k.queixo[1] - s[3] * 3 + X('abre') * 10 + (f.golpe ?? 0) * k.queixo[2] + .7 * ar, -3, 30));
      if (w) {
        const no = Math.max(X('nojo.R'), X('nojo.L')), fr = X('franze'); w.franze = fr + Math.max(0, -X('sob_d.R')) * .5; w.ruga = clamp(no * .9 + fr * .25 + .3 * f.nariz, 0, 1.3); w.narina = X('narina') * (.6 + .4 * Math.sin(t * 16)) + .3 * Math.max(0, ar) + .5 * f.nariz + .4 * (f.golpe ?? 0); w.largo = s[2] + X('largo'); w.bico = s[1]; w.lab_i = s[5] + X('lab_i') + .5 * no; w.bochecha = X('bochecha') + .35 * s[3] * f.som + .10 * ar; w.sopro = (k.sopro?.[1] ?? 0) * ar + (f.lq === 'mira' ? -.6 : f.lq === 'solta' || f.lq === 'dor' ? 1.1 : 0) * (vivo ? 1 : 0) - (vivo ? 0 : .5);
        for (const l of LADO) { w['sorri' + l] = X('sorri' + l); w['triste' + l] = X('triste' + l); w['nojo' + l] = X('nojo' + l) + .35 * f.nariz + .06 * ar; w['sob_d' + l] = X('sob_d' + l); w['sob_f' + l] = X('sob_f' + l); const q = X('palp' + l); w['fecha' + l] = clamp(Math.max(f.fech, q), 0, 1); w['abre' + l] = clamp(-q, 0, 1); }
      }
      const fr = k.frente, rep = fr ? Math.atan2(fr[0], fr[1]) / G : 0, dobra = (q, a, lado, y = 0) => fr ? q.setFromEuler(eu.set(0, y * G, 0)).multiply(qc.setFromAxisAngle(va.set(fr[1], 0, -lado * fr[0]).normalize(), a * G)) : gira(q, a, y);
      for (const [i, l] of LADO.entries()) {
        const lado = i ? 1 : -1, e = c.bones['olho' + l]; if (e && osso['olho' + l]) { const [yaw, p] = f.mira(e, J.cam.position, lado * rep, k.lim); dobra(osso['olho' + l], p, lado, yaw + (f.lq === 'aberto' ? lado * -9 : 0)); }
        if (osso['palp' + l]) { const q = clamp(X('palp' + l), -1.2, 1); dobra(osso['palp' + l], lerp(q < 0 ? q * k.abreP : q * k.fecha, k.fecha, f.fech), lado); } if (osso['palpi' + l]) gira(osso['palpi' + l], -clamp(X('palpi' + l), 0, 1.1) * 24 - f.fech * 8);
        if (osso['ore' + l]) { const o = X('orelha'), tq = Math.max(0, Math.sin(t * (1.3 + i * .37) + i * 2) - .93) * 14; gira(osso['ore' + l], (o < 0 ? -o * k.orelha[0] : -o * k.orelha[1]) + Math.sin(t * 34) * tq * 10 * (vivo ? 1 : 0)); }
      }
      if (osso.tromba) gira(osso.tromba, -k.tromba * clamp(Math.max(X('nojo.R'), X('nojo.L')) + .5 * X('narina') * Math.sin(t * 14), -.4, 1.2));
      if (f.luz && k.brilho) f.luz[0].value = f.luz[1] * (vivo ? 1 + k.brilho * (.5 * Math.sin(t * 7.3) * Math.sin(t * 3.1) + (f.lq === 'mira' ? .9 : 0) + (f.lq === 'dor' ? -1.5 : 0)) : Math.max(.12, 1 - (f.apaga = (f.apaga ?? 0) + dt * .7)));
    }
  };
  for (const n of ['barao', 'montaria', 'monteiro', 'sabujo', 'besteiro', 'batedor']) MONTA[n] = MONTA.fera;

  /* ------------------------------------------------------------ ligação com o jogo */
  const liga = (c, nome, dono) => c.rosto ?? (c.d.morfos || MONTA[nome] ? new Rosto(c, nome, dono) : null), de = d => (d?.c ?? d)?.rosto ?? null;
  const diz = (d, texto, o = {}) => { const r = de(d); if (!r || !texto) return null; r.diz(texto, { tudo: true, ...o }); return r; };
  { const f = J.cria; J.cria = (tipo, o) => { const e = f(tipo, o); if (e?.c) { const n = e.k.malha ?? tipo; if (JEITO[n]) liga(e.c, n, e); } return e; }; }
  /* quem está falando na legenda da luta é quem tem fala: o Barão e o Chaleira. No treino, as notas de elogio são do duque. */
  J.on('pronto', () => {
    const leg = UI.legenda, no = UI.nota, perto = l => l.filter(q => q.c?.rosto).sort((a, b) => a.c.rosto.d - b.c.rosto.d)[0]; UI.legenda = (t, s) => { leg(t, s); if (t && !/^\(/.test(t)) { const e = perto(J.inimigos.filter(q => q.tipo === 'barao' || q.tipo === 'chaleira')); if (e) diz(e, t); } };
    if (no) UI.nota = t => { no(t); const p = HIST.TREINO?.find(q => q.elogio === t || q.deNovo?.includes(t)); if (p) { const n = J.npcs.find(q => q.malha === 'duque'); if (n) diz(n, t); } };
  });
  /* garfo passando perto da cara: susto, cada um do seu jeito */
  J.on('golpe', g => { for (const n of J.npcs) { const r = n.c?.rosto; if (!r || r.longe) continue; const dx = n.c.root.position.x - P.x, dz = n.c.root.position.z - P.z, d = Math.hypot(dx, dz); if (d < 3.6 && Math.abs(J.angd(Math.atan2(-dx, -dz), P.yaw)) < 1.1) J.depois(.12, () => r.susto(clamp(1.5 - d * .3, .4, 1.1) * (g?.leve ? .85 : 1.2))); } });
  return { liga, diz, de, cara: (d, e, s) => de(d)?.cara(e, s), boca: BOCA, cps: d => { const k = de(d)?.k ?? JEITO.padrao; return 13.5 * lerp(k.ritmo[0], k.ritmo[1], .75); }, le, CARAS: Object.keys(CARAS), JEITO, Rosto, MONTA, IX, CF };
})();
