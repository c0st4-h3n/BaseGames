/* Cavaleiro Chaleira: duelo opcional na ponte. Honrado, cortês e fervendo.
   J.dueloChaleira(n) troca o NPC pelo inimigo; vencido, ele não morre: ajoelha, concede (flag chaleira_vencido, 1 lasca) e volta a ser NPC amigo.
   Os tempos de hits e avanco são os mesmos do clipe em blender/chaleira.py (tabela AV): mudou aqui, mude lá. */
'use strict';
{
const { R, clamp, lerp, V3, PI, G } = J, P = J.P, { tom, ruido } = SOM;
/* ------------------------------------------------------------ sons: um aviso próprio por golpe */
const lata = (v, f = 1, t = 0, d = .22) => { [1, 1.72, 2.63].forEach((k, i) => tom(.075 / (i + 1) * v, .001, d / (1 + i * .5), 620 * k * f * R(.97, 1.03), 600 * k * f, 'triangle', t)); };
SOM.def('chal_tampa', v => { lata(v * .8, 1.5); lata(v * .5, 1.62, .06, .14); lata(v * .3, 1.7, .11, .1); ruido(.05 * v, .001, .04, 4200, 2200); });
SOM.def('chal_treme', v => { [0, .05, .1, .15, .2].forEach(t => lata(v * .4, R(1.4, 1.75), t, .08)); });
SOM.def('chal_toque', v => { lata(v, .8, 0, .7); ruido(.06 * v, .001, .04, 3600, 1800); });
SOM.def('chal_serve', v => { for (let i = 0; i < 6; i++) tom(.05 * v, .01, .06, R(380, 520), R(620, 900), 'sine', i * .07); ruido(.04 * v, .05, .4, 1400, 700, 'bandpass', 2); });
SOM.def('chal_concha', v => { lata(v * .7, .62, 0, .9); tom(.09 * v, .45, .25, 150, 420, 'triangle'); });                                    // concha sobe: nota que cresce
SOM.def('chal_varre', v => { ruido(.13 * v, .5, .16, 500, 2400, 'bandpass', 3); [0, .12, .24, .36].forEach(t => lata(v * .35, .9 + t, t, .1)); });     // tampa de panela raspa na armadura
SOM.def('chal_apito', v => { for (const [f, k] of [[1180, .055], [1196, .045], [2360, .018]]) tom(k * v, .72, .28, f * .42, f, 'sine'); ruido(.07 * v, .75, .2, 1800, 5200, 'bandpass', 1.4); });      // o apito é o aviso
SOM.def('chal_vapor', v => { ruido(.26 * v, .03, .75, 5200, 1700, 'bandpass', .7); ruido(.16 * v, .02, .6, 900, 300, 'lowpass'); });
SOM.def('chal_estouro', v => { ruido(.40 * v, .01, .9, 6000, 500, 'bandpass', .6); tom(.26 * v, .003, .4, 120, 40); lata(v, .7, .02, .9); for (const f of [1320, 1337]) tom(.05 * v, .02, 1.1, f, f * .7, 'sine'); });
SOM.def('chal_cisca', v => { ruido(.15 * v, .06, .12, 1500, 420, 'bandpass', 1.6); lata(v * .3, .7, .05, .1); });
SOM.def('chal_passada', v => { tom(.14 * v, .002, .1, 110, 55); lata(v * .4, 1.1, 0, .1); });
SOM.def('chal_bica', v => { tom(.10 * v, .12, .16, 260, 520, 'square'); lata(v * .5, 1.9, .05, .12); });
SOM.def('chal_testada', v => { lata(v * 1.4, .75, 0, .8); tom(.2 * v, .002, .12, 180, 60); });
SOM.def('chal_florete', v => { tom(.08 * v, .10, .14, 700, 1500, 'triangle'); ruido(.06 * v, .04, .1, 3000, 6200); });
SOM.def('chal_trinca', v => { lata(v * .8, .7, 0, .5); lata(v * .8, .84, .14, .5); lata(v * .8, 1.05, .28, .6); });
SOM.def('chal_ferve', v => { for (let i = 0; i < 16; i++) tom(.055 * v, .01, .07, R(160, 300), R(340, 620), 'sine', i * .085 * (1 - i * .012)); tom(.05 * v, 1.3, .15, 500, 1300, 'sine'); });
SOM.def('chal_chao', v => { tom(.34 * v, .002, .28, 110, 34); ruido(.26 * v, .002, .2, 1200, 130, 'lowpass'); lata(v, .5, 0, 1.1); });
SOM.def('chal_dor', v => { lata(v * .9, .9, 0, .3); tom(.06 * v, .01, .14, 720, 420, 'sine', .03); });
let calado = 0; const diz = (t, s = 2.4, cd = 6) => { if (J.t < calado || J.S.zona === 'arena' && J.manual) return; calado = J.t + cd; UI.legenda?.(t, s); };

/* ------------------------------------------------------------ vapor: sai do bico, na direção em que o bico aponta, e da fresta da tampa */
const a_ = V3(), b_ = V3(), BICO = [.013, .273, .489], ALEM = [.017, .36, .575], FRESTA = [0, .30, .15], VAP = [.52, .56, .68];
function bico(c) { c.ponto('head', BICO, a_); c.ponto('head', ALEM, b_); b_.sub(a_).normalize(); return a_; }
const sopro = (c, n, o = {}) => { bico(c); const v = o.v ?? .5; J.poeira(a_.x, a_.y, a_.z, n, { cor: o.cor ?? VAP, s: o.s ?? .13, v: o.esp ?? .12, l: o.l ?? .9, g: -.35, a: o.a ?? .34, cresce: o.cresce ?? 3.2, dir: [b_.x * v, b_.y * v, b_.z * v] }); };
const fresta = (c, n, o = {}) => { c.ponto('head', FRESTA, a_); J.poeira(a_.x, a_.y, a_.z, n, { cor: VAP, s: o.s ?? .16, v: o.v ?? .4, l: o.l ?? .7, g: -.5, a: o.a ?? .36, cresce: 2.8, dir: [0, .7, 0] }); };
/* usado também pelo NPC em web/npcs.js: respira pelo bico; falando, solta baforadas */
J.vaporChaleira = (c, dt, k = 1) => { if (R() < dt * 3.2 * k) sopro(c, 1, { v: .35 }); };

/* ------------------------------------------------------------ ajudas */
const som = (e, n) => SOM.toca(n, e.x, e.z), poe = (e, f, l = 0) => [e.x + Math.sin(e.yaw) * f + Math.cos(e.yaw) * l, e.z + Math.cos(e.yaw) * f - Math.sin(e.yaw) * l];
const folga = (e, sim, m = 1.28) => { const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz) || 1, q = Math.min(m, e.dA ?? m); if (sim && d < q) { e.x += dx / d * (q - d); e.z += dz / d * (q - d); } e.dA = sim ? Math.max(d, Math.min(q, m)) : d; };
const chao = (e, f, k = 1) => { const [x, z] = poe(e, f), y = J.alt(x, z); som(e, 'chal_chao'); J.poeira(x, y + .1, z, 7, { s: .7, v: 1.8 * k, cor: [.26, .24, .27], a: .55 }); J.faisca(x, y + .1, z, 14, [1, .72, .36], { v: 3.2, l: .4 }); if (e.d < 8) J.treme(.42 * k); };
/* névoa que o jato deixa: bafos grandes e lentos. Ele se esconde nela e sai em investida */
const nevoa = (e, f) => { const [x, z] = poe(e, f, R(-.7, .7)); J.poeira(x, J.alt(x, z) + R(.3, 1.1), z, 1, { cor: [.50, .55, .70], s: 1.35, v: .18, l: 4.6, g: -.02, a: .55, cresce: 1.5 }); };
const meia = e => e.vida <= e.vidaMax * .5;

