/* O Pavilhão de Caça: pátio com dois encontros, salão de troféus, despensa escondida, altar e a sala do Barão.
   A porta do Barão começa erguida; cai quando o jogador entra e só sobe de novo com ele morto. Quem morre na luta acorda diante da porta. */
'use strict';
{
const zu = J.zu, F = () => J.S.flags, aqui = () => J.z?.id === 'pavilhao', ALTO = 4.15, PORTA = [-1.75, -20.9, 1.75, -20.9, .55];
SOM.def('tabuas', v => { for (let i = 0; i < 4; i++) { SOM.ruido(.4 * v, .001, .12, 2600 - i * 400, 300, 'bandpass', 1, i * .05); SOM.tom(.2 * v, .001, .1, 210 - i * 30, 80, 'square', i * .05); } });
SOM.def('estala', v => { SOM.ruido(.10 * v, .001, .04, 2600, 900, 'bandpass', 3); SOM.tom(.03 * v, .001, .03, 900, 300, 'square'); });
const luta = () => J.inimigos.find(e => e.tipo === 'barao');
function abrePorta(ja) { const q = J.z.mem; if (q.aberta) return; q.aberta = true; zu.ergue('porta_barao', ALTO, ja ? 0 : 3, ja ? null : 'grade'); }
function fechaPorta() { const q = J.z.mem; q.aberta = false; zu.ergue('porta_barao', 0, .42, null, () => { if (!aqui()) return; SOM.toca('grade_cai', 0, -20.9); J.treme(.7); J.poeira(0, .2, -20.9, 14, { s: .9, v: 2.2, cor: [.30, .24, .22] }); }); }
function comeca() {
  const e = luta(), q = J.z.mem; if (!e || !e.vivo || q.lutando || F().barao_morto) return; q.lutando = true; e.intocavel = false; fechaPorta(); const a = J.marca('antessala'); J.S.altar = { zona: 'pavilhao', x: a.x, z: a.z, yaw: a.yaw, id: 'pavilhao' }; J.salva(); J.chefe(e, { muros: [PORTA] });
}
function venceu() { if (!aqui()) return; const q = J.z.mem; if (q.venceu) return; q.venceu = true; q.lutando = false; F().barao_morto = 1; J.salva(); J.depois(1.2, () => aqui() && abrePorta()); }
J.on('barao_morto', venceu); J.on('morte', e => { if (e.tipo === 'barao' && aqui()) J.depois(9, venceu); });      // se a fala final não avisar, a porta abre do mesmo jeito
/* mundo aberto: dá para chegar aqui pela mata, sem passar por Montaria. O portão de fora só sobe depois dela */
function portaoDeFora() {
  const g = J.z.pecas.portao_fora; if (!J.z.aberto || !g) return; if (F().montaria_morta) { zu.ergue('portao_fora', J.z.mundo.sobe ?? 3.6, 0); return; } const z = g.position.z;
  J.obstaculo({ seg: [-2.6, z, 2.6, z, .55], ativo: true }); J.interagivel({ x: 0, z: z + 1.1, r: 2.4, texto: 'Bater no portão', f: () => { SOM.toca('ferro', 0, z); UI.nota('Trancado. Do outro lado alguém ri: "a caça ainda não acabou"'); } });
}
J.zona('pavilhao', {
  nome: 'O Pavilhão de Caça', arquivo: 'z_pavilhao', get frase() { return typeof HIST !== 'undefined' && HIST.zonas?.pavilhao?.frase || 'Limpe os pés. O tapete já foi alguém.'; }, corNevoa: [.24, .20, .50],
  climas: [
    { x: 0, z: 17, fog: [.155, .12, .33], fog2: [.20, .15, .45], ceu: [.80, .86, .94], perto: 6, longe: 60, lua: [.72, .55, 1.26], amb: [.17, .16, .34], chao: [.03, .11, .08] },
    { x: 0, z: 29, fog: [.14, .125, .33], fog2: [.18, .15, .45], ceu: [.80, .86, .94], perto: 5, longe: 56, lua: [.70, .55, 1.26], amb: [.16, .165, .34], chao: [.03, .12, .09] },
    { x: 0, z: -2.5, fog: [.115, .060, .075], fog2: [.17, .085, .10], perto: 5, longe: 48, lua: [.17, .12, .20], amb: [.27, .18, .19], chao: [.08, .045, .03] },
    { x: 0, z: -13, fog: [.115, .056, .065], fog2: [.17, .08, .09], perto: 5, longe: 48, lua: [.15, .10, .17], amb: [.27, .175, .18], chao: [.08, .045, .03] },
    { x: 0, z: -28, fog: [.135, .062, .060], fog2: [.20, .085, .08], perto: 7, longe: 52, lua: [.16, .10, .15], amb: [.215, .14, .15], chao: [.10, .05, .03] }
  ],
  nevoa: [[-6, 20, 7], [6, 11, 7], [0, 28, 6]], personagens: ['sabujo'],
  inimigos: [
    { tipo: 'batedor', em: 'bat1', id: 'bat1', rota: ['r1a', 'r1b', 'r1c'] }, { tipo: 'sabujo', em: 'sab1', id: 'sab1' },
    { tipo: 'monteiro', em: 'mon1', id: 'mon1', unico: true, rota: ['rm1', 'rm2'] },
    { tipo: 'barao', em: 'barao', id: 'barao', unico: true, quieto: true, se: S => !S.flags.barao_morto }],
  altares: [{ em: 'altar', id: 'pavilhao', nome: 'Altar do Pavilhão' }],
  itens: [{ id: 's1', em: 'segredo1', lascas: 1, cobres: 40, texto: 'Pegar a lasca' }],
  saidas: [{ em: 'saida_coutada', para: 'coutada', chega: 'de_pavilhao', texto: 'Voltar à Coutada', r: 2.4 }],
  gatilhos: [{ em: 'entrada_barao', r: 1.7, repete: true, f: comeca }],
  entra() {
    portaoDeFora(); abrePorta(true); const m = J.marca('vinho'); m && zu.bilhete('vinho', m.x, m.z, 'Ler a carta', 1.8);
    J.quebravel({ peca: 'tabuas', id: 'despensa', seg: [-4.6, -7.6, -4.6, -9.4, .5], r: 1, por: ['pesado', 'selo'], aviso: 'Tábuas soltas. Um golpe pesado quebra', f: () => { SOM.toca('tabuas', -4.6, -8.5); J.poeira(-4.6, 1, -8.5, 16, { s: .8, v: 2, cor: [.34, .25, .18] }); for (let i = 0; i < 14; i++) J.faisca(-4.5, .4 + i * .13, -8.5 + (i % 5 - 2) * .3, 1, [.6, .35, .15], { v: 3, g: 6, s: .07 }); UI.nota('Uma despensa'); } });
  },
  quadro(dt) {
    const q = J.z.mem; if (F().barao_morto && !q.lutando && !q.aberta) abrePorta(); if (J.modo !== 'jogo') return;
    if (!q.lutando && !F().barao_morto) { const e = luta(); if (e) e.intocavel = true; if (J.P.z < -22.7 && (!J.z.aberto || J.gradeZ('d', J.P.x, J.P.z) < .8)) comeca(); }      // ninguém contorna a entrada rente à parede, nem acorda o Barão de fora da sala
    if ((q.fogo = (q.fogo ?? 0) - dt) <= 0) { q.fogo = .12 + Math.random() * .5; const l = [[0, -33.8, 1.2], [-4.6, 14.6, .5]]; for (const [x, z, y] of l) if (Math.hypot(J.P.x - x, J.P.z - z) < 18) { SOM.toca('estala', x, z); J.faisca(x + (Math.random() - .5) * 1.6, y, z, 2, [1, .55, .15], { v: .9, g: -1.2, s: .05, l: 1.5 }); } }
  }
});
}
