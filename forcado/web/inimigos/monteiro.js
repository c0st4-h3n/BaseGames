/* Monteiro: caçador da Casa do Javali, mini-chefe comum. Lança de cruzeta nas duas mãos, guarda que só o golpe pesado quebra, armadilhas no cinto. */
'use strict';
{
const { clamp, angd, R, G, PI, T } = J, P = J.P, eu = new T.Euler(), ru = (t, ...a) => J.depois(t, () => SOM.ruido(...a));
SOM.def('monteiro_urra', v => { [0, .28].forEach(t => { ru(t + .46, .45 * v, .002, .09, 500, 120, 'lowpass'); }); [0, .012, .02].forEach((d, i) => SOM.tom((.16 - i * .03) * v, .10, .62, [118, 172, 236][i], [84, 118, 160][i], 'sawtooth', .84 + d)); ru(.84, .20 * v, .12, .55, 620, 340, 'bandpass', 1.6); });
SOM.def('monteiro_grunhe', v => { SOM.tom(.13 * v, .03, .20, 104, 82, 'sawtooth'); SOM.tom(.07 * v, .03, .16, 160, 120, 'square', .01); SOM.ruido(.10 * v, .03, .16, 520, 300, 'bandpass', 2); });
SOM.def('monteiro_esforco', v => { SOM.tom(.17 * v, .02, .20, 150, 92, 'sawtooth'); SOM.tom(.08 * v, .02, .18, 228, 130, 'square', .01); SOM.ruido(.16 * v, .02, .16, 760, 380, 'bandpass', 1.4); });
SOM.def('monteiro_estoca', v => { SOM.ruido(.26 * v, .02, .13, 900, 3400, 'bandpass', 1.8); SOM.tom(.05 * v, .01, .10, 420, 900, 'sine'); });
SOM.def('monteiro_varre', v => { SOM.ruido(.32 * v, .07, .22, 320, 1500, 'bandpass', 1.4); SOM.tom(.06 * v, .05, .2, 90, 170, 'sine'); });
SOM.def('monteiro_crava', v => { SOM.tom(.40 * v, .002, .26, 92, 34, 'sine'); SOM.ruido(.42 * v, .002, .16, 1300, 180, 'lowpass'); SOM.ruido(.12 * v, .001, .05, 5200, 2600); SOM.tom(.06 * v, .001, .5, 610, 590, 'triangle', .01); });
SOM.def('monteiro_bufa', v => { SOM.ruido(.24 * v, .05, .16, 380, 900, 'bandpass', 1.2); SOM.tom(.10 * v, .03, .16, 88, 64, 'sawtooth'); });
SOM.def('monteiro_raspa', v => { SOM.ruido(.22 * v, .03, .14, 1500, 500, 'bandpass', .9); });
SOM.def('monteiro_carga', v => { SOM.tom(.20 * v, .08, .75, 130, 168, 'sawtooth'); SOM.tom(.10 * v, .08, .7, 196, 246, 'sawtooth', .02); SOM.ruido(.16 * v, .1, .6, 560, 800, 'bandpass', 1.5); });
SOM.def('monteiro_empurra', v => { SOM.tom(.18 * v, .02, .16, 170, 96, 'sawtooth'); SOM.ruido(.2 * v, .01, .12, 700, 260, 'lowpass'); });
SOM.def('monteiro_guarda', v => { SOM.tom(.10 * v, .002, .10, 300, 210, 'triangle'); SOM.ruido(.12 * v, .002, .07, 1500, 600, 'bandpass', 1.5); });
SOM.def('monteiro_cospe', v => { SOM.tom(.06 * v, .10, .30, 120, 150, 'sawtooth'); ru(.80, .13 * v, .02, .05, 2600, 1200, 'bandpass', 1.4); });
SOM.def('monteiro_cai', v => { [.60, 1.78].forEach((t, i) => { SOM.tom((.26 + i * .14) * v, .002, .24, 84, 36, 'sine', t); ru(t, (.22 + i * .12) * v, .002, .18, 700, 140, 'lowpass'); }); });
SOM.def('monteiro_morre', v => { SOM.tom(.17 * v, .03, .55, 150, 70, 'sawtooth'); SOM.tom(.08 * v, .03, .5, 220, 96, 'square', .02); SOM.tom(.10 * v, .1, .7, 96, 48, 'sawtooth', .95); });
SOM.def('monteiro_passo', v => { SOM.tom(.10 * v, .003, .09, 78, 44, 'sine'); SOM.ruido(.08 * v, .003, .07, 520, 200, 'lowpass'); });
SOM.def('monteiro_fecha', v => { SOM.ruido(.34 * v, .001, .05, 6200, 2600); SOM.tom(.18 * v, .001, .20, 940, 900, 'triangle'); SOM.tom(.12 * v, .001, .32, 1510, 1460, 'triangle', .008); });
SOM.def('monteiro_arma', v => { [0, .05, .10].forEach(t => ru(t, .12 * v, .001, .025, 4200, 2600, 'bandpass', 2)); });

const po = (x, z, n, v = 1.4, s = .5) => J.poeira(x, J.alt(x, z) + .08, z, n, { cor: [.11, .09, .12], s, v, l: .8, a: .55 }), pe = (e, f, l = 0) => [e.x + Math.sin(e.yaw) * f * e.esc + Math.cos(e.yaw) * l * e.esc, e.z + Math.cos(e.yaw) * f * e.esc - Math.sin(e.yaw) * l * e.esc];
const sem = (e, l) => l.filter(n => (e.mem.ult ?? []).indexOf(n) < 0), costas = e => Math.abs(angd(Math.atan2(P.x - e.x, P.z - e.z), P.yaw));
/* emenda: em t, com chance p, passa para o próximo golpe sem voltar à base */
const emenda = (e, a, t, em, p, prox) => { if (a < em && t >= em && !e.mem.fim && e.d - e.raio < 3.4 && Math.abs(e.da) < 1.2 && R() < p * (e.vida < e.vidaMax * .5 ? 1.3 : 1)) { const n = typeof prox === 'function' ? prox(e) : prox; if (n) { e.mem.serie = (e.mem.serie ?? 0) + 1; e.golpeia(n); return true; } } };

/* espaço para a lança: no avanço, o corpo para antes de entrar no rosto do jogador (o núcleo só garante o encostar) */
const folga = (e, lim) => { const a = e.g.avanco; if (!a.some(q => e.gt >= q[0] && e.gt <= q[1] + .02)) return; e.mede(); const f = Math.min(lim * e.esc - e.d, .12); if (f > 0) { e.x -= Math.sin(e.yaw) * f; e.z -= Math.cos(e.yaw) * f; } };

/* armadilha de urso: a mesma do cinto, recortada da malha, em duas metades que fecham */
let metades = null; const chao = [];
function recorta(d) {
  if (metades) return metades; const g = J.K.monteiro.g, no = d.bones.findIndex(b => b[0] === 'trapa1'), ix = g.index.array, sk = g.attributes.skinIndex, ps = g.attributes.position, c = new T.Vector3(), tri = []; let n = 0;
  for (let i = 0; i < ix.length; i += 3) if (sk.getX(ix[i]) === no) { tri.push([ix[i], ix[i + 1], ix[i + 2]]); for (let k = 0; k < 3; k++) { c.x += ps.getX(ix[i + k]); c.y += ps.getY(ix[i + k]); c.z += ps.getZ(ix[i + k]); n++; } } if (!n) return null; c.divideScalar(n);
  const yaw = 62 * G, s = Math.sin(yaw), k = Math.cos(yaw), faz = lado => { const p = [], u = [], nn = [], gl = [], id = []; for (const t of tri) { const v = t.map(i => { const x = ps.getX(i) - c.x, y = ps.getY(i) - c.y, z = ps.getZ(i) - c.z; return [x * k - z * s, x * s + z * k, -y]; }), m = (v[0][0] + v[1][0] + v[2][0]) / 3; if (m * lado < 0) continue; t.forEach((i, q) => { id.push(p.length / 3); p.push(v[q][0], v[q][1], v[q][2]); u.push(g.attributes.uv.getX(i), g.attributes.uv.getY(i)); nn.push(0, 1, 0); gl.push(0); }); } const o = new T.BufferGeometry(); o.setAttribute('position', new T.Float32BufferAttribute(p, 3)); o.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); o.setAttribute('normal', new T.Float32BufferAttribute(nn, 3)); o.setAttribute('glow', new T.Float32BufferAttribute(gl, 1)); o.setIndex(id); o.computeVertexNormals(); return o; }; return metades = [faz(-1), faz(1)];
}
function solta(e) {
  const g = recorta(e.c.d); if (!g) return; const o = e.c.ponto('hand.L', [0, -.12, 0]), m = new T.Group(), mat = ENG.charMat(J.K.monteiro.t, { warm: .5, key: .9, fill: .9 }), par = g.map(q => { const a = new T.Mesh(q, mat); m.add(a); return a; }); m.scale.setScalar(1.75);
  const adi = R(.25, .6), tx = clamp(P.x + P.vx * adi, P.x - 1.6, P.x + 1.6) + R(-.3, .3), tz = clamp(P.z + P.vz * adi, P.z - 1.6, P.z + 1.6) + R(-.3, .3), dist = Math.hypot(tx - o.x, tz - o.z), tv = clamp(dist / 8, .32, .8), y1 = J.alt(tx, tz) + .05, g0 = 15;
  chao.push({ m, par, x: o.x, y: o.y, z: o.z, vx: (tx - o.x) / tv, vz: (tz - o.z) / tv, vy: (y1 - o.y + .5 * g0 * tv * tv) / tv, g: g0, t: 0, est: 'voa', de: e, zona: J.z.id }); J.cena.add(m); m.position.set(o.x, o.y, o.z); while (chao.filter(q => q.est !== 'some').length > 3) { const v = chao.find(q => q.est !== 'some'); v.est = 'some'; v.t = 0; }
}
function andaTrapa(dt) {
  for (let i = chao.length - 1; i >= 0; i--) {
    const q = chao[i]; q.t += dt; const m = q.m, abre = k => { q.par[0].rotation.z = -k; q.par[1].rotation.z = k; }; if (q.zona !== J.z.id) { J.cena.remove(m); chao.splice(i, 1); continue; }
    if (q.est === 'voa') { q.vy -= q.g * dt; q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; const y = J.alt(q.x, q.z) + .05; m.rotation.set(q.t * 9, q.t * 7, 0); abre(1.35); if (q.y < y && q.vy < 0) { q.y = y; q.est = 'arma'; q.t = 0; q.giro = R(6.3); po(q.x, q.z, 4, 1); SOM.toca('monteiro_arma', q.x, q.z); } }
    else if (q.est === 'arma') { m.rotation.set(0, q.giro, 0); const k = Math.min(1, q.t / .55); abre(1.35 * (1 - k * k)); if (k >= 1) { q.est = 'espera'; q.t = 0; q.brilho = ENG.addSprite(J.K.halo, .9); q.brilho.material = q.brilho.material.clone(); q.brilho.position.y = .12; m.add(q.brilho); } }
    else if (q.est === 'espera') { q.brilho.material.color.setRGB(...[.55, .20, .06].map(v => v * (.55 + .3 * Math.sin(J.t * 5 + i)))); if (Math.hypot(P.x - q.x, P.z - q.z) < .46 && P.est !== 'morto' && Math.abs(P.y - 1.6 - q.y) < 1.2) { const r = J.fere({ dano: 10 * (q.de?.k.danoMul ?? 1), de: q.de, nome: 'trapa', x: q.x, z: q.z, bloqueavel: false, aparavel: false, empurra: 0 }); if (r !== 'esquivou') { q.est = 'fecha'; q.t = 0; SOM.toca('monteiro_fecha', q.x, q.z); J.faisca(q.x, q.y + .2, q.z, 8, [1, .8, .4], { v: 2 }); if (r === 'ferido' && P.est !== 'morto') { P.vx = P.vz = 0; J.muda('tonto', { dur: .55 }); } } } else if (q.t > 11) { q.est = 'fecha'; q.t = 0; SOM.toca('monteiro_arma', q.x, q.z); } }
    else if (q.est === 'fecha') { if (q.brilho) { m.remove(q.brilho); q.brilho = null; } abre(1.42 * Math.min(1, q.t / .06)); if (q.t > 1.4) { q.est = 'some'; q.t = 0; } }
    else { m.position.y = q.y - q.t * .5; if (q.t > .7) { J.cena.remove(m); chao.splice(i, 1); } continue; }
    m.position.set(q.x, q.y, q.z);
  }
}
J.on('entra', () => { chao.forEach(q => J.cena.remove(q.m)); chao.length = 0; });

