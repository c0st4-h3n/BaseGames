/* Barão Teobaldo Varrasco: nobre caçador que está virando o javali do próprio escudo. Chefe final desta versão.
   Fase 1, o caçador: estocada, varrida, sequência de três (o último toque muda), laço que puxa, barrigada, trompa que chama dois sabujos uma vez.
   Metade da vida: quebra a lança no joelho e rasga a casaca. Fase 2, a caça: punhos no chão com onda, investida, presada, safanão, agarrão, salto que derruba os lustres.
   A zona chama: J.cria('barao', { x, z, yaw, id }) e, quando o jogador entra na sala, J.chefe(e, { muros }). Ele cuida da entrada, da troca de fase e da morte.
   Avisa: J.on('barao_morto', e => ...) depois da fala final; J.on('lustre_caiu', nome => ...). Usa se existirem: J.z.pecas.lustre1, lustre2 e a malha 'sabujo'. */
'use strict';
{
const { clamp, lerp, sm, angd, R, G, PI, T } = J, P = J.P, V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v0 = V3(), v1 = V3(), v2 = V3(), q0 = new T.Quaternion();

/* ------------------------------------------------------------ sons: cada golpe tem o seu aviso */
const { ruido, tom, def } = SOM;
const grunhe = (v, f0, f1, n, passo, g = .09) => { for (let i = 0; i < n; i++) tom(g * v, .015, passo * .95, f0 + (f1 - f0) * i / n + 9 * Math.sin(i * 2.1), f0 + (f1 - f0) * (i + 1) / n, 'sawtooth', i * passo); };
def('barao_passo', v => { ruido(.13 * v, .004, .13, 420, 90, 'lowpass'); tom(.16 * v, .004, .14, 72, 38); });
def('barao_ronca', v => { grunhe(v, 66, 52, 7, .07); ruido(.06 * v, .2, .35, 300, 180, 'bandpass', 4); });
def('barao_fareja', v => { [0, .17, .34, .51].forEach(t => setTimeout(() => ruido(.07 * v, .02, .08, 900, 1500, 'bandpass', 3), t * 1000)); });
def('barao_estocada', v => { ruido(.10 * v, .55, .2, 260, 620, 'bandpass', 3); grunhe(v, 70, 96, 8, .085, .05); });
def('barao_varrida', v => { ruido(.13 * v, .75, .2, 180, 420, 'bandpass', 2); tom(.07 * v, .7, .25, 82, 130, 'sawtooth'); });
def('barao_ergue', v => { ruido(.09 * v, .22, .12, 400, 1100, 'bandpass', 2); grunhe(v, 88, 120, 4, .07, .06); });
def('barao_ri', v => { [0, .13, .26, .39, .52].forEach((t, i) => tom((.11 - i * .012) * v, .02, .10, 118 - i * 7, 84, 'sawtooth', t)); });
def('barao_corta', v => { ruido(.24 * v, .035, .20, 380, 2600, 'bandpass', 1.3); tom(.12 * v, .02, .2, 130, 58); });
def('barao_laco', v => { [0, .37, .74].forEach(t => setTimeout(() => ruido(.11 * v, .15, .18, 420, 1500, 'bandpass', 2), t * 1000)); });
def('barao_corda', v => { ruido(.16 * v, .01, .14, 1700, 500, 'bandpass', 2); tom(.10 * v, .002, .2, 260, 120, 'triangle'); });
def('barao_trompa', v => { [[147, 0, .5], [147, .42, .18], [220, .58, .95]].forEach(([f, t, d]) => [1, 2, 3, 4].forEach((k, i) => tom(.14 / (i + 1) * v, .06, d, f * k, f * k * .985, i < 2 ? 'sawtooth' : 'triangle', t))); });
def('barao_urra', v => { grunhe(v, 150, 62, 12, .075, .13); ruido(.24 * v, .08, .9, 1100, 240, 'bandpass', 1.4); tom(.18 * v, .05, 1.0, 96, 44, 'square'); });
def('barao_guincha', v => { tom(.13 * v, .03, .45, 620, 1250, 'sawtooth'); tom(.08 * v, .03, .5, 930, 1700, 'square', .05); ruido(.12 * v, .05, .4, 2400, 1200, 'bandpass', 3); });
def('barao_raspa', v => { [.36, .72].forEach(t => setTimeout(() => ruido(.20 * v, .02, .22, 700, 260, 'bandpass', 1.4), t * 1000)); grunhe(v, 58, 110, 14, .078, .07); });
def('barao_soco', v => { ruido(.44 * v, .002, .30, 900, 70, 'lowpass'); tom(.42 * v, .002, .34, 92, 30); });
def('barao_inspira', v => { ruido(.12 * v, .4, .1, 320, 1300, 'bandpass', 2.4); tom(.05 * v, .35, .1, 120, 240, 'triangle'); });
def('barao_quebra', v => { ruido(.5 * v, .001, .10, 3200, 700, 'bandpass', .8); tom(.26 * v, .001, .10, 420, 120, 'square'); [.05, .09, .15].forEach(t => tom(.09 * v, .001, .06, 900 - t * 2000, 300, 'triangle', t)); });
def('barao_rasga', v => { [0, .05, .11, .18, .26].forEach((t, i) => setTimeout(() => ruido(.24 * v, .006, .10, 2600 - i * 260, 900, 'bandpass', 1), t * 1000)); });
def('barao_salto', v => { ruido(.12 * v, .4, .15, 200, 700, 'bandpass', 2); tom(.12 * v, .45, .15, 60, 150, 'sawtooth'); });
def('barao_range', v => { [0, .22, .41, .56, .68, .78].forEach((t, i) => tom(.05 * v, .02, .13, 640 + i * 60, 420, 'sawtooth', t)); });
def('barao_estilhaca', v => { ruido(.34 * v, .001, .5, 6200, 1600, 'highpass'); for (let i = 0; i < 9; i++) tom(.06 * v, .001, .22, 1500 + R(2600), 1200, 'triangle', R(.35)); tom(.34 * v, .002, .4, 110, 34); });
def('barao_dor', v => { grunhe(v, 128, 74, 4, .06, .11); });
def('barao_morre', v => { grunhe(v, 170, 46, 20, .1, .12); ruido(.2 * v, .1, 1.6, 700, 120, 'bandpass', 1.5); });

/* ------------------------------------------------------------ fala curta na tela, sem parar a luta */
const legenda = (t, s) => { const l = document.querySelector('#legenda'); if (l) l.style.bottom = J.modo === 'jogo' ? '25vh' : ''; UI.legenda?.(t, s); };      // na luta sobe, para não cair em cima da barra dele
let calado = 0; const diz = (t, s = 2.4, cd = 5) => { if (J.t < calado) return; calado = J.t + cd; legenda(t, s); for (let i = 0; i < Math.min(7, t.length / 6); i++) J.depois(i * .085, () => tom(.05, .01, .07, 92 + R(26), 74, 'sawtooth')); };
J.on('entra', () => { calado = 0; });

/* ------------------------------------------------------------ a roupa: o que some e o que cresce em cada fase */
const F2 = new Set(['idle2', 'walk2', 'corre2', 'lado2', 'ladoE2', 're2', 'dor2', 'aberto2', 'investida', 'punho1', 'punho2', 'punho3', 'punho3t', 'presada', 'safanao', 'agarra', 'segurando', 'salto', 'morre', 'fala', 'tomba']);
const ROUPA = ['x.hips', 'x.chest', 'x.barriga', 'x.arm.R', 'x.arm.L', 'x.fore.R', 'x.fore.L', 'aba_f.R', 'aba_f.L', 'aba_t.R', 'aba_t.L', 'trompa'], BICHO = ['y.chest', 'y.arm.L', 'crina', 'crina_h'];
function veste(e, dt = 0) {
  const c = e.c, m = e.mem, b = c.bones, bicho = e.fase === 2 || F2.has(c.cur), p = (n, s) => b[n]?.scale.setScalar(Math.max(1e-4, s)); m.cresce = bicho || m.rasgou ? Math.min(1, dt ? (m.cresce ?? 0) + dt * 4.5 : 1) : 0;
  const lanca = !bicho && !m.partiu, roupa = !bicho && !m.rasgou, k = m.cresce, inch = k + Math.sin(k * PI) * .35; p('lanca', +lanca); p('lanca_p', +lanca); for (const n of ROUPA) p(n, +roupa); p('peruca', +roupa); for (const n of BICHO) p(n, k > 0 ? inch : 0); p('presas', .66 + .34 * inch); for (const s of ['R', 'L']) { const g = e.g, h = e.est === 'golpe' && e.gn !== 'agarra' && MAOS[e.gn]?.includes(s) && g?.hits?.[0]?.t; const f = h ? sm(h[0] - .14, h[0] - .02, e.gt) * (1 - sm(h[1] + .02, h[1] + .25, e.gt)) : 0; p('fore.' + s, 1 + .22 * f); p('hand.' + s, 1 + .08 * k + .08 * f); } p('trompa_m', c.cur === 'trompa' && c.t > .40 && c.t < 2.42 ? 1 : 0); if (c.cur === 'trompa' && c.t > .40 && c.t < 2.42) p('trompa', 0);
  if (k > 0 && c.mat.side !== T.DoubleSide) { c.mat.side = T.DoubleSide; c.mat.needsUpdate = true; }      // sem isso o antebraço some quando vem de frente para a câmera
  if (m.olhoD) m.olhoD.material.opacity = k; if (m.olhoE) m.olhoE.scale.setScalar(.15 + .07 * k);
}

/* ------------------------------------------------------------ pedaços soltos: tira da malha os triângulos presos a certos ossos e deixa cair */
function pedaco(e, ossos) {
  const c = e.c, g = c.mesh.geometry, idx = ossos.map(n => c.list.indexOf(c.bones[n])), pri = c.bones[ossos[0]], ori = c.d.bones[idx[0]][2], si = g.attributes.skinIndex.array, sw = g.attributes.skinWeight.array, mapa = new Map(), pos = [], nor = [], uv = [], glow = [], ind = [], dono = i => sw[i * 4] >= sw[i * 4 + 1] ? si[i * 4] : si[i * 4 + 1], I = g.index.array, A = g.attributes;
  const pega = i => { if (mapa.has(i)) return mapa.get(i); const n = pos.length / 3; mapa.set(i, n); pos.push(A.position.getX(i) - ori[0], A.position.getY(i) - ori[1], A.position.getZ(i) - ori[2]); nor.push(A.normal.getX(i), A.normal.getY(i), A.normal.getZ(i)); uv.push(A.uv.getX(i), A.uv.getY(i)); glow.push(A.glow ? A.glow.getX(i) : 0); return n; };
  for (let t = 0; t < I.length; t += 3) if (idx.includes(dono(I[t])) && idx.includes(dono(I[t + 1])) && idx.includes(dono(I[t + 2]))) ind.push(pega(I[t]), pega(I[t + 1]), pega(I[t + 2]));
  const n = new T.BufferGeometry(), F = (a, k) => new T.BufferAttribute(new Float32Array(a), k); n.setAttribute('position', F(pos, 3)); n.setAttribute('normal', F(nor, 3)); n.setAttribute('uv', F(uv, 2)); n.setAttribute('glow', F(glow, 1)); n.setIndex(ind); n.computeBoundingBox();
  const cen = n.boundingBox.getCenter(V3()); n.translate(-cen.x, -cen.y, -cen.z); const m = new T.Mesh(n, e.mem.matPano ??= ENG.charMat(J.K.barao.t, { ...e.k.opt, side: T.DoubleSide })), s = pri.scale.x; pri.scale.setScalar(1); pri.updateWorldMatrix(true, false); m.position.copy(cen).applyMatrix4(pri.matrixWorld); pri.getWorldQuaternion(m.quaternion); m.scale.setScalar(e.esc); pri.scale.setScalar(s); m.frustumCulled = false; return m;
}
function solta(e, m, v, o = {}) { J.cena.add(m); (e.mem.soltos ??= []).push({ m, v: V3(...v), w: V3(R(-6, 6), R(-6, 6), R(-6, 6)), t: 0, ...o }); return m; }
function andaSoltos(e, dt) {
  const l = e.mem.soltos; if (!l) return; for (const q of l) {
    q.t += dt; const y = J.alt(q.m.position.x, q.m.position.z) + (q.pano ? .05 : .04); if (q.chao) { if (q.pano) q.m.scale.y = lerp(q.m.scale.y, .16, 1 - Math.exp(-dt * 9)); q.m.position.y = lerp(q.m.position.y, y, 1 - Math.exp(-dt * 12)); continue; }
    q.v.y -= (q.pano ? 7.5 : 13) * dt; if (q.pano) q.v.multiplyScalar(Math.exp(-dt * 1.5)); q.m.position.addScaledVector(q.v, dt); const a = q.w.length(); if (a > .01) q.m.quaternion.premultiply(q0.setFromAxisAngle(v0.copy(q.w).divideScalar(a), a * dt));
    if (q.m.position.y < y + (q.pano ? .25 : .10) && q.v.y < 0) { if (!q.pano && q.v.y < -2.2) { q.v.y *= -.32; q.v.x *= .6; q.v.z *= .6; q.w.multiplyScalar(.6); SOM.toca('ferro', q.m.position.x, q.m.position.z); J.poeira(q.m.position.x, y, q.m.position.z, 3, { s: .4 }); } else { q.chao = true; const eu = new T.Euler().setFromQuaternion(q.m.quaternion, 'YXZ'); q.m.quaternion.setFromEuler(q.pano ? new T.Euler(0, eu.y, 0, 'YXZ') : new T.Euler(PI / 2, eu.y, 0, 'YXZ')); J.poeira(q.m.position.x, y, q.m.position.z, 3, { s: .5 }); } }
  }
}

/* ------------------------------------------------------------ rastro da arma: uma faixa curta que mostra o arco */
const matR = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: 'attribute float k; varying float vk; void main(){ vk=k; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: 'varying float vk; void main(){ gl_FragColor=vec4(vec3(.62,.50,.34)*vk*vk*.55,1.); }' }), NR = 9;
const matP = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: 'attribute float k; attribute float u; varying vec2 v; void main(){ v=vec2(k,u); gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; void main(){ float b=1.-v.y*v.y; gl_FragColor=vec4(vec3(.90,.58,.36)*b*b*(.62+.38*sin(v.y*19.+2.*sin(v.y*7.)))*v.x*v.x*.62,1.); }' });
function rastro(e, liga, a, b) {
  const m = e.mem; if (!m.ras) { if (!liga) return; const g = new T.BufferGeometry(), i = []; g.setAttribute('position', new T.BufferAttribute(new Float32Array(NR * 6), 3)); g.setAttribute('k', new T.BufferAttribute(new Float32Array(NR * 2), 1)); for (let q = 0; q < NR - 1; q++) i.push(q * 2, q * 2 + 1, q * 2 + 2, q * 2 + 1, q * 2 + 3, q * 2 + 2); g.setIndex(i); m.ras = { g, l: [], m: new T.Mesh(g, matR) }; m.ras.m.frustumCulled = false; m.ras.m.renderOrder = 4; J.cena.add(m.ras.m); }
  const r = m.ras; if (liga) r.l.unshift([a.clone(), b.clone(), J.t]); r.l = r.l.filter(q => J.t - q[2] < .13).slice(0, NR); r.m.visible = r.l.length > 1; if (!r.m.visible) return; const p = r.g.attributes.position, k = r.g.attributes.k; for (let i = 0; i < NR; i++) { const q = r.l[Math.min(i, r.l.length - 1)]; p.setXYZ(i * 2, q[0].x, q[0].y, q[0].z); p.setXYZ(i * 2 + 1, q[1].x, q[1].y, q[1].z); const f = i >= r.l.length ? 0 : 1 - (J.t - q[2]) / .13; k.setX(i * 2, f * .35); k.setX(i * 2 + 1, f); } p.needsUpdate = k.needsUpdate = true;
}
const lado = V3();
/* rastro do punho s: cada ponto guarda por onde ele passou; a largura é calculada contra a câmera, senão a faixa some vista de frente */
function rastroP(e, s, liga, larg = .15) {
  const m = e.mem, tudo = m.rasP ??= {}; let r = tudo[s]; if (!r) { if (!liga) return; const g = new T.BufferGeometry(), i = [], A = (n, k) => g.setAttribute(n, new T.BufferAttribute(new Float32Array(NR * 2 * k), k)); A('position', 3); A('k', 1); A('u', 1); for (let q = 0; q < NR - 1; q++) i.push(q * 2, q * 2 + 1, q * 2 + 2, q * 2 + 1, q * 2 + 3, q * 2 + 2); for (let q = 0; q < NR; q++) { g.attributes.u.setX(q * 2, -1); g.attributes.u.setX(q * 2 + 1, 1); } g.setIndex(i); r = tudo[s] = { g, l: [], m: new T.Mesh(g, matP) }; r.m.frustumCulled = false; r.m.renderOrder = 4; J.cena.add(r.m); }
  if (liga) r.l.unshift([e.c.ponto(s === 'boca' ? 'head' : 'hand.' + s, s === 'boca' ? [0, .06, .56] : [0, -.02, .12], V3()), J.t]); r.l = r.l.filter(q => J.t - q[1] < .15).slice(0, NR); r.m.visible = r.l.length > 1; if (!r.m.visible) return;
  const p = r.g.attributes.position, k = r.g.attributes.k, n = r.l.length; for (let i = 0; i < NR; i++) { const j = Math.min(i, n - 1), q = r.l[j], a = r.l[Math.max(0, j - 1)][0], b = r.l[Math.min(n - 1, j + 1)][0], f = i >= n ? 0 : 1 - (J.t - q[1]) / .15; v1.copy(a).sub(b).cross(v2.copy(J.cam.position).sub(q[0])); const c = v1.length(); if (c > 1e-5) v1.divideScalar(c); else v1.copy(lado); if (i && v1.dot(lado) < 0) v1.negate(); lado.copy(v1); v1.multiplyScalar(larg * (.25 + .75 * f)); p.setXYZ(i * 2, q[0].x + v1.x, q[0].y + v1.y, q[0].z + v1.z); p.setXYZ(i * 2 + 1, q[0].x - v1.x, q[0].y - v1.y, q[0].z - v1.z); k.setX(i * 2, f); k.setX(i * 2 + 1, f); } p.needsUpdate = k.needsUpdate = true;
}
/* chamado depois que a pose do quadro está pronta (ver nasce), senão a faixa anda um quadro atrás da arma */
function rastros(e) {
  if (J.semDesenho) return; const c = e.c, g = e.g, at = e.est === 'golpe' && (g?.hits?.some(h => e.gt > h.t[0] - .07 && e.gt < h.t[1] + .05) || e.gn === 'agarra' && e.gt > 1.18 && e.gt < 1.40), lan = at && e.fase === 1 && e.gn !== 'barrigada' && e.gn !== 'puxao';
  if (lan) { c.ponto('lanca_p', [0, .55, 0], v1); c.ponto('lanca_p', [0, 1.45, 0], v2); } rastro(e, lan, v1, v2); const mb = at && e.fase === 2 ? MAOS[e.gn] ?? '' : ''; for (const s of ['R', 'L', 'boca']) rastroP(e, s, mb.includes(s), s === 'boca' ? .20 : .17);
}
/* aviso no chão: a borda marca onde pega; de fora vem um anel que fecha nela na hora do impacto (começa largo para aparecer sem olhar para o pé) */
const matA = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { k: { value: 0 } }, vertexShader: 'varying vec2 p; void main(){ p=position.xz; gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }', fragmentShader: 'uniform float k; varying vec2 p; void main(){ float r=length(p), b=smoothstep(.455,.485,r)*smoothstep(.51,.495,r), f=.985-.485*k, c=smoothstep(f-.05,f,r)*smoothstep(f+.012,f,r); gl_FragColor=vec4(vec3(.95,.16,.08)*(b*.9+c*(.45+.6*k)+.13*step(r,.5)*(.4+k)),1.); }' });
function anel(e, x, z, r, dur, fim, segue) { const m = new T.Mesh(new T.CircleGeometry(1, 40).rotateX(-PI / 2), matA()); m.position.set(x, J.alt(x, z) + .07, z); m.scale.set(r * 2, 1, r * 2); m.renderOrder = 2; J.cena.add(m); const q = { m, t: 0, dur, fim, segue, r }; (e.mem.aneis ??= []).push(q); return q; }
function andaAneis(e, dt) { const l = e.mem.aneis; if (!l?.length) return; for (const q of l) { q.t += dt; q.m.material.uniforms.k.value = Math.min(1, q.t / q.dur); q.segue?.(q, dt); if (q.t >= q.dur || q.fora) { J.cena.remove(q.m); q.m.geometry.dispose(); q.m.material.dispose(); if (!q.fora) q.fim?.(q); q.fora = true; } } e.mem.aneis = l.filter(q => !q.fora); }

