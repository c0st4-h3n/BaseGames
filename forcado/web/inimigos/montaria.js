/* Montaria, guardião da Casa do Javali. O modelo e os clipes vêm de blender/montaria.py.
   Para a zona:  J.chefe(e, { muros })  já dispara a entrada filmada;  J.montariaPedras()  registra pedra1..pedra5 (ou cria cinco);  J.on('montaria_morta', f)  ao fim da morte. */
'use strict';
{
const { T, PI, G, clamp, lerp, sm, R, angd, V3 } = J, P = J.P, A = V3(), B = V3(), C = V3(), D = V3(), qa = new T.Quaternion(), qb = new T.Quaternion(), eu = new T.Euler(), UM = V3(0, 0, 1);
/* na arena de testes não há cena filmada, a não ser com &filme no endereço */
const filma = () => J.z?.id !== 'arena' || /[?&]filme/.test(location.search);
const mundo = (e, lado, alto, frente) => { const s = Math.sin(e.yaw), c = Math.cos(e.yaw), x = e.x + s * frente + c * lado, z = e.z + c * frente - s * lado; return [x, J.alt(x, z) + alto, z]; };
const chao = (x, z, dy = 0) => J.alt(x, z) + dy;

/* ------------------------------------------------------------ sons: cada golpe se reconhece de ouvido */
const { ruido, tom, def } = SOM, atraso = (s, f) => setTimeout(f, s * 1000);
def('montaria_casco', v => { tom(.20 * v, .003, .10, 95, 42); ruido(.10 * v, .002, .07, 700, 160, 'lowpass'); });
def('montaria_passo', v => { tom(.10 * v, .006, .13, 70, 38); ruido(.05 * v, .004, .09, 420, 140, 'lowpass'); });
def('montaria_bufa', v => { ruido(.16 * v, .03, .28, 900, 260, 'bandpass', 1.4); tom(.05 * v, .02, .22, 88, 60, 'sawtooth'); });
def('montaria_raspa', v => { [.42, .88].forEach(t => atraso(t, () => { ruido(.20 * v, .05, .20, 2200, 420, 'bandpass', .9); tom(.10 * v, .01, .14, 80, 46); })); tom(.10 * v, .25, 1.0, 58, 96, 'sawtooth'); atraso(.18, () => ruido(.13 * v, .03, .2, 800, 300, 'bandpass', 1.4)); });
def('montaria_presada', v => { tom(.12 * v, .30, .42, 120, 62, 'sawtooth'); ruido(.07 * v, .25, .35, 300, 180, 'lowpass'); });
def('montaria_rasga', v => { ruido(.32 * v, .05, .20, 320, 2600, 'bandpass', 1.1); tom(.16 * v, .02, .24, 130, 300, 'sawtooth'); });
def('montaria_gancho', v => { ruido(.12 * v, .04, .16, 1300, 500, 'bandpass', 2); tom(.09 * v, .05, .24, 210, 120, 'square'); });
def('montaria_varre', v => { ruido(.28 * v, .05, .17, 420, 1500, 'bandpass', 1.1); });
def('montaria_giro', v => { tom(.13 * v, .10, .48, 90, 190, 'sawtooth'); tom(.05 * v, .06, .4, 300, 520, 'triangle', .1); });
def('montaria_roda', v => { ruido(.30 * v, .14, .30, 240, 1100, 'bandpass', .9); [0, .1, .19].forEach(t => atraso(t, () => tom(.14 * v, .003, .1, 90, 40))); });
def('montaria_coice', v => { [520, 640].forEach((f, i) => tom(.07 * v, .03, .24, f, f * .62, 'sawtooth', i * .13)); ruido(.08 * v, .02, .2, 2600, 1200, 'bandpass', 3); });
def('montaria_solta', v => { ruido(.30 * v, .02, .13, 700, 2600, 'bandpass', 1.2); tom(.18 * v, .004, .14, 160, 60); });
def('montaria_ergue', v => { tom(.15 * v, .55, .5, 62, 150, 'sawtooth'); ruido(.10 * v, .5, .4, 300, 900, 'bandpass', 1.6); });
def('montaria_pisao', v => { tom(.50 * v, .003, .55, 88, 26); ruido(.42 * v, .003, .42, 900, 70, 'lowpass'); ruido(.12 * v, .01, .7, 2600, 500, 'bandpass', .8); });
def('montaria_pedra', v => { ruido(.55 * v, .002, .5, 2600, 90, 'lowpass'); tom(.45 * v, .002, .4, 130, 30); [.09, .2, .31, .47].forEach(t => atraso(t, () => ruido(.13 * v, .002, .09, 1500, 420, 'bandpass', 1.2))); });
def('montaria_freia', v => { ruido(.24 * v, .04, .65, 1700, 260, 'bandpass', .8); });
def('montaria_tonto', v => { tom(.12 * v, .1, 1.3, 150, 58, 'sawtooth'); [0, .55, 1.1].forEach(t => tom(.035 * v, .05, .5, 620, 540, 'triangle', t)); });
def('montaria_corrente', v => { for (let i = 0; i < 6; i++) atraso(i * .045 + R(.03), () => { tom(.05 * v, .001, .10, 1500 + R(1500), 1100, 'triangle'); ruido(.05 * v, .001, .04, 5200, 2800); }); });
def('montaria_puxa', v => { ferroso(v); tom(.10 * v, .02, .35, 260, 420, 'sawtooth'); }); const ferroso = v => { [1, 1.51, 2.27].forEach((k, i) => tom(.08 / (i + 1) * v, .002, .4, 820 * k, 780 * k, 'triangle')); ruido(.14 * v, .001, .08, 4800, 2200); };
def('montaria_sacode', v => { for (let i = 0; i < 9; i++) atraso(.5 + i * .115, () => { ruido(.10 * v, .02, .07, 500 + 200 * (i % 2), 900, 'bandpass', 1); tom(.03 * v, .001, .08, 1800 + R(900), 1300, 'triangle'); }); tom(.09 * v, .4, .7, 70, 110, 'sawtooth'); });
def('montaria_lanca', v => ruido(.13 * v, .02, .26, 900, 3600, 'bandpass', 2.4)); def('montaria_crava', v => { tom(.20 * v, .002, .14, 210, 70); ruido(.20 * v, .002, .13, 2400, 300, 'lowpass'); tom(.05 * v, .003, .4, 330, 318, 'triangle'); });
def('montaria_urro', v => { [58, 87.5, 131].forEach((b, i) => tom((.24 - i * .05) * v, .12, 1.25, b * 1.5, b * .8, i === 1 ? 'square' : 'sawtooth')); ruido(.26 * v, .1, 1.1, 1300, 240, 'bandpass', 1.4); ruido(.12 * v, .15, 1.0, 380, 90, 'lowpass'); });
def('montaria_inspira', v => ruido(.12 * v, .5, .15, 300, 1100, 'bandpass', 1.6)); def('montaria_fareja', v => [0, .16, .32, .62, .78].forEach(t => atraso(t, () => ruido(.07 * v, .03, .07, 1500, 700, 'bandpass', 2.4))));
def('montaria_geme', v => { tom(.13 * v, .12, .9, 176, 84, 'sawtooth'); ruido(.08 * v, .1, .7, 700, 200, 'bandpass', 1.6); }); def('montaria_morre', v => { tom(.24 * v, .05, 1.7, 190, 46, 'sawtooth'); tom(.10 * v, .05, 1.5, 286, 70, 'square'); ruido(.2 * v, .05, 1.2, 1200, 140, 'lowpass'); });
def('montaria_tomba', v => { tom(.5 * v, .004, .7, 76, 24); ruido(.35 * v, .004, .6, 600, 60, 'lowpass'); }); def('montaria_sela', v => { tom(.22 * v, .002, .25, 150, 58); ferroso(v * .9); ruido(.2 * v, .002, .2, 1700, 260, 'lowpass'); atraso(.22, () => ferroso(v * .35)); });

/* ------------------------------------------------------------ preparo do modelo: clipes espelhados, recortes e rédeas */
const ESP = { gancho: 'ganchoD', giro: 'giroD', lado: 'ladoE', gira: 'giraD', curva: 'curvaE', volta: 'voltaD' };
const espelha = d => { if (d.espelhado) return; d.espelhado = true; const ns = d.bones.map(b => b[0]), par = ns.map(n => ns.indexOf(n.replace(/\.(R|L)$/, (_, l) => l === 'R' ? '.L' : '.R'))); for (const [de, para] of Object.entries(ESP)) { const a = d.anims[de]; if (!a) continue; const q = {}; for (const k in a.q) { const s = a.q[k]; q[par[k]] = s.map((v, i) => i % 4 === 1 || i % 4 === 2 ? -v : v); } d.anims[para] = { ...a, q, r: a.r.map((v, i) => i % 3 ? v : -v) }; } d.anims.alerta ??= d.anims.urro; };
const osso = (d, n) => d.bones.findIndex(b => b[0] === n), casa = (d, n) => V3(...d.bones[osso(d, n)][2]);
/* recorta(k, ['sela', ...]) -> geometria solta das peças presas a esses ossos, com a origem no primeiro */
const recortes = {}; const recorta = (k, l) => { const nome = l.join(); if (recortes[nome]) return recortes[nome].clone(); const g = k.g, js = l.map(n => osso(k.d, n)), o = casa(k.d, l[0]), si = g.attributes.skinIndex, ix = g.index.array, mapa = new Map(), p = [], n = [], uv = [], gl = [], i2 = []; for (let i = 0; i < ix.length; i += 3) if (js.includes(si.getX(ix[i])) && js.includes(si.getX(ix[i + 1])) && js.includes(si.getX(ix[i + 2]))) for (let j = 0; j < 3; j++) { const v = ix[i + j]; if (!mapa.has(v)) { mapa.set(v, p.length / 3); const a = g.attributes; p.push(a.position.getX(v) - o.x, a.position.getY(v) - o.y, a.position.getZ(v) - o.z); n.push(a.normal.getX(v), a.normal.getY(v), a.normal.getZ(v)); uv.push(a.uv.getX(v), a.uv.getY(v)); gl.push(0); } i2.push(mapa.get(v)); } const r = new T.BufferGeometry(), F = (a, m) => new T.BufferAttribute(new Float32Array(a), m); r.setAttribute('position', F(p, 3)); r.setAttribute('normal', F(n, 3)); r.setAttribute('uv', F(uv, 2)); r.setAttribute('glow', F(gl, 1)); r.setIndex(i2); return recortes[nome] = r, r.clone(); };
/* lança em pé, de ponta para +Z (lookAt aponta a ponta para onde ela voa) */
const lancaSolta = k => { const g = recorta(k, ['lanca1']), p = g.attributes.position; let m = 0; for (let i = 0; i < p.count; i++) { A.fromBufferAttribute(p, i); if (A.length() > m) { m = A.length(); B.copy(A); } } g.applyQuaternion(qa.setFromUnitVectors(B.normalize(), D.set(0, 0, -1))); return g; };
const matSolto = (k, o = {}) => ENG.charMat(k.t, { warm: .1, key: 1, fill: 1, ...o });

/* Rédeas: duas cordas de 8 nós entre a argola do cabresto e a sela. e.rd.mao (0..1) = quanto uma mão que não existe as segura no ar. */
function rediasDe(e) {
  const c = e.c, d = c.d, sela = casa(d, 'sela'), cab = casa(d, 'head'); return { mao: 0, alvo: 0, puxa: 0, solta: false, cordas: ['R', 'L'].map((s, i) => { const h = Array.from({ length: 8 }, (_, j) => casa(d, `r${s}${j}`)); return { lado: i ? 1 : -1, os: h.map((_, j) => c.bones[`r${s}${j}`]), rep: h, p: null, v: null, L: h.slice(1).map((x, j) => x.distanceTo(h[j])), dir: h.slice(1).map((x, j) => x.clone().sub(h[j]).normalize()), ini: h[0].clone().sub(cab), fim: h[7].clone().sub(sela) }; }) };
}
const dentro = (b, cx, cy, cz, rx, ry, rz, p) => { A.copy(p).applyMatrix4(qm.copy(b.matrixWorld).invert()); A.x = (A.x - cx) / rx; A.y = (A.y - cy) / ry; A.z = (A.z - cz) / rz; const l = A.length(); if (l < 1 && l > .001) { A.multiplyScalar(1 / l); A.x = A.x * rx + cx; A.y = A.y * ry + cy; A.z = A.z * rz + cz; p.copy(A.applyMatrix4(b.matrixWorld)); } }, qm = new T.Matrix4();
function correntes(e, dt) {
  const r = e.rd, c = e.c, b = c.bones, raiz = c.list[0]; c.root.updateMatrixWorld(true); r.mao += (r.alvo - r.mao) * (1 - Math.exp(-dt * (r.alvo > r.mao ? 14 : 5))); r.puxa = Math.max(0, r.puxa - dt * 2.6); const sela = r.selaSolta ?? b.sela;
  for (const q of r.cordas) {
    const ini = b.head.localToWorld(B.copy(q.ini)).clone(), k = r.mao, tr = k * .02; C.copy(q.fim); if (k > .01) { D.set(q.lado * .15 + Math.sin(J.t * 23 + q.lado) * tr, .74 + .16 * r.puxa + Math.sin(J.t * 17) * tr, .02 - .34 * r.puxa); C.lerp(D, k); } const fim = sela.localToWorld(C).clone(), dist = ini.distanceTo(fim), tot = q.L.reduce((a, x) => a + x, 0), enc = lerp(1, Math.min(1, dist * 1.004 / tot), k);
    if (!q.p || q.p[0].distanceTo(ini) > 2.5) { q.p = q.rep.map(h => raiz.localToWorld(h.clone())); q.a = q.p.map(x => x.clone()); }
    const n = dt > 0 ? Math.max(1, Math.min(4, Math.ceil(dt / .012))) : 0, h = n ? Math.min(dt, .05) / n : 0;
    for (let s = 0; s < n; s++) { const am = Math.exp(-h * 1.6); for (let i = 0; i < 8; i++) { const p = q.p[i], a = q.a[i]; A.copy(p).sub(a).multiplyScalar(am); a.copy(p); p.add(A); p.y -= 15 * h * h; } for (let it = 0; it < 7; it++) { q.p[0].copy(ini); if (!r.solta) q.p[7].copy(fim); for (let i = 0; i < 7; i++) { const p = q.p[i], o = q.p[i + 1]; A.copy(o).sub(p); const l = A.length() || 1, m = (l - q.L[i] * enc) / l * .5; if (l < q.L[i] * enc && k > .5) continue; const w0 = i === 0 ? 0 : 1, w1 = i === 6 && !r.solta ? 0 : 1, t = w0 + w1 || 1; p.addScaledVector(A, m * 2 * w0 / t); o.addScaledVector(A, -m * 2 * w1 / t); } } for (let i = 1; i < 8; i++) { const p = q.p[i]; if (k < .6) { dentro(b.chest, 0, -.13, .40, .78, .86, .98, p); dentro(b.head, 0, -.10, .16, .50, .50, .52, p); } const y = chao(p.x, p.z, .04); if (p.y < y) { p.y = y; q.a[i].lerp(p, .4); } } q.p[0].copy(ini); if (!r.solta) q.p[7].copy(fim); }
    raiz.getWorldQuaternion(qb).invert(); for (let i = 0; i < 7; i++) { const o = q.os[i]; o.position.copy(raiz.worldToLocal(A.copy(q.p[i]))); B.copy(q.p[i + 1]).sub(q.p[i]).applyQuaternion(qb).normalize(); o.quaternion.setFromUnitVectors(q.dir[i], B); }
  }
}
/* tranco nas rédeas: a cabeça sobe de repente */
const puxao = (e, f = 1) => { e.rd.puxa = 1; e.tr.vx -= 9 * f; e.tr.vy += R(-3, 3) * f; SOM.toca('montaria_puxa', e.x, e.z); };
/* esporas de ninguém: os estribos abrem e batem no flanco */
const espora = e => { for (const m of e.c.molas) if (/^estribo/.test(m.b.name)) { const s = m.b.name.endsWith('L') ? 1 : -1; m.v.x += Math.cos(e.yaw) * s * 6; m.v.z -= Math.sin(e.yaw) * s * 6; m.v.y += 1.5; } SOM.toca('montaria_corrente', e.x, e.z); };
/* depois do clipe e das molas: respiração do costado, tranco na cabeça, lanças que renascem, rédeas */
function extras(e, dt) {
  const b = e.c.bones, m = e.mem; m.ar = (m.ar ?? 0) + dt * (e.est === 'dorme' ? .26 : e.est === 'aberto' ? 1.5 : e.est === 'golpe' ? 1.2 : e.fase === 2 ? .95 : .7); const s = e.vivo ? Math.sin(m.ar * 2 * PI) : m.fole ?? 0; b.costela?.scale.set(1 + .055 * s, 1 + .035 * s, 1);
  const t = e.tr; t.vx += (-t.x * 130 - t.vx * 11) * dt; t.vy += (-t.y * 130 - t.vy * 11) * dt; t.x += t.vx * dt; t.y += t.vy * dt; (e.c.add.neck ??= new T.Quaternion()).setFromEuler(eu.set(t.x * .9, t.y * .7, 0)); (e.c.add.head ??= new T.Quaternion()).setFromEuler(eu.set(t.x * .6, t.y * .5, 0));
  for (const l of e.lancas) { if (l.t > 0) { l.t -= dt; l.b.scale.setScalar(Math.max(.001, sm(1.6, 0, l.t))); } } correntes(e, dt);
}

/* ------------------------------------------------------------ pedras da arena */
const quebradas = [];
J.montariaPedras = () => {
  const z = J.z; if (z.mem.pedrasM) return z.mem.pedrasM; const l = z.mem.pedrasM = []; const poe = p => { p.inteira = true; p.obs = J.obstaculo({ x: p.x, z: p.z, r: p.r, pedraM: p }); l.push(p); return p; };
  for (let i = 1; i <= 5; i++) { const g = z.pecas?.['pedra' + i]; if (!g) continue; g.updateWorldMatrix(true, true); const b = new T.Box3().setFromObject(g); if (b.isEmpty()) continue; const s = b.getSize(V3()), c = b.getCenter(V3()); poe({ g, x: c.x, z: c.z, alto: s.y, r: clamp((s.x + s.z) / 4 * .86, .6, 1.9), mat: null }); }
  if (!l.length) { const m = z.marcas?.montaria, cx = m?.[0] ?? 0, cz = m?.[1] ?? 0; for (let i = 0; i < 5; i++) { const a = (i + .35) / 5 * 2 * PI, x = cx + Math.sin(a) * 8.2, q = cz + Math.cos(a) * 8.2, g = new T.Group(); g.position.set(x, chao(x, q), q); z.grupo.add(g); const p = poe({ g, x, z: q, alto: 2.3, r: 1.05, mat: null }); J.fazMaterial('pedra').then(mat => { if (J.z !== z) return; const geo = new T.IcosahedronGeometry(1, 1), v = geo.attributes.position; for (let j = 0; j < v.count; j++) { A.fromBufferAttribute(v, j); const k = 1 + .22 * Math.sin(A.x * 5.1 + i) * Math.cos(A.y * 4.3 + A.z * 3.7 + i * 2); v.setXYZ(j, A.x * 1.02 * k, 1.05 + A.y * 1.35 * k, A.z * .98 * k); } geo.computeVertexNormals(); geo.setAttribute('ao', new T.BufferAttribute(new Float32Array(v.count).map((_, j) => clamp(.45 + v.getY(j) * .35, .4, 1)), 1)); const o = new T.Mesh(geo, mat); o.rotation.y = i * 1.7; g.add(o); }); } }
  return l;
};
const refazPedras = () => { for (const p of J.montariaPedras()) if (!p.inteira) { p.inteira = true; p.g.visible = true; J.dinamicos.includes(p.obs) || J.obstaculo(p.obs); } };
function quebraPedra(p, dx, dz) {
  p.inteira = false; J.semObstaculo(p.obs); p.g.visible = false; const y = chao(p.x, p.z), z = J.z; SOM.toca('montaria_pedra', p.x, p.z); J.treme(1.35); J.congela(.10); J.poeira(p.x, y + .9, p.z, 18, { s: 1.7, v: 3.4, l: 1.4, cor: [.24, .21, .27], a: .6 }); J.faisca(p.x, y + 1, p.z, 22, [1, .75, .4], { v: 4.5 });
  J.fazMaterial('pedra').then(mat => { if (J.z !== z) return; const l = []; for (let i = 0; i < 11; i++) { const g = new T.DodecahedronGeometry(1, 0), n = g.attributes.position.count; g.setAttribute('ao', new T.BufferAttribute(new Float32Array(n).fill(.8), 1)); const m = new T.Mesh(g, mat), e = R(.16, .46) * p.r; m.scale.set(e * R(.8, 1.3), e * R(.7, 1.1), e); m.position.set(p.x + R(-.6, .6) * p.r, y + R(.3, 1) * p.alto * .8, p.z + R(-.6, .6) * p.r); m.rotation.set(R(6), R(6), R(6)); z.grupo.add(m); l.push({ m, e, vx: dx * R(1, 6) + R(-2.6, 2.6), vz: dz * R(1, 6) + R(-2.6, 2.6), vy: R(1.5, 5), g: [R(-7, 7), R(-7, 7)] }); }
    const f = dt => { let vivo = false; for (const q of l) { if (q.fim) continue; vivo = true; q.vy -= 15 * dt; q.m.position.x += q.vx * dt; q.m.position.y += q.vy * dt; q.m.position.z += q.vz * dt; q.m.rotation.x += q.g[0] * dt; q.m.rotation.z += q.g[1] * dt; const h = chao(q.m.position.x, q.m.position.z, q.e * .45); if (q.m.position.y < h) { q.m.position.y = h; if (q.vy < -3) J.poeira(q.m.position.x, h, q.m.position.z, 1, { s: .5 }); q.vy *= -.28; q.vx *= .5; q.vz *= .5; q.g[0] *= .4; q.g[1] *= .4; if (Math.abs(q.vy) < .5) q.fim = true; } } if (!vivo) J.quadros = J.quadros.filter(x => x !== f); }; J.quadros.push(f); });
}

/* ------------------------------------------------------------ chuva de lanças */
const geoAviso = new T.CircleGeometry(1, 30).rotateX(-PI / 2); const avisos = new Set();
function aviso(x, z, r, dur, cor = [1, .30, .10]) { const m = new T.Mesh(geoAviso, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3, uniforms: { k: { value: 0 }, c: { value: V3(...cor) } }, vertexShader: 'varying vec2 p; void main(){ p=position.xz; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 p; uniform float k; uniform vec3 c; void main(){ float r=length(p); float a=smoothstep(.84,.94,r)*smoothstep(1.,.96,r)*.95+smoothstep(k,k-.10,r)*.42*step(r,.96); gl_FragColor=vec4(c*a*smoothstep(0.,.12,k),1.); }' })); m.scale.setScalar(r); m.position.set(x, chao(x, z, .07), z); m.renderOrder = 3; J.cena.add(m); avisos.add(m); const q = { m, t: 0, dur }; const f = dt => { q.t += dt; m.material.uniforms.k.value = clamp(q.t / dur, 0, 1); if (q.t >= dur) some(); }; const some = () => { J.cena.remove(m); avisos.delete(m); m.material.dispose(); J.quadros = J.quadros.filter(g => g !== f); }; J.quadros.push(f); return some; }
J.on('sai', () => { avisos.forEach(m => J.cena.remove(m)); avisos.clear(); });
const RAIO_L = 1.0;
function cai(e, x, z, dur) {
  aviso(x, z, RAIO_L, dur); const zona = J.z; J.depois(Math.max(0, dur - .34), () => { if (J.z !== zona) return; const m = new T.Mesh(e.geoL, e.matL), y = chao(x, z), vy = -38; SOM.toca('montaria_lanca', x, z); m.scale.setScalar(1.25);
    J.projetil({ x, y: y + 38 * .34, z, vx: .6, vy, vz: .5, r: .45, dano: 15, de: e, bloqueavel: false, malha: m, vida: 1.5, fantasma: true, fica: true, nome: 'lancas', aoBater(q, p) { SOM.toca('montaria_crava', x, z); J.poeira(x, y + .1, z, 4, { s: .8, v: 1.8 }); J.faisca(x, y + .15, z, 6, [1, .6, .3], { v: 2 }); J.treme(.25); if (!q && Math.hypot(P.x - x, P.z - z) < RAIO_L + .12) J.fere({ dano: 15, de: e, x, z, bloqueavel: false, empurra: 3, nome: 'lancas' }); m.position.set(x, y + .55, z); p.y = y + .55; let t = 0; const f = dt => { t += dt; m.rotation.z += Math.sin(t * 46) * .02 * Math.exp(-t * 5); if (t > 2.4) m.position.y -= dt * 1.2; if (t > 3.9) { J.cena.remove(m); J.quadros = J.quadros.filter(g => g !== f); } }; J.quadros.push(f); } }); });
}
function chuva(e) { const n = 8, pv = [P.x, P.z]; for (let i = 0; i < n; i++) J.depois(i * .15, () => { if (!e.vivo || P.est === 'morto') return; const l = e.lancas[i % e.lancas.length]; if (l.t <= 0) { e.c.ponto(l.b.name, [0, .2, 0], A); J.faisca(A.x, A.y, A.z, 6, [.8, .25, .15], { v: 2.2, up: 3 }); } l.t = R(4.5, 7); l.b.scale.setScalar(.001); SOM.toca('montaria_lanca', e.x, e.z); let x = P.x, z = P.z; if (i % 3 === 1) { x += P.vx * .55; z += P.vz * .55; } else if (i % 3 === 2) { const a = R(2 * PI), q = R(1.5, 3.4); x += Math.sin(a) * q; z += Math.cos(a) * q; } cai(e, x, z, 1.05); }); }

