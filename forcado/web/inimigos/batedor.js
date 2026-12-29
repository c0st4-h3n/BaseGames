/* Batedor: camponês forçado a espantar a caça. Patrulha batendo a matraca, chama os outros pela trompa costurada na boca, tem medo quando apanha muito.
   Os tempos de hits e avanco são os mesmos do clipe em blender/batedor.py (tabela AV): mudou aqui, mude lá. */
'use strict';
{
const { R, clamp, lerp, sm, V3, PI, G } = J, P = J.P, base = J.Inimigo.prototype;
/* ------------------------------------------------------------ sons: um aviso próprio por golpe */
const clac = (v, t = 0) => { SOM.tom(.13 * v, .001, .045, R(820, 1050), 430, 'square', t); SOM.tom(.10 * v, .001, .07, R(300, 360), 170, 'triangle', t); };
SOM.def('matraca', v => { [0, .075, .15, .225].forEach((t, i) => clac(v * (1 - i * .13), t)); SOM.ruido(.05 * v, .001, .05, 2600, 1200, 'bandpass', 2); });
SOM.def('matraca_1', v => { clac(v); clac(v * .5, .08); });
SOM.def('batedor_susto', v => { SOM.tom(.13 * v, .03, .16, 170, 300, 'sawtooth'); SOM.tom(.11 * v, .02, .3, 290, 190, 'sawtooth', .16); [.42, .5, .58].forEach(t => clac(v * .8, t)); });
SOM.def('batedor_ergue', v => { SOM.tom(.13 * v, .28, .22, 84, 150, 'sawtooth'); SOM.tom(.07 * v, .28, .2, 128, 226, 'square'); clac(v * .8, .30); clac(v * .8, .39); });
SOM.def('batedor_fogo', v => { SOM.ruido(.17 * v, .30, .16, 500, 2600, 'bandpass', .9); SOM.tom(.09 * v, .05, .34, 210, 120, 'sawtooth'); });
SOM.def('batedor_ar', v => SOM.ruido(.16 * v, .5, .12, 320, 1500, 'bandpass', 2.4));
SOM.def('trompa', v => { for (const [f, k] of [[146.8, .15], [148.1, .11], [220.2, .08], [293.6, .05]]) { SOM.tom(k * v, .12, 1.25, f * .94, f, 'sawtooth'); } SOM.ruido(.05 * v, .1, 1.0, 420, 380, 'bandpass', 3); });
SOM.def('trompa_fraca', v => { SOM.tom(.10 * v, .1, .62, 150, 82, 'sawtooth'); SOM.tom(.05 * v, .1, .5, 226, 118, 'triangle'); });
SOM.def('batedor_dor', v => { SOM.tom(.15 * v, .01, .2, 250, 130, 'sawtooth'); SOM.ruido(.08 * v, .01, .12, 700, 260, 'bandpass', 3); });
SOM.def('baque', v => { SOM.tom(.24 * v, .002, .17, 120, 42); SOM.ruido(.16 * v, .002, .13, 700, 140, 'lowpass'); });
SOM.def('chocalho', v => { SOM.tom(.035 * v, .001, .16, R(980, 1180), 900, 'triangle'); SOM.tom(.022 * v, .001, .1, R(1500, 1700), 1400, 'triangle'); });

/* ------------------------------------------------------------ tocha: chama que quase apaga, com luz própria só de perto */
const COR = [1, .43, .13], TOM = [[1, 1, 1], [1.14, .94, .78], [.82, .96, 1.12], [.94, 1.08, .82], [1.1, 1.02, .9]];
const ponta = V3();
function tocha(e, dt) {
  const b = e.c.bones.chama, alvo = e.vivo ? e.fogoA ?? 1 : e.et > 1.35 ? 0 : .8; e.fogoA = lerp(e.fogoA ?? 1, 1, 1 - Math.exp(-dt * 1.6)); e.fogo = lerp(e.fogo, alvo, 1 - Math.exp(-dt * (alvo > e.fogo ? 14 : 5)));
  const q = J.t * 9 + e.sem, t = .72 + .16 * Math.sin(q) + .12 * Math.sin(q * 2.3) - (Math.sin(q * .13) > .86 ? .34 : 0), f = Math.max(.001, e.fogo * t); b.scale.set(.75 * Math.sqrt(f) + .2 * f, f, .75 * Math.sqrt(f) + .2 * f); if (f < .02) b.scale.setScalar(.001);
  e.c.ponto('chama', [0, .1, 0], ponta); if (e.d < 15 && f > .03 && e.vivo | e.fogo > .05) { if (!e.luz) J.luzesSoltas.push(e.luz = { p: V3(), c: COR, r: 5.5, k0: 0, k: 0, d: 1e9, t: 0 }); e.luz.p.copy(ponta); e.luz.k0 = .85 * f; } else apaga(e);
  if (R() < dt * (e.fogo > 1.2 ? 16 : 3) && f > .1) J.faisca(ponta.x, ponta.y, ponta.z, 1, [1, .5, .15], { v: .35, g: -.7, s: .035, l: .9 }); if (!e.vivo && !e.fumou && e.fogo < .1) { e.fumou = true; J.poeira(ponta.x, ponta.y, ponta.z, 4, { cor: [.16, .15, .19], s: .3, v: .3, l: 1.6, g: -.5, a: .5 }); }
}
const apaga = e => { if (e.luz) { e.luz.d = 0; e.luz = null; } };
/* fase do clipe passou por x neste quadro? (sons e efeitos presos à animação) */
const passou = (e, x) => { const a = e.pA ?? 0, b = e.c.p; return a <= b ? a < x && b >= x : x > a || x <= b; };
const som = (e, n) => SOM.toca(n, e.x, e.z), poe = (e, f, l = 0) => [e.x + Math.sin(e.yaw) * f + Math.cos(e.yaw) * l, e.z + Math.cos(e.yaw) * f - Math.sin(e.yaw) * l];
/* no bote ele para a um braço de distância: o rosto não tapa a tela e a arma aparece */
const folga = (e, sim, m = 1.34 * e.esc) => { const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz) || 1, q = Math.min(m, e.dA ?? m); if (sim && d < q) { e.x += dx / d * (q - d); e.z += dz / d * (q - d); } e.dA = sim ? Math.max(d, Math.min(q, m)) : d; };
const dormem = e => J.inimigos.some(q => q !== e && q.vivo && q.est === 'dorme' && Math.hypot(q.x - e.x, q.z - e.z) < 26);