/* ------------------------------------------------------------ corda e laço */
const matC = new T.MeshBasicMaterial({ color: 0x6b4a26 });
function corda(e) { const m = e.mem; if (!m.corda) { const f = [0, 1, 2, 3].map(() => { const g = new T.Mesh(new T.CylinderGeometry(.022, .022, 1, 5).rotateX(PI / 2), matC); g.frustumCulled = false; J.cena.add(g); return g; }); const a = new T.Mesh(new T.TorusGeometry(.44, .034, 5, 14), matC); a.scale.y = .86; a.frustumCulled = false; J.cena.add(a); m.corda = { f, a }; } return m.corda; }
function estica(e, a, b, cai = .25) { const c = corda(e); for (let i = 0; i < 4; i++) { const k0 = i / 4, k1 = (i + 1) / 4, p = (k, o) => { o.lerpVectors(a, b, k); o.y -= Math.sin(k * PI) * cai; return o; }; p(k0, v1); p(k1, v2); const f = c.f[i]; f.visible = true; f.position.lerpVectors(v1, v2, .5); f.scale.z = v1.distanceTo(v2); f.lookAt(v2); } }
function semCorda(e) { const c = e.mem.corda; if (!c) return; c.a.visible = false; c.f.forEach(f => { f.visible = false; }); }
const MAOS = { punho1: 'R', punho2: 'L', punho3: 'RL', punho3t: 'RL', salto: 'RL', agarra: 'RL', safanao: 'L', presada: 'boca' };      // o que deixa rastro em cada golpe da fase 2
const mao = (e, s = 'L', o = v0) => e.c.ponto('hand.' + s, [0, -.02, .16], o);

