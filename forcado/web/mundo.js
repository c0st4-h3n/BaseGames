/* O mundo aberto: cria o terreno em pedaços à frente do jogador, apaga o que ficou para trás e emenda nele as áreas feitas no Blender, sem tela de carregamento.
   As contas do terreno estão em mapa.js. Aqui ficam malhas, plantas, colisão, lugares, encontros, água, horizonte e clima.
   Coordenadas: o jogo inteiro trabalha nas coordenadas da área ativa (J.z). O grupo "raiz" guarda o mundo e é deslocado para a área ativa ficar no zero. Quando outra área passa a ser a mais próxima, tudo que é móvel pula junto (J.assume) e ninguém vê. */
'use strict';
const MUNDO = (() => {
  const { T, clamp, lerp, sm, R, PI } = J, M = MAPA, S = M.SITIOS, AGUA = M.AGUA, LADO = 24, U = ENG.U, V3 = ENG.V3;
  const raiz = new T.Group(), chaoG = new T.Group(), off = { x: 0, y: 0, z: 0 }; raiz.name = 'mundo'; raiz.visible = false; raiz.add(chaoG); J.cena.add(raiz);
  const W = { x: 0, z: 0, y: 0 };                         // jogador no mundo
  let ligado = false, pecas = {}, base = null, ORC = 3.2;           // ORC: milissegundos por quadro para criar terreno
  const agora = () => performance.now(), noMundo = (x, z) => ({ x: x + off.x, z: z + off.z }), doMundo = (x, z) => ({ x: x - off.x, z: z - off.z });
  /* espera a vez: devolve o controle ao jogo quando o quadro já gastou a sua parte */
  let gasto = 0; const respira = async () => { if (J.modo === 'carrega' || J.manual) return; if (agora() - gasto > 5) { await new Promise(q => requestAnimationFrame(q)); gasto = agora(); } };

  /* ------------------------------------------------------------ malhas em base64 ou listas (mesmo formato das zonas) */
  const TIPOS = { p: Int16Array, uv: Int16Array, i: Uint16Array, n: Int8Array, c: Uint8Array, g: Int8Array }, abre = g => { const o = {}; for (const k in g) { const v = g[k]; if (typeof v !== 'string') { o[k] = v; continue; } const b = atob(v), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); o[k] = new TIPOS[k](u.buffer); } return o; };
  const geo = g => ENG.geomW(abre(g));

  /* ------------------------------------------------------------ chão: um material só, com cinco texturas misturadas por vértice */
  let matChao = null; async function fazChao() { const [c, t, r, m, p] = await Promise.all(['t_calcada.jpg', 't_terra.jpg', 't_cou_trilha.jpg', 't_cou_mata.jpg', 't_pedra.jpg'].map(n => J.textura(n))); matChao = ENG.chaoMat({ c, t, r, m, p }); }
  /* três níveis: células de 1, 2 e 4 m. Uma saia em volta esconde a emenda entre níveis diferentes */
  const NIV = [24, 12, 6], indices = NIV.map(n => { const L = n + 3, l = []; for (let j = 0; j < L - 1; j++) for (let i = 0; i < L - 1; i++) { const a = j * L + i, b = a + 1, c = a + L, d = c + 1; (i + j) % 2 ? l.push(a, c, b, b, c, d) : l.push(a, c, d, a, d, b); } return new T.BufferAttribute(new Uint16Array(l), 1); });
  const oC = {}, gH = new Float32Array(29 * 29);
  function malhaChao(q, niv) {
    const n = NIV[niv], e = LADO / n, L = n + 3, K = n + 5, x0 = q.x, z0 = q.z, mx = new Uint8Array(L * L * 4), tin = new Uint8Array(L * L * 4), pos = new Float32Array(L * L * 3), nor = new Int8Array(L * L * 4), uv = new Float32Array(L * L * 2); let mn = 1e9, mxH = -1e9;
    /* alturas com uma volta a mais, para as normais baterem com as do vizinho */
    for (let j = 0; j < K; j++) for (let i = 0; i < K; i++) { const dentro = i > 0 && j > 0 && i < K - 1 && j < K - 1, a = clamp(i - 2, -1, n + 1), b = clamp(j - 2, -1, n + 1); const x = x0 + a * e, z = z0 + b * e; M.chao(x, z, oC); gH[j * K + i] = oC.h; if (dentro) { const k = (j - 1) * L + i - 1; mx[k * 4] = oC.t * 255; mx[k * 4 + 1] = oC.urb * 255; mx[k * 4 + 2] = oC.rocha * 255; mx[k * 4 + 3] = oC.a * 255; tin[k * 4] = clamp(oC.r * 128, 0, 255); tin[k * 4 + 1] = clamp(oC.g * 128, 0, 255); tin[k * 4 + 2] = clamp(oC.b * 128, 0, 255); tin[k * 4 + 3] = 255; } }
    for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) {
      const k = j * L + i, saia = i === 0 || j === 0 || i === L - 1 || j === L - 1, a = clamp(i - 1, 0, n), b = clamp(j - 1, 0, n), g = (b + 2) * K + a + 2, h = gH[g], dx = (gH[g + 1] - gH[g - 1]) / (2 * e), dz = (gH[g + K] - gH[g - K]) / (2 * e), l = 1 / Math.sqrt(dx * dx + dz * dz + 1);
      if (saia) { const s = (b + 1) * L + a + 1; for (let c = 0; c < 4; c++) { mx[k * 4 + c] = mx[s * 4 + c]; tin[k * 4 + c] = tin[s * 4 + c]; } } else { if (h < mn) mn = h; if (h > mxH) mxH = h; }
      pos[k * 3] = a * e; pos[k * 3 + 1] = h - (saia ? .5 + e * .45 : 0); pos[k * 3 + 2] = b * e; nor[k * 4] = -dx * l * 127; nor[k * 4 + 1] = l * 127; nor[k * 4 + 2] = -dz * l * 127; uv[k * 2] = ((x0 + a * e) * .22) % 600; uv[k * 2 + 1] = (-(z0 + b * e) * .22) % 600; if (!saia) { const inc = Math.sqrt(dx * dx + dz * dz); mx[k * 4 + 2] = clamp(sm(.42, .95, inc + (M.ruido((x0 + a * e) / 4, (z0 + b * e) / 4, 350) - .5) * .5) * (mx[k * 4 + 2] / 255) * 1.2 * (1 - mx[k * 4 + 1] / 255), 0, 1) * 255; }
    }
    if (!niv) { const A = q.alt = new Float32Array(25 * 25); for (let j = 0; j < 25; j++) for (let i = 0; i < 25; i++) A[j * 25 + i] = gH[(j + 2) * K + i + 2]; }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 4, true)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setAttribute('mx', new T.BufferAttribute(mx, 4, true)); g.setAttribute('tin', new T.BufferAttribute(tin, 4, true)); g.setIndex(indices[niv]); g.boundingSphere = new T.Sphere(V3(LADO / 2, (mn + mxH) / 2, LADO / 2), Math.hypot(LADO * .72, (mxH - mn) / 2 + 1));
    if (q.m) { q.m.geometry.dispose(); q.m.geometry = g; } else { q.m = new T.Mesh(g, matChao); q.m.position.set(x0, 0, z0); q.m.updateMatrix(); q.m.matrixAutoUpdate = false; chaoG.add(q.m); } q.niv = niv; q.mn = mn; q.mx = mxH;
  }

  /* ------------------------------------------------------------ plantas. Para cada terra: [peça, peso, escala mínima, máxima]. dens: chance por casa da malha de cada tipo */
  const PLANTAS = {
    campo: { arv: .10, mato: .34, erva: .62, pedra: .10, l: { arv: ['arv_campo1', 'arv_campo2', 'arv_campo3'], mato: ['cardo1', 'cardo2', 'capim1', 'capim2', 'capim3'], erva: ['trigo1', 'trigo2', 'trigo3', 'capim1', 'capim2'], pedra: ['pedra1', 'pedra2', 'pedra3', 'pedra4'] } },
    mata: { arv: .74, mato: .52, erva: .30, pedra: .14, l: { arv: ['arv_mata1', 'arv_mata2', 'arv_mata3', 'arv_mata4', 'arv_mata5'], mato: ['moita1', 'moita2', 'moita3', 'samambaia1', 'samambaia2', 'toco1', 'toco2', 'tronco1', 'tronco2'], erva: ['samambaia1', 'samambaia2', 'capim1', 'capim2'], pedra: ['pedra1', 'pedra2', 'pedra3', 'pedra4'] } },
    serra: { arv: .24, mato: .16, erva: .16, pedra: .44, l: { arv: ['pinho1', 'pinho2', 'pinho3', 'rocha1', 'rocha2', 'rocha3', 'rocha4', 'agulha1', 'agulha2'], mato: ['cascalho1', 'cascalho2', 'cardo1', 'cardo2'], erva: ['capim1', 'capim3'], pedra: ['pedra1', 'pedra2', 'pedra3', 'pedra4', 'cascalho1'] } },
    solar: { arv: .16, mato: .12, erva: .40, pedra: .05, l: { arv: ['alamo1', 'alamo2'], mato: ['cardo1', 'moita1'], erva: ['capim1', 'capim2', 'capim3'], pedra: ['pedra1', 'pedra2'] } },
    cinza: { arv: .26, mato: .28, erva: .06, pedra: .12, l: { arv: ['carvao1', 'carvao2', 'carvao3'], mato: ['cinza1', 'cinza2', 'cinza1', 'toco1', 'brasa1'], erva: ['capim3'], pedra: ['pedra1', 'pedra2', 'cinza2'] } },
    alagado: { arv: .20, mato: .30, erva: .46, pedra: .06, agua: true, l: { arv: ['afogada1', 'afogada2', 'afogada3'], mato: ['junco1', 'junco2', 'junco3', 'entulho1', 'entulho2'], erva: ['junco1', 'junco2', 'junco3', 'capim2'], pedra: ['pedra2', 'pedra4', 'entulho1'] } },
    brejo: { arv: .44, mato: .40, erva: .56, pedra: .05, agua: true, l: { arv: ['mangue1', 'mangue2', 'mangue3'], mato: ['taboa1', 'taboa2', 'junco1', 'fungo1', 'fungo2', 'moita2', 'tronco1'], erva: ['taboa1', 'taboa2', 'junco2', 'samambaia1'], pedra: ['pedra1', 'pedra3'] } }
  };
  const CLASSE = { arv: { cel: 6, s: [.82, 1.22], est: 1.6, incl: 1.1, afunda: .1 }, mato: { cel: 4, s: [.75, 1.3], est: .7, incl: 1.2, afunda: .04 }, pedra: { cel: 6, s: [.6, 1.5], est: .5, incl: 9, afunda: .08 }, erva: { cel: 1.7, s: [.75, 1.35], est: .15, incl: 1, afunda: .03 } };
  const m4 = new T.Matrix4(), qt = new T.Quaternion(), pv = V3(), ev = V3(), eu = new T.Euler(), oP = {};
  function poe(q, nome, x, y, z, giro, esc = 1, tomba = 0) {        // acrescenta uma instância ao pedaço, com colisão e luz
    const P = pecas[nome]; if (!P) return; qt.setFromEuler(eu.set(tomba * Math.cos(giro * 3), giro, tomba * Math.sin(giro * 3), 'YXZ')); m4.compose(pv.set(x, y, z), qt, ev.setScalar(esc)); const l = q.inst[nome] ??= []; const e = m4.elements; for (let i = 0; i < 16; i++) l.push(e[i]);
    solidos(q, P, x, y, z, giro, esc);
  }
  function solidos(q, P, x, y, z, giro, esc = 1) { const s = Math.sin(giro), c = Math.cos(giro), v = (a, b) => [x + (c * a + s * b) * esc, z + (-s * a + c * b) * esc]; for (const [a, b, r] of P.col ?? []) q.col.push([...v(a, b), r * esc]); for (const [a, b, d, e, w] of P.seg ?? []) q.seg.push([...v(a, b), ...v(d, e), w * esc]); for (const l of P.luz ?? []) { const [a, b] = v(l.p[0], l.p[2]); q.luz.push({ ...l, w: [a, y + l.p[1] * esc, b], p: [0, 0, 0] }); } }
  function altNoPedaco(q, x, z) { const A = q.alt, u = clamp(x - q.x, 0, 23.999), v = clamp(z - q.z, 0, 23.999), i = u | 0, j = v | 0, f = u - i, g = v - j, o = j * 25 + i; return (A[o] * (1 - f) + A[o + 1] * f) * (1 - g) + (A[o + 25] * (1 - f) + A[o + 26] * f) * g; }
  function planta(q, classe) {
    const C = CLASSE[classe], n = Math.floor(LADO / C.cel), erva = classe === 'erva', d = M.dado(q.i, q.j, erva ? 501 : classe === 'arv' ? 502 : classe === 'mato' ? 503 : 504); q.inst = erva ? q.ervas = {} : q.fixas;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const x = q.x + (i + .08 + d() * .84) * C.cel, z = q.z + (j + .08 + d() * .84) * C.cel, a = d(), b = d(), c = d(), g = d(), t = d(), o = M.chao(x, z, oP), p = o.p; let r = a, terra = null; for (const k of M.IDT) { r -= p[k]; if (r <= 0) { terra = k; break; } } if (!terra) terra = p.maior; const Q = PLANTAS[terra];
      /* clareiras e moitas: a densidade varia de lugar para lugar */
      const mancha = M.fbm(x / 34, z / 34, 2, 520), dens = Q[classe] * (erva || classe === 'mato' ? sm(.28, .62, mancha) * 1.35 : sm(.70, .42, mancha) * .55 + .55) + (o.e && o.w < .2 && o.e.tipo !== 'apagada' ? (erva ? .5 : classe === 'mato' ? .22 : 0) * sm(o.e.larg + 4.5, o.e.larg + 1, o.ed) : 0); if (b > dens) continue;      // mato na beirada: a estrada fica emoldurada
      if (o.w > .25 || o.e && o.ed < o.e.larg + C.est || erva && o.t > .25) continue; if (o.lugar && Math.hypot(x - o.lugar.x, z - o.lugar.z) < o.lugar.r + (erva ? -1.5 : C.est * .8)) continue; const h = q.alt && erva ? altNoPedaco(q, x, z) : o.h; if (h < AGUA - (Q.agua ? classe === 'arv' ? 1.1 : .5 : -.12)) continue;
      const l = Q.l[classe], nome = l[c * l.length | 0]; if (o.e && /^(tronco|toco|entulho)/.test(nome) && o.ed < o.e.larg + (nome[0] === 't' && nome[1] === 'o' ? 1.8 : 4)) continue; if (C.incl < 5) { const k = Math.hypot(M.altura(x + .7, z) - h, M.altura(x, z + .7) - h) / .7; if (k > C.incl) continue; } const grande = /^(rocha|agulha)/.test(nome); poe(q, nome, x, h - C.afunda, z, nome.startsWith('pinho') ? .6 + (g - .5) * .87 : g * 6.283, lerp(C.s[0], C.s[1], t * t * .4 + t * .6), grande ? 0 : classe === 'arv' ? .05 : .1);
    }
    q.inst = q.fixas;
  }

  /* ------------------------------------------------------------ peças postas uma vez só: cerca da Coutada, portais, marcos e lanternas das estradas, cercas de campo. Guardadas por pedaço */
  const postas = new Map(); const guarda = (nome, x, z, giro, esc, dy = 0) => { const k = Math.floor(x / LADO) + ',' + Math.floor(z / LADO); let l = postas.get(k); if (!l) postas.set(k, l = []); l.push([nome, x, z, giro, esc ?? 1, dy]); };
  const naPorta = (s, x, z, folga = 0) => { x -= s.x; z -= s.z; for (const [a, b, c, d, w] of s.portas ?? []) { const bx = c - a, bz = d - b, t = clamp(((x - a) * bx + (z - b) * bz) / (bx * bx + bz * bz), 0, 1); if (Math.hypot(x - a - bx * t, z - b - bz * t) < w + folga) return true; } return false; };
  function prepara() {
    for (const id in S) {                                  // paliçada em volta da Coutada, seguindo o contorno
      const s = S[id]; if (s.cerca !== 'palicada') continue; const c = s.casca; let resto = 0; for (let i = 0; i < c.length; i++) { const [ax, az] = c[i], [bx, bz] = c[(i + 1) % c.length], l = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(l / 2.92)); for (let k = 0; k < n; k++) { const t = (k + .5) / n, x = s.x + ax + (bx - ax) * t, z = s.z + az + (bz - az) * t; if (naPorta(s, x, z, 1.2)) continue; guarda('palicada' + (1 + (k * 7 + i) % 2), x, z, Math.atan2(-(bz - az), bx - ax), l / n / 2.92 > 1.25 ? 1.2 : 1); } }
      for (const [a, b, d, e] of s.portas) { const l = Math.hypot(d - a, e - b); let p = null; for (let k = 0; k < 40 && !p; k++) { const t = k / 40, x = a + (d - a) * t, z = b + (e - b) * t; if (!M.dentro(s, s.x + x, s.z + z)) p = [x, z]; } p ??= [d, e]; guarda('portico', s.x + p[0], s.z + p[1], Math.atan2((d - a) / l, (e - b) / l)); }
    }
    for (const e of M.ESTRADAS) {
      const d = M.dado(e.n, 7, 600); let prox = 14 + d() * 14, lado = d() < .5 ? 1 : -1, ande = 0, muro = null; for (let i = 1; i < e.n - 1; i++) {
        const dx = e.x[i + 1] - e.x[i - 1], dz = e.z[i + 1] - e.z[i - 1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, passo = Math.hypot(e.x[i] - e.x[i - 1], e.z[i] - e.z[i - 1]); ande += passo; const x = e.x[i], z = e.z[i], livre = (o, r) => { const px = x + nx * o * lado, pz = z + nz * o * lado, s = M.sitio(px, pz); if (s && s.w > .3) return null; const q = M.estrada(px, pz); if (q && q.d < q.e.larg + .35) return null; if (M.LUGARES.some(u => Math.hypot(u.x - px, u.z - pz) < u.r + 1)) return null; return [px, pz]; };
        if (e.tipo === 'talha' && ande > prox) { prox = ande + 34 + d() * 18; const p = livre(e.larg + .75); if (p) guarda(d() < .72 ? 'lanterna' : 'marco', p[0], p[1], Math.atan2(-nx * lado, -nz * lado) + (d() - .5) * .5); lado *= -1; }
        const t = M.terras(x, z, oP), terra = t.maior; if (e.tipo === 'talha' && (terra === 'campo' || terra === 'solar')) { muro ??= { n: 0, l: 1 }; if (muro.n <= 0 && d() < .10) muro = { n: 3 + d() * 6 | 0, l: d() < .5 ? 1 : -1, k: terra === 'solar' ? 'sebe' : d() < .5 ? 'cerca' : 'murinho' }; if (muro.n > 0) { muro.n--; const a = lado; lado = muro.l; const p = livre(e.larg + 1.7); lado = a; if (p) guarda(muro.k + (1 + (d() * 2 | 0)), p[0], p[1], Math.atan2(-dz / l, dx / l)); } }
        if (terra === 'solar' && e.id === 'solar' && i % 3 === 0) for (const k of [1, -1]) { const a = lado; lado = k; const p = livre(e.larg + 3.4); lado = a; if (p) guarda('alamo' + (1 + (d() * 2 | 0)), p[0], p[1], d() * 6.28, .95 + d() * .2); }
      }
    }
  }

  /* ------------------------------------------------------------ pedaços: nascem, mudam de nível e morrem */
  const pedacos = new Map(); let fila = [], raioV = 90, sujo = true; const chave = (i, j) => i * 100003 + j;
  function nasce(i, j) {
    const q = { i, j, x: i * LADO, z: j * LADO, niv: -1, fixas: {}, ervas: null, col: [], seg: [], luz: [], alt: null, m: null }; q.inst = q.fixas;
    for (const c of ['arv', 'mato', 'pedra']) planta(q, c); const l = postas.get(i + ',' + j); if (l) for (const [n, x, z, g, e, dy] of l) poe(q, n, x, M.altura(x, z) + dy, z, g, e);
    for (const L of M.lugares(q.x + LADO / 2, q.z + LADO / 2, LADO, [])) if (L.solto && Math.floor(L.x / LADO) === i && Math.floor(L.z / LADO) === j) poe(q, L.peca, L.x, M.alturaL(L), L.z, L.giro);
    return q;
  }
  function apaga(q) { if (q.m) { chaoG.remove(q.m); q.m.geometry.dispose(); } }
  const nivelDe = d => d < 34 ? 0 : d < 62 ? 1 : 2;
  function planeja() {                                     // o que falta criar, do mais perto para o mais longe
    raioV = Math.min(118, U.uFog.value.y + 16); const n = Math.ceil(raioV / LADO) + 1, ci = Math.floor(W.x / LADO), cj = Math.floor(W.z / LADO); fila = []; for (let i = ci - n; i <= ci + n; i++) for (let j = cj - n; j <= cj + n; j++) { const dx = Math.max(i * LADO - W.x, W.x - (i + 1) * LADO, 0), dz = Math.max(j * LADO - W.z, W.z - (j + 1) * LADO, 0), d = Math.hypot(dx, dz); if (d > raioV) continue; const q = pedacos.get(chave(i, j)), v = nivelDe(d); if (!q || v < q.niv || v > q.niv + (d > (q.niv ? 72 : 46) ? 0 : 1) || d < 30 && !q.ervas) fila.push([d - (q ? 0 : 6), i, j, v, d]); } fila.sort((a, b) => a[0] - b[0]);
    for (const [k, q] of pedacos) { const dx = Math.max(q.x - W.x, W.x - q.x - LADO, 0), dz = Math.max(q.z - W.z, W.z - q.z - LADO, 0); if (Math.hypot(dx, dz) > raioV + 22) { apaga(q); pedacos.delete(k); sujo = true; } }
  }
  function cria([, i, j, v, d]) { const k = chave(i, j); let q = pedacos.get(k); if (!q) pedacos.set(k, q = nasce(i, j)); if (q.niv !== v) malhaChao(q, v); if (d < 30 && !q.ervas && q.alt) planta(q, 'erva'); q.d = d; sujo = true; }
  function trabalha(tudo) { const t = agora(); while (fila.length && (tudo || agora() - t < ORC)) cria(fila.shift()); }
  const pedacoEm = (x, z) => pedacos.get(chave(Math.floor(x / LADO), Math.floor(z / LADO)));

  /* ------------------------------------------------------------ instâncias: uma malha por material de cada peça, refeita quando muda o que está à vista */
  const lotes = {}; async function fazLote(nome) { const P = pecas[nome], f = async g => { const l = []; for (const n in g) l.push({ g: geo(g[n]), mat: await J.fazMaterial(n), m: null, cap: 0 }); return l; }; P.a = await f(P.g); P.b = P.g1 ? await f(P.g1) : P.a; delete P.g; delete P.g1; }
  function enche(l, blocos, total) { for (const q of l) { if (!q.m || q.cap < total) { if (q.m) { raiz.remove(q.m); q.m.dispose(); } if (!total) continue; q.cap = Math.ceil(total * 1.5) + 4; q.m = new T.InstancedMesh(q.g, q.mat, q.cap); q.m.frustumCulled = false; q.m.matrixAutoUpdate = false; q.m.instanceMatrix.setUsage(T.DynamicDrawUsage); raiz.add(q.m); } q.m.visible = total > 0; q.m.count = total; const a = q.m.instanceMatrix.array; let o = 0; for (const b of blocos) { a.set(b, o); o += b.length; } q.m.instanceMatrix.clearUpdateRanges?.(); q.m.instanceMatrix.addUpdateRange?.(0, total * 16); q.m.instanceMatrix.needsUpdate = true; } }
  const fru = new T.Frustum(), pm = new T.Matrix4(), esf = new T.Sphere(); let marcaV = '';
  function mostra() {
    const c = J.cam, cx = c.position.x + off.x, cz = c.position.z + off.z; pm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); fru.setFromProjectionMatrix(pm); const fim = U.uFog.value.y + 4, l = []; let k = '';
    for (const [n, q] of pedacos) { if (!q.m) continue; const dx = Math.max(q.x - cx, cx - q.x - LADO, 0), dz = Math.max(q.z - cz, cz - q.z - LADO, 0), d = Math.hypot(dx, dz); esf.center.set(q.x + 12 - off.x, (q.mn + q.mx) / 2 + 4 - off.y, q.z + 12 - off.z); esf.radius = 19 + (q.mx - q.mn) / 2 + 4; const v = d < fim && fru.intersectsSphere(esf); q.m.visible = v; if (v) { l.push([d, q]); k += n + (d < 45 ? 'a' : 'b') + (d < 40 && q.ervas ? 'e' : '') + '.'; } }
    if (k === marcaV && !sujo) return; marcaV = k; l.sort((a, b) => a[0] - b[0]); const A = {}, B = {}; for (const [d, q] of l) { const alvo = d < 45 ? A : B; for (const n in q.fixas) (alvo[n] ??= []).push(q.fixas[n]); if (d < 40 && q.ervas) for (const n in q.ervas) (A[n] ??= []).push(q.ervas[n]); }
    const soma = b => b ? b.reduce((s, x) => s + x.length, 0) / 16 : 0; for (const n in pecas) { const P = pecas[n]; if (!P.a) continue; if (P.b === P.a) enche(P.a, [...(A[n] ?? []), ...(B[n] ?? [])], soma(A[n]) + soma(B[n])); else { enche(P.a, A[n] ?? [], soma(A[n])); enche(P.b, B[n] ?? [], soma(B[n])); } } if (sujo) acende(); sujo = false;
  }

  /* ------------------------------------------------------------ luzes e fogos do mundo (as da área ativa continuam com ela) */
  let luzes = [], fogos = null; function acende() {
    luzes = []; for (const q of pedacos.values()) for (const l of q.luz) if (Math.hypot(l.w[0] - W.x, l.w[2] - W.z) < 80) luzes.push(l); for (const l of locais.values()) for (const q of l.luz) luzes.push(q); for (const l of luzes) l.p = [l.w[0] - off.x, l.w[1] - off.y, l.w[2] - off.z];
    if (fogos) { J.cena.remove(fogos); fogos.geometry.dispose(); } fogos = J.fazChamas(luzes); J.cena.add(fogos); fogos.visible = ligado;
  }

  /* ------------------------------------------------------------ altura, colisão e vista (coordenadas da área ativa) */
  const gradeD = (x, z) => { const a = J.z.mundo.alt; if (x < a.x0 || z < a.z0 || x > a.x0 + a.n - 1 || z > a.z0 + a.m - 1) return 99; return J.gradeZ('d', x, z); };
  function alt(x, z) { const wx = x + off.x, wz = z + off.z, q = pedacoEm(wx, wz); let h = (q?.alt ? altNoPedaco(q, wx, wz) : M.altura(wx, wz)) - off.y; const d = gradeD(x, z); if (d < .9) h = lerp(J.gradeZ('h', x, z), h, sm(.1, .9, d)); return h; }
  const vizinhos = (wx, wz, r, f) => { const a = Math.floor((wx - r) / LADO), b = Math.floor((wx + r) / LADO), c = Math.floor((wz - r) / LADO), d = Math.floor((wz + r) / LADO); for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const q = pedacos.get(chave(i, j)); if (q && f(q)) return true; } for (const l of locais.values()) if (Math.hypot(l.q.x - wx, l.q.z - wz) < l.q.r + r + 14 && f(l)) return true; return false; };
  const pw = { x: 0, z: 0 }; function empurra(p, r) {
    let t = false; pw.x = p.x + off.x; pw.z = p.z + off.z; vizinhos(pw.x, pw.z, 5, q => { for (const c of q.col) if (Math.abs(c[0] - pw.x) < 6 && J.tocaCol(pw, r, c[0], c[1], c[2])) t = true; for (const s of q.seg) if (J.tocaSeg(pw, r, s[0], s[1], s[2], s[3], s[4])) t = true; });
    /* água funda e barranco em pé seguram: volta para o último ponto firme, escorregando pelo lado que der */
    const cerca = (x, z) => { if (p._fx === undefined) return false; for (const id in S) { const s = S[id]; if (!s.cerca || !s.bb || longeDe(s, x, z) > 2) continue; if (M.dentro(s, x, z) !== M.dentro(s, p._fx, p._fz) && !naPorta(s, x, z, .5)) return true; } return false; };      // muro e paliçada: só pelas portas
    const fundo = (x, z) => { if (cerca(x, z)) return true; const d = gradeD(x - off.x, z - off.z); if (d < 1.5) return false; const h = alt(x - off.x, z - off.z) + off.y; if (h < AGUA - .95) return true; if (p._fx === undefined) return false; const l = Math.hypot(x - p._fx, z - p._fz); if (l < .004 || l > 1.5) return false; return (h - (alt(p._fx - off.x, p._fz - off.z) + off.y)) / l > 1.35; };
    if (p._fx !== undefined && Math.hypot(p._fx - pw.x, p._fz - pw.z) > 3) p._fx = undefined; if (fundo(pw.x, pw.z)) { t = true; if (p._fx === undefined) { const e = 1.5; let m = -1e9, a = pw.x, b = pw.z; for (let k = 0; k < 8; k++) { const x = pw.x + Math.sin(k * PI / 4) * e, z = pw.z + Math.cos(k * PI / 4) * e, h = M.altura(x, z); if (h > m) { m = h; a = x; b = z; } } pw.x += (a - pw.x) * .12; pw.z += (b - pw.z) * .12; } else if (!fundo(pw.x, p._fz)) pw.z = p._fz; else if (!fundo(p._fx, pw.z)) pw.x = p._fx; else { pw.x = p._fx; pw.z = p._fz; } }
    if (!fundo(pw.x, pw.z) || p._fx === undefined && M.altura(pw.x, pw.z) > AGUA - .95) { p._fx = pw.x; p._fz = pw.z; } p.x = pw.x - off.x; p.z = pw.z - off.z; return t;
  }
  /* limite de quem está dentro de uma área cercada; vila e campo aberto não têm */
  function preso(x, z) { const s = S[J.z.id]; if (!s?.cerca) return false; const wx = x + off.x, wz = z + off.z; return M.dentro(s, wx, wz) && !naPorta(s, wx, wz); }
  function vista(x0, z0, x1, z1, cruza, bola) { const a = x0 + off.x, b = z0 + off.z, c = x1 + off.x, d = z1 + off.z, mx = (a + c) / 2, mz = (b + d) / 2, r = Math.hypot(c - a, d - b) / 2 + 1; let v = true; vizinhos(mx, mz, r, q => { for (const s of q.seg) if (cruza(a, b, c, d, s[0], s[1], s[2], s[3])) { v = false; return true; } for (const [x, z, k] of q.col) if (k > .3 && bola(a, b, c, d, x, z, k)) { v = false; return true; } }); return v; }

  /* ------------------------------------------------------------ áreas do Blender: carregadas quando se chega perto, recortadas em quadras, assentadas no terreno */
  const sitios = {}, QUADRA = 27, longeDe = (s, x, z) => { const c = s.bb; return Math.hypot(Math.max(c[0] - x, x - c[2], 0), Math.max(c[1] - z, z - c[3], 0)); };
  const nomesDe = d => new Set([...(d.personagens ?? []), ...(d.inimigos ?? []).map(q => J.tipos[q.tipo]?.malha ?? q.tipo), ...(d.npcs ?? []).map(q => q.malha ?? q.tipo)]);
  const temFora = {};
  function traz(id) {
    const z = sitios[id] ??= { id }; return z.vem ??= (async () => {
      const d = J.zonas[id], s = S[id], [m, , fora] = await Promise.all([ENG.json(d.arquivo + '.json'), Promise.all([...nomesDe(d)].map(n => J.carregaPersonagem(n).catch(e => console.warn('sem personagem ' + n + ': ' + e.message)))), s.cerca === 'palicada' ? null : ENG.tenta('m_fora_' + id + '.json')]); gasto = agora(); await respira();
      const grupo = new T.Group(), quadras = [], pecasZ = {}; grupo.position.set(s.x, s.y, s.z); for (const [n, [x, y, k]] of Object.entries({ ...m.pecas, ...fora?.pecas })) { const q = pecasZ[n] = new T.Group(); q.position.set(x, y, k); q.name = n; q.userData0 = { p: [x, y, k], f: [] }; grupo.add(q); }
      const partes = [...Object.entries(m.g).map(q => [...q, false]), ...Object.entries(fora?.g ?? {}).map(q => [...q, true])];
      for (const [n, g, deFora] of partes) {
        const [a, b] = n.split('|'); if (n === 'chao' || n === 'chao_cou' || n.startsWith('longe_')) continue; const G = geo(g), mat = await J.fazMaterial(b ?? a); if (b) { const q = new T.Mesh(G, mat); q.name = n; q.position.copy(pecasZ[a].position).negate(); pecasZ[a].add(q); pecasZ[a].userData0.f.push(q); quadras.push([q, pecasZ[a].position.x, pecasZ[a].position.z, 5]); await respira(); continue; }
        /* assenta: fora do miolo da área, tudo desce ou sobe junto com o terreno */
        const p = G.attributes.position.array, ix = G.index.array, some = new Uint8Array(p.length / 3); if (!deFora) for (let i = 0; i < p.length; i += 3) { const w = M.sitio(p[i] + s.x, p[i + 2] + s.z); if (!w || w.w < .12) { some[i / 3] = 1; continue; } const wh = w.h; if (w.w < .995 || w.d < 1 && M.estrada(p[i] + s.x, p[i + 2] + s.z)) p[i + 1] += M.altura(p[i] + s.x, p[i + 2] + s.z) - wh; if (i % 9000 === 0) await respira(); }
        const cel = new Map(); for (let i = 0; i < ix.length; i += 3) { if (some[ix[i]] || some[ix[i + 1]] || some[ix[i + 2]]) continue; const u = ix[i] * 3, v = ix[i + 1] * 3, w = ix[i + 2] * 3, k = Math.floor((p[u] + p[v] + p[w]) / 3 / QUADRA) * 1000 + Math.floor((p[u + 2] + p[v + 2] + p[w + 2]) / 3 / QUADRA); let c = cel.get(k); if (!c) cel.set(k, c = []); c.push(ix[i], ix[i + 1], ix[i + 2]); } await respira();
        for (const v of cel.values()) { const h = new T.BufferGeometry(); for (const at in G.attributes) h.setAttribute(at, G.attributes[at]); h.setIndex(v); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9; for (const i of v) { const x = p[i * 3], y = p[i * 3 + 1], k = p[i * 3 + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (k < z0) z0 = k; if (k > z1) z1 = k; } const c = V3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); h.boundingSphere = new T.Sphere(c, Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 2); const q = new T.Mesh(h, mat); q.name = n; q.matrixAutoUpdate = false; grupo.add(q); quadras.push([q, c.x, c.z, Math.hypot(x1 - x0, z1 - z0) / 2]); } await respira();
      }
      m.g = null; const cruza = (a, b, c, d, e, f, g, h) => { const r = (c - a) * (h - f) - (d - b) * (g - e); if (Math.abs(r) < 1e-9) return false; const u = ((e - a) * (h - f) - (f - b) * (g - e)) / r, v = ((e - a) * (d - b) - (f - b) * (c - a)) / r; return u >= 0 && u <= 1 && v >= 0 && v <= 1; }; m.seg = m.seg.filter(q => !(s.portas ?? []).some(p => cruza(p[0], p[1], p[2], p[3], q[0], q[1], q[2], q[3])));      // a parede que fechava a saída para a tela de carregamento não existe mais
      if (fora) { m.seg = [...m.seg, ...(fora.seg ?? [])]; m.col = [...m.col, ...(fora.col ?? [])]; } z.def = d; z.mundo = m; z.grupo = grupo; z.quadras = quadras; z.marcas = m.marcas ?? {}; z.pecas = pecasZ; z.filhos = new Set(grupo.children); z.mem = {}; z.aberto = true; z.luz0 = m.luz.map(l => l.k); z.pronto = true; raiz.add(grupo); J.emite('sitio', id); return z;
    })().catch(e => { z.vem = null; throw e; });
  }
  function solta(id) { const z = sitios[id]; if (!z?.pronto || J.z === z) return; raiz.remove(z.grupo); z.grupo.traverse(o => o.geometry?.dispose()); delete sitios[id]; }
  /* devolve as peças móveis e luzes ao estado de fábrica: a lógica da área roda do começo a cada chegada */
  function zera(z) { for (const c of [...z.grupo.children]) if (!z.filhos.has(c)) z.grupo.remove(c); for (const n in z.pecas) { const q = z.pecas[n], o = q.userData0; q.clear(); o.f.forEach(m => q.add(m)); q.position.set(...o.p); q.rotation.set(0, 0, 0, 'XYZ'); q.scale.set(1, 1, 1); q.visible = true; q.userData = {}; } z.mundo.luz.forEach((l, i) => { l.off = false; l.k = z.luz0[i]; }); z.mem = {}; }

  /* ------------------------------------------------------------ troca de área sem parar o jogo */
  function situa(z) { const s = S[z.id], d = { x: off.x - s.x, y: off.y - s.y, z: off.z - s.z }; off.x = s.x; off.y = s.y; off.z = s.z; raiz.position.set(-off.x, -off.y, -off.z); raiz.updateMatrixWorld(true); return d; }
  function ativa(id) {
    const z = sitios[id], ant = J.z; ant.def.sai?.(); J.emite('sai', ant.id); zera(z); const d = situa(z); J.assume(z, d.x, d.y, d.z); if (J.S.perdidos) { const p = J.S.perdidos, a = S[p.zona]; if (a) { p.x += a.x - off.x; p.z += a.z - off.z; p.zona = id; } } J.S.zona = id; acende(); J.povoa(); z.def.entra?.(); J.emite('entra', id); J.salva();
  }
  /* com o jogo já andando, baixa em segundo plano o que falta do mundo, um arquivo por vez */
  let adiantou = false; async function adianta() { if (adiantou || J.manual) return; adiantou = true; await new Promise(q => setTimeout(q, 2500)); for (const id in S) { if (!sitios[id]) { await ENG.adianta(J.zonas[id].arquivo + '.json'); if (S[id].cerca !== 'palicada') await ENG.adianta('m_fora_' + id + '.json'); } for (const n of nomesDe(J.zonas[id])) await J.carregaPersonagem(n).catch(() => { }); } for (const q of M.LUGARES) await ENG.adianta('m_' + q.peca + '.json'); }
  /* chegada por altar, morte ou começo de jogo: aqui a tela pode esperar */
  let gen = 0; async function chega(id, onde, aoChegar) {
    const g = ++gen, pronto = ligado && sitios[id]?.pronto, d = J.zonas[id]; J.modo = 'carrega'; if (!pronto) UI.carrega(d.nome ?? id, d.frase ?? ''); await liga(); const z = await traz(id); if (g !== gen) return; const ant = J.z; if (ant) { ant.def.sai?.(); J.emite('sai', ant.id); }
    limpaBichos(true); J.larga(); zera(z); situa(z); J.assume(z, 0, 0, 0, true); for (const l of locais.values()) refaz(l); raiz.visible = true; ligado = true; const P = J.P, de = Object.keys(z.marcas).find(m => m.startsWith('de_')), o = (typeof onde === 'string' ? J.marca(onde) : onde) ?? J.marca('inicio') ?? (de ? J.marca(de) : null) ?? { x: 0, z: 0, yaw: 0 };
    if (J.S.perdidos) { const p = J.S.perdidos, a = S[p.zona]; if (a) { p.x += a.x - off.x; p.z += a.z - off.z; p.zona = id; } } Object.assign(P, { x: o.x, z: o.z, yaw: o.yaw ?? 0, pitch: 0, vx: 0, vz: 0, _fx: undefined }); onde_(); climaJa = true; planeja(); trabalha(true); P.y = J.alt(o.x, o.z) + 1.52; J.cam.position.set(P.x, P.y, P.z); andaLocais(true); andaLinha(true); await Promise.all([...locais.values()].map(l => l.vem)); J.S.zona = id; acende();
    J.climaJa(); J.povoa(); d.entra?.(); J.modo = 'jogo'; UI.carrega(null); aoChegar?.(); J.emite('entra', id); dentroDe = null; pisa(); J.salva(); adianta();
  }
  function desliga() { gen++; J.paz = false; if (!ligado) return; limpaBichos(true); ligado = false; raiz.visible = false; if (fogos) fogos.visible = false; nevoas.forEach(s => { s.visible = false; }); for (const l of [...locais.values()]) tira(l); for (const q of pedacos.values()) apaga(q); pedacos.clear(); fila = []; for (const k in cast) cast[k].visible = false; }
  let prim = null; const liga = () => prim ??= (async () => {
    const [c, m, h] = await Promise.all([ENG.json('chao_sitios.json'), ENG.tenta('mundo.json'), ENG.tenta('horizonte.json'), fazChao()]); if (!M.pronto) M.usa(c); for (const id in S) { const s = S[id], c = s.casca, X = c.map(q => q[0]), Z = c.map(q => q[1]); s.bb = [s.x + Math.min(...X), s.z + Math.min(...Z), s.x + Math.max(...X), s.z + Math.max(...Z)]; }
    pecas = m?.pecas ?? {}; for (const n in pecas) await fazLote(n); prepara(); await fazHorizonte(h?.pecas ?? {}); await fazAgua();
  })().catch(e => { prim = null; throw e; });

  /* ------------------------------------------------------------ lugares com nome: modelo próprio, coisas para ler e pegar, altar */
  const locais = new Map(), COMPORTA = {}, def = (peca, o) => { COMPORTA[peca] = o; };
  function tira(l) { l.fora = true; if (!l.solto) COMPORTA[l.q.peca]?.sai?.(l); if (l.grupo) { raiz.remove(l.grupo); l.grupo.traverse(o => o.geometry?.dispose()); } l.alvos.forEach(J.semInteragivel); l.itens.forEach(i => { J.cena.remove(i.m); J.itens = J.itens.filter(q => q !== i); J.semInteragivel(i.alvo); }); locais.delete(l.q.id); sujo = true; }
  function poeLocal(q) {
    const l = { q, col: [], seg: [], luz: [], alvos: [], itens: [], mem: {}, marcas: {}, pecas: {} }, s = Math.sin(q.giro), c = Math.cos(q.giro), y0 = M.alturaL(q); locais.set(q.id, l); const noM = (x, z) => [q.x + c * x + s * z, q.z - s * x + c * z]; l.p = (x, z) => { const [a, b] = noM(x, z); return { x: a - off.x, z: b - off.z, y: J.alt(a - off.x, b - off.z) }; };
    l.vem = (async () => {
      const m = await ENG.tenta('m_' + q.peca + '.json'); if (!m || l.fora) return; gasto = agora(); const g = l.grupo = new T.Group(); g.position.set(q.x, y0, q.z); g.rotation.y = q.giro; l.marcas = m.marcas ?? {}; for (const [n, [x, y, z]] of Object.entries(m.pecas ?? {})) { const u = l.pecas[n] = new T.Group(); u.position.set(x, y, z); u.name = n; g.add(u); }
      for (const n in m.g) { const [a, b] = n.split('|'), u = new T.Mesh(geo(m.g[n]), await J.fazMaterial(b ?? a)); u.name = n; if (b) { u.position.copy(l.pecas[a].position).negate(); l.pecas[a].add(u); } else g.add(u); await respira(); if (l.fora) return; }
      solidos(l, m, q.x, y0, q.z, q.giro); raiz.add(g); g.updateMatrixWorld(true); sujo = true; COMPORTA[q.peca]?.entra?.(l); coisas(l);
    })().catch(e => console.warn('lugar ' + q.id + ': ' + e.message)); return l;
  }
  function coisas(l) {
    const q = l.q, em = n => { const m = l.marcas[n]; return m ? l.p(m[0], m[1]) : null; }, poeAlvo = o => { const a = J.interagivel({ mundo: true, ...o }); l.alvos.push(a); return a; };
    if (q.altar) { const a = em('altar') ?? l.p(0, 2); poeAlvo({ x: a.x, z: a.z, r: 2.4, texto: 'Descansar no altar', f: () => J.descansa({ id: 'm_' + q.id, nome: q.nome }) }); }
    const c = typeof CRONICA !== 'undefined' ? CRONICA.lugar?.(q.id) : null; (c?.ler ?? []).forEach((t, i) => { const a = em('ler' + (i + 1)); if (a) poeAlvo({ x: a.x, z: a.z, r: 2, texto: t.dica, f: () => CRONICA.abre(t, q) }); });
    if (c?.cera) { const a = em('cera'); if (a) poeAlvo({ x: a.x, z: a.z, r: 2, texto: c.cera.dica, f: () => CRONICA.abre(c.cera, q) }); }      // ninho do selo nos quatro portões
    for (let i = 1; l.marcas['item' + i]; i++) { const a = em('item' + i), id = q.id + i; if (J.S.pegos['mundo:' + id]) continue; const it = J.item({ mundo: true, reg: 'mundo', id, x: a.x, z: a.z, ...(i === 1 ? { lascas: 1, texto: 'Pegar a lasca', cor: [.6, 1, .7] } : i === 2 ? { cobres: 70, texto: 'Pegar os cobres' } : { cobres: 45, texto: 'Revistar' }) }); l.itens.push(it); }
  }
  /* lugar sem nome: o modelo já é instância do pedaço; aqui entram só o que se lê e o que se acha */
  function poeSolto(q) {
    const l = { q, col: [], seg: [], luz: [], alvos: [], itens: [], mem: {}, marcas: {}, pecas: {}, solto: true, vem: null }, s = Math.sin(q.giro), c = Math.cos(q.giro); locais.set(q.id, l); l.p = (x, z) => { const a = q.x + c * x + s * z - off.x, b = q.z - s * x + c * z - off.z; return { x: a, z: b, y: J.alt(a, b) }; };
    l.repoe = () => {
      const C = typeof CRONICA !== 'undefined' ? CRONICA.solto?.(q) : null, t = C?.ler?.[0]; if (t) { const a = l.p(0, 2.6); l.alvos.push(J.interagivel({ mundo: true, x: a.x, z: a.z, r: 2.3, texto: t.dica, f: () => CRONICA.abre(t, q) })); }
      const v = M.sorte(q.x | 0, q.z | 0, 901), longe = Math.max(Math.abs(q.x), Math.abs(q.z)) > M.LARG; if (v < .55 && !J.S.pegos['mundo:' + q.id]) { const a = l.p(-2.2, -1.6), lasca = v < .10 && !longe; l.itens.push(J.item({ mundo: true, reg: 'mundo', id: q.id, x: a.x, z: a.z, ...(lasca ? { lascas: 1, texto: 'Pegar a lasca', cor: [.6, 1, .7] } : { cobres: 12 + Math.round(60 * v + 30 * M.perigo(q.x, q.z)), texto: 'Revistar' }) })); }
    }; l.repoe(); return l;
  }
  const refaz = l => { l.alvos = []; l.itens = []; l.repoe ? l.repoe() : l.grupo && coisas(l); };
  let ultT = null, ultL = null; const listaS = []; function andaLocais(ja) {
    for (const q of M.lugares(W.x, W.z, 60, listaS)) if (q.solto && !locais.has(q.id)) poeSolto(q); for (const l of [...locais.values()]) if (l.solto && Math.hypot(l.q.x - W.x, l.q.z - W.z) > 85) tira(l);
    for (const q of M.LUGARES) { const d = Math.hypot(q.x - W.x, q.z - W.z), l = locais.get(q.id); if (!l && d < 150) poeLocal(q); else if (l && d > 190) tira(l); }
    let perto = null, m = 1e9; for (const q of M.lugares(W.x, W.z, 40, [])) { const d = Math.hypot(q.x - W.x, q.z - W.z) - q.r; if (d < m) { m = d; perto = q; } } const L = m < 3 ? perto : null; if (L && L.id !== ultL) { ultL = L.id; J.emite('lugar', L); } else if (m > 14) ultL = null;
    const t = M.terras(W.x, W.z, {}).maior; if (t !== ultT) { ultT = t; J.emite('terra', t); }
  }

  /* ------------------------------------------------------------ encontros: caçadores do Barão soltos na mata e nos campos. Um por casa de 62 m, às vezes. Nascem fora da vista */
  const QE = 62, BANDOS = { campo: [['batedor'], ['batedor', 'sabujo'], ['sabujo'], ['batedor', 'batedor']], mata: [['batedor', 'sabujo'], ['besteiro', 'batedor'], ['sabujo', 'sabujo'], ['monteiro'], ['batedor', 'batedor', 'besteiro']], serra: [['besteiro'], ['besteiro', 'sabujo'], ['batedor', 'besteiro'], ['monteiro']], solar: [['batedor', 'besteiro'], ['sabujo', 'sabujo'], ['monteiro', 'sabujo']], cinza: [['sabujo'], ['sabujo', 'sabujo'], ['sabujo', 'sabujo', 'sabujo']], alagado: [['batedor'], ['besteiro', 'batedor'], ['sabujo']], brejo: [['sabujo'], ['batedor', 'sabujo'], ['besteiro']] };
  const bandos = new Map(); function bandoDe(i, j) {
    const d = M.dado(i, j, 700), x = (i + .15 + d() * .7) * QE, z = (j + .15 + d() * .7) * QE, v = d(), qual = d(), giro = d() * 6.28, L = Math.hypot(x, z); if (L < 115 || v > .40 + .25 * M.perigo(x, z)) return null; for (const id in S) if (S[id].bb && longeDe(S[id], x, z) < 26) return null; if (M.LUGARES.some(q => q.altar && Math.hypot(q.x - x, q.z - z) < 30)) return null; if (Math.hypot(x - 150, z + 100) < 75 && !J.S.flags.falou_dita) return null;      // quem acabou de sair do canil chega inteiro à vila
    const o = M.chao(x, z, {}); if (o.h < AGUA + .1 || o.lugar && !o.lugar.solto) return null; const l = BANDOS[o.p.maior]; return { id: i + '_' + j, x, z, giro, l: l[qual * l.length | 0], f: M.perigo(x, z) };
  }
  const CARTA_B = {}; let caca = false; async function trazBichos() { for (const n of ['batedor', 'sabujo', 'besteiro', 'monteiro']) { await J.carregaPersonagem(J.tipos[n]?.malha ?? n).catch(() => { }); } caca = true; }
  function limpaBichos(tudo) { for (const b of bandos.values()) if (b) for (const e of b.e) { if (e.vivo || tudo) { e.remove(); J.inimigos = J.inimigos.filter(q => q !== e); } } bandos.clear(); }
  function andaBichos() {
    if (!caca || J.modo !== 'jogo') return; const vai = U.uFog.value.y + 14, n = Math.ceil(vai / QE), ci = Math.floor(W.x / QE), cj = Math.floor(W.z / QE), mortos = J.S.mortos.mundo ??= {}; for (let i = ci - n; i <= ci + n; i++) for (let j = cj - n; j <= cj + n; j++) { const k = i + '_' + j; if (bandos.has(k)) continue; const b = CARTA_B[k] !== undefined ? CARTA_B[k] : CARTA_B[k] = bandoDe(i, j); if (!b) continue; const d = Math.hypot(b.x - W.x, b.z - W.z); if (d > vai || d < 40) continue;
        const e = []; b.l.forEach((t, u) => { const id = k + '_' + u; if (mortos[id]) return; const a = b.giro + u * 2.1, x = b.x + Math.sin(a) * (u ? 2.6 : 0) - off.x, z = b.z + Math.cos(a) * (u ? 2.6 : 0) - off.z, q = J.cria(t, { mundo: true, reg: 'mundo', id, x, z, yaw: b.giro, vidaMul: 1 + .45 * b.f, cobresMul: 1.2 + .9 * b.f, rota: u ? null : [[x, z], [x + Math.sin(b.giro) * 9, z + Math.cos(b.giro) * 9], [x + Math.sin(b.giro + 1.6) * 8, z + Math.cos(b.giro + 1.6) * 8]] }); if (q) e.push(q); }); bandos.set(k, { ...b, e }); }
    for (const [k, b] of bandos) if (Math.hypot(b.x - W.x, b.z - W.z) > vai + 30 && !b.e.some(e => e.vivo && e.est !== 'dorme' && e.d < 60)) { for (const e of b.e) if (!e.fora) { e.remove(); J.inimigos = J.inimigos.filter(q => q !== e); } bandos.delete(k); }
  }
  J.on('descansa', () => { if (ligado) limpaBichos(true); });

  /* ------------------------------------------------------------ água parada: um plano só, na altura do brejo e da enchente */
  let lago = null; async function fazAgua() { const t = await J.textura('t_cou_agua.jpg'); lago = new T.Mesh(new T.PlaneGeometry(260, 260, 1, 1).rotateX(-PI / 2), ENG.aguaMat(t)); lago.position.y = AGUA; lago.frustumCulled = false; lago.renderOrder = 2; raiz.add(lago); }
  /* ------------------------------------------------------------ horizonte: os castelos das casas, sempre na direção certa. Longe, ficam menores e mais perto do que são */
  const cast = {}, LUG = { solar: ['solar', 92], coruja: ['coruja', 96], sapo: ['sapo', 90], lampreia: ['lampreia', 96] }; async function fazHorizonte(p) { for (const n in p) { const g = cast[n] = new T.Group(); for (const m in p[n].g) { const q = new T.Mesh(geo(p[n].g[m]), await J.fazMaterial(m)); q.frustumCulled = false; g.add(q); } if (n === 'pavilhao') g.userData = { x: S.pavilhao.x, z: S.pavilhao.z - 88, y: S.pavilhao.y + 4 }; else { const q = M.LUGARES.find(l => l.id === n), d = LUG[n]?.[1] ?? 90; g.userData = { x: q.x - Math.sin(q.giro) * d, z: q.z - Math.cos(q.giro) * d, y: Math.max(AGUA, M.alturaL(q)) }; } raiz.add(g); } }
  function andaHorizonte() { const c = J.cam.position, cx = c.x + off.x, cy = c.y + off.y, cz = c.z + off.z; for (const n in cast) { const g = cast[n], u = g.userData, dx = u.x - cx, dz = u.z - cz, D = Math.hypot(dx, dz), v = Math.min(D, 190), k = D > 190 ? Math.max(.36, (190 / D) ** .62) : 1; g.visible = true; g.position.set(cx + dx / D * v, cy - 1.5 + (u.y - cy + 1.5) * v / D - (D > 190 ? 2 : 0), cz + dz / D * v); g.scale.setScalar(k); g.rotation.y = Math.atan2(-dx, -dz); } }

  /* linha do horizonte: o perfil de verdade do terreno além da névoa, em duas camadas, recalculado aos poucos conforme se anda. Mata aparece serrilhada, serra em ponta */
  const NH = 288, CAMADAS = [{ r: 152, d: [128, 160, 200], e: 1.15, k: .92 }, { r: 205, d: [270, 350, 450, 560], e: 1.7, k: 1.22 }], linha = []; let lin = 0; const oH = {};
  function fazLinha() { for (const c of CAMADAS) { const g = new T.BufferGeometry(), p = new Float32Array((NH + 1) * 6), ix = []; for (let i = 0; i < NH; i++) { const a = i * 2, b = a + 2; ix.push(a, b, a + 1, a + 1, b, b + 1); } g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setIndex(ix); const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { ...U, k: { value: c.k } }, vertexShader: 'varying vec3 w; varying float t; void main(){ vec4 q=modelMatrix*vec4(position,1.); w=q.xyz; t=mod(float(gl_VertexID),2.); gl_Position=projectionMatrix*viewMatrix*q; }', fragmentShader: 'uniform vec3 uFogC,uFogC2,uFogDir; uniform float k; varying vec3 w; varying float t; void main(){ float m=dot(normalize(w-cameraPosition),uFogDir)*.5+.5; vec3 c=mix(uFogC,uFogC2,m*m); gl_FragColor=vec4(c*mix(1.,k,smoothstep(.55,1.,t)),1.); }' })); m.frustumCulled = false; m.renderOrder = -5; linha.push({ ...c, m, p }); raiz.add(m); } }
  function coluna(i) { const a = i / NH * 2 * PI, s = Math.sin(a), q = Math.cos(a); for (const l of linha) { let m = -.02; for (const d of l.d) { const x = W.x + s * d, z = W.z + q * d, p = M.terras(x, z, oH); let h = Math.max(AGUA, M.crua(x, z, p)); h += (p.mata + p.brejo * .7) * (5 + 6 * M.ruido(x / 5, z / 5, 800)) + p.serra * 4 * M.ruido(x / 14, z / 14, 801); const v = (h * l.e - W.y) / d; if (v > m) m = v; } for (const j of i ? [i] : [0, NH]) { l.p.set([s * l.r, -24, q * l.r, s * l.r, m * l.r, q * l.r], j * 6); } } }
  function andaLinha(tudo) { if (!linha.length) fazLinha(); const n = tudo ? NH : 7; for (let k = 0; k < n; k++) coluna(lin = (lin + 1) % NH); for (const l of linha) { l.m.geometry.attributes.position.needsUpdate = true; l.m.position.set(W.x, W.y, W.z); } }

  /* ------------------------------------------------------------ clima de cada terra (mesmas cores das zonas) e névoa baixa que acompanha */
  const CL = { campo: { fog: [.16, .13, .33], fog2: [.20, .155, .46], perto: 9, longe: 96, lua: [.76, .60, 1.32], amb: [.17, .17, .35], chao: [.03, .12, .09], ceu: [.80, .88, .94] }, mata: { fog: [.12, .135, .32], fog2: [.165, .16, .46], perto: 6, longe: 70, lua: [.62, .50, 1.14], amb: [.125, .135, .27], chao: [.02, .13, .09], ceu: [.92, .98, 1] }, serra: { fog: [.17, .155, .40], fog2: [.22, .19, .55], perto: 10, longe: 104, lua: [.84, .70, 1.46], amb: [.17, .18, .40], chao: [.03, .10, .10], ceu: [.92, .94, 1.04] }, solar: { fog: [.185, .125, .32], fog2: [.24, .155, .44], perto: 8, longe: 92, lua: [.82, .60, 1.28], amb: [.175, .155, .33], chao: [.04, .10, .07], ceu: [.92, .86, .96] }, cinza: { fog: [.165, .10, .20], fog2: [.23, .13, .27], perto: 5, longe: 72, lua: [.62, .42, .84], amb: [.16, .125, .21], chao: [.07, .06, .04], ceu: [.92, .74, .78] }, alagado: { fog: [.11, .15, .33], fog2: [.15, .18, .47], perto: 8, longe: 92, lua: [.66, .64, 1.36], amb: [.135, .165, .35], chao: [.02, .13, .13], ceu: [.80, .94, 1.04] }, brejo: { fog: [.08, .155, .23], fog2: [.125, .165, .34], perto: 4, longe: 66, lua: [.52, .52, .98], amb: [.11, .155, .24], chao: [.02, .17, .10], ceu: [.78, .98, .92] } };
  const pC = {}, saiC = {}; let climaJa = false; function clima() { const p = M.terras(W.x, W.z, pC); for (const k of ['fog', 'fog2', 'ceu', 'lua', 'amb', 'chao']) { const v = saiC[k] ??= [0, 0, 0]; v[0] = v[1] = v[2] = 0; for (const n of M.IDT) { const w = p[n]; if (w < .003) continue; const c = CL[n][k]; v[0] += c[0] * w; v[1] += c[1] * w; v[2] += c[2] * w; } } saiC.perto = saiC.longe = 0; for (const n of M.IDT) { saiC.perto += CL[n].perto * p[n]; saiC.longe += CL[n].longe * p[n]; } const s = M.sitio(W.x, W.z); saiC.w = s ? Math.max(s.w, 0) : 0; return saiC; }
  const nevoas = []; function andaNevoa(dt) { if (!nevoas.length) for (let i = 0; i < 16; i++) { const s = new T.Sprite(new T.SpriteMaterial({ map: J.texFumo, color: new T.Color(.24, .20, .54), transparent: true, opacity: 0, depthWrite: false, fog: false })), k = R(7, 13); s.scale.set(k, k * .4, 1); s.userData = { x: 1e9, z: 0, f: R(6.3), o: R(.12, .26) }; J.cena.add(s); nevoas.push(s); }
    const p = pC, um = .35 + .65 * Math.min(1, (p.brejo ?? 0) + (p.alagado ?? 0) + (p.mata ?? 0) * .6), w = saiC.w ?? 0, c = J.cam.position; for (const s of nevoas) { const u = s.userData; if (Math.hypot(u.x - W.x, u.z - W.z) > 46) { const a = R(2 * PI), d = u.x > 1e8 ? R(8, 44) : R(34, 45); u.x = W.x + Math.cos(a) * d; u.z = W.z + Math.sin(a) * d; u.y = Math.max(AGUA, M.altura(u.x, u.z)) + .75; } s.visible = true; s.position.set(u.x - off.x + Math.sin(J.t * .08 + u.f) * 3, u.y - off.y, u.z - off.z + Math.cos(J.t * .07 + u.f) * 3); const l = s.position.distanceTo(c); s.material.opacity = u.o * um * (1 - w) * sm(3, 9, l) * sm(46, 30, l); s.material.color.setRGB(U.uFogC2.value.x * 1.25, U.uFogC2.value.y * 1.25, U.uFogC2.value.z * 1.25); } }

  /* ------------------------------------------------------------ quadro */
  let tT = 0, tL = 0, tS = 0, dentroDe = null, ux = 1e9, uz = 1e9; const onde_ = () => { W.x = J.P.x + off.x; W.z = J.P.z + off.z; W.y = J.P.y + off.y; };
  function pisa() { const s = M.sitio(W.x, W.z), id = s && s.w > .9 ? s.id : null; if (id && id !== dentroDe) { dentroDe = id; J.emite('pisa', id); } else if (!id) dentroDe = null; }
  function quadro(d) {
    if (!ligado || !J.z?.aberto) return; onde_(); if ((tT -= d) <= 0 || Math.hypot(W.x - ux, W.z - uz) > 5) { tT = .3; ux = W.x; uz = W.z; planeja(); } trabalha(false);
    if ((tL -= d) <= 0) {
      tL = .3; const at0 = e => e.vivo && !e.k.boneco && e.est !== 'dorme' && e.est !== 'volta'; J.paz = !J.chefeAtual?.vivo && !J.inimigos.some(e => at0(e) && e.d < 28);      // sem ninguém atrás, corre-se mais e sem cansar: o mundo é grande
      if (J.paz && J.modo === 'jogo' && J.P.est === 'livre' && (tS -= .3) <= 0) { tS = 9; guardaPos(); J.salva(); } andaLocais(); andaBichos(); pisa(); let m = 1e9, novo = null; for (const id in S) { const q = longeDe(S[id], W.x, W.z); if (q < 175) { const v = traz(id).catch(e => console.warn(e)); if (q < 22 && !sitios[id]?.pronto && J.modo === 'jogo') espera(id, v); } else if (q > 270) solta(id); if (q < m) { m = q; novo = id; } }
      const at = longeDe(S[J.z.id], W.x, W.z); if (novo !== J.z.id && m < 80 && m < at - 8 && sitios[novo]?.pronto && J.modo === 'jogo' && !J.chefeAtual?.vivo && J.P.est === 'livre' && (m < 45 || !J.inimigos.some(e => e.vivo && e.est !== 'dorme' && e.est !== 'volta' && e.d < 22))) ativa(novo); if (!caca && !trazBichos.foi) { trazBichos.foi = true; trazBichos(); } if (luzes.length || fogos) acendePerto();
    }
    if (lago) { const p = pC, a = (p.brejo ?? 0), b = (p.alagado ?? 0); lago.visible = [...pedacos.values()].some(q => q.mn < AGUA); lago.position.set(Math.round(W.x / 8) * 8, AGUA, Math.round(W.z / 8) * 8); lago.material.uniforms.uTint.value.setRGB(lerp(.42, .55, a), lerp(.62, 1.0, a), lerp(1.05, .62, a)); lago.material.uniforms.uDesl.value.set(lago.position.x % 5000, lago.position.z % 5000); }
    andaNevoa(d); andaLinha(); for (const l of locais.values()) if (l.grupo) COMPORTA[l.q.peca]?.quadro?.(l, J.dt); if (typeof CARTA !== 'undefined') CARTA.quadro?.(d);
  }
  /* conexão lenta demais: segura o jogador na porta até a área terminar de chegar */
  async function espera(id, v) { J.modo = 'carrega'; UI.carrega(J.zonas[id].nome ?? id, J.zonas[id].frase ?? ''); await v; UI.carrega(null); if (J.modo === 'carrega') J.modo = 'jogo'; }
  const guardaPos = () => { J.S.pos = { zona: J.z.id, x: +J.P.x.toFixed(2), z: +J.P.z.toFixed(2), yaw: +J.P.yaw.toFixed(2) }; };
  let acL = 0; function acendePerto() { if (Math.hypot(W.x - (acL.x ?? 1e9), W.z - (acL.z ?? 1e9)) > 12) { acL = { x: W.x, z: W.z }; acende(); } }
  /* antes de desenhar, com a câmera já no lugar */
  function desenha() { if (!ligado || !J.z?.aberto) return; raiz.updateMatrixWorld(); mostra(); andaHorizonte(); const c = J.cam.position, v = U.uFog.value.y + 3; for (const id in sitios) { const z = sitios[id]; if (!z.pronto) continue; const dx = c.x + off.x - S[id].x, dz = c.z + off.z - S[id].z; z.grupo.visible = longeDe(S[id], c.x + off.x, c.z + off.z) < v + 20; if (z.grupo.visible) for (const [h, x, k, r] of z.quadras) h.visible = Math.hypot(x - dx, k - dz) - r < v; } for (const l of locais.values()) if (l.grupo) l.grupo.visible = Math.hypot(l.q.x - c.x - off.x, l.q.z - c.z - off.z) - l.q.r - 8 < v; }
  const temNaArea = id => !!S[id] && !!J.zonas[id]?.arquivo;
  return { get ligado() { return ligado; }, raiz, off, W, noMundo, doMundo, def, chega, desliga, temNaArea, alt, empurra, preso, vista, quadro, desenha, clima, get luzes() { return luzes; }, ativa, traz, assentou: () => Promise.all([...Object.values(sitios).map(s => s.vem), ...[...locais.values()].map(l => l.vem)]), sitios, locais, pedacos, bandos, cast, prontoPerto: () => !fila.length, get fila() { return fila.length; }, orcamento(v) { ORC = v; }, limpaBichos, estat: () => ({ pedacos: pedacos.size, fila: fila.length, locais: [...locais.keys()], sitios: Object.keys(sitios).filter(k => sitios[k].pronto), bandos: bandos.size, ativa: J.z?.id }) };
})();
