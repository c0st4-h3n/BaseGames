/* Sabujo: cão de caça de couros costurados. Rodeia de lado, rosnando, e ataca pelas costas de quem encara outro.
   Entrada: { treino: true } versão mansa do tutorial; { chamado: true } já entra caçando (trompa do Barão). */
'use strict';
{
const { clamp, angd, R, G, PI, T } = J, P = J.P, q0 = new T.Quaternion(), qa = new T.Quaternion(), eu = new T.Euler();
SOM.def('sabujo_rosna', v => { for (let i = 0; i < 9; i++) SOM.tom((.05 + .03 * Math.sin(i)) * v, .02, .075, 92 - i * 2, 66, 'sawtooth', i * .075); SOM.ruido(.07 * v, .15, .55, 260, 190, 'bandpass', 4); });
SOM.def('sabujo_late', v => { SOM.tom(.24 * v, .006, .10, 350, 140, 'sawtooth'); SOM.ruido(.30 * v, .004, .11, 1500, 420, 'bandpass', 1.1); });
SOM.def('sabujo_alerta', v => { [.60, .88].forEach(t => { SOM.tom(.22 * v, .006, .11, 340, 140, 'sawtooth', t); SOM.tom(.10 * v, .004, .08, 700, 300, 'square', t); }); });
SOM.def('sabujo_bote', v => { for (let i = 0; i < 8; i++) SOM.tom(.075 * v, .02, .07, 80 + i * 15, 70 + i * 14, 'sawtooth', i * .066); SOM.ruido(.10 * v, .45, .12, 240, 900, 'bandpass', 2.5); });
SOM.def('sabujo_morde', v => { SOM.tom(.10 * v, .10, .22, 190, 120, 'sawtooth'); SOM.ruido(.09 * v, .2, .18, 500, 1200, 'bandpass', 2); });
SOM.def('sabujo_dentes', v => { SOM.ruido(.22 * v, .001, .045, 5200, 2100); SOM.tom(.10 * v, .001, .12, 1180, 1120, 'triangle'); SOM.tom(.07 * v, .001, .16, 1870, 1790, 'triangle', .012); });
SOM.def('sabujo_finta', v => { SOM.tom(.16 * v, .006, .08, 300, 170, 'sawtooth', .02); SOM.ruido(.18 * v, .01, .10, 900, 400, 'bandpass', 1.2); });
SOM.def('sabujo_arranca', v => { [0, .13, .26].forEach(t => SOM.tom(.11 * v, .02, .09, 130, 95, 'sawtooth', t)); SOM.ruido(.08 * v, .3, .12, 300, 700, 'bandpass', 2); });
SOM.def('sabujo_gane', v => { SOM.tom(.13 * v, .01, .20, 980, 560, 'triangle'); SOM.tom(.06 * v, .01, .16, 1500, 840, 'sine', .02); });
SOM.def('sabujo_morre', v => { SOM.tom(.15 * v, .02, .5, 900, 260, 'triangle'); SOM.tom(.10 * v, .05, .8, 210, 60, 'sawtooth', .25); SOM.ruido(.2 * v, .004, .2, 700, 140, 'lowpass'); });
SOM.def('sabujo_pata', v => SOM.ruido(.05 * v, .003, .05, 620, 240, 'lowpass'));

/* clipes espelhados nascem aqui, para não pesar no arquivo */
const espelha = (d, de, para) => { const a = d.anims[de]; if (!a || d.anims[para]) return; const id = n => d.bones.findIndex(b => b[0] === n), q = {}; for (const k in a.q) { const n = d.bones[k][0], m = n.endsWith('.R') ? n.slice(0, -1) + 'L' : n.endsWith('.L') ? n.slice(0, -1) + 'R' : n; q[id(m)] = a.q[k].map((v, i) => i % 4 === 1 || i % 4 === 2 ? -v : v); } d.anims[para] = { ...a, q, r: a.r.map((v, i) => i % 3 === 0 ? -v : v) }; };
/* 0: o jogador olha para ele. PI: está nas costas do jogador */
const costas = e => Math.abs(angd(Math.atan2(P.x - e.x, P.z - e.z), P.yaw)), po = (e, n, v = 1.2) => J.poeira(e.x, J.alt(e.x, e.z) + .08, e.z, n, { cor: [.10, .09, .13], s: .35, v, l: .6, a: .5 });
const outro = e => J.inimigos.some(o => o !== e && o.vivo && o.est !== 'dorme' && o.d < 7 && costas(o) < .75);
const muda = (e, s) => { if ((e.mem.trava ?? 0) > J.t) return; e.mem.dir = s; e.mem.trava = J.t + 1; };
function rodeia(e, raio, v, dt, clipe) {
  const m = e.mem, th = Math.atan2(e.x - P.x, e.z - P.z); if (e.tocou || e.preso > .3) { muda(e, -m.dir); e.preso = 0; }
  for (const o of J.inimigos) if (o !== e && o.vivo && o.tipo === 'sabujo' && o.d < 6) { const s = angd(Math.atan2(o.x - P.x, o.z - P.z), th); if (Math.abs(s) < 1 && Math.sign(s || 1) === m.dir) muda(e, -m.dir); }
  const alvo = th + m.dir * (PI / 2 + clamp((e.d - raio) * .55, -.8, .8)); e.vira(5.5, dt, alvo); e.anda(v * clamp(1.2 - Math.abs(angd(alvo, e.yaw)) * .8, .25, 1), dt, e.yaw, clipe ?? (m.dir > 0 ? 'rondaE' : 'rondaD'));
}
/* vê o garfo vir e pula para trás (nem sempre) */
const esperto = e => e.vivo && e.tipo === 'sabujo' && e.est === 'caca' && (e.mem.pulo ?? 0) < J.t && e.d - e.raio < 2.7 && costas(e) < .6;
J.on('golpe', () => { for (const e of J.inimigos) if (esperto(e) && R() < (e.mem.manso ? .12 : .72)) { e.mem.pulo = J.t + 1.1; J.depois(R(.03, .08), () => { if (e.vivo && e.est === 'caca') e.muda('salto'); }); } });
/* o focinho vai um metro à frente do corpo: no avanço, para antes de entrar no rosto do jogador */
const folga = (e, lim) => { if (!e.g.avanco.some(q => e.gt >= q[0] && e.gt <= q[1] + .02)) return; e.mede(); const f = Math.min(lim - e.d, .16); if (f > 0) { e.x -= Math.sin(e.yaw) * f; e.z -= Math.cos(e.yaw) * f; } };
const rasante = lado => ({ anim: lado > 0 ? 'passadaE' : 'passadaD', dur: 1.35, dano: 11, alcTotal: 4.2, empurra: 2, hits: [{ t: [.60, .78], raio: .72, frente: .75, lado: lado * .5 }], giroAte: 0, avanco: [[.42, .56, .85], [.56, .98, 3.1], [.98, 1.15, .45]], atravessa: true, de: [1.7, 3.6], ang: 45, peso: 1, cd: 4, rec: [.6, 1.2], som: 'sabujo_arranca', eventos: [[.45, e => po(e, 3)], [.68, 'sabujo_dentes'], [1.0, e => po(e, 3, .8)]],
  quadro(e, dt, a, t) { if (t < .44) e.vira(5, dt, e.a - lado * Math.asin(clamp(.98 / Math.max(1, e.d), 0, .8))); }, fim(e) { e.mem.dir = lado; e.mem.pausa = 0; } });
const golpes = {
  bote: { dur: 1.45, dano: 14, alcTotal: 4, empurra: 4, hits: [{ t: [.68, .86], alc: 1.35, larg: .36 }], giroAte: .56, giro: 3.4, avanco: [[.60, .68, .50], [.68, .90, 2.00], [.90, 1.02, .30]], de: [1.1, 2.9], ang: 26, peso: 2.4, cd: 1.6, rec: [.6, 1.3], som: 'sabujo_bote', eventos: [[.60, 'sabujo_late'], [.62, e => po(e, 4)], [.80, 'sabujo_dentes'], [.95, e => po(e, 5, 1.6)]], quadro(e) { folga(e, 1.5); } },
  mordida: { dur: 1.45, dano: 8, alcTotal: 2.6, hits: [{ t: [.50, .57], alc: 1.25, arco: 30 }, { t: [.90, .98], alc: 1.35, arco: 30, dano: 11, empurra: 3 }], giroAte: .40, giro: 3.2, avanco: [[.40, .52, .50], [.80, .94, .75]], de: [0, 1.35], ang: 34, peso: 3, rec: [.6, 1.3], som: 'sabujo_morde', eventos: [[.52, 'sabujo_dentes'], [.70, 'sabujo_morde'], [.94, 'sabujo_dentes']],
    quadro(e, dt, a, t) { folga(e, 1.4); if (t > .58 && t < .78) e.vira(2.6, dt); } },
  finta: { dur: 1.0, dano: 0, alcTotal: 0, hits: [], giroAte: .5, avanco: [[.30, .42, .55], [.52, .78, -1.75]], de: [.5, 2.8], ang: 30, peso: e => costas(e) > 1.5 ? 0 : 1.1, cd: 4, rec: [.1, .5], som: 'sabujo_finta', eventos: [[.42, 'sabujo_dentes'], [.80, e => po(e, 4)]],
    segue: e => e.d - e.raio < 3 && e.d - e.raio > 1.1 && R() < (e.o.treino ? .3 : .55) ? 'bote' : null, fim(e) { muda(e, -e.mem.dir); } },
  passadaE: rasante(1), passadaD: rasante(-1)
};
J.tipo('sabujo', {
  nome: 'Sabujo', vida: 30, postura: 22, firmeza: 5, dorT: .34, vel: 2.7, velCorre: 5.8, giro: 6, raio: .5, altura: 1.2, visao: 14, reacao: .2, chama: 9, desiste: 36, cobres: 7, mat: 'carne', cor: [1, .42, .14], peso: .7, po: [.24, .13, .08], barraY: 1.32, somAlerta: 'sabujo_alerta', somMorte: 'sabujo_morre',
  opt: { warm: .55, key: .8, fill: .75 }, rec: [.5, 1.2], golpes,
  molas: { rabo1: { k: 90, a: 9, g: 0, max: 26 }, rabo2: { k: 55, a: 6, g: 1.5, max: 46 }, rabo3: { k: 45, a: 5, g: 2, max: 60, d: new T.Vector3(0, -.10, -.22) }, 'orelha.L': { k: 70, a: 6, g: 5, max: 75, d: new T.Vector3(.06, -.24, .02) }, 'orelha.R': { k: 190, a: 9, g: 0, max: 34, d: new T.Vector3(-.06, .20, .02) }, placa: { k: 60, a: 4, g: 9, max: 65, d: new T.Vector3(0, -.16, 0) }, 'pele.L': { k: 45, a: 5, g: 5, max: 65, d: new T.Vector3(0, -.18, 0) }, 'pele.R': { k: 50, a: 5, g: 5, max: 65, d: new T.Vector3(0, -.16, 0) } },
  estados: { salto: { entra(e) { e.anim('finta', { force: true, at: .52, mix: .07 }); SOM.toca('sabujo_finta', e.x, e.z); }, quadro(e, dt) { const a = e.et, k = Math.max(0, Math.min(a, .28) - Math.max(0, a - dt)) / .28; e.x -= Math.sin(e.a) * 2.3 * k; e.z -= Math.cos(e.a) * 2.3 * k; e.vira(5, dt); if (a - dt < .28 && a >= .28) po(e, 3); if (a > .46) { e.cd = Math.min(e.cd, e.mem.manso ? .6 : R(-.1, .25)); e.muda('caca'); } } } },
  nasce(e) {
    const d = e.c.d, m = e.mem; espelha(d, 'rondaE', 'rondaD'); espelha(d, 'passadaE', 'passadaD'); espelha(d, 'dor', 'dorD'); m.dir = e.lado; m.prox = R(1.5, 6); m.pausa = 0; m.ritmo = R(1, 2.4);
    const an = e.anim; e.anim = function (n, o) { an.call(this, n === 'dor' ? m.dor ?? 'dor' : n, o); };
    const at = e.atinge; e.atinge = function (d, y) { const v = { bote: [.64, .92], passadaE: [.52, .84], passadaD: [.52, .84] }[e.gn]; if (e.est === 'golpe' && v && e.gt > v[0] && e.gt < v[1] && !m.pesado && !m.manso) return; at.call(this, d, y); };      // já no ar, só o golpe pesado derruba o bote
    m.olhos = [-1, 1].map(s => { const h = ENG.addSprite(J.K.halo, .15); h.material = h.material.clone(); h.material.color.setRGB(.85, .42, .08); h.position.set(s * .115, .068, .205); e.c.prende(h, 'head'); return h; });
    if (e.o.treino) { e.vida = e.vidaMax = 24; const g = {}; for (const n in golpes) g[n] = { ...golpes[n], cd: (golpes[n].cd ?? 0) + 1, rec: [1.8, 2.8] }; e.k = { ...e.k, danoMul: .5, golpes: g, rec: [1.8, 2.8] }; m.manso = true; }
    if (e.o.chamado) { e.muda('caca'); e.cd = R(.6, 1.2); }
  },
  /* sem ver ninguém: patrulha, e entre um ponto e outro fareja o chão ou se sacode como cão molhado */
  dorme(e, dt) {
    const m = e.mem; if (m.gesto) { if (!e.c.done) return; m.gesto = null; m.prox = R(3.5, 8); }
    e.rondaRota(dt); m.prox -= dt; if (m.prox < 0 && (!e.o.rota || e.rt > 0) && !e.o.anim) { m.gesto = R() < .6 ? 'fareja' : 'sacode'; e.anim(m.gesto, { force: true, mix: .3 }); if (e.o.rota) e.rt = e.c.dur(m.gesto) + .3; }
  },
  cerebro(e, dt) {
    const m = e.mem, dl = e.d - e.raio, atras = costas(e), distraido = outro(e); m.fuga = Math.max(0, (m.fuga ?? 0) - dt); m.rosna = (m.rosna ?? R(.3, 2)) - dt; if (m.rosna < 0 && e.d < 9) { m.rosna = R(2.4, 4.5); SOM.toca('sabujo_rosna', e.x, e.z); }
    if (e.d > 6.5 || !J.vista(e.x, e.z, P.x, P.z)) { m.quer = null; return e.vai(P.x, P.z, e.d > 9 || !m.manso ? e.k.velCorre : e.k.vel, dt, e.d > 9 || !m.manso ? 'corre' : 'trote'); }
    if (m.fuga > 0) return rodeia(e, 4.2, e.k.vel * 1.1, dt, 'trote');                      // apanhou: sai do alcance antes de voltar
    if (e.cd <= 0 && J.vez(e)) {
      if (distraido && atras < 1.9 && (m.volta ??= 3) > 0) { m.volta -= dt; return rodeia(e, 3, 3.5, dt, 'trote'); }       // o jogador encara outro: dá a volta
      m.quer ??= dl > 1.4 && R() < .34 ? 'mordida' : 'algo'; if (Math.abs(e.da) > .42) { e.vira(7.5, dt); e.anim('vira'); return; }
      const n = m.quer === 'mordida' ? e.sorteia(['mordida']) : e.sorteia(); if (n) { m.quer = null; m.volta = null; return e.golpeia(n); }
      if (m.quer === 'algo' && dl > 1.35 && dl < 2.9) { e.vira(6, dt); return e.anda(1.05, dt, e.yaw, 'walk'); } return e.vai(P.x, P.z, m.quer === 'mordida' ? 4.6 : e.k.vel, dt, m.quer === 'mordida' ? 'corre' : 'trote');
    }
    if (dl < 2 && !m.manso && atras < 1.6) return rodeia(e, 3.9, 3.9, dt, 'trote');            // o jogador avança: escapa de lado, no trote
    if (dl < 1.15 && atras < 1.4) { e.vira(6, dt); return e.anda(1.35, dt, e.a + PI, 're'); }     // perto demais: recua mostrando os dentes
    m.pausa -= dt; if (m.pausa < -m.ritmo) { m.pausa = R() < .45 && dl > 1.7 ? R(.7, 1.3) : 0; m.ritmo = R(1.2, 2.8); if (R() < .4) muda(e, -m.dir); }
    if (m.pausa > 0) { e.vira(6, dt); if (Math.abs(e.da) > .6) e.anim('vira'); else e.anim('tenso', { mix: .25 }); } else if (distraido && atras < 1.9) rodeia(e, 3.1, 2.9, dt, 'trote'); else rodeia(e, 3.3, m.manso ? 1.3 : 1.7, dt);
  },
  aoLevar(e, i) { const m = e.mem; m.pesado = i.tipo === 'pesado' || i.quebra; const l = Math.hypot(i.dx ?? 0, i.dz ?? 0) || 1, lx = ((i.dx ?? 0) * Math.cos(e.yaw) - (i.dz ?? 0) * Math.sin(e.yaw)) / l; m.dor = (Math.abs(lx) < .25 ? R() < .5 : lx > 0) ? 'dor' : 'dorD'; m.quer = null; if (e.vida > 0) SOM.toca('sabujo_gane', e.x, e.z); if (e.vida > 0 && R() < (m.manso ? .4 : .8)) { m.pulo = J.t + .9; J.depois(.13, () => { if (e.vivo && (e.est === 'dor' || e.est === 'caca')) e.muda('salto'); }); } if (R() < .35) m.fuga = R(.6, 1); },
  aoMorrer(e) { e.mem.olhos.forEach(h => h.parent?.remove(h)); J.depois?.(.95, () => { if (!e.fora) po(e, 7, 1); }); },
  /* olhar que procura o jogador nas passadas em que a cabeça vai solta, e barulho de patas no ritmo do clipe */
  sempre(e, dt) {
    const c = e.c, m = e.mem, solto = e.vivo && e.est === 'caca' && (c.cur === 'trote' || c.cur === 'walk' || c.cur === 'corre' || c.cur === 'vira'), y = solto ? clamp(e.da, -1.05, 1.05) : 0; m.oy = (m.oy ?? 0) + (y - (m.oy ?? 0)) * Math.min(1, dt * 9);
    if (Math.abs(m.oy) > .01) { (c.add.neck ??= new T.Quaternion()).setFromEuler(eu.set(0, m.oy * .45, 0)); (c.add.head ??= new T.Quaternion()).setFromEuler(eu.set(0, m.oy * .55, 0)); } else { c.add.neck = c.add.head = undefined; }
    const b = { trote: [0, .5], corre: [.02, .1, .48, .57], walk: [0, .25, .5, .75], rondaE: [0, .22, .5, .72], rondaD: [0, .22, .5, .72], re: [0, .5], vira: [0, .5] }[c.cur]; if (b && e.d < 16) { const a = m.fp ?? 0; for (const q of b) if (a < c.p ? a <= q && c.p > q : q >= a || q < c.p) SOM.toca('sabujo_pata', e.x, e.z); } m.fp = c.p;
  }
});
}