/* ------------------------------------------------------------ segurar o jogador (laço e agarrão) */
J.estados.agarrado ??= { trava: true, vel: 0, entra() { BRACOS.toca('tonto', { dur: 3, mix: .06 }); }, quadro() { }, sai() { } };
const preso = e => P.est === 'agarrado' && P.ed.de === e;
function prendeJ(e, d = {}) { J.muda('agarrado', { de: e, ...d }); P.vx = P.vz = 0; }
function largaJ(e) { if (preso(e)) { J.muda('livre'); P.vx = P.vz = 0; } }
const olhaPara = (x, y, z, k) => { P.yaw += angd(Math.atan2(-(x - P.x), -(z - P.z)), P.yaw) * k; P.pitch = lerp(P.pitch, Math.atan2(y - P.y, Math.hypot(x - P.x, z - P.z)), k); };

/* ------------------------------------------------------------ efeitos dos golpes */
const chao = (e, f, l = 0) => [e.x + Math.sin(e.yaw) * f + Math.cos(e.yaw) * l, e.z + Math.cos(e.yaw) * f - Math.sin(e.yaw) * l];
const perto = e => clamp(1.25 - (e.d ?? 5) / 9, 0, 1);
function pancada(e, f, l = 0, k = 1) { const [x, z] = chao(e, f, l), y = J.alt(x, z); SOM.toca('barao_soco', x, z); J.treme(.75 * k * perto(e)); J.poeira(x, y + .1, z, 8 * k | 0, { cor: [.24, .19, .24], s: .9, v: 2.4, l: .8, a: .55 }); J.faisca(x, y + .08, z, 12 * k | 0, [1, .6, .3], { v: 3.4, up: 1 }); }
const poeira = (e, f, n = 4) => { const [x, z] = chao(e, f); J.poeira(x, J.alt(x, z) + .1, z, n, { s: .6, v: 1.5, a: .5, cor: [.2, .16, .22] }); };
const comendo = () => P.est === 'come', fome = (e, a, b) => comendo() ? b : a;

