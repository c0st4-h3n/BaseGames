/* Canil do Duque: tutorial em cinco passos com o espantalho, depois um sabujo solto. Traz também os materiais usados por canil, vila e pavilhão. */
'use strict';
{
const C = ENG.C, D = THREE.DoubleSide, m = (n, t, o) => J.material('z_' + n, 't_zon_' + t, o);
m('tabua', 'tabua.jpg', { side: D, tint: C(1.25, 1.2, 1.15) }); m('reboco', 'reboco.jpg', { side: D, tint: C(1.4, 1.32, 1.24) }); m('palha', 'palha.jpg', { side: D, tint: C(1.15, 1.1, 1) }); m('monte', 'feno.jpg', { side: D }); m('pelo', 'pelo.jpg', { side: D }); m('laje', 'laje.jpg', { side: D }); m('ouro', 'ouro.jpg', { side: D, tint: C(1.1, 1.1, 1.1) }); m('osso', 'osso.jpg', { side: D }); m('tapete', 'tapete.jpg', { side: D }); m('brasa', 'brasa.jpg', { emit: 1, fog: .5, side: D }); m('brasao', 'brasoes.png', { cut: .5, side: D }); m('selo', 'brasoes.png', { cut: .5, side: D, tint: C(1.5, 1.2, .8) });
m('linho', 'pano.jpg', { side: D, tint: C(1.15, 1.05, .88) }); m('pardo', 'pano.jpg', { side: D, tint: C(.86, .58, .40) }); m('azul', 'pano.jpg', { side: D, tint: C(.48, .62, .92) }); m('vermelho', 'pano.jpg', { side: D, tint: C(1.15, .30, .26) }); m('escuro', 'pano.jpg', { side: D, tint: C(.34, .16, .20) }); m('couro', 'pano.jpg', { side: D, tint: C(.66, .38, .24) });
J.material('z_breu', 't_pedra.jpg', { side: D, tint: C(.04, .04, .07) }); J.material('z_agua', 't_pedra.jpg', { tint: C(.22, .46, .52) }); J.material('z_olho', 't_pedra.jpg', { tint: C(3.2, 1.7, .4), emit: 1, fog: .4, bias: 5 }); J.material('z_feno', 't_cartoes.png', { cut: .38, side: D, sway: .3, tint: C(1.6, 1.2, .62) });

/* ajudas das três zonas (guardadas em J.zu) */
const zu = J.zu = {
  /* npc('dita', 'marca', {...}) devolve uma lista (vazia se o personagem ainda não existe) */
  npc: (quem, em, x = {}) => typeof NPCS !== 'undefined' && NPCS[quem] ? [{ ...NPCS[quem], em, falar: typeof HIST !== 'undefined' && HIST.fala ? HIST.fala(quem) : undefined, quem, ...x }] : [],
  quem: q => J.npcs.find(n => n.quem === q),
  /* papel ou objeto que abre um bilhete da história */
  bilhete: (id, x, z, texto, r = 1.9) => { if (typeof HIST === 'undefined' || !HIST.leBilhete) return; J.interagivel({ x, z, r, texto, f: () => HIST.leBilhete(id) }); },
  /* move uma peça até uma altura (relativa à posição original) em t segundos */
  ergue: (nome, dy, t = 1, som, fim) => { const p = J.z.pecas[nome]; if (!p) return fim?.(); p.userData.y0 ??= p.position.y; const a = p.position.y, b = p.userData.y0 + dy; let k = 0, foi = false; if (som) SOM.toca(som, p.position.x, p.position.z); if (t <= 0) { p.position.y = b; return fim?.(); } J.quadros.push(dt => { if (foi) return; k = Math.min(1, k + dt / t); const q = dy < 0 || b < a ? k * k : J.sm(0, 1, k); p.position.y = a + (b - a) * q; if (k >= 1) { foi = true; fim?.(); } }); },
  luzes: (id, on) => { for (const l of J.luzes()) if (l.id === id) J.apaga(l, !on); }
};
SOM.def('grade', v => { for (let i = 0; i < 9; i++) SOM.tom(.05 * v, .002, .09, 190 + 40 * (i % 3), 120, 'square', i * .085); SOM.ruido(.12 * v, .05, .9, 500, 220, 'bandpass', 2); }); SOM.def('grade_cai', v => { SOM.ruido(.5 * v, .002, .4, 1800, 90, 'lowpass'); SOM.tom(.4 * v, .002, .5, 110, 34); [1, 1.5, 2.3].forEach((k, i) => SOM.tom(.10 * v, .002, .9, 300 * k, 280 * k, 'triangle', .02 * i)); });
SOM.def('range', v => { SOM.tom(.07 * v, .12, .35, 210, 330, 'sawtooth'); SOM.tom(.05 * v, .1, .3, 420, 610, 'triangle', .05); }); SOM.def('corda', v => { SOM.ruido(.10 * v, .15, .5, 300, 900, 'bandpass', 5); SOM.tom(.06 * v, .2, .5, 130, 260, 'sawtooth'); }); SOM.def('palha', v => { SOM.ruido(.3 * v, .002, .16, 1300, 300, 'lowpass'); SOM.tom(.16 * v, .002, .12, 150, 70); });

/* ------------------------------------------------------------ o espantalho: não anda, não morre, bate devagar quando o treino pede */
const flags = () => J.S.flags, emTreino = () => !flags().treino_feito, passoAtual = () => flags().treino ?? 0;
J.tipo('espantalho', {
  malha: 'z_espantalho', boneco: true, nome: 'Espantalho', vida: 9999, postura: 1e9, firmeza: 0, semAbrir: true, dorT: .55, peso: 1e6, vel: .01, giro: 1.5, raio: .42, altura: 1.9, visao: 0, desiste: 1e9, cobres: 0, cor: [1, .85, .4], po: [.42, .34, .16], opt: { warm: .2 },
  molas: { 'esc.F': { k: 42, a: 3.2, max: 55 }, 'esc.T': { k: 42, a: 3.2, max: 55 }, 'esc.R': { k: 38, a: 3, max: 60 }, 'esc.L': { k: 38, a: 3, max: 60 }, bola: { k: 36, a: 2.6, g: 1, max: 70 } },
  golpes: {
    /* gira no poste com o saco de areia esticado: dá para bloquear */
    varre: { anim: 'varre', dur: 2.0, dano: 9, hits: [{ t: [1.02, 1.16], alc: 2.3, arco: 80 }], giroAte: .8, giro: 2.4, rec: [1., 1.4], som: 'corda', eventos: [[.94, 'varrida']], empurra: 2.4 },
    /* o braço comprido cai de cima, em linha: só saindo da frente */
    desce: { anim: 'desce', dur: 2.1, dano: 12, bloqueavel: false, hits: [{ t: [1.12, 1.24], alc: 2.7, larg: .42 }], giroAte: .86, giro: 2.4, rec: [1., 1.5], som: 'range', eventos: [[1.02, 'pesado'], [1.16, e => { const x = e.x + Math.sin(e.yaw) * 1.9, z = e.z + Math.cos(e.yaw) * 1.9; J.poeira(x, J.alt(x, z) + .1, z, 7, { s: .8, v: 1.8, cor: [.30, .24, .20] }); J.treme(.25); SOM.toca('acerto_forte', x, z); }]], empurra: 4 }
  },
  nasce(e) { e.muda('caca'); e.cd = 1.2; },
  cerebro(e, dt) {
    const p = passoAtual(), quer = emTreino() ? (J.z.mem.ativo && (p === 3 ? 'varre' : p === 4 ? 'desce' : null)) : J.t - (e.mem.bateram ?? -99) < 5 ? (Math.random() < .5 ? 'varre' : 'desce') : null;
    if (e.d < 6) e.vira(quer ? 1.5 : .5, dt); e.anim('idle'); if (quer && e.cd <= 0 && e.d < 3.1 && Math.abs(e.da) < .5) e.golpeia(quer);
  },
  sempre(e) {
    e.x = e.x0; e.z = e.z0; e.vx = e.vz = 0; e.barraT = 0; const q = e.mem; if (e.est !== 'golpe') { q.esq = q.levou = q.contou = false; return; }
    /* esquiva vale se o jogador saiu do golpe esquivando, com ou sem o porrete passar por dentro dele */
    if (e.gt > .45 && J.P.est === 'esquiva') q.esq = true; if (e.gt > 1.3 && !q.contou) { q.contou = true; if (e.gn === 'desce' && q.esq && !q.levou) conta(4); }
  },
  aoLevar(e) { e.vida = e.vidaMax; e.post = 0; e.mem.bateram = J.t; SOM.toca('palha', e.x, e.z); J.poeira(e.x, 1.3, e.z, 2, { cor: [.55, .45, .2], s: .35, v: 1.6, l: .8, a: .7 }); }
});

/* ------------------------------------------------------------ treino. J.S.flags.treino: 0 andar, 1 leve, 2 pesado, 3 bloqueio, 4 esquiva, 5 sabujo; depois treino_feito */
const M = () => J.z.mem, aqui = () => J.z?.id === 'canil', RESERVA = [['Andar', 'W A S D andam. Vá até o espantalho.'], ['Golpe leve', 'Botão esquerdo golpeia. Acerte três vezes.'], ['Golpe pesado', 'Segure o botão esquerdo e solte.'], ['Bloqueio', 'Segure o botão direito e apare dois golpes.'], ['Esquiva', 'Espaço esquiva. Escape de dois golpes.'], ['O sabujo', 'Sobreviva.']], META = [1, 3, 1, 2, 2, 1];
function fala(l, fim) { const n = zu.quem('duque'); n && l?.length ? UI.fala(n, l, fim) : fim?.(); }
function comeca(p) {
  const f = flags(); f.treino = p; J.salva(); const t = M().t = typeof HIST !== 'undefined' && HIST.treino?.(p) || null, r = RESERVA[p]; M().n = 0; M().ativo = false;
  fala(t?.duque, () => { if (!aqui()) return; M().ativo = true; M().desde = J.t; UI.aviso(t?.titulo ?? r[0], t?.texto ?? r[1], 7); if (p === 5) solta(); const e = boneco(); if (e) e.cd = Math.max(e.cd, 1.4); }); J.emite('treino', p);
}
function conta(p, k = 1) { if (!aqui() || !emTreino() || passoAtual() !== p || !M().ativo) return; M().n += k; if (M().n >= META[p]) conclui(p); }
function conclui(p) {
  M().ativo = false; const f = flags(), t = M().t; if (t?.elogio) UI.nota(t.elogio); SOM.toca('clique');
  if (p < 5) return J.depois(1.5, () => aqui() && comeca(p + 1)); f.treino_feito = 1; J.salva(); J.recalcula(true); J.S.paes = J.S.paesMax; J.depois(1.6, () => { if (!aqui()) return; abrePortao(); J.emite('treino', 6); });
}
const boneco = () => J.inimigos.find(e => e.tipo === 'espantalho');
function abrePortao(ja) { zu.ergue('portao', 2.75, ja ? 0 : 2.2, ja ? null : 'grade'); if (M().muro) { J.semObstaculo(M().muro); M().muro = null; } }
/* a jaula sobe e o sabujo sai. Sem o módulo do sabujo o passo se conclui sozinho, para ninguém ficar preso */
function solta() {
  zu.ergue('grade_sabujo', 2.35, 1.1, 'grade', () => { if (M().jaula) { J.semObstaculo(M().jaula); M().jaula = null; } }); const q = J.marca('sabujo_treino'), e = J.cria('sabujo', { treino: true, x: q.x, z: q.z, yaw: q.yawP }); M().cao = e; if (!e) { J.depois(2, () => conta(5)); return; }
  e.muda('caca'); e.cd = 1.8; let t = 0; J.quadros.push(dt => { if (!e.vivo || (t += dt) > 1.5 || e.x < 10.8) return; if (e.est === 'golpe') return; e.x -= 3.6 * dt; e.z += (4.1 - e.z) * Math.min(1, 6 * dt); });
}
J.on('acerto', (e, i) => { if (!aqui() || e.tipo !== 'espantalho') return; if (i.tipo === 'leve') conta(1); if (i.tipo === 'pesado') conta(2); });
J.on('bloqueou', i => { if (i.de?.tipo === 'espantalho') conta(3); });
J.on('ferido', i => { if (!aqui() || i.de?.tipo !== 'espantalho') return; i.de.mem.levou = true; J.P.vida = Math.max(J.P.vida, 34); const l = M().t?.deNovo; if (emTreino() && l) UI.nota(l[(M().k = (M().k ?? -1) + 1) % l.length]); });
J.on('morte', e => { if (aqui() && e.o.treino) conta(5); });

J.zona('canil', {
  nome: 'O Canil do Duque', arquivo: 'z_canil', get frase() { return typeof HIST !== 'undefined' && HIST.zonas?.canil?.frase || 'Dez baias. Uma ocupada.'; },
  climas: [{ x: 0, z: 0, fog: [.15, .125, .33], fog2: [.19, .15, .44], perto: 6, longe: 62, lua: [.78, .60, 1.36], amb: [.19, .19, .39], chao: [.03, .12, .09], ceu: [.76, .85, .92] }],
  nevoa: [[-6, 2, 7], [7, 3, 7], [0, -8, 8]], personagens: ['z_espantalho', 'sabujo'],
  inimigos: [{ tipo: 'espantalho', em: 'espantalho', quieto: true }],
  get npcs() { return zu.npc('duque', 'duque'); },
  saidas: [{ em: 'saida', para: 'vila', chega: 'de_canil', texto: 'Descer à vila', se: S => S.flags.treino_feito, r: 2.2 }],
  entra() {
    const f = flags(), q = J.z.mem, pc = J.z.pecas; if (f.treino_feito) abrePortao(true); else q.muro = J.obstaculo({ seg: [-16.2, -6.3, -16.2, -3.1, .5] }); q.jaula = J.obstaculo({ seg: [12.7, 2.9, 12.7, 5.3, .4] });
    for (const c of ['javali', 'sapo', 'coruja', 'lampreia']) if (pc['selo_' + c]) pc['selo_' + c].visible = false; if (f.selo_entregue && pc.selo_javali) pc.selo_javali.visible = true;
    zu.bilhete('tigela', 1.05, 10.4, 'Olhar a tigela', 1.5); zu.bilhete('contas', -9.0, -9.3, 'Ler o livro de contas', 1.9);
    if (!f.treino_feito) { J.gatilho({ x: -15, z: -4.7, r: 1.6, repete: true, f: () => emTreino() && UI.nota('O portão está descido') }); q.t = null; q.espera = 1.2; }
  },
  quadro(dt) {
    const f = flags(), q = J.z.mem, P = J.P, pc = J.z.pecas; if (f.selo_entregue && pc.selo_javali && !pc.selo_javali.visible) { pc.selo_javali.visible = true; const s = pc.selo_javali.position; J.faisca(s.x, s.y, s.z, 40, [1, .8, .35], { v: 1.6, g: -.4, s: .1, l: 1.4 }); J.brilha(s, [1, .7, .3], 6, 1.6, 1.4); SOM.toca('ferro', s.x, s.z); }
    if (f.treino_feito || J.modo !== 'jogo') return; if (q.espera > 0 && (q.espera -= dt) <= 0) comeca(passoAtual());
    /* passo 0: chegar perto do duque; a primeira conversa conta como parte do passo */
    if (passoAtual() === 0 && q.ativo) { const n = zu.quem('duque'), a = n ?? J.marca('espantalho'), d = Math.hypot(P.x - a.x, P.z - a.z); if (n && n.falar && !f.duque_visto) { if (d < 3.4 && !q.disse) { q.disse = true; P.vx = P.vz = 0; n.falar(n); } else if (d > 5) q.disse = false; } else if (d < 3.6) conta(0); }
  }
});
}
