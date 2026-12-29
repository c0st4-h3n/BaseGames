/* Besteiro: caçador encapuzado que mira de ouvido. Guarda distância, atira só com linha livre e precisa de 2,2 s para recarregar: é a hora de chegar perto.
   Na entrada da zona, `fixo: true` (ou `jirau: true`) deixa ele plantado no lugar; `dy` levanta o corpo. Tempos e avanco iguais aos de blender/besteiro.py (tabela AV). */
'use strict';
{
const { R, clamp, lerp, sm, V3, PI, G, T } = J, P = J.P, base = J.Inimigo.prototype;
/* ------------------------------------------------------------ sons */
SOM.def('corda_range', v => { for (let i = 0; i < 6; i++) SOM.tom(.045 * v, .004, .05, 150 + i * 26 + R(14), 120 + i * 24, 'sawtooth', i * (.17 - i * .012)); SOM.ruido(.05 * v, .5, .2, 700, 2100, 'bandpass', 8); });
SOM.def('trava', v => { SOM.tom(.16 * v, .001, .04, 1900, 900, 'square'); SOM.tom(.12 * v, .001, .10, 640, 420, 'triangle', .015); });
SOM.def('disparo', v => { SOM.tom(.30 * v, .001, .20, 310, 74, 'triangle'); SOM.tom(.12 * v, .001, .34, 156, 148, 'sawtooth'); SOM.ruido(.22 * v, .001, .09, 3200, 700, 'bandpass', 1); });
SOM.def('virote_crava', v => { SOM.tom(.18 * v, .001, .08, 240, 90, 'square'); SOM.tom(.07 * v, .001, .28, 92, 86, 'triangle'); SOM.ruido(.12 * v, .001, .06, 1800, 500, 'lowpass'); });
SOM.def('guizos', v => { for (let i = 0; i < 3; i++) SOM.tom(.022 * v, .001, .07, R(2900, 4300), 2800, 'triangle', i * .028); });
SOM.def('besteiro_grito', v => { SOM.tom(.10 * v, .02, .34, 1650, 880, 'sawtooth'); SOM.tom(.05 * v, .02, .3, 2480, 1300, 'square', .02); SOM.ruido(.05 * v, .02, .3, 2600, 1500, 'bandpass', 5); });
SOM.def('besteiro_dor', v => { SOM.tom(.11 * v, .005, .16, 980, 430, 'sawtooth'); SOM.ruido(.08 * v, .005, .1, 1500, 600, 'bandpass', 3); });
SOM.def('besteiro_esforco', v => { SOM.tom(.10 * v, .12, .2, 210, 330, 'sawtooth'); SOM.ruido(.05 * v, .1, .2, 900, 1500, 'bandpass', 3); });

/* ------------------------------------------------------------ virote */
const EIXO = [.30, -.02, .952], PONTA = EIXO.map(x => x * .40); let pecas = null; const ponta = V3();
function virote() {
  pecas ??= { h: new T.CylinderGeometry(.011, .011, .44, 4).rotateX(PI / 2), p: new T.ConeGeometry(.03, .12, 4).rotateX(PI / 2).translate(0, 0, .27), a: new T.PlaneGeometry(.075, .13).rotateX(PI / 2).translate(0, 0, -.18), mh: new T.MeshBasicMaterial({ color: 0x8a6a40 }), mp: new T.MeshBasicMaterial({ color: 0xff8a2a }), ma: new T.MeshBasicMaterial({ color: 0xb02a18, side: T.DoubleSide }) };
  const g = new T.Group(), a2 = new T.Mesh(pecas.a, pecas.ma); a2.rotation.z = PI / 2; g.add(new T.Mesh(pecas.h, pecas.mh), new T.Mesh(pecas.p, pecas.mp), new T.Mesh(pecas.a, pecas.ma), a2); const h = ENG.addSprite(J.K.halo, .5); h.material.color.setRGB(.75, .3, .08); h.position.z = .26; g.add(h); return g;
}
/* virote que errou fica fincado um tempo onde bateu */
function finca(p) { const m = p.m; m.children[4].visible = false; const f = Math.hypot(p.vx, p.vz) || 1; m.position.set(p.x - p.vx / f * .1, Math.max(p.y, J.alt(p.x, p.z) + .04), p.z - p.vz / f * .1); let t = 0; const f_ = dt => { t += dt; m.rotation.x += Math.sin(t * 70) * .05 * Math.exp(-t * 9); if (t > 5) { J.cena.remove(m); J.quadros = J.quadros.filter(q => q !== f_); } }; J.quadros.push(f_); }
const som = (e, n) => SOM.toca(n, e.x, e.z), fixo = e => e.o.fixo || e.o.jirau, vista = e => J.vista(e.x, e.z, P.x, P.z);
const mostra = (e, n, s) => e.c.bones[n].scale.setScalar(s ? 1 : .001), passou = (e, x) => { const a = e.pA ?? 0, b = e.c.p; return a <= b ? a < x && b >= x : x > a || x <= b; };
/* trava a pontaria: guarda para onde o som indica que você vai (parte do caminho). Quem anda agachado ou para fica mais difícil de ouvir */
function trava(e, sobra, fino) { const o = e.ouve, v = 25, tv = sobra + Math.hypot(o.x - e.x, o.z - e.z) / v, k = fino ? .72 : .45; e.alvo = { x: o.x + P.vx * tv * k, z: o.z + P.vz * tv * k, y: P.y - .42 }; }
function atira(e, dano, abre) {
  const o = e.c.ponto('virote', PONTA, V3()), a = e.alvo ?? { x: P.x, y: P.y - .42, z: P.z }, v = 25; let dx = a.x - o.x, dz = a.z - o.z; const dh = Math.max(.6, Math.hypot(dx, dz)); const q = Math.atan2(dx, dz), y = Math.abs(J.angd(q, e.yaw)) > .5 ? e.yaw : q, z = y + R(-abre, abre), tv = dh / v;
  /* encostado no jogador, o virote sai de dentro do corpo dele: começa um pouco atrás */
  const x0 = dh < 1 ? e.x : o.x, z0 = dh < 1 ? e.z : o.z; J.projetil({ x: x0, y: o.y, z: z0, vx: Math.sin(z) * v, vy: (a.y - o.y) / tv + .5 * 2.4 * tv, vz: Math.cos(z) * v, g: 2.4, r: .13, dano, de: e, vida: 1.7, malha: virote(), rastro: [1, .45, .12], nome: abre < .02 ? 'virote_mirado' : 'virote_rapido', fica: true, aoBater(al, p) { if (al) { J.cena.remove(p.m); som(e, 'acerto'); } else { SOM.toca('virote_crava', p.x, p.z); J.faisca(p.x, p.y, p.z, 6, [1, .55, .2], { v: 1.4, s: .05 }); finca(p); } } });
  e.carregada = false; mostra(e, 'virote', false); e.brilho = 0; som(e, 'disparo'); J.brilha({ x: o.x, y: o.y, z: o.z }, [1, .5, .15], 3.4, 1.5, .10); J.poeira(o.x, o.y, o.z, 2, { cor: [.34, .30, .32], s: .18, v: .5, l: .5, a: .4 }); e.vx -= Math.sin(z) * (fixo(e) ? 0 : 1.1); e.vz -= Math.cos(z) * (fixo(e) ? 0 : 1.1);
}
const tiroLado = (nome, grau) => ({ dur: 1.05, dano: 15, tiro: .55, hits: [], anim: nome, giroAte: .46, giro: 7, avanco: [[.10, .84, 1.5, grau]], de: [1.9, 10], ang: 55, peso: e => e.d < 7 ? 2.2 : 1, rec: [.1, .3], som: 'besteiro_esforco', empurra: 2,
  se: e => e.carregada && !fixo(e) && vista(e) && J.vista(e.x, e.z, e.x + Math.sin(e.a + grau * G) * 2.1, e.z + Math.cos(e.a + grau * G) * 2.1), entra(e) { e.alvo = null; }, eventos: [[.16, 'corda_range'], [.42, e => { trava(e, .13, false); som(e, 'trava'); }], [.55, e => atira(e, 15, .03)]], quadro(e, dt, a, t) { e.brilho = sm(.12, .5, t) * (t < .55 ? 1 : 0); }, fim: e => e.muda(e.d < 3 && !fixo(e) ? 'foge' : 'recarrega') });

J.tipo('besteiro', {
  malha: 'besteiro', nome: 'Besteiro', vida: 32, postura: 38, firmeza: 6, vel: 1.7, velCorre: 4.3, velRonda: 1.5, giro: 6, raio: .4, altura: 1.98, visao: 17, cobres: 10, mat: 'carne', cor: [1, .5, .2], po: [.30, .22, .20], opt: { warm: .22, key: 1.1, fill: 1 },
  prefere: 8.5, rec: [.3, .9], reacao: .35, chama: 9, desiste: 38, dorT: .32, somAlerta: 'besteiro_grito', somMorte: 'besteiro_grito',
  molas: {
    penacho: { d: V3(0, .15, -.11), k: 120, a: 7, max: 40 }, 'orelha.R': { d: V3(-.05, .13, -.03), k: 260, a: 9, max: 22 }, 'orelha.L': { d: V3(.05, .13, -.03), k: 260, a: 9, max: 22 }, 'tira.R': { d: V3(-.025, -.31, -.06), k: 50, a: 5, g: 4, max: 60 }, 'tira.L': { d: V3(.025, -.31, -.06), k: 50, a: 5, g: 4, max: 60 },
    abaF: { d: V3(0, -.47, .05), k: 40, a: 5, g: 3, max: 48 }, abaT: { d: V3(0, -.47, -.05), k: 36, a: 4.5, g: 3, max: 52 }, aljava: { d: V3(0, -.2, 0), k: 130, a: 8, g: 2, max: 16 }, caca: { d: V3(0, -.25, 0), k: 44, a: 3.4, g: 5, max: 55 }
  },
  golpes: {
    /* para, vira a orelha para você e ergue a besta; a ponta acende. A cabeça estala para a frente = mira travada. Dali a ,20 s o virote sai: esquive no estalo ou no tiro */
    mirado: { dur: 2.0, dano: 22, tiro: 1.30, hits: [], giroAte: 1.08, giro: 5, de: [3.2, 17], ang: 60, peso: e => e.d > 5.5 || fixo(e) ? 3.4 : .6, rec: [.1, .3], som: 'guizos', se: e => e.carregada && vista(e), entra(e) { e.alvo = null; },
      eventos: [[.30, 'corda_range'], [1.09, e => { trava(e, .21, true); som(e, 'trava'); e.c.ponto('virote', PONTA, ponta); J.brilha(ponta, [1, .55, .18], 4.5, 2.2, .22); }], [1.30, e => atira(e, 22, .012)]],
      quadro(e, dt, a, t) { e.brilho = t < 1.3 ? sm(.30, 1.0, t) * .9 + (t > 1.09 ? 1.1 : 0) : 0; if (t > .5 && t < .95 && !vista(e)) { e.perde = (e.perde ?? 0) + dt; if (e.perde > .25) { e.perde = 0; e.brilho = 0; e.cd = .3; e.muda('caca'); } } else e.perde = 0; }, fim: e => e.muda(e.d < 3 && !fixo(e) ? 'foge' : 'recarrega') },
    rapido: tiroLado('rapido', 90), rapidoE: tiroLado('rapidoE', -90),
    /* encolhe, levanta o joelho e empurra você para longe com a sola */
    coice: { dur: 1.3, dano: 10, alcTotal: 2, hits: [{ t: [.52, .61], alc: 1.38, arco: 26 }], giroAte: .40, giro: 4.5, avanco: [[.40, .54, .34]], de: [0, 1.4], ang: 50, peso: 6, cd: 2.4, rec: [.2, .5], som: 'besteiro_esforco', empurra: 9, se: e => (e.dy ?? 0) < 1 && Math.abs(J.alt(e.x, e.z) - J.alt(P.x, P.z)) < 1,
      eventos: [[.47, 'varrida'], [.53, 'guizos'], [.86, e => { som(e, 'passo_leve'); som(e, 'guizos'); }]], fim(e) { if (!fixo(e) && e.d < 3.4) e.muda('foge'); } }
  },
  nasce(e) {
    e.k = Object.create(e.k); const k = R(.95, 1.05); if (e.o.esc === undefined) { e.esc *= k; e.altura *= k; e.c.root.scale.setScalar(e.esc); } const u = e.c.mat, tom = J.escolhe([[1, 1, 1], [.86, 1, 1.1], [1.1, .94, .84], [.98, 1.06, .84]]); u.uniforms.uTom = { value: V3(...tom) }; u.fragmentShader = u.fragmentShader.replace('uniform float uFlash', 'uniform vec3 uTom; uniform float uFlash').replace('vec3 t=texture2D(map,vUv).rgb;', 'vec3 t=texture2D(map,vUv).rgb*mix(uTom,vec3(1.),vG);'); if (R() < .4) e.c.bones.caca.scale.setScalar(.001);
    e.carregada = true; mostra(e, 'virote2', false); e.brilho = 0; e.br = 0; e.halo = ENG.addSprite(J.K.halo, .01); e.halo.material.color.setRGB(1, .45, .12); e.halo.position.set(...PONTA); e.c.prende(e.halo, 'virote'); e.pausa = R(2, 7); e.ouve = { x: P.x, z: P.z }; if (e.o.dy) e.dy = e.o.dy; if (fixo(e)) { e.atravessa = true; e.k.visao = e.o.visao ?? 21; e.fx = e.x; e.fz = e.z; }
    e.anim = (n, o) => base.anim.call(e, n === 'idle' && e.est !== 'dorme' && e.est !== 'volta' && P.est !== 'morto' ? 'pronto' : n === 'dor' ? e.dorN : n === 'morre' ? e.morteN : n, o); e.dorN = 'dor'; e.morteN = 'morre'; e.morre = i => { e.morteN = i?.pelasCostas ? 'morre' : i?.tipo === 'pesado' || (i?.final ?? 0) > 24 || R() < .35 ? 'morre2' : 'morre'; base.morre.call(e, i); };
  },
  dorme(e, dt) { const r = fixo(e) ? null : e.o.rota; if (e.gesto) { e.anim('escuta'); if (e.c.cur === 'escuta' && e.c.done) { e.gesto = false; e.pausa = R(5, 11); } return; } e.pausa -= dt; if (e.pausa <= 0 && (!r || (e.rt ?? 0) > 0)) { e.gesto = true; e.anim('escuta', { force: true, mix: .25 }); return; } if (!r) return e.anim('idle', { mix: .3 }); e.rt = (e.rt ?? 0) - dt; if (e.rt > 0) return e.anim('idle', { mix: .3 }); e.ri ??= 0; let q = r[e.ri % r.length]; if (typeof q === 'string') { const m = J.marca(q); if (!m) return; q = [m.x, m.z]; } if (e.vai(q[0], q[1], 1.15, dt) < .7) { e.ri++; e.rt = R(2, 5); } },
  cerebro(e, dt) {
    const k = e.k, fx = fixo(e), ve = vista(e); if (e.d < 1.9 && (e.apanhou || e.cd < .25)) { const n = e.sorteia(['coice']); if (n) { const r = e.apanhou; e.apanhou = false; e.golpeia(n); if (r) { e.g = Object.create(e.g); e.g.armadura = true; } return; } }
    if (!fx && e.d < 4.2 && ((e.fugiu ?? 0) < J.t || e.apanhou && (e.salvo ?? 0) < J.t)) return e.muda('foge');
    if (!e.carregada) return e.muda(!fx && e.d < 3.2 && (e.fugiu ?? 0) < J.t ? 'foge' : 'recarrega'); if (e.cd <= 0 && J.vez(e)) { const n = e.sorteia(); if (n) return e.golpeia(n); }
    if (fx) { e.vira(k.giro, dt); return e.anim('pronto'); } 
    if (!ve) { e.vai(P.x, P.z, k.vel, dt); return; } if (e.d > 13) e.vai(P.x, P.z, e.d > 17 ? k.velCorre * .8 : k.vel, dt); else if (e.d < 5) { e.vira(k.giro, dt); e.anda(1.6, dt, e.a + PI, 're'); } else e.ronda(clamp(e.d, 7, 11), k.velRonda, dt);
  },
  estados: {
    /* corre para longe, de lado se houver parede */
    foge: { entra(e) { e.fugiu = J.t + 3.6; if (e.apanhou) e.salvo = J.t + 2.4; e.rumo = null; som(e, 'guizos'); e.intocavel = e.apanhou; e.apanhou = false; }, sai(e) { e.intocavel = false; }, quadro(e, dt) { if (e.et > .32) e.intocavel = false; if (!e.rumo) { let m = -9; for (let i = -3; i <= 3; i++) { const a = e.a + PI + i * .55, x = e.x + Math.sin(a) * 5, z = e.z + Math.cos(a) * 5, n = (J.vista(e.x, e.z, x, z) ? 2 : 0) - Math.abs(i) * .3 + R(.3); if (n > m) { m = n; e.rumo = [a]; } } } if (e.et < .30 && e.d < 3) { e.vira(8, dt); e.anda(5 * (1 - e.et * 2), dt, e.rumo[0], 're'); } else { e.vira(12, dt, e.rumo[0]); if (Math.abs(J.angd(e.rumo[0], e.yaw)) < 1.2) e.anda(e.k.velCorre, dt, e.yaw, 'corre'); } if (e.et > 1.15 || e.et > .5 && e.d > 7 || e.tocou && e.et > .4) { e.muda(e.carregada ? 'caca' : 'recarrega'); e.cd = Math.min(e.cd, .3); } } },
    /* 2,2 s de guarda aberta: pé no estribo, puxa a corda (estala em 1,06), virote no trilho (1,86). Qualquer golpe interrompe e ele recomeça */
    recarrega: { entra(e) { e.anim('recarrega', { force: true, mix: .14 }); mostra(e, 'virote', false); }, sai(e) { mostra(e, 'virote2', false); }, quadro(e, dt) { const t = e.et, a = t - dt, em = x => a < x && t >= x; e.vira(2.5, dt); if (em(.44)) { som(e, 'passo_leve'); som(e, 'guizos'); } if (em(.62)) som(e, 'corda_range'); if (em(1.06)) som(e, 'trava'); if (em(1.50)) mostra(e, 'virote2', true); if (em(1.86)) { mostra(e, 'virote2', false); mostra(e, 'virote', true); e.carregada = true; som(e, 'trava'); } if (t >= 2.2) { e.cd = R(.15, .6); e.muda('caca'); } } }
  },
  aoLevar(e) { e.dorN = R() < .5 ? 'dor' : 'dorE'; som(e, 'besteiro_dor'); som(e, 'guizos'); e.brilho = 0; e.apanhou = true; if ((e.reviu ?? 0) < J.t) { e.reviu = J.t + 2.6; e.cds.coice = 0; } e.cd = Math.min(e.cd, .1); },
  aoMorrer(e) { e.brilho = 0; e.halo.visible = false; const b = e.morteN === 'morre2'; J.depois(b ? .84 : .57, () => { som(e, 'baque'); som(e, 'guizos'); }); J.depois(b ? 1.08 : 1.44, () => { som(e, 'baque'); som(e, 'guizos'); const f = b ? -.9 : .2, x = e.x + Math.sin(e.yaw) * f, z = e.z + Math.cos(e.yaw) * f; J.poeira(x, J.alt(x, z) + .1, z, 6, { s: .6, v: 1, cor: [.24, .2, .2] }); }); },
  sempre(e, dt) {
    if (e.fx !== undefined) { e.x = e.fx; e.z = e.fz; e.vx = e.vz = 0; }
    const quieto = P.agachado || Math.hypot(P.vx, P.vz) < .4, l = 1 - Math.exp(-dt * (quieto ? P.agachado ? 1.6 : 6 : 14)); e.ouve.x = lerp(e.ouve.x, P.x, l); e.ouve.z = lerp(e.ouve.z, P.z, l);
    if (e.est === 'alerta' && e.et > .8 && e.d < 14) e.muda('caca'); if (e.est !== 'golpe') e.brilho = 0; e.br = lerp(e.br, e.brilho, 1 - Math.exp(-dt * 16)); const f = e.br * (.88 + .12 * Math.sin(J.t * 31)), h = e.halo; h.visible = e.vivo; h.scale.setScalar(.16 + .95 * f); h.material.color.setRGB(.55 + .6 * f, .22 + .32 * f, .06 + .14 * f);
    if (f > .06 && e.d < 26) { if (!e.luz) J.luzesSoltas.push(e.luz = { p: V3(), c: [1, .48, .14], r: 5, k0: 0, k: 0, d: 1e9, t: 0 }); e.c.ponto('virote', PONTA, e.luz.p); e.luz.k0 = .9 * f; if (R() < dt * 12 * f) J.faisca(e.luz.p.x, e.luz.p.y, e.luz.p.z, 1, [1, .5, .15], { v: .4, g: -.4, s: .035, l: .5 }); } else if (e.luz) { e.luz.d = 0; e.luz = null; }
    const c = e.c.cur; if (e.cAnt === c && /^(walk|corre|lado|ladoE|re)$/.test(c) && (passou(e, .02) || passou(e, .52))) { som(e, 'passo_leve'); som(e, 'guizos'); } if (e.cAnt === c && c === 'escuta' && passou(e, .76)) som(e, 'guizos'); e.cAnt = c; e.pA = e.c.p;
  },
  aoRemover(e) { if (e.luz) { e.luz.d = 0; e.luz = null; } }
});
}