/* --------- lustres: rangem, marcam o chão e caem uma vez só. Sem lustres, despenca reboco do teto */
function derruba(e) {
  const pc = J.z.pecas ?? {}, mem = J.z.mem ?? (J.z.mem = {}), l = ['lustre1', 'lustre2'].filter(n => pc[n] && !mem['caiu_' + n]).map(n => ({ n, o: pc[n], d: Math.hypot(pc[n].position.x - P.x, pc[n].position.z - P.z) })).sort((a, b) => a.d - b.d)[0];
  if (l) { const { n, o } = l, x = o.position.x, z = o.position.z, y0 = o.position.y, y1 = J.alt(x, z) + .35; mem['caiu_' + n] = 1; SOM.toca('barao_range', x, z); diz('Cuidado com a cabeça!', 2, 8);
    anel(e, x, z, 1.75, 1.25, () => { o.position.y = y1; o.rotation.set(.16, R(3), -.12); SOM.toca('barao_estilhaca', x, z); J.treme(.9); J.poeira(x, y1, z, 16, { s: 1.3, v: 3, cor: [.26, .22, .28] }); J.faisca(x, y1 + .2, z, 40, [1, .8, .4], { v: 5 }); J.brilha({ x, y: 1, z }, [1, .6, .2], 7, 2, .5); if (Math.hypot(P.x - x, P.z - z) < 1.95) J.fere({ dano: 24, de: e, x, z, bloqueavel: false, empurra: 5, nome: 'lustre' }); for (const q of J.inimigos) if (q !== e && q.vivo && Math.hypot(q.x - x, q.z - z) < 1.9) J.acerta(q, { dano: 60, postura: 99, tipo: 'lustre' }); for (const q of J.luzes?.() ?? []) if (Math.hypot(q.p[0] - x, q.p[2] - z) < 1.6 && q.p[1] > y1 + .6) J.apaga(q); J.emite('lustre_caiu', n); },
      q => { const k = q.t / q.dur; o.rotation.z = Math.sin(q.t * 23) * .05 * sm(0, .5, k); if (k > .72) o.position.y = lerp(y0, y1, ((k - .72) / .28) ** 2); if (R() < .3) J.poeira(x + R(-.4, .4), y0 - .4, z + R(-.4, .4), 1, { s: .3, v: .3, g: 3, l: 1 }); }); return; }
  for (let i = 0; i < 3; i++) { const a = R(2 * PI), r = i ? R(1.3, 2.6) : 0, p = { x: P.x + P.vx * .35 + Math.cos(a) * r, z: P.z + P.vz * .35 + Math.sin(a) * r }; J.empurra(p, .5); const { x, z } = p, pd = new T.Mesh(pedra(R(.16, .28)), matC2); let y = 5.5; J.cena.add(pd); pd.position.set(x, 9, z); pd.visible = false; (e.mem.lixo ??= []).push(pd);
    anel(e, x, z, .95, 1.0 + i * .16, () => { J.cena.remove(pd); const yy = J.alt(x, z); SOM.toca('barao_soco', x, z); J.poeira(x, yy + .2, z, 7, { s: .8, v: 2 }); J.faisca(x, yy + .1, z, 8, [.8, .7, .6], { v: 3 }); if (Math.hypot(P.x - x, P.z - z) < 1.15) J.fere({ dano: 10, de: e, x, z, bloqueavel: false, empurra: 2, nome: 'reboco' }); }, q => { const k = q.t / q.dur; if (k > .6) { pd.visible = true; y = lerp(5.5, .2, ((k - .6) / .4) ** 1.6); pd.position.y = J.alt(x, z) + y; pd.rotation.x = q.t * 5; } }); }
}
const matC2 = new T.MeshBasicMaterial({ vertexColors: true });
/* pedaço de reboco: faces pintadas pela direção, luar em cima e breu embaixo */
function pedra(r) { const g = new T.IcosahedronGeometry(r, 0), n = g.attributes.normal, c = new Float32Array(n.count * 3); for (let i = 0; i < n.count; i += 3) { const k = .10 + .42 * clamp(n.getY(i) * .6 + n.getX(i) * .3 + .35, 0, 1) + R(.05); for (let j = 0; j < 3; j++) c.set([k * .92, k * .86, k], (i + j) * 3); } g.setAttribute('color', new T.BufferAttribute(c, 3)); return g; }