const golpes = {
  /* fica na ponta dos pés com a concha no céu, despenca, crava no chão e dá dois puxões para soltar: a grande abertura dele */
  concha: { dur: 2.6, dano: 26, alcTotal: 3.4, hits: [{ t: [.92, 1.03], alc: 1.95, arco: 26 }], giroAte: .80, giro: 3.2, avanco: [[.12, .44, .30, 180], [.74, .94, 1.15]], de: [.2, 2.3], ang: 35, peso: 3, cd: 2.2, rec: [.2, .5], empurra: 6, som: 'chal_concha',
    eventos: [[.80, 'pesado'], [.93, e => chao(e, 1.5)], [1.30, 'chal_cisca'], [1.62, 'chal_cisca'], [1.80, e => { som(e, 'chal_tampa'); const [x, z] = poe(e, 1.35); J.poeira(x, J.alt(x, z) + .1, z, 4, { s: .5, v: 1.2, cor: [.26, .24, .27], a: .5 }); }], [1.30, () => R() < .5 && diz('Um momento. Prendeu.', 2, 14)]], quadro(e, dt, a, t) { folga(e, t > .7 && t < 1.8, 1.92); } },
  /* some com a tampa de panela atrás da cintura e varre tudo, deitada */
  varrida: { dur: 2.0, dano: 20, alcTotal: 3, hits: [{ t: [.83, .96], alc: 1.8, arco: 82 }], giroAte: .70, giro: 2.8, avanco: [[.14, .50, .20, 180], [.70, .92, .95]], de: [0, 1.7], ang: 70, peso: 2.4, cd: 2.6, rec: [.25, .6], empurra: 6, som: 'chal_varre', segue: e => e.fase === 2 && R() < .45 && e.d < 2.9 ? 'cutucada' : null, eventos: [[.76, 'varrida'], [.98, 'chal_tampa']], quadro(e, dt, a, t) { folga(e, t > .66, 1.5); } },
  /* enche até quase estourar (o apito é o aviso) e sopra girando a cabeça. Não dá para bloquear vapor */
  jato: { dur: 3.0, dano: 10, alcTotal: 4.4, hits: [{ t: [1.10, 1.20], alc: 3.5, arco: 24 }, { t: [1.36, 1.46], alc: 3.6, arco: 24 }, { t: [1.62, 1.72], alc: 3.6, arco: 24 }], bloqueavel: false, aparavel: false, giroAte: .98, giro: 2.4, avanco: [[1.02, 1.80, .30, 180]], de: [.6, 3.4], ang: 40, peso: 1.9, cd: 9, rec: [.2, .5], empurra: 3, som: 'chal_apito',
    eventos: [[.98, () => diz('Com licença.', 1.6, 20)], [1.04, 'chal_vapor'], [1.42, 'chal_vapor'], [2.0, 'chal_tampa']], fim(e) { e.quer = e.d > 2.4 ? 'investida' : null; },
    quadro(e, dt, a, t) { const c = e.c; if (t < 1 && R() < dt * 22 * t) fresta(c, 1, { a: .3 * t + .1 }); if (t > 1.05 && t < 1.76) { sopro(c, R() < dt * 65 ? 1 : 0, { v: 6.4, esp: .5, s: .32, l: .60, a: .85, cresce: 5, cor: [.78, .84, 1] }); if (R() < dt * 16) nevoa(e, R(1.2, 3.8)); } if (t > 1.95 && t < 2.6 && R() < dt * 9) fresta(c, 1); } },
  /* cisca o chão como touro e dispara atrás da tampa. Se errar e achar o muro, bate de cara */
  investida: { dur: 2.9, dano: 24, alcTotal: 6.6, hits: [{ t: [1.0, 1.70], alc: 1.3, larg: .48 }], giroAte: .92, giro: 3.6, avanco: [[.30, .80, .35, 180], [.98, 1.72, 6.2]], de: [2.4, 7.5], ang: 30, peso: 2.6, cd: 6, rec: [.2, .5], empurra: 11, som: 'chal_cisca',
    eventos: [[.40, e => { som(e, 'chal_cisca'); pe(e, -.5); }], [.68, e => { som(e, 'chal_cisca'); pe(e, -.5); }], [.84, 'chal_treme'], [1.0, 'pesado'], ...[1.10, 1.25, 1.40, 1.55, 1.70].map(t => [t, e => { som(e, 'chal_passada'); pe(e, -.2); if (e.d < 6) J.treme(.14); }]), [1.82, 'chal_cisca'], [2.1, 'chal_tampa']],
    entra(e) { e.g = Object.create(e.g); }, quadro(e, dt, a, t) { const f = Math.abs(e.da) < .65; e.g.atravessa = !f; if (f) folga(e, t > .98 && t < 1.8, 1.5); else e.dA = undefined; if (t > 1.72 && t < 1.95 && R() < dt * 30) pe(e, .3); if (t > 1.12 && t < 1.74 && e.tocou) { som(e, 'chal_testada'); som(e, 'chal_tampa'); if (e.d < 9) J.treme(.5); e.vx = -Math.sin(e.yaw) * 3; e.vz = -Math.cos(e.yaw) * 3; e.abre(2.0); diz('Muro. Anotado.', 2, 16); } } },
  /* o jogador colou nele: empina e martela com o bico. Dói nos dois */
  bicada: { dur: 1.6, dano: 16, alcTotal: 2, hits: [{ t: [.54, .64], alc: 1.35, arco: 34 }], giroAte: .42, giro: 4, avanco: [[.08, .36, .18, 180], [.42, .56, .55]], de: [0, .95], ang: 50, peso: 2.6, cd: 3.2, rec: [.4, .8], empurra: 5, som: 'chal_bica', segue: e => e.fase === 2 && R() < .4 && e.d < 2.2 ? 'varrida' : null, eventos: [[.48, 'golpe'], [.60, 'chal_testada'], [.88, 'chal_tampa']], quadro(e, dt, a, t) { folga(e, t > .42 && t < 1.2, 1.38); } },
  /* a concha vira florete: sai de trás da tampa, rápida e reta */
  cutucada: { dur: 1.2, dano: 16, alcTotal: 3, hits: [{ t: [.47, .57], alc: 2.05, larg: .26 }], giroAte: .36, giro: 5, avanco: [[.08, .32, .18, 180], [.38, .50, .85]], de: [.6, 2.4], ang: 26, peso: e => e.fase === 2 ? 2.2 : 1, cd: 1.8, rec: [.3, .7], ritmo: .88, empurra: 3, som: 'chal_florete', eventos: [[.42, 'estocada']], quadro(e, dt, a, t) { folga(e, t > .36 && t < .9, 2.05); } },
  /* fecha a guarda atrás da tampa. Bater nela rende uma cutucada de volta; golpe pesado abre */
  guarda: { dur: 1.7, hits: [], giroAte: 1.7, giro: 5, de: [0, 3], ang: 60, peso: e => e.fase === 2 ? .7 : 1.5, cd: 5, rec: [.1, .35], som: 'chal_toque', quadro(e, dt, a, t) { e.emGuarda = t > .14 && t < 1.55; if (e.revida && t > e.revida) { e.revida = 0; e.emGuarda = false; e.golpeia('cutucada'); } }, entra(e) { e.revida = 0; }, fim(e) { e.emGuarda = false; } },
  /* metade da vida: treme, bate os pés e estoura */
  ferve: { so: true, dur: 2.8, dano: 15, alcTotal: 3.2, hits: [{ t: [1.49, 1.62], raio: 2.35, frente: 0 }], aparavel: false, giroAte: 1.4, giro: 1.5, rec: [.2, .5], empurra: 10, som: 'chal_ferve',
    eventos: [[.72, 'chal_passada'], [1.20, 'chal_passada'], [.35, 'chal_treme'], [.8, 'chal_treme'], [1.1, 'chal_treme'], [1.50, e => { e.fase = 2; som(e, 'chal_estouro'); J.treme(.7); J.onda({ x: e.x, z: e.z, r1: 2.9, dur: .5, largura: 0, cor: [.8, .85, 1] }); for (let i = 0; i < 14; i++) { const q = i / 14 * 2 * PI; J.poeira(e.x + Math.sin(q) * .5, J.alt(e.x, e.z) + R(.4, 1.6), e.z + Math.cos(q) * .5, 1, { cor: VAP, s: .7, v: .2, l: 1.1, g: -.1, a: .5, cresce: 2.6, dir: [Math.sin(q) * 3.6, .3, Math.cos(q) * 3.6] }); } }], [1.9, () => diz('Perdão. Ferveu.', 2.4, 3)]],
    quadro(e, dt, a, t) { if (t < 1.5 && R() < dt * 26 * t) fresta(e.c, 1, { v: .7 }); } },
  /* só fervendo: concha na horizontal, soco de tampa, salto com a concha */
  trinca: { fase: 2, dur: 3.2, dano: 18, alcTotal: 3.6, hits: [{ t: [.80, .92], alc: 1.95, arco: 70 }, { t: [1.28, 1.39], alc: 1.5, larg: .42, dano: 15, empurra: 7 }, { t: [2.04, 2.16], raio: 1.05, frente: 1.5, dano: 25, empurra: 7 }], giroAte: 1.94, giro: 2.6, avanco: [[.10, .42, .20, 180], [.70, .86, .75], [1.12, 1.32, .65], [1.72, 2.04, 1.05]], de: [0, 2.5], ang: 45, peso: 3, cd: 5, rec: [.4, .8], empurra: 4, som: 'chal_trinca',
    eventos: [[.74, 'varrida'], [1.14, 'chal_treme'], [1.24, 'golpe'], [1.33, 'chal_toque'], [1.56, 'chal_concha'], [1.94, 'pesado'], [2.05, e => { chao(e, 1.45, 1.25); const [x, z] = poe(e, 1.45); J.onda({ x, z, r0: .3, r1: 1.6, dur: .35, largura: 0, cor: [1, .7, .4] }); }]], quadro(e, dt, a, t) { folga(e, t > .66, t < 1.05 ? 1.75 : t < 1.6 ? 1.42 : 1.8); } }
};
const pe = (e, f) => { const [x, z] = poe(e, f, R(-.15, .15)); J.poeira(x, J.alt(x, z) + .05, z, 2, { s: .4, v: .8, cor: [.26, .24, .27], a: .45, l: .7 }); };