/* ------------------------------------------------------------ urro que apaga as tochas */
function apagaTochas(e, dur) { const m = e.mem; acende(e); m.apagadas = (J.luzes() ?? []).filter(l => l.k > 0 && !l.off && Math.hypot(l.p[0] - e.x, l.p[2] - e.z) < 20); for (const l of m.apagadas) { J.apaga(l, true); J.poeira(l.p[0], l.p[1] + .3, l.p[2], 3, { s: .7, l: 1.4, g: -.6, cor: [.2, .2, .24] }); } if (m.lant === undefined) { m.lant = J.lanterna.k; J.lanterna.k *= .30; } m.escuro = dur; }
function acende(e) { const m = e.mem; for (const l of m.apagadas ?? []) { J.apaga(l, false); J.faisca(l.p[0], l.p[1] + .2, l.p[2], 8, l.c, { v: 1, g: -1 }); } m.apagadas = null; if (m.lant !== undefined) { J.lanterna.k = m.lant; m.lant = undefined; } m.escuro = 0; }

/* o clipe girou ou andou com a raiz: passa isso para o bicho antes de trocar de clipe */
function assenta(e, clipe) { const c = e.c, b = c.list[0], q = b.userData.q; if (!q) return; A.copy(UM).applyQuaternion(q); const y = Math.atan2(A.x, A.z), dx = b.position.x - c.base.x, dz = b.position.z - c.base.z, s = Math.sin(e.yaw), k = Math.cos(e.yaw); e.x += k * dx + s * dz; e.z += -s * dx + k * dz; e.yaw += y; q.premultiply(qa.setFromEuler(eu.set(0, -y, 0))); b.position.x = c.base.x; b.position.z = c.base.z; if (clipe) c.play(clipe, { force: true, mix: .24 }); }