/* ------------------------------------------------------------ os golpes */
const corta = [.93, 'barao_corta'], f1 = 1, f2 = 2;
const golpes = {
  /* ---- fase 1, o caçador */
  estocada: { fase: f1, dur: 1.80, dano: 21, alcTotal: 4.6, hits: [{ t: [.96, 1.10], alc: 3.05, larg: .30 }], giroAte: .82, giro: 3.4, passo: [.86, 1.02, 1.5, 2.35], de: [1.1, 4.0], ang: 35, peso: e => fome(e, e.d > 3.2 ? 3 : 1.7, 9), cd: 1.2, rec: [.45, .95], empurra: 6, som: 'barao_estocada', eventos: [corta, [.97, e => poeira(e, .6)]] },
  varrida: { fase: f1, dur: 2.0, dano: 20, alcTotal: 4, hits: [{ t: [1.04, 1.19], alc: 2.75, arco: 92 }], giroAte: .90, giro: 2.6, passo: [.95, 1.12, .7, 2.2], de: [0, 2.6], ang: 80, peso: 2.2, cd: 3, rec: [.5, 1.0], empurra: 6, som: 'barao_varrida', eventos: [[1.0, 'barao_corta']] },
  /* três toques; o terceiro vem logo, vem tarde ou não vem */
  seq1: { fase: f1, dur: .98, dano: 11, alcTotal: 3.8, hits: [{ t: [.58, .71], alc: 2.45, arco: 48 }], giroAte: .50, giro: 4, passo: [.50, .64, .85, 2.0], de: [0, 2.7], ang: 40, peso: 3.2, cd: 3.5, som: 'barao_ergue', eventos: [[.54, 'barao_corta']], mix: .1, segue: 'seq2' },
  seq2: { fase: f1, so: true, dur: .70, dano: 11, alcTotal: 3.8, hits: [{ t: [.35, .47], alc: 2.45, arco: 62 }], giroAte: .26, giro: 4.5, passo: [.24, .38, .7, 2.0], mix: .04, eventos: [[.31, 'barao_corta']], segue: e => { const r = R(); return r < .42 ? 'seq3' : r < .85 ? 'seq3t' : null; }, fim(e) { e.cd = R(.25, .5); } },
  seq3: { fase: f1, so: true, dur: 1.25, dano: 17, alcTotal: 3.8, hits: [{ t: [.40, .53], alc: 2.55, larg: .42 }], giroAte: .30, giro: 4.5, passo: [.28, .43, .8, 2.0], mix: .04, rec: [.75, 1.25], eventos: [[.05, 'barao_ergue'], [.36, 'barao_corta'], [.50, e => pancada(e, 2.3, 0, .6)]] },
  seq3t: { fase: f1, so: true, dur: 1.98, dano: 21, alcTotal: 4.2, hits: [{ t: [1.09, 1.22], alc: 2.65, larg: .46 }], giroAte: .98, giro: 3.4, passo: [.98, 1.12, 1.1, 2.0], mix: .04, rec: [.85, 1.35], eventos: [[.05, 'barao_ergue'], [.36, 'barao_ri'], [.40, () => R() < .4 && diz('Contou até três, foi?', 1.6, 12)], [1.05, 'barao_corta'], [1.18, e => pancada(e, 2.4, 0, .9)]] },
  barrigada: { fase: f1, dur: 1.42, dano: 13, alcTotal: 2.4, hits: [{ t: [.66, .80], raio: 1.0, frente: .85 }], giroAte: .54, giro: 4, avanco: [[.56, .70, .6]], de: [0, .95], ang: 60, peso: 3, cd: 3.2, rec: [.35, .8], empurra: 13, som: 'barao_inspira', eventos: [[.62, 'barao_ronca'], [.70, e => { poeira(e, .9, 5); }]] },
  /* laço: a corda gira no alto; se pegar, puxa para a cabeçada */
  laco: { fase: f1, dur: 2.3, dano: 5, alcTotal: 9, hits: [], giroAte: 1.05, giro: 3.2, de: [2.6, 9], ang: 35, peso: e => fome(e, e.d > 4.2 ? 3.2 : 1.1, 8), cd: 8, rec: [.4, .9], som: 'barao_laco', eventos: [[.35, () => diz('Vem cá, vem.', 1.8, 10)], [1.13, e => jogaLaco(e)]],
    entra(e) { e.mem.lacoSolto = false; }, quadro(e, dt, a, t) { const c = e.mem.corda; if (!e.mem.lacoSolto && t > .30 && t < 1.13) { const h = mao(e, 'L', V3()), k = Math.min(1, (t - .3) / .2), an = t * 2.7 * 2 * PI, q = corda(e), r = .75 * k; q.a.visible = true; q.a.position.set(h.x + Math.cos(an) * r, h.y + .28 * k, h.z + Math.sin(an) * r); q.a.rotation.set(PI / 2 + .25 * Math.sin(an), .25 * Math.cos(an), 0); estica(e, h, q.a.position, -.05); } else if (e.mem.lacoSolto && !e.mem.proj && c) semCorda(e); } },
  puxao: { fase: f1, so: true, dur: 1.62, dano: 16, alcTotal: 3.2, hits: [{ t: [.92, 1.05], alc: 1.75, arco: 38 }], giroAte: .82, giro: 5, avanco: [[.84, .96, .55]], mix: .06, rec: [.6, 1.1], empurra: 8, eventos: [[.12, 'barao_corda'], [.52, 'barao_inspira'], [.90, 'barao_ronca']],
    quadro(e, dt, a, t) { const q = corda(e), h = mao(e, 'L', V3()); if (preso(e)) { if (t > .13 && t < .50) { const alvo = e.raio + 1.0, d = Math.hypot(P.x - e.x, P.z - e.z), v = Math.min(Math.max(0, d - alvo), 22 * dt), s = Math.sin(e.a), c = Math.cos(e.a); P.x -= s * v; P.z -= c * v; P.vx = P.vz = 0; } olhaPara(e.x, J.alt(e.x, e.z) + 2, e.z, 1 - Math.exp(-dt * 12)); q.a.visible = true; q.a.position.set(P.x + Math.sin(e.a) * -.25, P.y - .55, P.z + Math.cos(e.a) * -.25); q.a.rotation.set(PI / 2, 0, 0); estica(e, h, q.a.position, .06); if (t > .56) { J.muda('livre'); semCorda(e); } } else semCorda(e); }, fim(e) { largaJ(e); semCorda(e); } },
  trompa: { fase: f1, dur: 2.8, dano: 0, alcTotal: 0, hits: [], giroAte: .8, de: [1.6, 20], ang: 70, peso: e => fome(e, 9, 0), cd: 999, rec: [.6, 1.0], se: e => !e.mem.chamou && e.vida < e.vidaMax * .86 && !!J.tipos.sabujo && !!J.K.sabujo, eventos: [[.55, () => diz('Meninas! Tragam a perna!', 2.4, 0)], [1.04, 'barao_trompa'], [1.10, e => { J.treme(.3); J.brilha({ x: e.x, y: 2.2, z: e.z }, [1, .7, .3], 6, 1.2, .5); }], [1.55, e => chamaCaes(e)]] },

  /* ---- fase 2, a caça */
  punho1: { fase: f2, dur: .96, dano: 13, alcTotal: 3, hits: [{ t: [.55, .66], raio: .85, frente: 1.35, lado: -.1 }], giroAte: .46, giro: 5, passo: [.45, .58, .85, 2.0], recua: [.10, .40, 1.9], de: [0, 1.9], ang: 45, peso: 3.4, cd: 2.4, mix: .1, som: 'barao_ergue', eventos: [[.52, 'barao_corta'], [.715, e => pancada(e, 1.0, .12)]], segue: 'punho2' },
  punho2: { fase: f2, so: true, dur: .72, dano: 12, alcTotal: 3, hits: [{ t: [.34, .45], raio: .85, frente: 1.35, lado: .1 }], giroAte: .24, giro: 5.5, passo: [.22, .37, .85, 2.0], recua: [0, .20, 1.9], mix: .04, eventos: [[.31, 'barao_corta'], [.51, e => pancada(e, 1.0, -.14)]], segue: e => { const r = R(); return r < .40 ? 'punho3' : r < .82 ? 'punho3t' : null; }, fim(e) { e.cd = R(.15, .4); } },
  punho3: { fase: f2, so: true, dur: 1.85, dano: 18, alcTotal: 3.4, hits: [{ t: [.60, .72], raio: 1.1, frente: 1.35 }], giroAte: .48, giro: 4.5, passo: [.46, .62, .7, 2.0], recua: [.05, .38, 1.9], mix: .04, rec: [.6, 1.1], eventos: [[.05, 'barao_ergue'], [.56, 'barao_corta'], [.62, e => ondaChao(e, 1.4, 5.0, 10)], [.68, e => pancada(e, 1.0, 0, 1.6)]] },
  punho3t: { fase: f2, so: true, dur: 2.4, dano: 20, alcTotal: 3.6, hits: [{ t: [1.14, 1.26], raio: 1.15, frente: 1.35 }], giroAte: 1.0, giro: 4, passo: [1.0, 1.16, 1.2, 2.0], recua: [.10, .60, 1.9], mix: .04, rec: [.6, 1.1], eventos: [[.10, 'barao_urra'], [1.10, 'barao_corta'], [1.16, e => ondaChao(e, 1.4, 6.0, 11)], [1.22, e => pancada(e, 1.0, 0, 1.6)]] },
  presada: { fase: f2, dur: 1.32, dano: 16, alcTotal: 2.8, hits: [{ t: [.55, .68], alc: 1.70, arco: 52 }], giroAte: .47, giro: 5, passo: [.46, .60, .9, 1.7], recua: [.10, .40, 1.7], de: [0, 1.7], ang: 45, peso: 2.4, cd: 1.6, rec: [.25, .6], empurra: 8, som: 'barao_ronca', eventos: [[.54, 'barao_guincha']] },
  safanao: { fase: f2, dur: 1.45, dano: 14, alcTotal: 2.8, hits: [{ t: [.56, .72], raio: 1.35, frente: -.55 }], giroAte: 0, de: [0, 1.6], ang: 180, se: e => Math.abs(e.da) > 1.5, peso: 12, cd: 2.2, rec: [.1, .35], empurra: 9, som: 'barao_fareja', eventos: [[.52, 'barao_corta']], fim(e) { e.cd = R(.1, .35); } },
  /* investida: raspa o chão, corre em linha travada; parede ou coluna no caminho o derruba */
  investida: { fase: f2, dur: 2.85, dano: 24, alcTotal: 12, hits: [{ t: [1.18, 2.24], raio: .80, frente: .85 }], giroAte: 1.08, giro: 3.6, de: [2.6, 13], ang: 40, peso: e => fome(e, e.d > 4.5 ? 4.5 : 1.4, 9), cd: 7, rec: [.35, .8], empurra: 13, som: 'barao_raspa', eventos: [[.55, e => poeira(e, -.7, 5)], [.91, e => poeira(e, -.7, 6)], [1.14, 'barao_guincha'], [2.12, 'barao_corta']],
    entra(e) { e.mem.corr = null; }, quadro(e, dt, a, t) { const m = e.mem; if (t < 1.15 || t > 2.12) return; if (m.corr && dt > 0) { const and = (e.x - m.corr.x) * Math.sin(e.yaw) + (e.z - m.corr.z) * Math.cos(e.yaw); if (e.tocou && and < m.corr.q * .45 && t > 1.24) { m.corr = null; SOM.toca('barao_soco', e.x, e.z); J.treme(.9); const [x, z] = chao(e, 1.1); J.poeira(x, 1.2, z, 14, { s: 1.1, v: 2.6 }); J.faisca(x, 1.4, z, 24, [1, .8, .5], { v: 4 }); if (R() < .6) diz(R() < .5 ? 'Quem pôs isso aqui?' : 'Essa parede é nova.', 2, 8); e.c.tranco(e.yaw + PI, 1.6); e.cds.investida = J.t + 5; return e.abre(2.3); } }
      const v = 10.4 * sm(1.13, 1.30, t) * (1 - .75 * sm(1.98, 2.12, t)), q = v * dt; m.corr = { x: e.x, z: e.z, q }; e.x += Math.sin(e.yaw) * q; e.z += Math.cos(e.yaw) * q; if (R() < .5) poeira(e, -.6, 2); } },
  /* agarrão: de pé, braços abertos, urra. Não dá para bloquear */
  agarra: { fase: f2, dur: 2.75, dano: 3, empurra: 0, alcTotal: 3.4, hits: [{ t: [1.22, 1.44], alc: 1.45, arco: 42, aoAcertar(e, r) { if (e.vivo && r !== 'esquivou' && P.est !== 'morto' && J.modo === 'jogo' && !J.imortal) { J.emite('pegou', e); e.muda('agarrando'); } } }], bloqueavel: false, giroAte: 1.12, giro: 3, avanco: [[1.14, 1.34, 2.2]], de: [0, 3.0], ang: 40, peso: e => e.mem.agarrou > J.t ? 0 : 2.2, cd: 9, rec: [.5, 1.0], eventos: [[.40, 'barao_urra'], [.62, e => { J.brilha({ x: e.x, y: 2.2, z: e.z }, [1, .12, .08], 9, 2.6, .8); J.treme(.35 * perto(e)); }], [1.18, 'barao_corta']],
    quadro(e, dt, a, t) { const ol = clamp(Math.min((t - .4) / .15, (1.4 - t) / .1), 0, 1); e.mem.furia = ol; } },
  salto: { fase: f2, dur: 2.35, dano: 22, alcTotal: 4, hits: [{ t: [1.30, 1.40], raio: 1.55, frente: 1.4 }], bloqueavel: false, giroAte: .56, giro: 5, atravessa: true, de: [1.6, 9], ang: 50, peso: e => e.d > 3.2 ? 3 : 1.1, cd: 10, rec: [.4, .9], empurra: 9, som: 'barao_salto', eventos: [[.62, e => { poeira(e, 0, 9); J.treme(.4 * perto(e)); SOM.toca('barao_guincha', e.x, e.z); }], [1.31, e => { ondaChao(e, 1.5, 5.2, 10); poeira(e, 0, 9); J.treme(1.1); derruba(e); }], [1.395, e => pancada(e, 1.0, 0, 1.6)]],
    entra(e) { e.mem.pulo = null; }, quadro(e, dt, a, t) { const m = e.mem; if (t < .60) return; if (!m.pulo) { const d = clamp(e.d - 1.7, 0, 6.8), al = { x: e.x + Math.sin(e.a) * d, z: e.z + Math.cos(e.a) * d }; J.empurra(al, e.raio * .8); m.pulo = { x0: e.x, z0: e.z, ...al }; const [x, z] = [al.x + Math.sin(e.a) * 1.4, al.z + Math.cos(e.a) * 1.4]; anel(e, x, z, 1.75, .71); } if (t < 1.36) { const k = clamp((t - .60) / .71, 0, 1), q = m.pulo; e.dy = 1.75 * 4 * k * (1 - k); e.atravessa = k < .85; e.x = lerp(q.x0, q.x, k); e.z = lerp(q.z0, q.z, k); } else { e.dy = 0; e.atravessa = false; } } }
};
/* passo: [t0, t1, metros, distância em que para]. Como avanco, mas o corpo não entra na cara do jogador: quem chega nele é a arma.
   recua: [t0, t1, distância]. Se o jogador está colado, ele recua até 35 cm enquanto arma o golpe, para o punho caber na tela */
