/* NPCs: ficha de cada um e a camada viva por cima dos clipes do Blender (olhar, piscar, manias, fala, virar com passos).
   Uso na zona:  npcs: [{ ...NPCS.duque, em: 'duque', falar: HIST.fala('duque') }]
   Cada NPC criado ganha:  n.gesto('luva')  toca um clipe próprio uma vez;  n.diz('texto')  fala por um tempo proporcional ao texto (sem isso, a conversa alterna falas e escuta sozinha);  n.gestos  lista de nomes. */
'use strict';
const NPCS = (() => {
  const { T, G, R, clamp, sm, angd, PI } = J, V = () => new T.Vector3(), Q = () => new T.Quaternion(), va = V(), vb = V(), qw = Q(), qp = Q(), qd = Q(), qi = Q(), eu = new T.Euler();
  /* quem está no retrato da conversa */
  let falando = null; const q0 = J.quadro, s0 = J.semQuadro; J.quadro = (n, q) => { if (falando !== n) { falando = n; if (n.v) n.v.comecou = true; } return q0(n, q); }; J.semQuadro = () => { falando = null; s0(); };
  const lista = (n, base) => Object.keys(n.c.d.anims).filter(k => k.replace(/\d+$/, '') === base);
  function prepara(n) {
    /* o motor só pendura o osso 0 na malha; bigorna e escudo encostado são raízes à parte e ficariam na origem do mundo */
    for (const b of n.c.list) if (!b.parent) n.c.mesh.add(b);
    const c = n.c, d = c.d.anims; d.talk ??= d.fala; const v = n.v = { t: 0, clipe: c.cur, modo: 'calma', falas: lista(n, 'fala'), calmas: lista(n, n.calma ?? 'idle'), k: 0, prox: R(3, 7), pisca: R(1, 4), olha: 0, giro: 0, ate: 0 };
    n.gestos ??= []; n.gesto = nome => { if (!c.tem(nome)) return false; v.modo = 'gesto'; toca(n, nome, { force: true, mix: .28 }); return true; };
    n.diz = texto => { v.modo = 'fala'; v.ate = v.t + clamp(String(texto ?? '').length / 26, 1.1, 7); v.dito = true; if (!/^fala/.test(v.clipe) || R() < .75) fala(n); };
    n.postura = (calmaN, falaN, gestos) => { n.calma = calmaN; v.calmas = lista(n, calmaN); v.falas = lista(n, falaN); n.gestos = gestos ?? []; };      // troca o jeito de ficar parado e de falar (preso na gaiola, ajoelhado...)
    if (n.calma && n.calma !== 'idle' && c.cur === 'idle' && v.calmas.length) toca(n, v.calmas[0], { mix: 0, at: R(2) });
    return v;
  }
  function toca(n, k, o = {}) { n.v.clipe = n.c.tem(k) ? k : 'idle'; n.c.play(n.v.clipe, { mix: .32, ...o }); }
  function fala(n) { const v = n.v; if (!v.falas.length) return; v.k = (v.k + 1 + (v.falas.length > 2 ? R(v.falas.length - 1) | 0 : 0)) % v.falas.length; toca(n, v.falas[v.k], { force: true, mix: .3 }); }
  function calma(n) { const v = n.v; v.modo = 'calma'; v.prox = v.t + R(...(n.pausa ?? [5, 11])); const l = v.calmas.length ? v.calmas : ['idle']; toca(n, l[R(l.length) | 0], { mix: .4 }); }
  /* olhar: gira o osso para o alvo por cima da animação, com limite e peso */
  function olhar(n, osso, alvo, peso, lim, vel, dt) {
    const b = n.c.bones[osso]; if (!b) return; const s = n.c.add[osso] ??= Q(); b.updateWorldMatrix(true, false); b.getWorldQuaternion(qw); qw.multiply(qi.copy(s).invert()); va.setFromMatrixPosition(b.matrixWorld); va.y += (n.olhoY ?? .12) * n.c.root.scale.x; va.subVectors(alvo, va).normalize();
    va.applyQuaternion(qi.copy(qw).invert()); const gy = clamp(Math.atan2(va.x, va.z), -lim * G, lim * G), gx = clamp(-Math.asin(clamp(va.y, -1, 1)), -lim * .55 * G, lim * .55 * G); eu.set(gx * peso, gy * peso, 0, 'YXZ'); qd.setFromEuler(eu); s.slerp(qd, 1 - Math.exp(-dt * vel));
  }
  const pesoOlhar = c => { const o = c.d.anims[c.cur]?.olha; if (o === undefined) return .9; if (!Array.isArray(o)) return o; const t = c.t; let a = o[0]; for (const q of o) { if (q[0] > t) { const k = sm(a[0], q[0], t); return a[1] + (q[1] - a[1]) * k; } a = q; } return a[1]; };
  function vive(n, dt) {
    const c = n.c, v = n.v ?? prepara(n); if (dt <= 0) return; v.t += dt; const P = J.P, con = falando === n, dx = P.x - n.x, dz = P.z - n.z, d = Math.hypot(dx, dz), an = c.d.anims[c.cur];
    if (c.cur !== v.clipe) { if (an.loop || !c.done) { if (con) v.comecou = false; return resto(n, dt, con, d); } calma(n); }          // outro módulo tocou um clipe: respeita até acabar
    if (con) {
      if (v.comecou) { v.comecou = false; if (!v.dito) { v.modo = 'fala'; v.ate = v.t + R(2.2, 3.6); fala(n); } }
      else if (v.modo === 'fala' && v.t > v.ate) { v.modo = 'ouve'; v.ate = v.t + R(1.2, 2.4); toca(n, v.calmas[0] ?? 'idle', { mix: .4 }); }
      else if (v.modo === 'ouve' && v.t > v.ate && !v.dito) { v.modo = 'fala'; v.ate = v.t + R(2.4, 4); fala(n); }
      else if (v.modo === 'gesto' && c.done) { v.modo = 'ouve'; v.ate = v.t + .6; toca(n, v.calmas[0] ?? 'idle', { mix: .35 }); }
      else if (v.modo === 'fala' && !an.loop && c.done) fala(n);
    } else {
      v.dito = false; if (v.modo === 'fala' || v.modo === 'ouve') calma(n);
      if (v.modo === 'gesto' && c.done) calma(n); const l = n.gestos ?? [];
      if (v.modo === 'calma' && v.t > v.prox && d < 16) { if (l.length && R() < (n.mania ?? .8)) n.gesto(l[R(l.length) | 0]); else calma(n); }
      /* vira o corpo dando passinhos quando o jogador sai da frente */
      if (n.vira !== false && v.modo !== 'gesto') { const alvo = d < 6.5 ? Math.atan2(dx, dz) : n.yaw0, dif = angd(alvo, c.root.rotation.y); if (v.modo === 'vira') { c.root.rotation.y += clamp(dif, -2.1 * dt, 2.1 * dt); if (Math.abs(dif) < .06) calma(n); } else if (Math.abs(dif) > .85) { v.giro += dt; if (v.giro > .45) { v.giro = 0; v.modo = 'vira'; toca(n, c.tem('vira') ? 'vira' : 'idle', { mix: .15 }); } } else v.giro = 0; }
    }
    resto(n, dt, con, d);
  }
  function resto(n, dt, con, d) {
    const c = n.c, v = n.v, perto = con || d < (n.repara ?? 7), a = Math.abs(angd(Math.atan2(J.cam.position.x - n.x, J.cam.position.z - n.z), c.root.rotation.y)); v.olha += ((perto && a < 1.75 ? 1 : 0) - v.olha) * (1 - Math.exp(-dt * 3)); const p = v.olha * pesoOlhar(c);
    for (const [o, q] of Object.entries(n.olhos ?? { head: [1, 52, 6] })) olhar(n, o, J.cam.position, p * q[0], q[1], q[2], dt);
    if (c.bones.palp) { v.pisca -= dt; if (v.pisca < -.16) v.pisca = R() < .18 ? .12 : R(1.6, 5); const k = v.pisca < 0 ? Math.sin(clamp(-v.pisca / .16, 0, 1) * PI) : 0; (c.add.palp ??= Q()).setFromEuler(eu.set(k * (n.fecha ?? 62) * G, 0, 0, 'XYZ')); }
    n.sempre?.(n, dt, con, d);
  }
  /* ------------------------------------------------------------ acontecimentos presos ao clipe: metadado ev = [[t, 'nome']] */
  const local = (n, x, y, z) => { const r = n.c.root, e = r.scale.x, a = r.rotation.y, s = Math.sin(a), c = Math.cos(a); return [r.position.x + (c * x + s * z) * e, r.position.y + y * e, r.position.z + (-s * x + c * z) * e]; }, soa = (n, q) => SOM.toca(q, n.x, n.z);
  SOM.def('npc_bigorna', v => { [1, 1.48, 2.31, 3.17].forEach((k, i) => SOM.tom(.12 / (i + 1) * v, .001, .7 - i * .12, 910 * k, 902 * k, 'triangle')); SOM.ruido(.14 * v, .001, .05, 5600, 2400); SOM.tom(.16 * v, .001, .1, 210, 90); });
  SOM.def('npc_bigorna2', v => { [1, 1.52].forEach((k, i) => SOM.tom(.05 / (i + 1) * v, .001, .35, 1180 * k, 1170 * k, 'triangle')); SOM.ruido(.05 * v, .001, .03, 5200, 2600); });
  SOM.def('npc_grade', v => { [0, .05, .11].forEach(t => { SOM.tom(.07 * v, .001, .16, R(420, 560), 400, 'square', t); SOM.tom(.05 * v, .001, .1, R(1500, 1900), 1300, 'triangle', t); }); });
  SOM.def('npc_vento', v => SOM.ruido(.13 * v, .5, .9, 260, 900, 'bandpass', 2.2)); SOM.def('npc_pagina', v => { SOM.ruido(.09 * v, .08, .16, 1800, 5200, 'bandpass', 1.2); SOM.ruido(.05 * v, .01, .07, 3800, 1500); });
  SOM.def('npc_casca', v => { SOM.ruido(.09 * v, .02, .09, 900, 2600, 'bandpass', 3); SOM.tom(.03 * v, .002, .05, 340, 240, 'square'); }); SOM.def('npc_estalo', v => { SOM.tom(.06 * v, .001, .04, 640, 300, 'square'); SOM.ruido(.07 * v, .001, .03, 3400, 1500); });
  const EV = {
    bate(n) { const [x, y, z] = local(n, -.24, .70, .535); soa(n, 'npc_bigorna'); J.faisca(x, y, z, 16, [1, .62, .18], { v: 2.6, s: .05, l: .55, g: 8 }); J.brilha({ x, y: y + .1, z }, [1, .5, .15], 3.4, .9, .16); },
    toca(n) { const [x, y, z] = local(n, -.24, .70, .535); soa(n, 'npc_bigorna2'); J.faisca(x, y, z, 5, [1, .6, .2], { v: 1.3, s: .04, l: .4, g: 8 }); },
    grade(n) { soa(n, 'npc_grade'); }, vento(n) { soa(n, 'npc_vento'); }, pagina(n) { soa(n, 'npc_pagina'); }, casca(n) { soa(n, 'npc_casca'); }, estalo(n) { soa(n, 'npc_estalo'); }, solta(n) { SOM.toca('varrida', n.x, n.z); }, tampa(n) { soa(n, 'chal_tampa'); }, toque(n) { soa(n, 'chal_toque'); }, serve(n) { soa(n, 'chal_serve'); J.vaporChaleira?.(n.c, 1, 1); }, tapa(n) { n.aoBater?.(n); }
  };
  function eventos(n) { const c = n.c, v = n.v, l = c.d.anims[c.cur]?.ev; if (l) { const d = c.dur(c.cur), a = v.evc === c.cur ? v.evt : -1, t = c.t % d, b = t < a ? -1 : a; for (const [q, nome] of l) if (q > b && q <= t) EV[nome]?.(n); v.evt = t; } else v.evt = -1; v.evc = c.cur; }
  const base = { quadroF(n, dt) { vive(n, dt); if (dt > 0 && n.v) eventos(n); }, segue: false };
  /* Jonas na gaiola: encosta nas grades da porta (barras a 1,07 m do centro, uma a cada 25,7 graus) e só gesticula por entre elas. Solto, comemora e volta aos clipes normais. */
  const naGaiola = () => J.z?.id === 'coutada' && !J.S.flags.jonas_solto;
  function gaiola(n) {
    const v = n.v, p = naGaiola(); if (v.preso === p) return; const antes = v.preso; v.preso = p; n.postura(p ? 'preso' : 'idle', p ? 'falapreso' : 'fala', p ? ['agarra'] : ['acena']);
    if (p) { const a = PI / 14; n.x += Math.sin(n.yaw0 + a) * .68; n.z += Math.cos(n.yaw0 + a) * .68; n.yaw0 += a; n.vira = false; const r = n.c.root; r.rotation.y = n.yaw0; r.position.x = n.x; r.position.z = n.z; n.som?.position.set(n.x, r.position.y + .03, n.z); n.quadro = { d: 1.22, cy: .80, y: 1.03, lado: .1 }; n.c.play('preso', { mix: 0 }); v.clipe = 'preso'; v.modo = 'calma'; }
    else if (antes) { n.vira = undefined; n.quadro = { d: 1.05, cy: 1.08, y: 1.02, lado: .1 }; if (!falando) n.gesto('acena'); }
  }
  /* ------------------------------------------------------------ fichas. quadro: retrato da conversa (d distância, cy altura da câmera, y altura do olhar + .2, lado) */
  return {
    duque: { ...base, malha: 'duque', nome: 'Duque Alarico', chamo: 'o Duque', raio: .5, esc: 1, quadro: { d: 1.15, cy: 1.84, y: 1.90, lado: -.14 }, gestos: ['luva', 'chama', 'escudo'], pausa: [6, 13],
      opt: { warm: .25, molas: { manto: { k: 50, a: 6, g: 2, max: 26 }, 'orelha.R': { k: 95, a: 6, max: 34 }, 'orelha.L': { k: 95, a: 6, max: 34 }, placa: { k: 70, a: 3, g: 6, max: 70 } } } },
    dita: { ...base, malha: 'dita', nome: 'Dita', chamo: 'Dita', raio: .62, esc: 1, opt: { warm: .4, molas: { tranca: { k: 60, a: 5, g: 4, max: 34 } } }, quadro: { d: 1.2, cy: 1.50, y: 1.47, lado: .16 }, gestos: ['martela', 'martela', 'limpa'], pausa: [3, 7], mania: 1, vira: false },
    quiteria: { ...base, malha: 'quiteria', nome: 'Ama Quitéria', chamo: 'Ama Quitéria', raio: .42, esc: 1, opt: { warm: .25, molas: { terco1: { k: 26, a: 3.2, g: 9, max: 85 }, terco2: { k: 26, a: 2.6, g: 9, max: 85 } } }, quadro: { d: 1.12, cy: 1.18, y: 1.09, lado: -.12 }, gestos: ['reza', 'espia'], olhos: { head: [1, 44, 6] } },
    jonas: { ...base, malha: 'jonas', nome: 'Jonas', chamo: 'Jonas', raio: .3, esc: 1, opt: { warm: .2, molas: { cobertor: { k: 46, a: 5, g: 3, max: 46 } } }, quadro: { d: 1.05, cy: 1.08, y: 1.02, lado: .1 }, gestos: ['acena'], pausa: [3, 7], sempre: gaiola },
    monge: { ...base, malha: 'monge', nome: 'Monge de Cera', chamo: 'o Monge', raio: .5, esc: 1, opt: { warm: .3, molas: { chama: { k: 60, a: 6, g: -7, f: .8, max: 40 } } }, quadro: { d: 1.75, cy: 1.62, y: 1.92, lado: -.14 }, gestos: ['pagina', 'protege'], olhos: { head: [1, 38, 4] }, olhoY: .28 },
    caranguejo: { ...base, malha: 'caranguejo', nome: 'Caranguejo-Torre', chamo: 'o Caranguejo-Torre', raio: 1.0, esc: 1, opt: {}, olhos: { 'olho.R': [.8, 34, 5], 'olho.L': [.8, 34, 3.4] }, olhoY: .3, quadro: { d: 2.6, cy: 1.3, y: 1.1, lado: -.3 }, gestos: ['limpa', 'esfrega'] },
    chaleira: { ...base, malha: 'chaleira', nome: 'Cavaleiro Chaleira', chamo: 'o Cavaleiro Chaleira', raio: .55, esc: 1, calma: 'espera', quadro: { d: 1.5, cy: 1.72, y: 1.76, lado: -.16 }, gestos: ['prova', 'reverencia'], pausa: [5, 11], olhos: { head: [1, 46, 5] }, olhoY: .16,
      opt: { warm: .35, key: 1.05, fill: .8, molas: Object.fromEntries(['pencaF', 'pencaT', 'pencaR', 'pencaL'].map(k => [k, { k: 60, a: 3.4, g: 7, max: 42 }])) }, sempre: (n, dt) => J.vaporChaleira?.(n.c, dt, falando === n ? 2.2 : 1) }
  };
})();
