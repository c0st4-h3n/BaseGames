/* Formas do garfo, golpes do jogador e árvore de aprimoramento. */
'use strict';
/* FORMAS[id] = { nome, no: nó que libera, ramo, malhas: [por estágio], leves: [golpes do combo], pesado, carga: clipe, secundario: 'bloqueio' | nome em J.secundarios, guarda, rastro: [m, m] no cabo, cor } */
const FORMAS = {
  estabulo: { nome: 'Forcado de Estábulo', malhas: ['g_estabulo'], leves: ['est1', 'est2'], pesado: 'estP', carga: 'carga', secundario: 'bloqueio', guarda: 'estabulo', rastro: [.62, 1.06], cor: [.42, .50, .78] }
};
/* GOLPES[id] = { clipe, dur, leve, prep: s até decidir se é golpe segurado, hits: [{ t: [s, s], dano, postura, alc: m além do corpo do inimigo, arco: meio ângulo em graus, quebra, empurra, congela, costas }],
   fol, cancela: s em que aceita o próximo golpe, esquivaEm, avanco: [[t0, t1, m]], som, somEm, firme: não é interrompido, vel, entra(), quadro(dt, t0, t1), sai() } */
const GOLPES = {
  est1: { dur: .56, leve: true, prep: .10, hits: [{ t: [.165, .24], dano: 10, postura: 9, alc: 2.15, arco: 15, empurra: 1.6 }], fol: 13, cancela: .33, esquivaEm: .28, avanco: [[.10, .20, .55]], som: 'estocada', somEm: .12 },
  est2: { dur: .60, leve: true, prep: .12, hits: [{ t: [.19, .28], dano: 11, postura: 11, alc: 1.85, arco: 62, empurra: 1.8 }], fol: 14, cancela: .38, esquivaEm: .32, avanco: [[.12, .23, .4]], som: 'varrida', somEm: .14 },
  estP: { dur: .92, hits: [{ t: [.15, .24], dano: 26, postura: 34, alc: 2.0, arco: 26, quebra: true, empurra: 3.4, congela: .09, treme: .7 }], fol: 27, cancela: .62, esquivaEm: .52, avanco: [[.05, .2, .7]], som: 'pesado', somEm: .06 }
};
J.estagio = f => { const r = FORMAS[f]?.ramo; return r ? Object.keys(ARVORE.nos).filter(n => ARVORE.nos[n].ramo === r && J.S.nos[n]).length : 1; };
const ARVORE = { ramos: {}, nos: {} };