/* ------------------------------------------------------------ rendição e volta a ser NPC */
function concede(e) {
  if (!e.vivo) return; e.vivo = false; e.vida = 1; e.intocavel = true; e.emGuarda = false; e.g = null; e.post = 0; e.muda('rende'); e.anim('rende', { force: true, mix: .1 }); som(e, 'chal_estouro'); som(e, 'abre'); J.lento(.25, 1);
  if (J.chefeAtual === e) { J.chefeAtual = null; UI.chefe(null); } (e.muros ?? []).forEach(J.semObstaculo); e.muros = null; SOM.musica?.('zona');
  J.projeteis.forEach(q => { if (q.de === e) q.fora = true; }); if (J.S.flags.chaleira_vencido) return; J.S.flags.chaleira_vencido = 1; J.lasca(1); J.emite('chaleira_vencido', e); J.salva();
}
const CONCEDE = ['Basta. Eu concedo.', 'Lutou bem. Pediu licença antes. Quase ninguém pede.', 'Tome esta lasca. Era do meu brasão. Eu não lembro mais o que tinha desenhado.', 'A ponte é sua. Volte para conversar. Eu passo o caldo.'];
function amigo(e, ajoelha) {
  const base = e.duelo ?? { ...NPCS.chaleira, quem: 'chaleira' }; J.inimigos = J.inimigos.filter(q => q !== e); e.remove(); e.fora = true; const n = J.npc({ ...base, x: e.x, z: e.z, yaw: e.yaw, dy: e.dy, anim: ajoelha ? 'rendido' : 'espera' }); if (!n) return; n.quadroF(n, 0); if (base.casa) n.yaw0 = base.casa[2]; if (!ajoelha) return n;      // quadroF(n, 0) só prepara: n.postura e n.gesto passam a existir
  const q0 = n.quadro; n.postura('rendido', 'falarende', []); n.vira = false; n.quadro = { d: 1.75, cy: 1.35, y: 1.30, lado: -.14 }; n.c.play('rendido', { force: true, mix: 0, at: 0 });
  const levanta = () => { n.quadro = q0; n.postura('espera', 'fala', base.gestos); n.vira = undefined; n.gesto('levanta'); J.vaporChaleira(n.c, 1, 9); };
  J.depois(.7, () => { if (J.modo === 'jogo' && Math.hypot(P.x - n.x, P.z - n.z) < 9 && UI.fala) UI.fala(n, CONCEDE, levanta); else levanta(); }); return n;
}
const estados = {
  rende: { quadro(e, dt) { e.vira(1.5, dt); if (e.et > .95 && !e.caiu) { e.caiu = true; som(e, 'chal_chao'); som(e, 'chal_tampa'); pe(e, .2); } if (R() < dt * 14) fresta(e.c, 1); if (e.et > 2.58) { e.muda('rendido'); e.anim('rendido', { force: true, mix: 0 }); } } },
  rendido: { quadro(e, dt) { if (e.et > .1 && !e.trocou) { e.trocou = true; J.depois(0, () => { if (J.inimigos.includes(e)) amigo(e, true); }); } } }
};

