/* O mapa do mundo: onde fica cada casa, estrada e lugar, e a conta que dá altura e cor de chão para qualquer ponto. Sem Three.js e sem tela: serve ao jogo, ao desenho do mapa e às ferramentas.
   Coordenadas do mundo em metros: x para leste, z para sul, a Vila de Poeira no zero. O mundo não tem borda: fora do mapa começam os Ermos, gerados pela mesma conta. */
'use strict';
const MAPA = (() => {
  const PI = Math.PI, clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, SEMENTE = 1361;
  /* ------------------------------------------------------------ sorte e ruído (sempre iguais para o mesmo lugar) */
  const mistura = (x, y, s = 0) => { let h = Math.imul(x | 0, 374761393) ^ Math.imul(y | 0, 668265263) ^ Math.imul(s + SEMENTE | 0, 2147483647 ^ 0x5bd1e995); h = Math.imul(h ^ h >>> 13, 1274126177); h ^= h >>> 16; h = Math.imul(h, 2246822519); return (h ^ h >>> 13) >>> 0; }, sorte = (x, y, s) => mistura(x, y, s) / 4294967296;
  const dado = (x, y, s) => { let e = mistura(x, y, s) || 1; return () => { e ^= e << 13; e ^= e >>> 17; e ^= e << 5; return (e >>> 0) / 4294967296; }; };        // sequência de números de um lugar
  const ruido = (x, z, s = 0) => { const i = Math.floor(x), j = Math.floor(z), f = x - i, g = z - j, u = f * f * f * (f * (f * 6 - 15) + 10), v = g * g * g * (g * (g * 6 - 15) + 10), a = sorte(i, j, s), b = sorte(i + 1, j, s), c = sorte(i, j + 1, s), d = sorte(i + 1, j + 1, s); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
  const fbm = (x, z, o, s = 0) => { let t = 0, a = .5, n = 0; for (let i = 0; i < o; i++) { t += ruido(x, z, s + i * 17) * a; n += a; a *= .5; const q = x * 1.62 - z * 1.18; z = x * 1.18 + z * 1.62; x = q; } return t / n; };
  const AGUA = -1.1;                                     // altura da água parada (brejo e terra alagada)

  /* ------------------------------------------------------------ as quatro áreas modeladas no Blender. x, z, y: onde fica o zero delas no mundo
     cerca: só se entra pelas portas [x0, z0, x1, z1, meia largura] (coordenadas da área). urb: chão de calçada e terra batida */
  const SITIOS = {
    vila: { nome: 'Vila de Poeira', x: 0, z: 0, y: 0, urb: 1, raio: 40 },
    canil: { nome: 'O Canil do Duque', x: 196, z: -128, y: 7, urb: 1, raio: 24, cerca: 'muro', portas: [[-12, -4.7, -27, -4.7, 1.9]] },
    coutada: { nome: 'A Coutada', x: -150, z: -236, y: 2, urb: 0, raio: 110, cerca: 'palicada', portas: [[20, 84, 20, 112, 3.2], [0, -84, 0, -106, 2.6]] },
    pavilhao: { nome: 'O Pavilhão de Caça', x: -132, z: -478, y: 10, urb: 1, raio: 44, cerca: 'muro', portas: [[0, 26, 0, 40, 2.4]] }
  };
  /* ------------------------------------------------------------ terras. Cada uma pesa perto do seu centro; longe de todas, os Ermos sorteiam a paisagem
     base e amp: altura média e tamanho dos morros. serra: quanto as cristas são afiadas. cor: tinge o chão. pedra: rocha à mostra nas encostas */
  const TERRAS = {
    campo: { nome: 'Os Campos da Talha', casa: null, c: [[0, 0, 190], [120, -40, 150]], base: 1.6, amp: 5.5, cor: [1.06, .96, .80], pedra: .3 },
    mata: { nome: 'A Mata do Javali', casa: 'javali', c: [[-150, -250, 200], [-140, -470, 170]], base: 4.5, amp: 7, cor: [.92, .88, .94], pedra: .35 },
    serra: { nome: 'A Serra da Vigília', casa: 'coruja', c: [[150, -440, 210], [60, -300, 110]], base: 15, amp: 21, serra: 1, cor: [.86, .88, 1.08], pedra: 1 },
    solar: { nome: 'O Domínio do Duque', casa: 'cao', c: [[320, -190, 150], [210, -140, 70]], base: 9, amp: 5, cor: [.92, .90, .92], pedra: .4 },
    cinza: { nome: 'Terra Raspada', casa: null, c: [[250, 190, 125]], base: 2.6, amp: 4, cor: [.50, .45, .50], pedra: .2 },
    alagado: { nome: 'A Enchente', casa: 'lampreia', c: [[50, 400, 200]], base: -1.25, amp: 2.5, cor: [.72, .84, .98], pedra: .2 },
    brejo: { nome: 'O Brejo da Sede', casa: 'sapo', c: [[-320, 190, 200]], base: -.95, amp: 1.5, cor: [.70, .90, .66], pedra: .1 }
  };
  const IDT = Object.keys(TERRAS), SOLTAS = ['serra', 'mata', 'campo', 'brejo'];       // paisagens que os Ermos misturam
  const LARG = 620;                                       // até aqui vai o mapa desenhado
  /* pesos das terras num ponto: { campo: .7, mata: .3 }, o maior em .maior. A divisa é torta */
  function terras(x, z, o = {}) {
    const wx = x + (fbm(x / 70, z / 70, 2, 5) - .5) * 90, wz = z + (fbm(x / 70 + 9, z / 70, 2, 6) - .5) * 90; let s = 0, maior = null, mv = 0; for (const n of IDT) { let v = 0; for (const [cx, cz, r] of TERRAS[n].c) { const d = ((wx - cx) ** 2 + (wz - cz) ** 2) / (r * r); if (d < 4.5) v = Math.max(v, (1 - d / 4.5) ** 4); } o[n] = v; s += v; }
    const e = Math.max(0, .06 - s) * 1.2; o.ermo = e / .072; if (e > 0) { const q = fbm(wx / 420, wz / 420, 3, 40); SOLTAS.forEach((n, i) => { const v = e * Math.max(0, 1 - Math.abs((q - .30) / .125 - i)) + 1e-5; o[n] += v; s += v; }); }
    /* dois jeitos de pesar: manso para a altura (sem degrau na divisa), firme para cor, plantas e clima */
    let b = 0, a = 0, k = 0, s2 = 0, s3 = 0; for (const n of IDT) { const v = o[n] / s, m = v * Math.sqrt(v), f = v * v * v, t = TERRAS[n]; b += t.base * m; a += t.amp * m; k += (t.serra ?? 0) * m; s2 += m; s3 += f; o[n] = f; } o.base = b / s2; o.amp = a / s2; o.afia = k / s2;
    for (const n of IDT) { const v = o[n] /= s3; if (v > mv) { mv = v; maior = n; } } o.maior = maior; return o;
  }
  const crista = v => 1 - Math.abs(v * 2 - 1);
  /* altura da terra crua, sem estrada nem casa */
  function crua(x, z, p) {
    const a = p.amp, k = p.afia; let h = p.base + (fbm(x / 62, z / 62, 4, 1) - .5) * 2 * a * (1 - k * .55); if (k > .01) { const c = crista(fbm(x / 118 + 3, z / 118, 4, 70)); h += k * a * (c * c * 1.5 - .72); h = lerp(h, 6 + Math.log(1 + Math.exp((h - 6) / 2.5)) * 2.5, k); } return h + (fbm(x / 7.5, z / 7.5, 2, 90) - .5) * .55;
  }

  /* ------------------------------------------------------------ grades das áreas modeladas (chao_sitios.json) */
  const b64 = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); }; let pronto = false;
  function usa(j) { for (const n in j) { const q = j[n], s = SITIOS[n]; s.g = { x0: q.x0, z0: q.z0, n: q.n, m: q.m, h: b64(q.h, Int16Array), t: b64(q.g, Uint8Array), a: b64(q.a, Uint8Array), d: b64(q.d, Uint8Array) }; s.casca = q.casca; s.caixa = [s.x + q.x0 + 1, s.z + q.z0 + 1, s.x + q.x0 + q.n - 2, s.z + q.z0 + q.m - 2]; } pronto = true; ESTRADAS.forEach(nivela); return MAPA; }
  const DE = { vila: [7, 26], canil: [3.5, 24], coutada: [13, 30], pavilhao: [4.5, 26] };              // peso inteiro até a primeira distância, zero na segunda
  const gr = (g, k, i, j, f, q) => { const a = g[k], o = j * g.n + i; return (a[o] * (1 - f) + a[o + 1] * f) * (1 - q) + (a[o + g.n] * (1 - f) + a[o + g.n + 1] * f) * q; };
  /* a área que manda num ponto: devolve { id, w peso, h, t trilha, a sombra, d } ou null. Só existe uma por vez (ficam longe umas das outras) */
  const rS = {}; function sitio(x, z, o = rS) { for (const n in SITIOS) { const s = SITIOS[n], c = s.caixa; if (!c || x < c[0] || z < c[1] || x > c[2] || z > c[3]) continue; const g = s.g, u = x - s.x - g.x0, v = z - s.z - g.z0, i = u | 0, j = v | 0, f = u - i, q = v - j, d = gr(g, 'd', i, j, f, q) / 4, w = 1 - sm(DE[n][0], DE[n][1], d); if (w <= 0) return null; o.id = n; o.w = w; o.d = d; o.h = s.y + gr(g, 'h', i, j, f, q) / 100; o.t = gr(g, 't', i, j, f, q) / 255; o.a = gr(g, 'a', i, j, f, q) / 255; o.urb = s.urb; return o; } return null; }

  /* ------------------------------------------------------------ estradas. tipo: talha (estrada de carroça, com marcos e lanternas), trilha (vereda), apagada (raspada do mapa do Duque) */
  const ESTRADAS = [
    { id: 'canil', nome: 'Subida do Canil', tipo: 'talha', larg: 1.9, p: [[20.6, -18.6], [36, -31], [70, -40], [104, -62], [136, -100], [160, -126], [178, -132.7], [186, -132.7]] },
    { id: 'coutada', nome: 'Estrada da Caça', tipo: 'talha', larg: 1.9, p: [[-24, 5.4], [-34, 6.4], [-52, 0], [-74, -24], [-94, -62], [-112, -98], [-127, -122], [-130, -134], [-130, -148]] },
    { id: 'pavilhao', nome: 'Alameda das Presas', tipo: 'talha', larg: 2., p: [[-150, -318], [-150, -346], [-132, -378], [-142, -414], [-133, -440], [-132, -452]] },
    { id: 'solar', nome: 'Estrada Branca', tipo: 'talha', larg: 2.4, p: [[104, -62], [150, -78], [200, -92], [244, -104], [280, -142], [312, -192], [330, -212]] },
    { id: 'coruja', nome: 'Subida da Vigília', tipo: 'talha', larg: 1.7, p: [[70, -40], [84, -78], [78, -130], [58, -190], [78, -262], [122, -330], [118, -388], [156, -430], [172, -466]] },
    { id: 'sapo', nome: 'Estrada da Sede', tipo: 'talha', larg: 1.7, p: [[-52, 0], [-80, 34], [-132, 52], [-186, 88], [-226, 134], [-276, 152], [-326, 186]] },
    { id: 'lampreia', nome: 'Caminho dos Filhos', tipo: 'talha', larg: 1.8, p: [[2, 24], [5, 42], [10, 74], [-12, 128], [18, 196], [6, 270], [34, 340], [40, 392]] },
    { id: 'raspada', nome: 'Estrada Raspada', tipo: 'apagada', larg: 1.3, p: [[10, 74], [62, 104], [124, 112], [180, 152], [238, 182], [262, 192]] },
    { id: 'larga', nome: 'Estrada Raspada', tipo: 'apagada', larg: 2.1, p: [[262, 192], [304, 128], [296, 60], [322, -8], [298, -70], [280, -142]] },
    { id: 'dique', nome: 'O Dique', tipo: 'trilha', larg: 1.3, p: [[-326, 186], [-300, 246], [-226, 268], [-160, 330], [-80, 346], [-14, 366], [34, 340]] },
    { id: 'lenha', nome: 'Vereda da Lenha', tipo: 'trilha', larg: 1.1, p: [[-94, -62], [-150, -70], [-206, -94], [-213, -134], [-258, -174], [-268, -262], [-240, -352], [-186, -400], [-142, -414]] },
    { id: 'cera', nome: 'Vereda da Cera', tipo: 'trilha', larg: 1.1, p: [[58, -190], [6, -214], [-32, -280], [-58, -356], [-104, -404], [-142, -414]] },
    { id: 'moinho', nome: 'Vereda do Moinho', tipo: 'trilha', larg: 1.1, p: [[-80, 34], [-90, 78], [-79, 112], [-78, 142], [-46, 156], [-12, 128]] }
  ];
  const HC = 16, malhaE = new Map(), PASSO = 3;
  for (const e of ESTRADAS) {                             // curva de Catmull-Rom com um ponto a cada 3 m, espalhada numa malha de busca
    const p = e.p, P = i => p[clamp(i, 0, p.length - 1)], l = []; for (let i = 0; i < p.length - 1; i++) { const a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2), n = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / PASSO)); for (let k = 0; k < n; k++) { const t = k / n, f = q => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t); l.push([f(0), f(1)]); } } l.push(p[p.length - 1]);
    e.n = l.length; e.x = new Float32Array(l.map(q => q[0])); e.z = new Float32Array(l.map(q => q[1])); e.y = new Float32Array(e.n); e.comp = 0; const al = 13; for (let i = 0; i < e.n - 1; i++) { e.comp += Math.hypot(e.x[i + 1] - e.x[i], e.z[i + 1] - e.z[i]); const a = Math.floor((Math.min(e.x[i], e.x[i + 1]) - al) / HC), b = Math.floor((Math.max(e.x[i], e.x[i + 1]) + al) / HC), c = Math.floor((Math.min(e.z[i], e.z[i + 1]) - al) / HC), d = Math.floor((Math.max(e.z[i], e.z[i + 1]) + al) / HC); for (let u = a; u <= b; u++) for (let v = c; v <= d; v++) { const k = u * 4096 + v; let q = malhaE.get(k); if (!q) malhaE.set(k, q = []); q.push(e, i); } }
  }
  /* ponto mais perto de uma estrada (até 13 m): { d, y altura, e estrada, i } ou null */
  const rE = { d: 0, y: 0, e: null, i: 0 }; function estrada(x, z, o = rE) { const l = malhaE.get(Math.floor(x / HC) * 4096 + Math.floor(z / HC)); if (!l) return null; let m = 1e9; for (let k = 0; k < l.length; k += 2) { const e = l[k], i = l[k + 1], ax = e.x[i], az = e.z[i], bx = e.x[i + 1] - ax, bz = e.z[i + 1] - az, t = clamp(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz || 1), 0, 1), d = Math.hypot(x - ax - bx * t, z - az - bz * t) - e.larg; if (d < m) { m = d; o.d = d + e.larg; o.y = e.y[i] + (e.y[i + 1] - e.y[i]) * t; o.e = e; o.i = i; } } return m < 13 ? o : null; }
  /* altura ao longo da estrada: a do terreno, alisada, sem rampa forte e sempre fora d'água. Nos cruzamentos as duas chegam à mesma altura */
  const NOS = new Map(); function nivela(e) {
    const n = e.n, h = new Float32Array(n), q = {}, fixo = new Uint8Array(n); for (let i = 0; i < n; i++) { const s = sitio(e.x[i], e.z[i]), c = crua(e.x[i], e.z[i], terras(e.x[i], e.z[i], q)); h[i] = Math.max(AGUA + .75, s ? lerp(c, s.h, s.w) : c); if (s && s.d < .2) { h[i] = s.h; fixo[i] = 1; } }
    const no = i => Math.round(e.x[i] / 4) + ',' + Math.round(e.z[i] / 4); for (let i = 0; i < n; i++) { const v = NOS.get(no(i)); if (v !== undefined && !fixo[i]) { h[i] = v; fixo[i] = 1; } }
    const y = e.y; y.set(h); for (let v = 0; v < 260; v++) for (let i = 0; i < n; i++) if (!fixo[i]) { const m = (y[Math.max(0, i - 1)] + y[Math.min(n - 1, i + 1)]) / 2; y[i] += (m - y[i]) * .5 + (h[i] - y[i]) * .012; } for (let v = 0; v < 60; v++) for (let i = 1; i < n; i++) { const d = y[i] - y[i - 1], l = PASSO * .22; if (Math.abs(d) > l) { const c = (Math.abs(d) - l) * Math.sign(d) / 2; if (!fixo[i]) y[i] -= c; if (!fixo[i - 1]) y[i - 1] += c; } }
    for (let i = 0; i < n; i++) { y[i] = Math.max(AGUA + .7, y[i]); NOS.set(no(i), y[i]); }
  }

  /* ------------------------------------------------------------ lugares com nome. peca: modelo em web/assets (m_<peca>.json ou peça de mundo.json); r: raio aplainado; giro em radianos (0 olha para o sul)
     porta: casa que ainda não abriu. altar: descanso. raspado: o mapa do Duque não mostra */
  const LUGARES = [
    { id: 'cruzeiro', nome: 'Cruzeiro das Talhas', x: 97, z: -51, giro: .9, r: 7, altar: true, peca: 'cruzeiro' },
    { id: 'solar', nome: 'Solar do Escudo Raspado', x: 336, z: -222, giro: -.62, r: 17, peca: 'porta_solar', porta: 'cao', altar: false },
    { id: 'coruja', nome: 'Torre da Vigília', x: 176, z: -478, giro: -.35, r: 17, peca: 'porta_coruja', porta: 'coruja', altar: true },
    { id: 'sapo', nome: 'Casarão da Sede', x: -338, z: 193, giro: 1.15, r: 16, peca: 'porta_sapo', porta: 'sapo', altar: true },
    { id: 'lampreia', nome: 'Castelo da Enchente', x: 41, z: 404, giro: 3.08, r: 16, peca: 'porta_lampreia', porta: 'lampreia', altar: true },
    { id: 'cardal', nome: 'Cardal', x: 264, z: 200, giro: 0, r: 26, peca: 'cardal', altar: true, raspado: true },
    { id: 'moinho', nome: 'Moinho sem Vento', x: -99, z: 112, giro: 1.2, r: 11, peca: 'moinho' },
    { id: 'forca', nome: 'Morro da Forca', x: 34, z: 118, giro: -.8, r: 8, peca: 'forca' },
    { id: 'ermida', nome: 'Ermida do Sono', x: 42, z: -212, giro: .5, r: 10, peca: 'ermida' },
    { id: 'vigia', nome: 'Torre do Lenhador', x: -230, z: -120, giro: .7, r: 8, peca: 'vigia' },
    { id: 'menires', nome: 'As Sete Velhas', x: -278, z: -300, giro: 0, r: 12, peca: 'menires' },
    { id: 'celeiro', nome: 'Celeiro da Talha', x: 168, z: -52, giro: .3, r: 12, peca: 'celeiro' },
    { id: 'balsa', nome: 'Balsa Parada', x: -112, z: 352, giro: .4, r: 7, peca: 'balsa' },
    { id: 'poco', nome: 'Poço Lacrado', x: -178, z: 72, giro: .9, r: 7, peca: 'poco_lacrado' },
    { id: 'sinos', nome: 'Campo dos Sinos', x: 134, z: -300, giro: -1.1, r: 9, peca: 'sinos' },
    { id: 'jaulas', nome: 'Jaulas da Marquesa', x: 26, z: 228, giro: -1.4, r: 8, peca: 'jaulas' }
  ];
  /* ------------------------------------------------------------ lugares sem nome: um por quadra de 92 m, às vezes. tipo escolhido pela terra */
  const QL = 92, TIPOS = {
    campo: ['carroca', 'espantalhos', 'cruz', 'curral', 'poco', 'casebre', 'acampamento'], mata: ['acampamento', 'armadilhas', 'toras', 'cruz', 'casebre', 'menir'], serra: ['totem', 'menir', 'arco', 'cruz', 'acampamento'], solar: ['estatua', 'arco', 'cruz', 'carroca'], cinza: ['chamine', 'carroca', 'cruz', 'chamine'], alagado: ['barco', 'telhado', 'cruz', 'jaula'], brejo: ['barco', 'telhado', 'totem', 'jaula', 'cruz']
  }, cacheL = new Map();
  const perigo = (x, z) => clamp((Math.hypot(x, z) - 60) / 560, 0, 1.6);   // quanto mais longe da vila, pior a companhia
  function daQuadra(i, j) {
    const k = i + ',' + j; if (cacheL.has(k)) return cacheL.get(k); if (cacheL.size > 900) cacheL.clear(); const d = dado(i, j, 200), x = (i + .16 + d() * .68) * QL, z = (j + .16 + d() * .68) * QL; let r = null; const s = sitio(x, z), e = estrada(x, z), v = d(), a = d(), giro = d() * 6.283, qual = d();
    if (v < .74 && !s && !(e && e.d < e.e.larg + 7) && !Object.values(SITIOS).some(q => Math.hypot(q.x - x, q.z - z) < q.raio + 26) && !LUGARES.some(q => Math.hypot(q.x - x, q.z - z) < 58)) { const t = terras(x, z, {}), l = TIPOS[t.maior], h = crua(x, z, t); if (h > AGUA + .5 || /barco|telhado|jaula/.test(l[qual * l.length | 0])) r = { id: 'q' + i + '_' + j, x, z, giro, r: 5.5, peca: l[qual * l.length | 0], terra: t.maior, sorte: a, solto: true }; }
    cacheL.set(k, r); return r;
  }
  /* lugares (com e sem nome) cujo centro está a até r metros */
  function lugares(x, z, r, o = []) { o.length = 0; for (const q of LUGARES) if (Math.hypot(q.x - x, q.z - z) < r) o.push(q); const a = Math.floor((x - r) / QL), b = Math.floor((x + r) / QL), c = Math.floor((z - r) / QL), d = Math.floor((z + r) / QL); for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const q = daQuadra(i, j); if (q && Math.hypot(q.x - x, q.z - z) < r) o.push(q); } return o; }
  const alturaL = q => q.y ??= Math.max(q.peca === 'barco' || q.peca === 'telhado' ? AGUA - .35 : AGUA + .7, semLugar(q.x, q.z, {}).h);

  /* ------------------------------------------------------------ o chão pronto. o = { h, t trilha 0..1, urb calçada 0..1, rocha 0..1, a sombra, r, g, b tinta, p pesos das terras, sitio, w } */
  function semLugar(x, z, o) {
    const p = terras(x, z, o.p ??= {}), s = sitio(x, z); let h = s && s.w >= 1 ? s.h : crua(x, z, p); o.t = 0; o.urb = 0; o.a = 1; o.sitio = null; o.w = 0; if (s) { if (s.w < 1) h = lerp(h, s.h, s.w); o.t = s.t * s.w; o.a = lerp(1, s.a, s.w); o.urb = s.urb * sm(.25, .8, s.w); o.sitio = s.id; o.w = s.w; o.ds = s.d; }
    const e = estrada(x, z); o.e = null; if (e) { const q = e.e, l = q.larg, w = s ? sm(-.1, .9, s.d) : 1; if (w > 0) { const f = 1 - sm(l * .8, l + 5.5, e.d), n = (ruido(x / 2.1, z / 2.1, 300) - .5) * 1.1; h = lerp(h, e.y - .06 * (1 - sm(0, l, e.d)), f * w); const k = (1 - sm(l * .55, l * 1.15, e.d + n)) * (q.tipo === 'apagada' ? .30 + .5 * ruido(x / 9, z / 9, 310) : q.tipo === 'trilha' ? .85 : 1) * w; o.t = Math.max(o.t, k); o.e = q; o.ed = e.d; } } o.h = h; return o;
  }
  const lista = []; let lx = 1e9, lz = 1e9; function chao(x, z, o = {}) {
    semLugar(x, z, o); const cx = Math.floor(x / 24), cz = Math.floor(z / 24); if (cx !== lx || cz !== lz) { lx = cx; lz = cz; lugares((cx + .5) * 24, (cz + .5) * 24, 56, lista); } o.lugar = null;
    if (o.w < 1) for (const q of lista) { const d = Math.hypot(x - q.x, z - q.z); if (d > q.r + 9) continue; const k = 1 - sm(q.r, q.r + 9, d), y = alturaL(q); o.h = lerp(o.h, y + (ruido(x / 5, z / 5, 320) - .5) * .12, k); if (d < q.r + 1.5) o.lugar = q; o.t = Math.max(o.t, (1 - sm(q.r * .5, q.r * .95, d + (ruido(x / 2.4, z / 2.4, 330) - .5) * 3)) * (q.solto ? .55 : .8)); }
    const p = o.p; let r = 0, g = 0, b = 0, k = 0; for (const n of IDT) { const v = p[n]; if (v < .004) continue; const c = TERRAS[n].cor; r += c[0] * v; g += c[1] * v; b += c[2] * v; k += TERRAS[n].pedra * v; } const u = .86 + .28 * fbm(x / 17, z / 17, 2, 340); if (o.sitio) { const w = o.w * (o.sitio === 'coutada' ? 1 : o.urb); r = lerp(r, 1, w); g = lerp(g, .97, w); b = lerp(b, 1, w); }
    if (o.e && o.w < 1) { const q = o.e, l = q.larg, d = o.ed + (ruido(x / 2.1, z / 2.1, 300) - .5) * 1.1, f = (q.tipo === 'talha' ? 1 : q.tipo === 'trilha' ? .75 : .4) * (1 - o.w), k = (1 - sm(l * .7, l * 1.2, d)) * f, m = (1 - sm(l * 1.4, l * 1.4 + 2.2, d)) * f * (1 - k) * .36, c = q.id === 'solar' ? [1.62, 1.52, 1.4] : [1.5, 1.34, 1.06]; r *= lerp(1, c[0], k) * (1 - m); g *= lerp(1, c[1], k) * (1 - m); b *= lerp(1, c[2], k) * (1 - m); }      // terra batida clara, beirada escura: a estrada se lê de longe
    o.r = r * u; o.g = g * u; o.b = b * u; o.rocha = k; return o;
  }
  const oA = {}, altura = (x, z) => chao(x, z, oA).h;
  /* está dentro da cerca de uma área? (contorno) */
  const dentro = (s, x, z) => { const c = s.casca; if (!c) return false; x -= s.x; z -= s.z; let r = false; for (let i = 0, j = c.length - 1; i < c.length; j = i++) { const [xi, zi] = c[i], [xj, zj] = c[j]; if (zi > z !== zj > z && x < (xj - xi) * (z - zi) / (zj - zi) + xi) r = !r; } return r; };
  const MAPA = { SITIOS, TERRAS, ESTRADAS, LUGARES, TIPOS, LARG, AGUA, IDT, usa, get pronto() { return pronto; }, terras, crua, sitio, estrada, lugares, daQuadra, alturaL, chao, altura, dentro, perigo, sorte, dado, ruido, fbm, clamp, lerp, sm, QL };
  return MAPA;
})();
if (typeof module !== 'undefined') module.exports = MAPA;
