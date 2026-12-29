/* Interface provisória: o módulo definitivo mantém estas mesmas funções. */
'use strict';
const UI = (() => {
  const $ = q => document.querySelector(q), vis = (e, on) => e.classList.toggle('some', !on); let tNota = 0, dica = null, chefe = null;
  return {
    inicia() {}, async capa() { J.recalcula(true); await J.vaiPara('arena', { x: 0, z: 6, yaw: 0 }); },
    jogando() { vis($('#hud'), true); }, carrega(n, f) { vis($('#carrega'), !!n); $('#carrega').textContent = n ? n + '… ' + f : ''; if (!n) vis($('#hud'), true); },
    quadro(d) { const P = J.P; $('#vida i').style.transform = `scaleX(${Math.max(0, P.vida / P.vidaMax)})`; $('#folego i').style.transform = `scaleX(${P.fol / P.folMax})`; $('#bolsa').textContent = `pão ${J.S.paes}  cobres ${J.S.cobres}  lascas ${J.S.lascas}`; if (chefe) $('#chefe i').style.transform = `scaleX(${Math.max(0, chefe.vida / chefe.vidaMax)})`; if ((tNota -= d) < 0) vis($('#nota'), false); },
    nota(t) { $('#nota').textContent = t; vis($('#nota'), true); tNota = 2.2; }, aviso(a, b = '', s = 3) { $('#nota').textContent = a + ' ' + b; vis($('#nota'), true); tNota = s; }, dica(t) { if (t === dica) return; dica = t; $('#dica').textContent = t ? 'E: ' + t : ''; vis($('#dica'), !!t); },
    chefe(e, titulo) { chefe = e; vis($('#chefe'), !!e); if (e) $('#chefe b').textContent = e.k.nome; }, cobres() {}, semFolego() {}, cena(on) { vis($('#hud'), !on); }, toque() {}, direcional() {},
    /* fala(npc, linhas, fim): linhas = textos ou { t, o: [[resposta, () => novasLinhas | nada]] } */
    fala(n, linhas, fim) { fim?.(); }, abre(q) {}, tecla(e, a) {}, morreu() { J.depois(1.6, () => J.renasce()); }
  };
})();