J.tipo('chaleira', {
  malha: 'chaleira', nome: 'Cavaleiro Chaleira', titulo: 'Guardião de uma ponte só', chefe: true, vida: 260, postura: 120, raio: .5, altura: 2.1, peso: 2.4, vel: 1.75, velCorre: 3.9, velRonda: 1.2, giro: 4.5, prefere: 1.35, cobres: 0, mat: 'ferro', cor: [1, .74, .4], po: [.4, .42, .5], somAlerta: 'chal_toque',
  opt: { warm: .35, key: 1.05, fill: .8 }, rec: [.3, .7], golpes, estados, dorT: .46,
  molas: { pencaF: { k: 60, a: 3.4, g: 7, max: 42 }, pencaT: { k: 60, a: 3.4, g: 7, max: 42 }, pencaR: { k: 60, a: 3.4, g: 7, max: 42 }, pencaL: { k: 60, a: 3.4, g: 7, max: 42 } },
  ritmo: e => e.fase === 2 && e.gn !== 'ferve' ? 1.18 : 1,
  /* armadura de panela: só leva dano cheio aberto ou com a concha presa no chão */
  defesa: e => e.est === 'aberto' || e.est === 'golpe' && e.gn === 'concha' && e.gt > 1.05 && e.gt < 1.9 ? 1 : .76,
  nasce(e) { e.fase = 1; e.morre = () => concede(e); e.vap = 0; },
  cerebro(e, dt) {
    if (e.fase === 1 && meia(e)) return e.golpeia('ferve'); if (e.quer && e.cd <= .1) { const q = e.quer; e.quer = null; if (e.d > 2.6 && e.d < 8 && Math.abs(e.da) < .8) return e.golpeia(q); }
    J.cerebro(e, dt);
  },
  aoLevar(e, i) { if (i.final > 10) { som(e, 'chal_dor'); fresta(e.c, 1); } if (e.fase === 1 && meia(e) && e.est === 'golpe' && e.gn !== 'ferve') e.golpeia('ferve'); },
  aoGuardar(e, i) { if (!e.revida && e.gn === 'guarda') e.revida = Math.min(1.5, e.gt + .10); som(e, 'chal_toque'); },
  aoFechar(e) { if (e.fase === 1 && meia(e)) e.golpeia('ferve'); },
  sempre(e, dt) {
    if (e.emGuarda && !(e.est === 'golpe' && e.gn === 'guarda')) e.emGuarda = false; if (!e.vivo) return; const q = e.fase === 2;
    J.vaporChaleira(e.c, dt, q ? 3 : 1); if (q) { if (R() < dt * 6) fresta(e.c, 1); e.vap -= dt; if (e.vap < 0) { e.vap = R(.9, 2); som(e, 'chal_treme'); } }
    /* fervendo, a tampa nunca para */
    const s = e.c.add.tampa ??= new J.T.Quaternion(), g = q && e.gn !== 'ferve' ? -Math.abs(Math.sin(J.t * 27)) * (5 + 5 * Math.sin(J.t * 3.1)) * G : 0; s.set(Math.sin(g / 2), 0, 0, Math.cos(g / 2));
  }
});