/* ------------------------------------------------------------ investida */
const VMAX = 11.5, pega = { x: 0, z: 0 };
function arranca(e, curva) {
  const m = e.mem, g = e.g; e.atravessa = true; m.co = { v: 7, ang: 0, passou: false, curva, dist: 0, casco: 0, ini: J.t }; e.mede(); const d = Math.max(.1, e.d - 2.3); g.hits[0].t[0] = Math.max(.04, d / 10.6 - .02); if (curva) { const s = m.ladoC, c = Math.max(3, e.d), f = 34 * G; m.co.w = s * VMAX * 2 * Math.sin(f) / c; m.co.fase = 0; } e.c.speed = 1;
}
function corre(e, dt, t) {
  const m = e.mem, o = m.co, g = e.g; o.v = Math.min(VMAX, o.v + dt * 16); e.c.speed = o.v / 9.5; e.mede();
  if (!o.passou) { if (o.curva) { const alvo = e.a - m.ladoC * 34 * G * clamp((e.d - 1.5) / 6, 0, 1); if (t < .22) e.vira(4.2, dt, alvo); else if (e.d > 2.2) { e.yaw += clamp(o.w * dt, -.09, .09); if (e.d > 3.7) e.vira(.8, dt); } } else if (e.d > 3.4) e.vira(t < .3 ? 2.4 : .75, dt); if (e.d < 2.6 || Math.abs(e.da) > 1.35) { o.passou = true; o.resta = o.curva && !m.segunda ? R(4.6, 5.6) : R(4.2, 5.4); } } else if (o.curva && o.resta > 1.5) e.yaw += o.w * dt * .5;
  const s = Math.sin(e.yaw), c = Math.cos(e.yaw), an = o.v * dt; e.x += s * an; e.z += c * an; o.dist += an; if (o.passou) o.resta -= an;
  /* quem corre de encontro ao bicho também apanha */
  if (t < g.hits[0].t[0] && !e.bateram[0] && e.alcanca(g.hits[0])) g.hits[0].t[0] = t;
  o.casco -= dt; if (o.casco <= 0) { o.casco = .11; SOM.toca('montaria_casco', e.x, e.z); J.poeira(e.x - s * .9 + R(-.4, .4), chao(e.x, e.z, .1), e.z - c * .9, 2, { s: 1.1, v: 1.6, l: .8, cor: [.20, .16, .24] }); J.treme(.28 * sm(14, 2, e.d)); }
  const fx = e.x + s * 1.75, fz = e.z + c * 1.75; for (const p of J.montariaPedras()) if (p.inteira && (Math.hypot(fx - p.x, fz - p.z) < p.r + .42 || Math.hypot(e.x - p.x, e.z - p.z) < p.r + .75)) return bate(e, p);
  pega.x = fx; pega.z = fz; if (J.empurra(pega, .55)) { e.x -= s * an; e.z -= c * an; J.treme(.7); J.poeira(fx, chao(fx, fz, .8), fz, 6, { s: 1.2, v: 2 }); SOM.toca('montaria_pisao', fx, fz); return para(e, true); }
  if (o.passou && o.resta <= 0 || t > 2.5) para(e, false);
}
function para(e, parede) { const m = e.mem, o = m.co; e.atravessa = false; m.vf = parede ? 2.5 : o.v; if (o.curva && !m.segunda && !parede && e.fase === 2) { m.segunda = true; return e.golpeia(m.ladoC > 0 ? 'volta' : 'voltaD'); } m.segunda = false; e.golpeia('freia'); }
function bate(e, p) { const s = Math.sin(e.yaw), c = Math.cos(e.yaw); e.atravessa = false; e.mem.segunda = false; quebraPedra(p, s, c); e.vx = -s * 5; e.vz = -c * 5; e.flash = .7; const dano = Math.min(24, e.vida - 1); e.vida -= dano; e.abre(4.2, { anim: 'tonto' }); SOM.toca('montaria_tonto', e.x, e.z); J.brilha({ x: p.x, y: 1.4, z: p.z }, [1, .6, .3], 8, 1.6, .35); if (!J.S.flags.montaria_dica) { J.S.flags.montaria_dica = 1; UI.nota('Montaria ficou tonta'); } J.emite('montaria_pedra', e, p); }
const derrapa = (e, dt, t, dur, v0) => { const v = v0 * Math.max(0, 1 - t / dur) ** 1.35, s = Math.sin(e.yaw), c = Math.cos(e.yaw); e.x += s * v * dt; e.z += c * v * dt; if (v > 1.5 && R() < dt * 26) J.poeira(e.x + s * R(.2, 1.2), chao(e.x, e.z, .1), e.z + c * R(.2, 1.2), 2, { s: 1.2, v: 1.4, l: .9, cor: [.20, .16, .24] }); };