const golpes = {
  estocada: { dur: 1.5, dano: 22, alcTotal: 3.6, empurra: 5, hits: [{ t: [.70, .82], alc: 2.15, larg: .20 }], giroAte: .56, giro: 3.2, avanco: [[.58, .74, .80]], de: [1.1, 2.9], ang: 26, peso: 2.4, rec: [.4, 1.0], som: 'monteiro_grunhe', eventos: [[.60, 'monteiro_esforco'], [.66, 'monteiro_estoca'], [.74, e => po(...pe(e, .5), 5)]], quadro(e, dt, a, t) { folga(e, 1.55); emenda(e, a, t, 1.0, .5, 'estocada2'); } },
  estocada2: { so: true, dur: 1.3, dano: 18, alcTotal: 3.4, empurra: 5, hits: [{ t: [.44, .55], alc: 2.15, larg: .20 }], giroAte: .34, giro: 4.2, avanco: [[.36, .48, .60]], rec: [.6, 1.2], som: 'monteiro_grunhe', eventos: [[.36, 'monteiro_esforco'], [.40, 'monteiro_estoca'], [.47, e => { po(...pe(e, .5), 6); SOM.toca('monteiro_passo', e.x, e.z); }]], quadro(e) { folga(e, 1.55); } },
  varrida: { dur: 1.6, dano: 20, alcTotal: 2.9, empurra: 6, hits: [{ t: [.74, .87], alc: 2.05, arco: 80 }], giroAte: .60, giro: 3, avanco: [[.62, .84, .45]], de: [0, 2.3], ang: 60, peso: 2, rec: [.4, 1.0], som: 'monteiro_grunhe', eventos: [[.62, 'monteiro_esforco'], [.70, 'monteiro_varre']], quadro(e, dt, a, t) { folga(e, 1.35); emenda(e, a, t, 1.10, .55, 'revez'); } },
  revez: { so: true, dur: 1.4, dano: 18, alcTotal: 2.9, empurra: 6, hits: [{ t: [.52, .66], alc: 2.05, arco: 80 }], giroAte: .40, giro: 3.6, avanco: [[.44, .62, .45]], rec: [.6, 1.2], som: 'monteiro_grunhe', eventos: [[.44, 'monteiro_esforco'], [.48, 'monteiro_varre']], quadro(e, dt, a, t) { folga(e, 1.35); emenda(e, a, t, 1.16, e.vida < e.vidaMax * .5 ? .5 : .15, e => R() < .5 ? 'cima' : 'estocada'); } },
  cima: { dur: 1.85, dano: 30, alcTotal: 3, empurra: 5, hits: [{ t: [.93, 1.03], alc: 2.1, larg: .42, guarda: 34 }], giroAte: .82, giro: 2.6, avanco: [[.82, .97, .60]], de: [.8, 2.4], ang: 28, peso: 1.4, cd: 4, rec: [.7, 1.3], som: 'monteiro_grunhe', eventos: [[.84, 'monteiro_esforco'], [.90, 'monteiro_varre'], [.975, e => { const [x, z] = pe(e, 2.3); SOM.toca('monteiro_crava', x, z); po(x, z, 12, 2.2, .7); J.faisca(x, J.alt(x, z) + .1, z, 12, [1, .75, .4], { v: 3 }); if (e.d < 6) J.treme(.55); }]], quadro(e) { folga(e, 1.75); } },
  investida: { dur: 2.2, dano: 26, alcTotal: 6.2, empurra: 9, hits: [{ t: [.86, 1.54], raio: .55, frente: 1.35 }], giroAte: .80, giro: 3.6, atravessa: true, avanco: [[.72, .82, .35], [.82, 1.50, 4.30], [1.50, 1.74, .55]], de: [2.6, 6.4], ang: 24, peso: 2.6, cd: 7, rec: [.6, 1.2], som: 'monteiro_bufa', eventos: [[.24, 'monteiro_raspa'], [.42, 'monteiro_bufa'], [.44, 'monteiro_raspa'], [.30, e => po(...pe(e, -.3, -.2), 5, 1.6)], [.50, e => po(...pe(e, -.3, -.2), 6, 1.8)], [.72, 'monteiro_carga'], ...[.84, 1.005, 1.17, 1.335].map(t => [t, e => { SOM.toca('monteiro_passo', e.x, e.z); po(e.x, e.z, 3); if (e.d < 5) J.treme(.16); }]), [1.54, e => { po(...pe(e, .6), 10, 2, .7); SOM.toca('monteiro_raspa', e.x, e.z); }]],
    quadro(e, dt, a, t) { if (e.bateram[0]) { if (Math.abs(e.da) < 1.2) folga(e, 1.6); } else if (t > .82 && t < 1.4 && Math.abs(e.da) < .8) e.vira(.55, dt); } },
  empurrao: { so: true, dur: 1.15, dano: 11, alcTotal: 1.7, empurra: 8, hits: [{ t: [.46, .58], alc: .95, arco: 55 }], giroAte: .40, giro: 5, avanco: [[.38, .50, .50]], rec: [.3, .8], som: 'monteiro_bufa', quadro(e) { folga(e, 1.2); }, eventos: [[.38, 'monteiro_empurra'], [.48, e => { po(...pe(e, .5), 5); SOM.toca('monteiro_passo', e.x, e.z); }]], segue: e => e.d - e.raio > 1 && R() < .5 ? 'estocada' : null },
  armadilha: { dur: 1.2, dano: 0, alcTotal: 0, hits: [], giroAte: .6, giro: 4, de: [2.2, 6], ang: 40, peso: 1.5, cd: 9, rec: [.2, .7], som: 'monteiro_grunhe', eventos: [[.22, 'monteiro_arma'], [.60, e => { SOM.toca('monteiro_esforco', e.x, e.z); solta(e); }]] }
};
J.tipo('monteiro', {
  nome: 'Monteiro', vida: 120, postura: 62, firmeza: 20, dorT: .44, vel: 1.45, velCorre: 3.6, giro: 4, raio: .5, altura: 2.1, esc: 1.08, visao: 13, reacao: .25, chama: 8, desiste: 34, cobres: 28, mat: 'carne', cor: [1, .45, .16], peso: .4, po: [.20, .12, .08], somAlerta: 'monteiro_urra', somMorte: 'monteiro_morre',
  opt: { warm: .55, key: .8, fill: .75 }, rec: [.6, 1.3], golpes, ritmo: e => e.gn === 'investida' && e.bateram[0] && e.gt < 1.5 ? 2.6 : 1,       // acertou a investida: freia logo
  molas: { barba: { k: 80, a: 8, g: 4, max: 34, d: new T.Vector3(0, -.24, .05) }, 'orelha.R': { k: 160, a: 8, g: 0, max: 30 }, 'orelha.L': { k: 150, a: 7, g: 0, max: 34 }, capa1: { k: 80, a: 9, g: 4, max: 34, d: new T.Vector3(0, -.36, -.08) }, capa2: { k: 45, a: 6, g: 5, max: 48, d: new T.Vector3(0, -.42, -.04) }, trapa1: { k: 35, a: 3.5, g: 8, max: 55, d: new T.Vector3(.02, -.26, .02) }, trapa2: { k: 40, a: 3.5, g: 8, max: 55, d: new T.Vector3(.02, -.24, 0) }, trapa3: { k: 32, a: 3.5, g: 8, max: 55, d: new T.Vector3(-.03, -.26, 0) }, trapo: { k: 25, a: 3.5, g: 9, max: 170, d: new T.Vector3(0, -.28, 0) } },
  estados: {
    guarda: { firme: true, entra(e, d) { e.emGuarda = true; e.anim('guarda', { mix: .14 }); e.mem.pancadas = 0; e.mem.gT = d.dur ?? R(1.5, 2.8); SOM.toca('monteiro_guarda', e.x, e.z); }, sai(e) { e.emGuarda = false; e.mem.gCd = J.t + R(2.6, 5); },
      quadro(e, dt) { const m = e.mem; e.vira(4.5, dt); if (m.soca && e.et > .1) { m.soca = false; return e.golpeia('empurrao'); } if (e.d - e.raio > 1.5) e.anda(.95, dt, e.yaw, 'guarda_anda'); else e.anim('guarda', { mix: .2 });
        if (e.et > m.gT) { e.cd = 0; const n = e.sorteia(e.d - e.raio < 1.4 ? ['varrida', 'cima', 'estocada'] : undefined); if (n && J.vez(e)) e.golpeia(n); else e.muda('caca'); } } }
  },
  nasce(e) { const m = e.mem, an = e.anim; m.prox = R(2, 6); m.ritmo = 0; e.anim = function (n, o) { an.call(this, n === 'dor' ? (m.dor = m.dor === 'dor' ? 'dor2' : 'dor') : n, o); }; },
  /* ócio: encostado na lança; de vez em quando cospe e limpa a boca, ou se agacha para ler o rastro */
  dorme(e, dt) {
    const m = e.mem; if (m.gesto) { if (!e.c.done) return; m.gesto = null; m.prox = R(5, 10); }
    e.rondaRota(dt); m.prox -= dt; if (m.prox < 0 && (!e.o.rota || e.rt > 0) && !e.o.anim) { m.gesto = R() < .55 ? 'cospe' : 'rastro'; e.anim(m.gesto, { force: true, mix: .3 }); if (m.gesto === 'cospe') SOM.toca('monteiro_cospe', e.x, e.z); if (e.o.rota) e.rt = e.c.dur(m.gesto) + .3; }
  },
  cerebro(e, dt) {
    const m = e.mem, dl = e.d - e.raio, vez = J.vez(e), livre = J.vista(e.x, e.z, P.x, P.z); m.gCd ??= J.t + R(1, 3); m.serie = 0;
    if (!livre || dl > 7) return e.vai(P.x, P.z, dl > 7 ? e.k.velCorre : e.k.vel * 1.4, dt, dl > 7 ? 'corre' : 'walk');
    if (e.cd <= 0 && vez) { const n = e.sorteia(sem(e, Object.keys(golpes))) ?? e.sorteia(); if (n) { m.ult = [n]; m.paciencia = 0; return e.golpeia(n); } if (Math.abs(e.da) > .4) { e.vira(4.5, dt); return e.anim(dl < 2.6 ? 'lado' : 'walk'); } return e.vai(P.x, P.z, dl > 3.4 ? e.k.velCorre * .9 : e.k.vel, dt, dl > 3.4 ? 'corre' : 'walk'); }
    if (dl < 2.6 && m.gCd < J.t && P.est !== 'tonto' && R() < dt * 1.6) return e.muda('guarda');                                        // levanta a guarda
    if (dl < 1.1) { e.vira(4.5, dt); return e.anda(1.05, dt, e.a + PI, 're'); }
    if (dl > 3.6) return e.vai(P.x, P.z, e.k.vel, dt, 'walk');
    m.ritmo -= dt; if (m.ritmo < -1.2) m.ritmo = R(.6, 1.6); if (m.ritmo > 0) { e.vira(4.5, dt); if (Math.abs(e.da) > .5) e.anim('lado'); else e.anim('tenso', { mix: .25 }); } else e.ronda(2.6 + e.raio, 1.05, dt);
  },
  /* bater na guarda: a lança segura, e quem insiste leva a haste no peito */
  aoGuardar(e, i) { const m = e.mem; m.pancadas = (m.pancadas ?? 0) + 1; e.et = Math.min(e.et, m.gT - .5); if (e.est === 'guarda' && m.pancadas >= 2 && R() < (m.pancadas >= 3 ? .85 : .45) && e.d - e.raio < 1.9) { m.pancadas = 0; m.soca = true; e.et = 0; e.mem.gT = 9; } },
  aoLevar(e, i) { const m = e.mem; if (e.vida <= 0) return; SOM.toca('monteiro_grunhe', e.x, e.z); m.levou = (m.levou ?? 0) + 1; if (e.est === 'caca' && m.levou >= 2 && m.gCd < J.t + 1.4 && R() < .6) { m.levou = 0; e.muda('guarda', { dur: R(1, 1.9) }); } },
  aoMorrer(e) { SOM.toca('monteiro_cai', e.x, e.z); J.depois(.78, () => { if (!e.fora) po(e.x, e.z, 6); }); J.depois(1.92, () => { if (e.fora) return; po(...pe(e, .7), 14, 2, .7); if (e.d < 7) J.treme(.35); }); chao.forEach(q => { if (q.de === e && q.est !== 'some') { q.est = 'fecha'; q.t = 0; } }); },
  aoRemover(e) { for (let i = chao.length - 1; i >= 0; i--) if (chao[i].de === e) { J.cena.remove(chao[i].m); chao.splice(i, 1); } },
  sempre(e, dt) {
    const c = e.c, m = e.mem; if (J.inimigos.find(o => o.tipo === 'monteiro') === e) andaTrapa(dt);
    const solto = e.vivo && e.est === 'caca' && /^(walk|corre|lado|ladoE|re|tenso)$/.test(c.cur), y = solto ? clamp(e.da, -.9, .9) : 0; m.oy = (m.oy ?? 0) + (y - (m.oy ?? 0)) * Math.min(1, dt * 8); if (Math.abs(m.oy) > .01) (c.add.head ??= new T.Quaternion()).setFromEuler(eu.set(0, m.oy, 0)); else c.add.head = undefined;
    const b = { walk: [.02, .52], corre: [.02, .52], lado: [.02, .52], ladoE: [.02, .52], re: [.02, .52], guarda_anda: [.02, .52] }[c.cur]; if (b && e.d < 18) { const a = m.fp ?? 0; for (const q of b) if (a < c.p ? a <= q && c.p > q : q >= a || q < c.p) { SOM.toca('monteiro_passo', e.x, e.z); if (c.cur === 'corre') po(e.x, e.z, 2, .8, .35); } m.fp = c.p; }
  }
});
}
