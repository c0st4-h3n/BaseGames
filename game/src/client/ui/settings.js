// Configurações e ajuda.
import { h } from './dom.js';
import { ico } from './icons.js';

export function createSettings(U) {
  const { state, bus } = U, S = state.settings;
  const save = () => { state.saveSettings(); bus.emit('settings:changed'); };
  const win = U.wm.create({ id: 'settings', title: 'Configurações', icon: 'gear', cls: 'w-set', onOpen: () => sync(), modal: true, blocking: true });
  const on = (k) => (k === 'postfx' ? S.postfx !== false : !!S[k]); // postfx: ausente = ligado
  const syncs = []; const sync = () => syncs.forEach((f) => f());
  const seg = (key, opts) => { const b = opts.map(([v, t]) => h('button', { text: t, onclick: () => { S[key] = v; U.sound('click'); save(); sync(); } })); syncs.push(() => b.forEach((x, i) => { const on = S[key] === opts[i][0]; x.classList.toggle('on', on); x.setAttribute('aria-pressed', String(on)); })); return h('div.seg', { role: 'group' }, b); };
  const range = (key, label, ic) => { const out = h('b.rg-v'); const i = h('input', { type: 'range', min: 0, max: 100, step: 1, 'aria-label': label, oninput: () => { S[key] = i.value / 100; paint(); bus.emit('settings:changed'); }, onchange: () => { save(); U.sound('click'); } }); const paint = () => { out.textContent = Math.round(S[key] * 100) + '%'; i.style.setProperty('--v', S[key] * 100 + '%'); }; syncs.push(() => { i.value = S[key] * 100; paint(); }); return h('div.set-r.rg', null, h('span', { html: ico(ic) + label }), i, out); };
  const tog = (key, label, sub) => { const b = h('button.tog', { role: 'switch', 'aria-label': label, onclick: () => { S[key] = !on(key); U.sound('click'); save(); sync(); } }, h('i')); syncs.push(() => { b.classList.toggle('on', on(key)); b.setAttribute('aria-checked', String(on(key))); }); return h('div.set-r', null, h('span.set-l', null, label, sub ? h('small', { text: sub }) : null), b); };
  const qn = { low: 'baixa', medium: 'média', high: 'alta' }, qi = h('small.set-n'); syncs.push(() => { qi.textContent = S.quality === 'auto' ? `Ajustada ao seu aparelho. Agora: ${qn[state.quality] || 'média'}.` : S.quality === 'high' ? 'Mais bonita, exige mais do aparelho.' : S.quality === 'low' ? 'Mais leve, poupa bateria.' : 'Equilíbrio entre visual e desempenho.'; }); bus.on('quality:changed', () => { if (win.isOpen()) sync(); });
  const d = document, canFull = d.fullscreenEnabled || d.webkitFullscreenEnabled;
  const full = canFull ? h('button.btn', { html: ico('full') + '<span>Tela cheia</span>', onclick: () => { U.sound('click'); try { const e = d.documentElement; if (d.fullscreenElement || d.webkitFullscreenElement) (d.exitFullscreen || d.webkitExitFullscreen).call(d); else { const p = (e.requestFullscreen || e.webkitRequestFullscreen).call(e); p?.catch?.(() => U.notify.toast('A tela cheia não está disponível aqui', 'info')); } } catch { U.notify.toast('A tela cheia não está disponível aqui', 'info'); } } }) : null;
  win.body.append(
    h('div.set-links', null, full, h('button.btn', { html: ico('map') + '<span>Mapa</span>', onclick: () => { win.close(true); U.open('map'); } }), h('button.btn', { html: ico('help') + '<span>Ajuda</span>', onclick: () => { win.close(true); U.open('help'); } })),
    h('h4', { text: 'Imagem' }), h('div.set-r.col', null, h('span', { text: 'Qualidade gráfica' }), seg('quality', [['auto', 'Auto'], ['low', 'Baixa'], ['medium', 'Média'], ['high', 'Alta']]), qi),
    tog('postfx', 'Efeitos de imagem', 'Grão, vinheta e brilho de sonho'), tog('shake', 'Tremor de tela'), tog('dmgNumbers', 'Números de dano'), tog('showNames', 'Nomes sobre os personagens'),
    h('h4', { text: 'Som' }), range('music', 'Música', 'music'), range('sfx', 'Efeitos', 'sound'));

  const help = U.wm.create({ id: 'help', title: 'Ajuda', icon: 'help', cls: 'w-help', modal: true, blocking: true });
  const K = (k, t) => `<li><span>${k.split(' ').map((x) => (x === '–' ? '<em>a</em>' : `<kbd>${x}</kbd>`)).join('')}</span>${t}</li>`;
  const tips = `<h4>Primeiros passos</h4><ol class="steps"><li>Fale com a <b>Capitã Ysolde</b> na praça e aceite a primeira missão.</li><li>Siga a seta do rastreador até o <b>portal do bosque</b>, ao norte.</li><li>Selecione um inimigo, ataque e use as habilidades quando brilharem.</li><li>Saia do <b>círculo vermelho</b> no chão: é um golpe pesado chegando.</li></ol>`;
  const cmds = `<h4>No chat</h4><ul class="keys cmds"><li><span><kbd>/m texto</kbd></span>Falar com o mundo todo</li><li><span><kbd>/sentar</kbd></span>Sentar e descansar</li><li><span><kbd>/acenar</kbd></span>Acenar</li><li><span><kbd>/comemorar</kbd></span>Comemorar</li></ul>`;
  help.body.innerHTML = state.isTouch
    ? `<h4>Controles</h4><ul class="touch-help"><li><b>Andar</b>Arraste o polegar esquerdo na parte de baixo da tela.</li><li><b>Câmera</b>Arraste no lado direito da tela. Dois dedos aproximam.</li><li><b>Atacar</b>O botão grande busca o inimigo mais próximo e continua batendo.</li><li><b>Trocar alvo</b>Use o botão da mira ou toque no inimigo.</li><li><b>Conversar</b>Chegue perto e toque no botão que aparece.</li><li><b>Mapa</b>Toque no minimapa.</li><li><b>Chat</b>A aba Local fala só com quem está perto. As outras falam com o mundo.</li></ul>${cmds}${tips}`
    : `<div class="help-c"><div><h4>Movimento</h4><ul class="keys">${K('W A S D', 'Andar')}${K('Arrastar', 'Girar a câmera')}${K('Roda', 'Aproximar')}</ul><h4>Combate</h4><ul class="keys">${K('Tab', 'Próximo alvo')}${K('Espaço', 'Atacar')}${K('1 – 5', 'Habilidades')}${K('Q', 'Poção de vida')}${K('Esc', 'Limpar alvo')}</ul></div><div><h4>Interface</h4><ul class="keys">${K('F', 'Conversar, usar portal')}${K('I', 'Inventário')}${K('J', 'Missões')}${K('M', 'Mapa')}${K('Enter', 'Chat')}</ul></div><div>${cmds}</div><div>${tips}</div></div>`;
  return { win, help };
}