/* ------------------------------------------------------------ escolha do golpe: posição do jogador, memória e fase */
const rep = (e, n) => { const h = e.mem.hist ?? [], b = n.replace(/D$|E$/, ''); return h[0] === b ? .22 : h[1] === b ? .6 : 1; }, peso = (n, p) => e => p * rep(e, n), ad = e => Math.abs(e.da);
const poeiraPata = (l, f, n = 5) => e => { const [x, y, z] = mundo(e, l, .1, f); J.poeira(x, y, z, n, { s: 1, v: 1.9, l: .9, cor: [.22, .17, .22], dir: [-Math.sin(e.yaw) * 1.6, .5, -Math.cos(e.yaw) * 1.6] }); };
const gancho = d => ({ anim: d > 0 ? 'gancho' : 'ganchoD', dur: 1.2, dano: 17, alcTotal: 1.9, hits: [{ t: [.50, .57], raio: .80, frente: 1.65, lado: -.45 * d, empurra: 5 }, { t: [.55, .65], raio: .95, frente: 1.75, lado: .62 * d, empurra: 5 }], giroAte: .40, giro: 1.7, avanco: [[.46, .62, .45]], de: [0, 2.0], ang: 80, peso: peso('gancho', 2.6), se: e => e.da * d > -.12, rec: [.35, .8], som: 'montaria_gancho', eventos: [[.46, 'montaria_varre']], mix: .1 });
const giro = d => ({ anim: d > 0 ? 'giro' : 'giroD', dur: 1.65, dano: 22, alcTotal: 2.1, hits: [{ t: [.74, .84], raio: 1.05, lado: 1.65 * d, frente: .25, empurra: 8 }, { t: [.82, .94], raio: 1.0, lado: .95 * d, frente: -1.55, empurra: 8 }], giroAte: 0, de: [0, 2.0], ang: 180, se: e => ad(e) > .80 && ad(e) < 2.70 && e.da * d > 0, peso: peso('giro', 5), rec: [.4, .9], som: 'montaria_giro', eventos: [[.64, 'montaria_roda'], [.80, poeiraPata(.8 * d, .6)], [1.12, poeiraPata(0, -1.2, 6)]], mix: .1, segue: e => { assenta(e); return e.fase === 2 && R() < .45 && (e.mede(), ad(e) < .7 && e.d < 3.6) ? 'presada' : null; }, fim: e => e.c.play('idle', { force: true, mix: .24 }) });
const curva = d => ({ anim: d > 0 ? 'curva' : 'curvaE', dur: 1.0, hits: [], fase: 2, giroAte: 0, de: [3.3, 16], ang: 70, peso: peso('curva', 4.8), se: () => R() < .5 === d > 0, som: 'montaria_corrente', eventos: [[.02, e => { e.mem.ladoC = d; e.mem.segunda = false; puxao(e, .4); }], [.42, e => puxao(e, .5)], [.74, espora], [.62, poeiraPata(-.4 * d, .6)]], quadro: (e, dt, a, t) => { if (t < .88) e.vira(2.3, dt, e.a - d * 34 * G * clamp((e.d - 1.5) / 6, 0, 1)); }, segue: 'corridaC', mix: .1 });
/* atropelado: vai para o lado em que já estava, não na frente do focinho */
const atropela = (e, r) => { if (r !== 'ferido' && r !== 'bloqueou') return; const s = Math.sin(e.yaw), c = Math.cos(e.yaw), l = c * (P.x - e.x) - s * (P.z - e.z) >= 0 ? 1 : -1, k = r === 'ferido' ? 1 : .8; P.vx = (c * l * 19 + s * 6) * k; P.vz = (-s * l * 19 + c * 6) * k; e.mem.solto = J.t + .75; e.mem.co.passou = true; e.mem.co.resta = 5; if (r === 'ferido') J.congela(.08); };
const corrida = c => ({ anim: 'galope', dur: 3, livre: true, so: true, dano: c ? 25 : 28, hits: [{ t: [.1, 3], raio: .95, frente: 1.4, empurra: 11, aoAcertar: atropela }], giroAte: 0, alcTotal: 5, som: 'montaria_bufa', entra: e => arranca(e, c), quadro: (e, dt, a, t) => corre(e, dt, t), mix: .1 });
const volta = d => ({ anim: d > 0 ? 'volta' : 'voltaD', dur: .98, hits: [], so: true, giroAte: 0, som: 'montaria_puxa', eventos: [[.04, e => { puxao(e, .3); }], [.1, 'montaria_freia'], [.70, espora]], quadro: (e, dt, a, t) => derrapa(e, dt, t, .55, Math.min(e.mem.vf, 8)), segue: e => { assenta(e); e.mem.ladoC *= -1; return 'corridaC'; }, mix: .08 });
const GOLPES = {
  presada: { dur: 1.6, dano: 24, alcTotal: 2.3, hits: [{ t: [.79, .90], raio: .85, frente: 1.75, empurra: 8 }], giroAte: .64, giro: 1.5, avanco: [[.66, .86, .8]], de: [0, 2.7], ang: 50, peso: peso('presada', 3.4), rec: [.4, .9], som: 'montaria_presada', eventos: [[.74, 'montaria_rasga'], [1.14, 'montaria_casco']], mix: .1, segue: e => { e.mede(); return R() < (e.fase === 2 ? .5 : .28) && e.d < 3.9 && ad(e) < 1.1 ? (e.da > 0 ? 'gancho' : 'ganchoD') : null; } },
  gancho: gancho(1), ganchoD: gancho(-1), giro: giro(1), giroD: giro(-1),
  coice: { dur: 1.6, dano: 26, alcTotal: 2.4, hits: [{ t: [.76, .92], raio: .86, frente: -1.95, empurra: 11 }], giroAte: 0, de: [0, 2.0], ang: 180, se: e => ad(e) > 2.55, peso: peso('coice', 6), rec: [.4, .9], som: 'montaria_coice', eventos: [[.70, 'montaria_solta'], [.70, poeiraPata(0, -1, 6)], [1.2, 'montaria_casco'], [1.2, poeiraPata(0, -1, 4)]], mix: .1 },
  pisao: { dur: 2.0, dano: 24, alcTotal: 4.5, hits: [{ t: [1.11, 1.20], raio: 1.05, frente: 1.3, empurra: 7 }], giroAte: .86, giro: 1.5, de: [0, 3.2], ang: 180, peso: e => (ad(e) < 1.31 ? 1.9 : ad(e) > 2.55 ? 1.6 : .5) * rep(e, 'pisao'), cd: 7, rec: [.5, 1.], som: 'montaria_ergue', mix: .12, eventos: [[1.13, e => { const [x, y, z] = mundo(e, 0, 0, .75); SOM.toca('montaria_pisao', x, z); J.treme(1.1); J.poeira(x, y + .1, z, 14, { s: 1.5, v: 3.4, l: 1.1, cor: [.22, .18, .25] }); J.onda({ x, z, r0: .8, r1: 9.5, dur: 1.0, dano: 14, de: e, cor: [1, .62, .25] }); if (e.fase === 2) J.depois(.42, () => { if (e.vivo && J.modo === 'jogo') { SOM.toca('montaria_casco', x, z); J.onda({ x, z, r0: .8, r1: 9.5, dur: 1.05, dano: 12, de: e, cor: [1, .4, .15] }); } }); }]] },
  investida: { anim: 'raspa', dur: 1.3, hits: [], giroAte: 1.16, giro: 2.4, de: [2.5, 24], ang: 62, peso: e => (e.fase === 1 ? 5 : 1.8) * rep(e, 'investida'), som: 'montaria_raspa', eventos: [[.5, poeiraPata(-.36, -.1)], [.95, poeiraPata(-.36, -.1, 7)]], segue: 'corrida', mix: .14 },
  corrida: corrida(false), curva: curva(1), curvaE: curva(-1), corridaC: corrida(true), volta: volta(1), voltaD: volta(-1),
  freia: { dur: 1.2, hits: [], so: true, giroAte: 0, som: 'montaria_freia', quadro: (e, dt, a, t) => derrapa(e, dt, t, .72, Math.min(e.mem.vf ?? 6, 10)), rec: [.3, .9], mix: .07 },
  lancas: { anim: 'sacode', dur: 2.2, hits: [], fase: 2, giroAte: 0, de: [0, 14], ang: 180, peso: e => 3 * rep(e, 'lancas'), cd: 11, rec: [.2, .6], som: 'montaria_sacode', eventos: [[.86, chuva]], mix: .12 },
  urro: { dur: 2.3, dano: 8, alcTotal: 3.4, hits: [{ t: [.93, 1.04], raio: 2.6, frente: 1.1, empurra: 13 }], fase: 2, giroAte: .8, giro: 2, de: [0, 14], ang: 90, peso: e => e.mem.escuro > 0 ? 0 : 2.4 * rep(e, 'urro'), cd: 24, rec: [.1, .4], som: 'montaria_inspira', eventos: [[.90, 'montaria_urro'], [.95, e => { J.treme(.9); apagaTochas(e, 7.5); const [x, y, z] = mundo(e, 0, 1.2, 1.9); J.poeira(x, y, z, 8, { s: 1, v: 1, l: .7, dir: [Math.sin(e.yaw) * 7, 0, Math.cos(e.yaw) * 7], cor: [.3, .28, .34], a: .35 }); }]], mix: .14, segue: e => { e.mede(); return e.d > 3.6 ? (R() < .5 ? 'curva' : 'curvaE') : null; } }
};
for (const [n, g] of Object.entries(GOLPES)) { const f = g.entra; g.entra = e => { if (!g.so) { (e.mem.hist ??= []).unshift(n.replace(/D$|E$/, '')); e.mem.hist.length = Math.min(3, e.mem.hist.length); } f?.(e); }; }