const dupla = e => { let m = null, d = 5.5; for (const q of J.inimigos) if (q !== e && q.vivo && !q.k.chefe && q.d < d && q.est !== 'dorme' && q.est !== 'volta') { m = q; d = q.d; } return m; };
/* os toques deste golpe cairiam junto com os de um companheiro? cada um precisa da sua esquiva */
const choca = (e, n) => { const meus = e.k.golpes[n].hits; return J.inimigos.some(q => q !== e && q.vivo && q.est === 'golpe' && q.d < 6 && (q.g.hits ?? []).some(h => meus.some(m => h.t[0] > q.gt - .1 && Math.abs(h.t[0] - q.gt - m.t[0]) < .36))); };
J.tipo('batedor', {
  malha: 'batedor', nome: 'Batedor', vida: 38, postura: 32, firmeza: 8, vel: 1.95, velCorre: 3.8, velRonda: 1.15, giro: 5, raio: .42, altura: 1.75, visao: 12, cobres: 8, mat: 'carne', cor: [1, .5, .2], po: [.34, .24, .13],
  opt: { warm: .2, key: 1, fill: .8 }, prefere: 1.45, rec: [.7, 1.4], reacao: .3, chama: 7, dorT: .42, somAlerta: 'batedor_susto', somMorte: 'batedor_dor',
  molas: {
    bate0: { d: V3(.013, .19, .11), k: 70, a: 4, g: 9, max: 75 }, bate1: { d: V3(.013, .19, .11), k: 70, a: 4, g: 9, max: 75 }, trompa: { d: V3(.2, -.04, .24), k: 300, a: 13, max: 9 }, 'ponta.R': { d: V3(-.15, -.02, -.02), k: 110, a: 7, max: 38 }, 'ponta.L': { d: V3(.12, -.10, -.02), k: 70, a: 6, max: 50 },
    capa: { d: V3(0, -.42, .04), k: 34, a: 4.5, g: 3, max: 55 }, trapoF: { d: V3(0, -.4, .02), k: 40, a: 5, g: 3, max: 48 }, trapoL: { d: V3(0, -.36, 0), k: 44, a: 5, g: 3, max: 45 }, chocalho: { d: V3(0, -.2, 0), k: 50, a: 3, g: 4, max: 60 }
  },
  golpes: {
    /* matraca erguida por trás da cabeça, desce com o corpo todo; às vezes emenda no revés */
    pancada: { dur: 1.2, dano: 19, alcTotal: 2.6, hits: [{ t: [.64, .74], alc: 1.7, arco: 30 }], giroAte: .5, giro: 3.6, avanco: [[.14, .40, .30, 180], [.50, .66, .85]], de: [0, 2.0], ang: 40, peso: 2.4, fim(e) { e.bote = R() < .5; }, rec: [.6, 1.1], som: 'batedor_ergue', empurra: 5,
      eventos: [[.56, 'varrida'], [.70, e => { const [x, z] = poe(e, 1.35, .1); som(e, 'matraca_1'); som(e, 'baque'); J.poeira(x, J.alt(x, z) + .1, z, 4, { s: .5, v: 1.2, cor: [.24, .2, .2], a: .5 }); if (e.d < 6) J.treme(.16); }]],
      quadro(e, dt, a, t) { folga(e, t > .5); e.g.armadura = t > .10 && t < .8; if (a < .94 && t >= .94 && e.emenda) { e.emenda = false; if (!choca(e, 'reves')) e.golpeia('reves', { emenda: true }); } }, entra(e) { e.g = Object.create(e.g); e.emenda = R() < .42; } },
    /* volta da pancada: recolhe a tábua por cima do ombro esquerdo e varre */
    reves: { so: true, dur: .95, dano: 14, alcTotal: 2.4, hits: [{ t: [.38, .48], alc: 1.65, arco: 70 }], giroAte: .27, giro: 3.2, avanco: [[.30, .44, .35]], mix: .1, entra(e) { e.g = Object.create(e.g); }, quadro(e, dt, a, t) { folga(e, t > .3); e.g.armadura = t > .2 && t < .55; }, rec: [.9, 1.5], som: 'matraca_1', empurra: 4, eventos: [[.12, 'batedor_ar'], [.33, 'varrida']] },
    /* agacha com a tocha recuada no quadril: toque de fogo com a esquerda, depois a matraca de ponta com a direita */
    estocada: { dur: 1.7, dano: 11, alcTotal: 3.3, hits: [{ t: [.53, .61], alc: 1.5, larg: .34, dano: 13 }, { t: [.97, 1.06], alc: 1.75, larg: .34, dano: 17 }], giroAte: .41, giro: 3.4, avanco: [[.10, .34, .25, 180], [.42, .56, 1.0], [.88, 1.0, .7]], de: [.5, 2.7], ang: 34, peso: 1.3, cd: 2.5, fim(e) { e.raiva = false; e.bote = R() < .35; }, se: e => e.bote || e.d < 2.35 * e.esc, rec: [.8, 1.3], som: 'batedor_fogo', empurra: 3,
      entra(e) { e.g = Object.create(e.g); }, quadro(e, dt, a, t) { folga(e, t > .44); e.g.armadura = (t > .36 || e.raiva) && t < 1.1; if (t > .64 && t < .84) e.vira(2.2, dt); }, eventos: [[.40, e => { e.fogoA = 2.6; }], [.50, 'estocada'], [.54, e => { e.c.ponto('chama', [0, .1, 0], ponta); J.faisca(ponta.x, ponta.y, ponta.z, 9, [1, .5, .14], { v: 1.6, g: 2, s: .05, l: .5, dir: [Math.sin(e.yaw) * 1.8, .3, Math.cos(e.yaw) * 1.8] }); }], [.80, 'matraca_1'], [.94, 'estocada']] },
    /* ergue a trompa para o céu: acorda quem estiver por perto. Qualquer golpe leve interrompe. */
    trompa: { dur: 2.6, hits: [], giroAte: .5, giro: 2, de: [1.9, 15], ang: 110, peso: 7, cd: 22, rec: [.5, 1], som: 'batedor_ar', se: dormem,
      eventos: [[1.04, 'trompa'], [1.36, e => { J.alerta(e.x, e.z, 26, e); for (const q of J.inimigos) if (q !== e && q.vivo && q.est === 'caca' && Math.hypot(q.x - e.x, q.z - e.z) < 14) q.cd = Math.min(q.cd, .1); }]],
      quadro(e, dt, a, t) { if (t > 1.04 && t < 2 && R() < dt * 14) { e.c.ponto('trompa', [.30, .02, .28], ponta); J.poeira(ponta.x, ponta.y, ponta.z, 1, { cor: [.30, .28, .34], s: .28, v: .3, l: .8, a: .42, cresce: 3, dir: [Math.sin(e.yaw) * .5 + .3, 1.3, Math.cos(e.yaw) * .5] }); } if (a < 1.04 && t >= 1.04 && e.d < 12) J.treme(.12); } }
  },
  nasce(e) {
    e.k = Object.create(e.k); e.seq = 0; e.idV = R(); e.bote = R() < .25;
    if (e.o.esc === undefined) { const k = R(.93, 1.07); e.esc *= k; e.raio *= k; e.altura *= k; e.c.root.scale.setScalar(e.esc); }
    const u = e.c.mat, tom = J.escolhe(TOM), v = R(.86, 1.06); u.uniforms.uTom = { value: V3(tom[0] * v, tom[1] * v, tom[2] * v) }; u.fragmentShader = u.fragmentShader.replace('uniform float uFlash', 'uniform vec3 uTom; uniform float uFlash').replace('vec3 t=texture2D(map,vUv).rgb;', 'vec3 t=texture2D(map,vUv).rgb*mix(uTom,vec3(1.),vG);'); u.uniforms.uWarm.value = R(.12, .28);
    for (const [n, c] of [['capa', .3], ['chocalho', .4], ['trapoL', .4], ['ponta.R', .15]]) if (R() < c) e.c.bones[n].scale.setScalar(.001);
    e.sem = R(20); e.fogo = 1; const h = ENG.addSprite(J.K.halo, .85); h.material.color.setRGB(.62, .24, .07); h.position.set(.01, .1, .03); e.c.prende(h, 'chama'); e.pausa = R(2, 7);
    /* o núcleo pede 'idle', 'dor' e 'morre'; aqui viram a versão que combina com a hora */
    e.anim = (n, o) => base.anim.call(e, n === 'idle' && e.est !== 'dorme' && e.est !== 'volta' && P.est !== 'morto' ? 'pronto' : n === 'dor' ? e.dorN : n === 'morre' ? e.morteN : n, o); e.dorN = 'dor'; e.morteN = 'morre';
    e.morre = i => { e.morteN = i?.pelasCostas ? 'morre' : i?.tipo === 'pesado' || (i?.final ?? 0) > 24 || R() < .3 ? 'morre2' : 'morre'; base.morre.call(e, i); };
  },
  /* sem ver ninguém: anda pela rota sacudindo a matraca; parado, às vezes sopra a tocha para ela não morrer */
  dorme(e, dt) {
    const r = e.o.rota; if (e.gesto) { e.anim('sopra'); if (e.c.cur === 'sopra' && e.c.done) { e.gesto = false; e.pausa = R(6, 13); } return; } e.pausa -= dt; if (e.pausa <= 0 && (!r || (e.rt ?? 0) > 0)) { e.gesto = true; e.anim('sopra', { force: true, mix: .3 }); return; }
    if (!r) return e.anim(e.o.anim ?? 'idle', { mix: .3 }); e.rt = (e.rt ?? 0) - dt; if (e.rt > 0) return e.anim('idle', { mix: .3 }); e.ri ??= 0; let q = r[e.ri % r.length]; if (typeof q === 'string') { const m = J.marca(q); if (!m) return; q = [m.x, m.z]; } if (e.vai(q[0], q[1], .95, dt, 'patrulha') < .7) { e.ri++; e.rt = R(1.5, 4); }
  },
  cerebro(e, dt) {
    const k = e.k, vez = J.vez(e), pref = k.prefere * e.esc + e.raio, q = dupla(e); let espera = e.cd > 0 || !vez;
    /* em dupla: um bate e o outro corre em volta para pegar você pelas costas; o segundo golpe só começa meio segundo depois do primeiro */
    if (q) {
      const bate = q.est === 'golpe'; if (bate && e.viu !== q.g) { e.viu = q.g; e.cd = Math.min(e.cd, R(.30, .55)); } else if (!bate) e.viu = null; if (bate && q.gt < .5) espera = true;
      const am = Math.atan2(e.x - P.x, e.z - P.z), df = J.angd(am, Math.atan2(q.x - P.x, q.z - P.z)), s = Math.abs(df) > .15 ? Math.sign(df) : e.lado;
      if (Math.abs(df) < 1.75 && e.d < 5.5 && (bate || espera || e.idV > q.idV) && (e.voltaT ?? 0) < 2.4) { e.voltaT = (e.voltaT ?? 0) + dt; const r = Math.max(pref * 1.35, Math.min(e.d, 3)), b = am + s * .75; e.vai(P.x + Math.sin(b) * r, P.z + Math.cos(b) * r, k.velCorre, dt, 'corre'); return; }
      if (Math.abs(df) > 1.75) e.voltaT = 0; else e.voltaT = Math.max(0, (e.voltaT ?? 0) - dt * .5);
    }
    if (!espera) { const n = e.sorteia(); if (n && !choca(e, n)) return e.golpeia(n); }
    if (espera && e.d > 2.4 && e.d < 8 && (e.mem.am ?? 0) < J.t && R() < dt * (vez ? .5 : 1.1)) { e.mem.am = J.t + R(6, 11); return e.muda('gesto'); }
    e.corre = e.d > (e.corre ? 3.2 : 5.5); if (e.d > pref * (espera ? 1.6 : 1)) e.vai(P.x, P.z, e.corre ? k.velCorre : k.vel, dt, e.corre ? 'corre' : 'walk'); else if (espera) e.ronda(pref * 1.45, k.velRonda, dt); else { e.vira(k.giro, dt); if (Math.abs(e.da) > .5 || e.d - e.raio > .9) e.anda(k.vel * .55, dt); else e.anim('idle'); }
  },
  estados: {
    gesto: { entra(e) { e.anim('ameaca', { force: true }); som(e, 'matraca'); }, quadro(e, dt) { e.vira(4, dt); if (passou(e, .42)) som(e, 'matraca'); if (passou(e, .67)) { som(e, 'baque'); const [x, z] = poe(e, .3, .1); J.poeira(x, J.alt(x, z) + .05, z, 3, { s: .4, v: .9, a: .45, cor: [.24, .2, .2] }); } if (e.et > 1.35) { e.cd = Math.min(e.cd, .2); e.muda('caca'); } } },
    medo: { firme: true, entra(e) { som(e, 'batedor_susto'); e.intocavel = true; }, sai(e) { e.intocavel = false; }, quadro(e, dt) { if (e.et > .4) e.intocavel = false; e.vira(7, dt); const v = 7.6 * (1 - sm(.12, .4, e.et)); if (v > .3) e.anda(v, dt, e.a + PI, 're'); else e.anim('pronto', { mix: .1 }); if (e.et > .42 + e.hesita) { e.cd = 0; if (e.d < 3.7 * e.esc && J.vez(e)) { e.raiva = true; e.golpeia('estocada'); } else e.muda('caca'); } } }
  },
  aoLevar(e, i) { /* apanhou duas vezes seguidas: pula para trás, fora do alcance, e volta com a estocada */
    e.seq = J.t - (e.tl ?? -9) < 1.2 ? e.seq + 1 : 1; e.tl = J.t; e.k.firmeza = 8; if (e.seq >= 2 && e.vida > 0 && e.est !== 'aberto' && !(e.est === 'golpe' && e.g?.armadura)) { e.seq = 0; e.k.firmeza = 99; e.muda('medo'); }
    e.dorN = R() < .5 ? 'dor' : 'dorE'; som(e, 'batedor_dor'); e.hesita = R(0, .25); e.fogoA = .5; },
  aoMorrer(e) { const b = e.morteN === 'morre2'; J.depois(b ? .86 : .6, () => som(e, 'baque')); J.depois(b ? 1.2 : .98, () => som(e, 'trompa_fraca')); if (!b) J.depois(1.44, () => { som(e, 'baque'); som(e, 'matraca_1'); const [x, z] = poe(e, .7); J.poeira(x, J.alt(x, z) + .1, z, 6, { s: .6, v: 1, cor: [.24, .2, .2] }); }); else J.depois(.86, () => { const [x, z] = poe(e, -.7); J.poeira(x, J.alt(x, z) + .1, z, 6, { s: .6, v: 1, cor: [.24, .2, .2] }); }); },
  sempre(e, dt) {
    tocha(e, dt); const c = e.c.cur; if (e.cAnt === c) { if (c === 'patrulha' && (passou(e, .06) || passou(e, .56))) som(e, 'matraca'); if ((c === 'corre' || c === 'walk') && (passou(e, .02) || passou(e, .52))) { som(e, 'passo_leve'); if (e.c.bones.chocalho.scale.x > .5 && c === 'corre') som(e, 'chocalho'); } if (c === 'idle' && passou(e, .655)) som(e, 'matraca_1'); if (c === 'sopra' && passou(e, .41)) { som(e, 'trompa_fraca'); e.fogoA = 3; } } e.cAnt = c; e.pA = e.c.p;
  },
  aoRemover: apaga
});
}
