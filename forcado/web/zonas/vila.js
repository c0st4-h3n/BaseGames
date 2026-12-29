/* Vila de Poeira: centro do jogo. Sem inimigos. Muda com a história: Jonas volta para casa; depois do Barão a praça acende e a corda da forca some. */
'use strict';
{
const zu = J.zu, F = () => J.S.flags, jonasEmCasa = S => S.flags.jonas_solto || S.flags.jonas_entregue;
SOM.def('martelo', v => { SOM.tom(.13 * v, .001, .7, 1480, 1430, 'triangle'); SOM.tom(.07 * v, .001, .4, 2310, 2290, 'sine'); SOM.ruido(.12 * v, .001, .05, 3000, 900, 'bandpass', 2); });
SOM.def('corvo', v => { for (let i = 0; i < 2; i++) { SOM.tom(.05 * v, .01, .20, 560, 380, 'sawtooth', i * .27); SOM.ruido(.05 * v, .01, .18, 1500, 800, 'bandpass', 3, i * .27); } });
J.zona('vila', {
  nome: 'Vila de Poeira', arquivo: 'z_vila', get frase() { return typeof HIST !== 'undefined' && HIST.zonas?.vila?.frase || 'Todo mundo aqui deve alguma coisa.'; },
  climas: [
    { x: 0, z: 0, fog: [.16, .13, .34], fog2: [.20, .155, .45], ceu: [.76, .85, .92], perto: 7, longe: 66, lua: [.74, .58, 1.30], amb: [.175, .175, .36], chao: [.03, .12, .09] },
    { x: 0, z: -25.5, fog: [.10, .06, .13], fog2: [.14, .08, .18], perto: 5, longe: 46, lua: [.34, .24, .50], amb: [.17, .13, .22], chao: [.06, .06, .05] },
    { x: 15, z: 2.4, fog: [.17, .115, .27], fog2: [.22, .15, .36], ceu: [.76, .85, .92], perto: 7, longe: 60, lua: [.62, .48, 1.0], amb: [.18, .15, .28], chao: [.05, .09, .06] },
    { x: 1, z: 21, fog: [.17, .15, .31], fog2: [.21, .17, .42], ceu: [.72, .82, .9], perto: 4, longe: 46, lua: [.70, .60, 1.16], amb: [.17, .18, .33], chao: [.03, .13, .08] }
  ],
  nevoa: [[-4, 6, 8], [1, 20, 9], [-9.5, -25, 7], [-22, 5, 7], [16, -15, 6]],
  get npcs() { return [...zu.npc('monge', 'monge'), ...zu.npc('dita', 'dita'), ...zu.npc('quiteria', 'quiteria'), ...zu.npc('caranguejo', 'caranguejo'), ...zu.npc('jonas', 'jonas', { se: jonasEmCasa })]; },
  altares: [{ em: 'altar', id: 'vila' }],
  itens: [{ id: 's1', em: 'segredo1', lascas: 1, texto: 'Pegar a lasca' }, { id: 's2', em: 'segredo2', paes: 1, cobres: 25, texto: 'Pegar o farnel', cor: [.95, .7, .35] }],
  saidas: [{ em: 'saida_canil', para: 'canil', chega: 'de_vila', texto: 'Subir ao canil', r: 2.6 }, { em: 'saida_coutada', para: 'coutada', chega: 'de_vila', texto: 'Entrar na Coutada', r: 2.8 }],
  entra() {
    const q = J.z.mem, m = J.marca; q.bate = 1; q.corvo = 6; festa(!!F().barao_morto); for (const [id, t] of [['edital', 'Ler o edital'], ['sopa', 'Olhar a panela']]) { const p = m(id); p && zu.bilhete(id, p.x, p.z, t, 1.9); }
  },
  quadro(dt) {
    const q = J.z.mem, f = F(); if (!!f.barao_morto !== q.festa) festa(!!f.barao_morto);
    if (jonasEmCasa(J.S) && !zu.quem('jonas') && zu.npc('jonas', 'jonas').length) { const p = J.marca('jonas'); J.npc({ ...zu.npc('jonas', 'jonas')[0], x: p.x, z: p.z, yaw: p.yawP }); }
    /* a Dita martela quando ninguém fala com ela: três batidas e uma pausa, com faísca na bigorna */
    if (J.modo === 'jogo' && (q.bate -= dt) <= 0) { q.k = ((q.k ?? 0) + 1) % 4; q.bate = q.k ? .62 : 2.6; const x = 16.05, z = 2.5; if (q.k && Math.hypot(J.P.x - x, J.P.z - z) > 3.2) { SOM.toca('martelo', x, z); J.faisca(x, .92, z, 5, [1, .55, .15], { v: 1.6, g: 4, s: .05, l: .5 }); } }
    if ((q.corvo -= dt) <= 0) { q.corvo = 9 + Math.random() * 14; const a = Math.random() * 6.28; SOM.toca('corvo', J.P.x + Math.cos(a) * 14, J.P.z + Math.sin(a) * 14); }
  }
});
function festa(on) { const pc = J.z.pecas; J.z.mem.festa = on; if (pc.luz_festa) pc.luz_festa.visible = on; if (pc.laco) pc.laco.visible = !on; zu.luzes('festa', on); }
}