/* ------------------------------------------------------------ cérebro */
function cerebro(e, dt) {
  const m = e.mem, dl = e.d - e.raio, a = ad(e); if (m.pend && e.fase === 1) return e.muda('redeas'); if (e.cd <= 0) { const n = e.sorteia(); if (n) return e.golpeia(n); }
  m.it = (m.it ?? 0) - dt; if (m.it <= 0) { m.it = R(.9, 2); const r = R(); m.int = dl < 2.2 ? (r < .4 ? 'recua' : 'encara') : r < .55 ? 'ronda' : 'encara'; m.ls = e.da > 0 ? 1 : -1; if (R() < .4) m.ls *= -1; }
  const roda = () => { const s = e.da > 0 ? 1 : -1, v = clamp(a * 2.2, .5, e.fase === 2 ? 1.75 : 1.45); e.yaw += s * Math.min(a, v * dt); e.anim(s > 0 ? 'gira' : 'giraD', { speed: v / (78 * G) }); };
  if (a > .42) return roda();
  if (dl > 6.5 || e.cd <= 0 && dl > 2.6) { e.vira(1.5, dt); return e.anda(dl > 6 ? 3.6 : 1.9, dt, e.yaw, dl > 6 ? 'corre' : 'walk'); }
  if (m.int === 'recua' && dl < 3.4) { e.vira(1.2, dt); return e.anda(1.1, dt, e.yaw + PI, 're'); }
  if (m.int === 'ronda') { e.vira(1.3, dt); return e.anda(1.0, dt, e.a + m.ls * PI / 2, m.ls > 0 ? 'lado' : 'ladoE'); }
  if (dl > 3.2) { e.vira(1.3, dt); return e.anda(1.35, dt); } e.vira(.6, dt); e.anim('idle');
}
/* corpo comprido: tira o jogador de dentro da cabeça e da garupa (o núcleo só conhece um círculo) */
function capsula(e) {
  if (!e.vivo || P.est === 'morto' || J.modo !== 'jogo' || e.mem.solto > J.t || e.est === 'golpe' && /^(giro|coice)/.test(e.gn)) return;
  const s = Math.sin(e.yaw), c = Math.cos(e.yaw), dx = P.x - e.x, dz = P.z - e.z, f = s * dx + c * dz, l = c * dx - s * dz, k = clamp(f, -1.10, 1.65), d = Math.hypot(l, f - k), r = k > .8 ? .90 : .98; if (d >= r || d < .001 || e.atravessa && (f > .2 || P.est === 'esquiva')) return;
  const q = (r - d) / d, x = P.x + (c * l + s * (f - k)) * q, z = P.z + (-s * l + c * (f - k)) * q; P.x = x; P.z = z; J.empurra(P, .34); if (e.atravessa) return;
  e.x -= clamp(x - P.x, -.12, .12); e.z -= clamp(z - P.z, -.12, .12);          // jogador espremido na parede: quem cede é o bicho
}