for (const g of Object.values(golpes)) if (g.passo) { const [t0, t1, m, para] = g.passo, [r0, r1, perto] = g.recua ?? [0, 1, 0], q = g.quadro; g.quadro = function (e, dt, a, t) { const vai = d => { e.x += Math.sin(e.yaw) * d; e.z += Math.cos(e.yaw) * d; }, fr = (x, y) => Math.max(0, Math.min(t, y) - Math.max(a, x)) / (y - x), k = fr(t0, t1), v = fr(r0, r1); if (k > 0) vai(Math.min(m * k, Math.max(0, e.d - para))); if (v > 0 && e.d < perto && Math.abs(e.da) < 1) vai(-Math.min(.35 * v, perto - e.d)); q?.call(g, e, dt, a, t); }; }
/* clipe próprio de cada golpe tem o nome do golpe; k.golpes[n].anim só quando difere */
function ondaChao(e, f, r1, dano) { const [x, z] = chao(e, f); J.onda({ x, z, r0: .7, r1, dur: r1 / 7.2, dano, de: e, largura: .5, cor: [.95, .55, .25] }); }
function jogaLaco(e) {
  const m = e.mem, h = mao(e, 'L', V3()); m.lacoSolto = true; e.mede(); const dy = P.y - .55 - h.y, d = Math.max(1.5, Math.hypot(P.x - h.x, P.z - h.z)), v = 13.5, a = Math.atan2(P.x + P.vx * .12 - h.x, P.z + P.vz * .12 - h.z), alvo = clamp(angd(a, e.yaw), -.35, .35) + e.yaw, q = corda(e); SOM.toca('barao_corda', e.x, e.z); semCorda(e);
  const ma = new T.Mesh(q.a.geometry, matC); ma.scale.y = .86; m.proj = J.projetil({ x: h.x, y: h.y, z: h.z, vx: Math.sin(alvo) * v, vy: dy / d * v, vz: Math.cos(alvo) * v, r: .36, dano: 5, de: e, malha: ma, bloqueavel: false, vida: .72, nome: 'laco', quadro(p) { p.m.rotation.z += .2; if (e.vivo) estica(e, mao(e, 'L', V3()), v0.set(p.x, p.y, p.z).clone(), .15); if (p.vida < .02) semLaco(e); },
    aoBater(al, p) { semLaco(e); if (al !== P || P.est === 'morto' || J.modo !== 'jogo' || J.imortal || !e.vivo || e.est !== 'golpe' || e.gn !== 'laco') return; prendeJ(e, { laco: true }); e.golpeia('puxao'); } });
}
function semLaco(e) { e.mem.proj = null; semCorda(e); }
function chamaCaes(e) {
  const m = e.mem; if (m.chamou) return; m.chamou = true; m.caes = []; for (const l of [-1, 1]) { let p = null; const mk = J.z.marcas?.['sabujo_barao' + (l < 0 ? 1 : 2)]; if (mk) p = { x: mk[0], z: mk[1] }; else for (const [f, la] of [[-1.5, 2.4], [0, 2.8], [1.2, 2.4], [-2, .8], [0, 1.6]]) { const [x, z] = chao(e, f, la * l), q = { x, z }; J.empurra(q, .6); if (Math.hypot(q.x - x, q.z - z) < .3 && J.vista(e.x, e.z, x, z)) { p = q; break; } } p ??= { x: e.x, z: e.z }; const s = J.cria('sabujo', { x: p.x, z: p.z, yaw: Math.atan2(P.x - p.x, P.z - p.z), chamado: true, cobresMul: .3, vidaMul: .8 }); if (s) { m.caes.push(s); J.poeira(p.x, .5, p.z, 10, { s: 1, v: 1.8 }); } }
}
/* os cães perdem a vontade: correm para longe e somem */
function dispensa(e) { for (const s of e.mem.caes ?? []) if (s.vivo && !s.fora) { s.vivo = false; s.k = { ...s.k, estados: { ...s.k.estados, foge: { quadro(q, dt) { q.a = Math.atan2(q.x - P.x, q.z - P.z); q.vira(7, dt, q.a); q.anda(5.5, dt, q.yaw); J.empurra(q, q.raio); q.c.mat.uniforms.uFade.value = sm(.9, 2.2, q.et); if (q.et > 2.3) { q.remove(); q.fora = true; } } } } }; s.muda('foge'); } }

/* ------------------------------------------------------------ câmera das cenas: acha um canto livre em volta dele */
function cam(e, ang, d, h, alvoH) { for (const o of [0, .35, -.35, .7, -.7, 1.1, -1.1, 1.6, -1.6]) for (const k of [1, .78, .6]) { const a = e.yaw + ang + o, x = e.x + Math.sin(a) * d * k, z = e.z + Math.cos(a) * d * k, q = { x, z }; J.empurra(q, .35); if (Math.hypot(q.x - x, q.z - z) < .05 && J.vista(e.x, e.z, x, z)) return [x, J.alt(x, z) + h, z]; } return [e.x + Math.sin(e.yaw + ang) * d * .5, J.alt(e.x, e.z) + h, e.z + Math.cos(e.yaw + ang) * d * .5]; }
const em = (e, h, f = 0) => { const [x, z] = chao(e, f); return [x, J.alt(e.x, e.z) + h, z]; };
const filma = (l, fim) => { if (J.modo !== 'jogo' || J.semDesenho) { fim?.(false); return; } J.filma(l, () => fim?.(true)); };