/* ------------------------------------------------------------ J.dueloChaleira(n): n = o NPC com quem se acabou de falar (opcional) */
const muros = () => J.z.id === 'coutada' ? [[-26.8, -18.3, -21.2, -18.3, .5], [-26.8, -30.7, -21.2, -30.7, .5]] : [];
J.dueloChaleira = n => {
  n ??= J.npcs.find(q => q.quem === 'chaleira' || q.nome === 'Cavaleiro Chaleira'); if (!n || J.chefeAtual || !J.K.chaleira) return null;
  const { c, som: sb, alvo, v, gesto, diz: _d, postura: _p, ...o } = n; o.casa ??= [n.x, n.z, n.yaw0]; J.cena.remove(c.root); J.cena.remove(sb); alvo && J.semInteragivel(alvo); J.npcs = J.npcs.filter(q => q !== n);
  const e = J.cria('chaleira', { x: n.x, z: n.z, yaw: c.root.rotation.y }); e.duelo = o; e.dy = n.dy ?? 0; e.muda('alerta'); e.anim('alerta', { force: true, mix: 0 }); e.cd = .7; som(e, 'chal_toque'); J.depois(1.0, () => diz('Em guarda. Por gentileza.', 2.6, 4)); J.chefe(e, { muros: muros() });
  /* se o jogador morrer ou descansar no meio, os inimigos são recriados sem ele: o cavaleiro volta para o lugar, como se nada fosse */
  if (!J.z.mem.voltaChaleira) { J.z.mem.voltaChaleira = true; const z = J.z; J.quadros.push(() => { if (J.z !== z) return; const d = z.mem.duelo; if (d && !d.trocou && !J.inimigos.includes(d)) { z.mem.duelo = null; (d.muros ?? []).forEach(J.semObstaculo); d.muros = null; if (!J.npcs.some(q => q.quem === 'chaleira')) J.npc({ ...d.duelo, x: d.duelo.casa[0], z: d.duelo.casa[1], yaw: d.duelo.casa[2], anim: 'espera' }); } }); }
  J.z.mem.duelo = e; return e;
};
}