/* ------------------------------------------------------------ cenas: entrada, transição e morte */
const tomada = (e, l) => l.map(q => ({ ...q, p: mundo(e, ...q.p), a: mundo(e, ...q.a), ...(q.vai ? { vai: mundo(e, ...q.vai) } : {}), ...(q.a2 ? { a2: mundo(e, ...q.a2) } : {}) }));
/* o HUD some nas cenas: o nome entra na própria camada da cena e vai embora com ela */
function letreiro(a, b) { const c = document.querySelector('#cena'); if (!c || J.modo !== 'cena') return; c.querySelector('.montariaNome')?.remove(); const d = document.createElement('div'); d.className = 'montariaNome'; d.style.cssText = 'position:absolute;left:0;right:0;bottom:15vh;text-align:center;opacity:0;transition:opacity .45s;text-shadow:0 3px 0 #0a0508,0 0 12px #0a0508'; d.innerHTML = `<div style="font:700 clamp(2.4rem,7vw,5rem)/1 'Grenze Gotisch',serif;color:#f3e6c8">${a}</div><div style="font-size:clamp(1rem,2vw,1.35rem);margin-top:.35rem;color:#e2cd9f">${b}</div>`; c.append(d); void d.offsetWidth; d.style.opacity = 1; }
const ROT_CHEIO = [['levanta', 1, .9], ['fareja', 1], ['urro', 1.05]], ROT_CURTO = [['urro', 1.15]];
const estados = {
  entrada: { firme: true,
    entra(e) { const v = J.S.flags.montaria_vista; e.mem.rot = (v ? ROT_CURTO : ROT_CHEIO).slice(); e.mem.esp = v ? 0 : .9; e.mem.passoR = -1; e.intocavel = true; if (e.d === undefined) e.mede(); e.yaw = Math.atan2(P.x - e.x, P.z - e.z); J.S.flags.montaria_vista = 1; e.poe(); const fim = () => { if (e.est === 'entrada') e.muda('caca'); }, nome = () => { if (e.est === 'entrada') letreiro(e.k.nome, e.k.titulo); };
      if (!filma()) return; if (v) { J.filma(tomada(e, [{ p: [1.5, .9, 5.4], a: [0, 1.35, 1], vai: [.9, .8, 4.3], fov: 46, t: 2.05 }]), () => { document.querySelector('.montariaNome')?.remove(); fim(); }); nome(); } else { J.depois(6.9, nome); J.filma(tomada(e, [{ p: [3.1, 1.0, -1.7], a: [.1, .75, -.1], vai: [3.0, 1.35, 1.3], a2: [0, 1.15, .7], fov: 44, t: 3.3 }, { p: [1.25, 1.25, 4.7], a: [0, 1.15, 1.6], vai: [.65, 1.3, 4.0], a2: [-.15, 1.2, 1.6], fov: 40, t: 3.55 }, { p: [-1.6, .55, 4.6], a: [0, 1.45, .8], vai: [-1.1, .65, 3.7], fov: 50, t: 2.35 }]), () => { document.querySelector('.montariaNome')?.remove(); fim(); }); } },
    quadro(e, dt) { const m = e.mem; if (m.esp > 0) { m.esp -= dt; e.anim('deitado'); return; } if (m.passoR < 0 || e.c.done) { m.passoR++; const q = m.rot[m.passoR]; if (!q) return e.muda('caca'); e.anim(q[0], { force: true, speed: q[1], mix: .25 }); m.foi = 0; const s = { levanta: 'montaria_geme', fareja: 'montaria_fareja', urro: 'montaria_inspira' }[q[0]]; SOM.toca(s, e.x, e.z); } const c = e.c; if (c.cur === 'urro' && c.t > .9 && !m.foi) { m.foi = 1; SOM.toca('montaria_urro', e.x, e.z); J.treme(1); espora(e); } if (c.cur === 'levanta' && c.t > 1.9 && !m.foi) { m.foi = 1; SOM.toca('montaria_corrente', e.x, e.z); poeiraPata(0, -.8)(e); } },
    sai(e) { e.intocavel = false; e.cd = .7; } },
  redeas: { firme: true,
    entra(e) { const m = e.mem; m.pend = false; m.foiR = 0; e.intocavel = true; e.atravessa = false; e.fase = 2; e.post = 0; e.anim('redeas', { force: true, mix: .22 }); SOM.toca('montaria_geme', e.x, e.z); J.projeteis.filter(p => p.de === e).forEach(p => { p.vida = 0; }); if (filma()) { const s = J.cam.position.x * Math.cos(e.yaw) - 0 > e.x * Math.cos(e.yaw) ? 1 : -1; J.filma(tomada(e, [{ p: [3.0 * s, 2.75, -2.7], a: [0, 1.85, .25], vai: [2.7 * s, 2.7, -2.1], fov: 40, t: 1.12 }, { p: [4.1 * s, 1.25, 2.1], a: [0, 1.75, .35], vai: [3.7 * s, 1.1, 2.7], fov: 48, t: 1.80 }, { p: [.9 * s, .55, 4.7], a: [0, 1.9, .5], vai: [.55 * s, .6, 3.9], a2: [0, 1.75, .5], fov: 52, t: 1.75 }]), () => { if (e.est === 'redeas') e.muda('caca'); }); } },
    quadro(e, dt) { const m = e.mem, t = e.c.t; const faz = (k, q, f) => { if (t >= q && m.foiR < k) { m.foiR = k; f(); } }; faz(1, .55, () => { espora(e); }); faz(2, 1.0, () => { e.rd.alvo = 1; puxao(e, .5); J.treme(.5); J.faisca(...e.c.ponto('sela', [0, .7, 0], A).toArray(), 18, [1, .7, .3], { v: 1.6, g: -.4 }); }); faz(3, 1.96, () => { puxao(e, .4); J.treme(.7); }); faz(4, 2.6, () => { SOM.toca('montaria_pisao', e.x, e.z); poeiraPata(0, .8, 9)(e); J.treme(.8); }); faz(5, 3.0, () => { SOM.toca('montaria_urro', e.x, e.z); J.treme(1.1); }); if (e.c.done) e.muda('caca'); },
    sai(e) { e.intocavel = false; e.rd.alvo = 1; e.cd = .25; e.cds.urro = J.t + 9; e.cds.lancas = J.t + 3; } }
};
J.on('chefe', e => { if (e?.tipo === 'montaria' && e.est !== 'entrada' && filma()) e.muda('entrada'); });
J.on('acordou', e => { if (e?.tipo === 'montaria' && J.chefeAtual !== e) { e.c.play('idle', { force: true, mix: .3 }); J.chefe(e, { muros: e.o.muros }); } });