/* ------------------------------------------------------------ estados próprios */
const estados = {
  entrada: { firme: true,
    entra(e, d) { e.g = null; e.intocavel = true; e.anim('alerta', { force: true, mix: .25, at: d.curta ? 1.0 : 0 }); if (!d.curta) SOM.toca('barao_fareja', e.x, e.z); },
    quadro(e, dt) { e.vira(3, dt); const t = e.c.t, m = e.mem; if (t > 1.38 && !m.bateu) { m.bateu = true; pancada(e, .3, -.8, .7); if (e.ed.curta) diz(R() < .5 ? 'De novo? Bicho teimoso dá caldo grosso.' : 'Voltou. Guardei o prato quente.', 2.6, 0); } if (t > 2.3 && !m.apontou) { m.apontou = true; SOM.toca('barao_ronca', e.x, e.z); } if (e.c.done || e.et > 4) { e.cd = .5; e.muda('caca'); } }, sai(e) { e.intocavel = false; } },
  quebra: { firme: true,
    entra(e) { const m = e.mem; e.g = null; e.intocavel = true; e.post = 0; m.troca = false; m.ev = 0; largaJ(e); semLaco(e); e.anim('quebra', { force: true, mix: .12 }); SOM.toca('barao_dor', e.x, e.z); for (const s of m.caes ?? []) if (s.vivo) { s.vx += Math.sin(Math.atan2(s.x - e.x, s.z - e.z)) * 6; s.vz += Math.cos(Math.atan2(s.x - e.x, s.z - e.z)) * 6; }
      const a = angd(e.a ?? e.yaw, e.yaw); filma([{ p: cam(e, a + .75, 3.6, 1.15), vai: cam(e, a + .55, 3.1, 1.3), a: em(e, 1.45), a2: em(e, 1.62), fov: 56, t: 1.55 }, { p: cam(e, a - .5, 3.4, 1.0), vai: cam(e, a - .35, 3.0, 1.1), a: em(e, 1.6), a2: em(e, 1.75), fov: 50, t: 1.35 }, { p: cam(e, a + .12, 2.6, 1.2), vai: cam(e, a + .12, 2.2, 1.25), a: em(e, 2.12), fov: 52, t: .85 }], pulou => { if (e.est === 'quebra' && e.et < 3.6 && pulou) { eventosQ(e, 3.7); e.et = 3.6; e.c.t = 3.6; } }); },
    quadro(e) { eventosQ(e, e.et); if (e.et >= 4.4 || e.c.done) { e.cd = .35; e.muda('caca'); } },
    sai(e) { eventosQ(e, 9); e.intocavel = false; } },
  agarrando: { firme: true,
    entra(e) { const m = e.mem; m.bateuJ = 0; m.agarrou = J.t + 14; e.g = null; e.anim('segurando', { force: true, mix: .08 }); prendeJ(e); SOM.toca('barao_ronca', e.x, e.z); J.treme(.6); const s = Math.sin(e.yaw), c = Math.cos(e.yaw), q = { x: e.x + s * 1.62, z: e.z + c * 1.62 }, x0 = q.x, z0 = q.z; J.empurra(q, .5); e.x += q.x - x0; e.z += q.z - z0; m.py = P.y; },
    quadro(e, dt) {
      const m = e.mem, t = e.et, c = Math.cos(e.yaw), s = Math.sin(e.yaw); if (preso(e)) { if (e.et - dt < .7 && t >= .7) diz('Magro. Vai dar caldo.', 2, 0);
        const k = 1 - Math.exp(-dt * 16), rec = sm(1.85, 2.06, t) * .45, d = 1.62 + .10 * Math.sin(t * 9) * (t < .5) - rec, la = -rec * 1.1; P.x = lerp(P.x, e.x + s * d + c * la, k); P.z = lerp(P.z, e.z + c * d - s * la, k); P.vx = P.vz = 0; const sobe = sm(0, .34, t) * .62 + rec * .3; P.y = m.py = lerp(m.py, J.alt(e.x, e.z) + 1.52 + sobe, k); const r = e.c.ponto('head', [0, .15, .40], v0); olhaPara(r.x, r.y, r.z, 1 - Math.exp(-dt * 14)); P.yaw += Math.sin(t * 31) * .006; P.pitch += Math.sin(t * 27) * .005;
        if (t >= 1.57 && m.bateuJ < 1) { m.bateuJ = 1; P.inv = 0; SOM.toca('barao_soco', e.x, e.z); J.fere({ dano: 8 * (e.k.danoMul ?? 1), de: e, bloqueavel: false, empurra: 0, nome: 'agarra' }); J.treme(1.2); J.congela?.(.07); }
        if (t >= 2.14 && m.bateuJ < 2 && preso(e)) { m.bateuJ = 2; P.inv = 0; J.muda('livre'); SOM.toca('barao_corta', e.x, e.z); J.fere({ dano: 14 * (e.k.danoMul ?? 1), de: e, bloqueavel: false, empurra: 10, nome: 'agarra' }); if (P.est !== 'morto') { J.muda('tonto', { dur: .75 }); P.inv = Math.max(P.inv, 1.1); } }
      } if (e.et - dt < 1.15 && t >= 1.15) SOM.toca('barao_inspira', e.x, e.z); if (e.c.done || t > 3.2) { e.cd = R(.5, .9); e.muda('caca'); } }, sai(e) { largaJ(e); } }
};
/* acontecimentos da troca de fase, na ordem, sem depender da câmera */
function eventosQ(e, t) {
  const m = e.mem, l = [
    [.60, () => diz('Lança é coisa de homem.', 1.9, 0)],
    [1.29, () => { const a = pedaco(e, ['lanca']), b = pedaco(e, ['lanca_p', 'fita']); m.partiu = true; veste(e); SOM.toca('barao_quebra', e.x, e.z); J.treme(.7); const p = e.c.ponto('lanca_p', [0, 0, 0], V3()); J.faisca(p.x, p.y, p.z, 26, [1, .75, .4], { v: 3.6 }); J.poeira(p.x, p.y, p.z, 4, { s: .4, cor: [.4, .28, .16] }); const cola = (q, osso) => { const o = e.c.bones[osso]; J.cena.add(q); q.updateMatrixWorld(true); o.updateWorldMatrix(true, false); o.attach(q); return q; }; m.metades = [cola(a, 'hand.R'), cola(b, 'hand.L')]; }],
    [2.18, () => { const s = Math.sin(e.yaw), c = Math.cos(e.yaw); (m.metades ?? []).forEach((q, i) => { const k = i ? 1 : -1; J.cena.attach(q); solta(e, q, [c * k * 4.2 - s * .6, 2.6, -s * k * 4.2 - c * .6]); }); m.metades = null; SOM.toca('barao_corda', e.x, e.z); }],
    [2.86, () => diz('E homem eu já fui.', 2.2, 0)],
    [2.93, () => { const s = Math.sin(e.yaw), c = Math.cos(e.yaw), p = (o, l, f, y, x = {}) => solta(e, pedaco(e, o), [c * l + s * f, y, -s * l + c * f], { pano: true, ...x }); p(['x.chest', 'x.hips', 'x.barriga'], .4, -3.4, 2.6); p(['x.arm.R', 'x.fore.R'], -4, -.6, 2.4); p(['x.arm.L', 'x.fore.L'], 4, -.8, 2.8); p(['aba_t.R', 'aba_t.L'], -.8, -3, 1.6); p(['aba_f.R', 'aba_f.L'], .6, 1.8, 1.8); p(['peruca', 'pluma', 'rabicho'], 1.2, 1.6, 4.4, { pano: false }); m.rasgou = true; veste(e, .001); SOM.toca('barao_rasga', e.x, e.z); SOM.toca('barao_urra', e.x, e.z); J.treme(1); J.brilha({ x: e.x, y: 1.8, z: e.z }, [1, .2, .1], 9, 2.4, .8); J.poeira(e.x, 1.6, e.z, 16, { s: 1, v: 3, cor: [.30, .07, .10] }); }],
    [3.90, () => { e.fase = 2; e.k = { ...e.k, vel: 1.85, velCorre: 4.6, velRonda: 1.7, prefere: .85, giro: 5.2, altura: 2.0, rec: [.35, .85] }; e.cds = {}; e.cds.investida = J.t + 1.5; e.cds.agarra = J.t + 5; e.cds.salto = J.t + 3; pancada(e, .9, -.5, 1.2); pancada(e, .9, .5, 1.2); J.emite('barao_fase2', e); }]
  ]; while (m.ev < l.length && t >= l[m.ev][0]) l[m.ev++][1]();
}

/* ------------------------------------------------------------ depois da morte: ajoelha, fala, tomba */
function fim(e, dt) {
  const m = e.mem, f = m.fim; f.t += dt; if (e.dy > 0) e.dy = Math.max(0, e.dy - 9 * dt);
  if (f.n === 0 && (e.c.done || f.t > 3.3)) { f.n = 1; f.t = 0; const pode = J.modo === 'jogo' && !J.semDesenho && P.est !== 'morto'; if (!pode) { f.n = 3; e.anim('tomba', { force: true, mix: .2 }); acaba(e); return; }
    e.anim('fala', { force: true, mix: .35 });  SOM.toca('barao_ronca', e.x, e.z); m.halo = 1;
    J.depois(.06, () => legenda('Boa caçada, bicho.', 1.9)); J.filma([{ p: cam(e, .55, 2.5, 1.15), vai: cam(e, .45, 2.1, 1.25), a: em(e, 1.55, .1), a2: em(e, 1.6, .1), fov: 44, t: 2.3 }, { p: cam(e, -.18, 1.75, 1.35), vai: cam(e, -.1, 1.5, 1.45), a: em(e, 1.58, .15), fov: 42, t: 3.6 }, { p: cam(e, -.95, 4.2, 1.25), vai: cam(e, -.85, 3.9, 1.0), a: em(e, 1.0), a2: em(e, .5, .4), fov: 50, t: 2.6 }], () => { if (f.n < 3) { f.n = 3; e.anim('tomba', { force: true, mix: .15 }); } acaba(e); }); }
  else if (f.n === 1 && f.t > 2.3) { f.n = 2; legenda('Quem... quem está segurando a sua coleira?', 3.5); SOM.toca('barao_fareja', e.x, e.z); }
  else if (f.n === 2 && f.t > 6.0) { f.n = 3; f.t = 0; e.anim('tomba', { force: true, mix: .2 }); SOM.toca('barao_dor', e.x, e.z); }
  else if (f.n === 3) { m.apaga = Math.min(1, (m.apaga ?? 0) + dt * .5); if (e.c.cur === 'tomba' && e.c.t > 1.12 && !f.caiu) { f.caiu = true; pancada(e, 1.0, 0, 1.4); } if (e.c.done && !f.fora) f.fora = true; }
}
function acaba(e) { const m = e.mem; if (m.acabou) return; m.acabou = true; J.emite('barao_morto', e); }