/* a morte: o corpo tomba; a sela não aceita, sobe sozinha, puxa a cabeça duas vezes e só então cai */
function morte(e, dt) {
  const m = e.mem, q = m.mo; q.t += dt; const t = q.t, faz = (k, s, f) => { if (t >= s && q.k < k) { q.k = k; f(); } };
  faz(1, .95, () => { SOM.toca('montaria_casco', e.x, e.z); poeiraPata(.4, .6)(e); }); faz(2, 2.0, () => { SOM.toca('montaria_tomba', e.x, e.z); poeiraPata(0, .7, 8)(e); J.treme(.4); }); faz(3, 2.55, () => SOM.toca('montaria_geme', e.x, e.z)); faz(4, 3.92, () => { SOM.toca('montaria_tomba', e.x, e.z); const [x, y, z] = mundo(e, -1.2, .1, 0); J.poeira(x, y, z, 18, { s: 1.7, v: 2.8, l: 1.5, cor: [.22, .18, .25] }); J.treme(1.1); });
  m.fole = t < 3.9 ? Math.sin(t * 7) : t < 5.4 ? .7 * Math.sin((t - 3.9) * 4.2) * (1 - (t - 3.9) / 1.6) : 0;
  faz(5, 4.55, () => { const b = e.c.bones; b.sela.updateWorldMatrix(true, false); const s = q.sela = new T.Mesh(recorta(J.K[e.k.malha ?? 'montaria'], ['sela', 'estribo.R', 'estribo.L']), matSolto(J.K.montaria)); s.frustumCulled = false; b.sela.matrixWorld.decompose(s.position, s.quaternion, A); q.p0 = s.position.clone(); q.q0 = s.quaternion.clone(); q.q1 = new T.Quaternion().setFromEuler(eu.set(0, e.yaw, 0)); const [x, , z] = mundo(e, -.75, 0, -.05); q.p1 = V3(x, chao(x, z, 1.72), z); J.z.grupo.add(s); for (const n of ['sela', 'estribo.R', 'estribo.L']) b[n].scale.setScalar(.0001); e.rd.selaSolta = s; e.rd.alvo = 1; J.faisca(s.position.x, s.position.y, s.position.z, 16, [1, .75, .3], { v: 2 }); SOM.toca('montaria_puxa', e.x, e.z); });
  if (q.sela && q.k < 8) { const k = sm(4.55, 5.35, t), s = q.sela; s.position.lerpVectors(q.p0, q.p1, k); s.position.y += Math.sin(t * 2.6) * .04 * k; s.quaternion.slerpQuaternions(q.q0, q.q1, k); s.rotateX(-.22 * e.rd.puxa * k); s.rotateZ(Math.sin(t * 3.3) * .05 * k); }
  faz(6, 5.55, () => { puxao(e, 1.5); }); faz(7, 6.35, () => { puxao(e, 2.2); J.treme(.3); });
  faz(8, 7.35, () => { e.rd.alvo = 0; e.rd.solta = true; e.rd.selaSolta = q.sela; q.vy = 0; q.gx = .5; SOM.toca('montaria_corrente', e.x, e.z); });
  if (q.k >= 8 && !q.fim) { const s = q.sela, y = chao(s.position.x, s.position.z); if (!q.bateu) { q.vy -= 13 * dt; s.position.y += q.vy * dt; s.rotateZ(dt * .9); s.rotateX(dt * .35); if (s.position.y < y + .52) { s.position.y = y + .52; q.bateu = t; q.qb = s.quaternion.clone(); SOM.toca('montaria_sela', s.position.x, s.position.z); J.treme(.45); J.poeira(s.position.x, y, s.position.z, 9, { s: 1, v: 2 }); J.faisca(s.position.x, y + .3, s.position.z, 12, [1, .8, .4], { v: 2.4 }); fimMorte(e); } } else { const u = t - q.bateu, w = Math.exp(-u * 1.9) * Math.sin(u * 7.5) * .34; s.quaternion.copy(q.qb).slerp(qa.setFromEuler(eu.set(.12, e.yaw + .25, .62, 'YXZ')), sm(0, .7, u)); s.rotateZ(w); s.position.y = lerp(y + .52, y + .40, sm(0, .6, u)); if (u > 4) q.fim = true; } }
}
function fimMorte(e) { if (e.mem.avisou) return; e.mem.avisou = true; J.emite('montaria_morta', e); }