/* ------------------------------------------------------------ a ficha */
const m_ = (k, a, g, max, d, f) => ({ k, a, g, max, ...(d ? { d: V3(...d) } : {}), ...(f ? { f } : {}) });
J.tipo('barao', {
  nome: 'Barão Teobaldo', titulo: 'Casa do Javali', chefe: true, vida: 780, postura: 150, raio: 1.0, altura: 2.45, peso: 5, vel: 1.45, velCorre: 3.4, velRonda: 1.25, giro: 4, prefere: 1.5, cobres: 400, some: 1e9, mat: 'carne', cor: [1, .34, .16], po: [.30, .05, .08], somMorte: 'barao_morre',
  opt: { warm: .8, fill: .8 }, rec: [.5, 1.0], golpes, estados,
  molas: { barriga: m_(120, 6, 3, 9, [0, -.10, .50]), papada: m_(110, 6, 4, 18, [0, -.24, .07]), 'orelha.R': m_(150, 8, 0, 30, [-.2, .12, -.04]), 'orelha.L': m_(150, 8, 0, 30, [.2, .12, -.04]), pluma: m_(55, 4, 2, 40, [.05, .20, -.22]), rabicho: m_(70, 5, 5, 38, [0, -.35, -.08]), 'aba_t.R': m_(60, 5, 6, 46, [-.02, -.6, -.12]), 'aba_t.L': m_(60, 5, 6, 46, [.02, -.6, -.12]), 'aba_f.R': m_(65, 5, 6, 40, [-.05, -.42, .08]), 'aba_f.L': m_(65, 5, 6, 40, [.05, -.42, .08]), trompa: m_(60, 5, 6, 40, [.05, -.3, 0]), fita: m_(50, 4, 6, 70, [0, -.3, 0]) },
  nasce(e) {
    const m = e.mem, an = e.anim, pl = e.c.play; e.anim = function (n, o) { an.call(this, this.fase === 2 && this.c.tem(n + '2') ? n + '2' : n, o); }; e.c.play = function (n, o) { pl.call(this, n, o); veste(e); }; const up = e.c.update; e.c.update = function (dt, fixo) { up.call(this, dt, fixo); rastros(e); };
    m.olhoE = ENG.addSprite(J.K.halo, .16); m.olhoE.material = m.olhoE.material.clone(); m.olhoE.material.color.setRGB(.95, .50, .08); m.olhoE.position.set(.096, .212, .335); e.c.prende(m.olhoE, 'head'); m.olhoD = ENG.addSprite(J.K.halo, .18); m.olhoD.material = m.olhoD.material.clone(); m.olhoD.material.color.setRGB(.95, .30, .06); m.olhoD.position.set(-.096, .212, .335); e.c.prende(m.olhoD, 'head'); veste(e); m.pe = {}; m.lixo = [];
    if (!J.K.sabujo && J.tipos.sabujo) J.carregaPersonagem('sabujo').catch(() => {});
  },
  dorme(e) { e.anim('idle'); e.vira(.6, J.dt, e.d < 14 ? e.a : e.yaw0); },
  cerebro(e, dt) {
    const m = e.mem; if (m.troca) return e.muda('quebra'); if (e.fase === 2) e.cd -= dt * .35; if (comendo()) { e.cd -= dt * 2; if (!m.viuCome) { m.viuCome = true; diz('Come. Engorda. Eu espero.', 2, 14); } } else m.viuCome = false; m.ronca = (m.ronca ?? 2) - dt; if (m.ronca < 0) { m.ronca = R(3, 6); SOM.toca(R() < .6 ? 'barao_ronca' : 'barao_fareja', e.x, e.z); } J.cerebro(e, dt);
  },
  aoLevar(e, i) { const m = e.mem; if (e.fase === 1 && e.vida <= e.vidaMax * .5 && !m.troca && e.est !== 'quebra') { m.troca = true; if (!preso(e) && e.est !== 'agarrando') e.muda('quebra'); } else if (i.final > 14 && R() < .5) SOM.toca('barao_dor', e.x, e.z); },
  /* couro grosso: o fogo do mago entra um pouco menos, fora do atordoamento */
  defesa: (e, i) => e.est !== 'aberto' && (i.fogo || /fatuo|brasa/.test(i.tipo)) ? .78 : 1,
  aoRemover(e) { const m = e.mem; largaJ(e); if (e.vivo) e.est = 'fora'; if (m.proj) m.proj.fim = true; for (const l of [m.soltos, m.aneis]) for (const q of l ?? []) J.cena.remove(q.m); for (const q of m.lixo ?? []) J.cena.remove(q); if (m.ras) J.cena.remove(m.ras.m); for (const q of Object.values(m.rasP ?? {})) J.cena.remove(q.m); if (m.corda) { J.cena.remove(m.corda.a); m.corda.f.forEach(f => J.cena.remove(f)); } },
  aoMorrer(e) { const m = e.mem; J.S.flags.barao_morto = 1; J.S.selos.javali = 1; J.lasca(2); m.fim = { n: 0, t: 0 }; largaJ(e); semLaco(e); dispensa(e); for (const q of m.aneis ?? []) q.fora = true; if (e.fase === 1) { m.partiu = m.rasgou = true; } if (J.semDesenho) J.depois(.1, () => acaba(e)); },
  sempre(e, dt) {
    const m = e.mem, c = e.c; veste(e, dt); andaSoltos(e, dt); andaAneis(e, dt); if (m.troca && e.est !== 'quebra' && e.vivo && !preso(e) && (e.est === 'caca' || e.est === 'aberto')) e.muda('quebra');
    if (preso(e) && !(e.est === 'agarrando' || e.est === 'golpe' && e.gn === 'puxao')) largaJ(e); if (m.fim) fim(e, dt); else if (!(e.est === 'golpe' && e.gn === 'salto')) { if (e.dy > 0) e.dy = Math.max(0, e.dy - 9 * dt); e.atravessa = false; } if (!(e.est === 'golpe' && (e.gn === 'laco' || e.gn === 'puxao')) && m.corda && !m.proj) semCorda(e); if (/2$/.test(c.cur) && c.cur !== 'walk2') e.preso = 0;
    m.furia = e.est === 'golpe' && e.gn === 'agarra' ? m.furia ?? 0 : Math.max(0, (m.furia ?? 0) - dt * 4); const ap = 1 - (m.apaga ?? 0), fu = m.furia; m.olhoE.material.color.setRGB(.95 * ap + fu * .5, .50 * ap * (1 - fu * .7), .08 * ap); m.olhoD.material.color.setRGB((.95 * ap + fu * .5) * m.cresce, .30 * ap * m.cresce * (1 - fu * .6), .06 * ap * m.cresce); if (fu > 0) { m.olhoE.scale.setScalar(.22 + fu * .35); m.olhoD.scale.setScalar(.18 + fu * .35); }
    /* passos pesados: som, poeira e um tremor leve quando a sola chega ao chão */
    if (e.vivo && dt > 0 && !J.semDesenho) for (const s of ['R', 'L']) { c.ponto('foot.' + s, [0, -.10, 0], v0); const y = v0.y - e.dy - J.alt(e.x, e.z), q = m.pe; if (y > .10) q[s] = true; else if (q[s] && y < .055) { q[s] = false; SOM.toca('barao_passo', v0.x, v0.z); J.poeira(v0.x, v0.y + .05, v0.z, 2, { s: .35, v: .8, a: .4, l: .6 }); if (e.d < 7) J.treme(.13 * perto(e)); } }
  }
});
/* apresentação: cena curta na primeira vez, só uma provocação nas seguintes */
J.on('chefe', e => {
  if (e.tipo !== 'barao') return; const visto = J.S.flags.barao_visto, cena = !visto && J.z.id !== 'arena' || new URLSearchParams(location.search).get('cena') === '1'; e.muda('entrada', { curta: !cena }); if (!cena) return; J.S.flags.barao_visto = 1; J.depois(.06, () => diz('Olha só. O jantar veio andando.', 3, 0));
  filma([{ p: cam(e, angd(e.a ?? e.yaw, e.yaw) + .5, 4.6, .8), vai: cam(e, angd(e.a ?? e.yaw, e.yaw) + .3, 3.4, 1.1), a: em(e, 1.3), a2: em(e, 1.7), fov: 48, t: 1.9 }, { p: cam(e, angd(e.a ?? e.yaw, e.yaw) - .25, 2.5, 1.5), vai: cam(e, angd(e.a ?? e.yaw, e.yaw) - .15, 2.2, 1.6), a: em(e, 2.0), fov: 44, t: 1.3 }], () => {});
});
}