/* ------------------------------------------------------------ ficha */
J.tipo('montaria', {
  malha: 'montaria', nome: 'Montaria', titulo: 'O primeiro bicho que saiu do escudo', chefe: true, vida: 620, postura: 210, postVolta: 6, peso: 6, vel: 1.35, velCorre: 3.6, giro: 1.5, raio: 1.0, altura: 2.35, cobres: 160, mat: 'carne', cor: [.9, .28, .14], po: [.20, .06, .05], opt: { warm: .12, key: .95, fill: 1 }, some: 6.2, somMorte: 'montaria_morre',
  molas: { 'ear.R': { k: 130, a: 8, max: 38 }, 'ear.L': { k: 130, a: 8, max: 38 }, tail: { k: 70, a: 5, max: 55 }, tail2: { k: 45, a: 4, g: 3, max: 70 }, crina1: { k: 170, a: 7, max: 16 }, crina2: { k: 170, a: 7, max: 16 }, crina3: { k: 190, a: 7, max: 14 }, 'manta.R': { k: 60, a: 5, g: 1, max: 22 }, 'manta.L': { k: 60, a: 5, g: 1, max: 22 }, 'estribo.R': { k: 26, a: 1.8, g: 5, max: 65 }, 'estribo.L': { k: 26, a: 1.8, g: 5, max: 65 }, fita: { k: 24, a: 2.6, g: 1, max: 80 }, gril0: { k: 20, a: 2.4, g: 9, max: 110 }, gril1: { k: 20, a: 2.4, g: 9, max: 110 }, lanca1: { k: 260, a: 5, max: 9 }, lanca2: { k: 260, a: 5, max: 9 }, lanca3: { k: 240, a: 5, max: 9 }, lanca4: { k: 260, a: 5, max: 9 }, lanca5: { k: 260, a: 5, max: 9 }, lanca6: { k: 260, a: 5, max: 9 } },
  golpes: GOLPES, estados, cerebro,
  /* couro de javali: golpe leve entra pouco, golpe pesado entra quase todo; a lama do pelo abafa o fogo e as chaminhas soltas não desequilibram um bicho desse tamanho. Tonta ou aberta, entra tudo */
  defesa(e, i) { if (i.tipo === 'fatuo') i.postura = 1; return e.est === 'aberto' ? 1 : clamp(1 - (5.4 / Math.max(1, i.dano)) ** 2, .4, .94) * (i.fogo || /fatuo|brasa/.test(i.tipo) ? .82 : 1); },
  dorme(e) { e.anim('deitado'); },
  nasce(e) {
    const k = J.K.montaria, d = k.d, c = e.c; espelha(d); e.rd = rediasDe(e); e.tr = { x: 0, y: 0, vx: 0, vy: 0 }; e.geoL = lancaSolta(k); e.matL = matSolto(k); e.lancas = [1, 2, 3, 4, 5, 6].map(i => ({ b: c.bones['lanca' + i], t: 0 }));
    const si = k.g.attributes.skinIndex, po = k.g.attributes.position; for (const m of c.molas) if (/^(crina|lanca|ear|fita|estribo|gril1|tail2|manta)/.test(m.b.name)) { const j = osso(d, m.b.name), h = casa(d, m.b.name), o = V3(); let n = 0; for (let i = 0; i < po.count; i++) if (si.getX(i) === j) { o.x += po.getX(i); o.y += po.getY(i); o.z += po.getZ(i); n++; } if (n) { o.multiplyScalar(1 / n).sub(h); if (o.length() > .02) m.d = o.setLength(Math.max(.18, o.length())); } }
    const up = c.update.bind(c); c.update = (dt, fixo) => { up(dt, e.est === 'golpe' && e.g?.livre ? undefined : fixo); extras(e, dt); }; c.play('deitado', { force: true }); refazPedras();
  },
  aoLevar(e) { if (e.fase === 1 && e.vida <= e.vidaMax * .55) { e.vida = Math.max(e.vida, e.vidaMax * .40); if (e.est === 'aberto') e.mem.pend = true; else if (e.est !== 'redeas') { e.g = null; e.muda('redeas'); } } },
  aoFechar(e) { if (e.mem.pend && e.fase === 1) e.mem.pend = true; },
  aoMorrer(e) {
    const m = e.mem, s = Math.sin(e.yaw), c = Math.cos(e.yaw); acende(e); e.intocavel = false; if (e.atravessa) { e.vx += s * 9; e.vz += c * 9; } e.atravessa = false; m.mo = { t: 0, k: 0 }; e.rd.alvo = 0; J.S.flags.montaria_morta = 1; J.lasca(2); J.salva();
    if (filma()) J.filma(tomada(e, [{ p: [4.4, 1.15, 2.4], a: [0, 1.15, .3], vai: [3.6, .85, 3.1], a2: [-.2, .8, .4], fov: 46, t: 5.4 }, { p: [1.9, .75, 3.5], a: [-.4, 1.25, .1], vai: [1.5, .95, 3.0], a2: [-.6, 1.1, 0], fov: 46, t: 5.2 }]), () => {});
  },
  aoRemover(e) { acende(e); if (e.mem.mo) fimMorte(e); },
  sempre(e, dt) { const m = e.mem; if (m.mo) return morte(e, dt); if (m.escuro > 0 && (m.escuro -= dt) <= 0) acende(e); capsula(e);
    if (e.fase === 2 && e.est === 'caca' && (m.jt = (m.jt ?? 2) - dt) <= 0) { m.jt = R(1.6, 3.4); puxao(e, R(.35, .8)); if (R() < .5) espora(e); }
    if ((e.est === 'caca' || e.est === 'volta') && /walk|corre|lado|re|gira/.test(e.c.cur)) { const p = Math.floor(e.c.p * 4); if (p !== m.pp) { m.pp = p; SOM.toca(e.c.cur === 'corre' ? 'montaria_casco' : 'montaria_passo', e.x, e.z); } } if (e.est === 'caca' && R() < dt * .35) { SOM.toca('montaria_bufa', e.x, e.z); e.c.ponto('snout', [0, -.25, .2], A); J.poeira(A.x, A.y, A.z, 2, { s: .4, v: .5, l: .6, cor: [.4, .4, .5], a: .28, g: -.2, dir: [Math.sin(e.yaw), -.4, Math.cos(e.yaw)] }); } }
});
/* quem volta ao lugar depois encontra a sela no chão */
J.on('entra', id => { if (id !== 'coutada' || !J.S.flags.montaria_morta || !J.K.montaria) return; const m = J.z.marcas.montaria; if (!m) return; const s = new T.Mesh(recorta(J.K.montaria, ['sela', 'estribo.R', 'estribo.L']), matSolto(J.K.montaria)); s.position.set(m[0], chao(m[0], m[1], .40), m[1]); s.rotation.set(.12, .8, .62, 'YXZ'); J.z.grupo.add(s); });
}
