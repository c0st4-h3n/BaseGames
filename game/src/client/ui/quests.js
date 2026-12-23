// Diário de missões.
import { h, esc } from './dom.js';
import { ico } from './icons.js';
import { NPCS } from '../../shared/questlogic.js';
import { ZONES } from '../../shared/data/zones.js';
import { activeQuests, availableQuests, doneQuests, npcPlace } from './data.js';
import { objectivesHTML, rewardsEl } from './npc.js';

export function createJournal(U) {
  const { state, bus } = U; let tab = 'on', openId = null, dirty = true;
  const win = U.wm.create({ id: 'quests', title: 'Diário de missões', icon: 'book', cls: 'w-quest', onOpen: () => { const a = activeQuests(state.self || { quests: {} }); if (!a.some((v) => v.q.id === openId)) openId = a[0]?.q.id || null; render(); }, onClose: () => U.tip.hide(), pos: () => ({ x: Math.max(20, innerWidth - 760), y: Math.max(20, innerHeight * .14) }) });
  const list = h('div.jl'); const mk = (id, t) => h('button.tab', { text: t, onclick: () => { tab = id; U.sound('click'); render(); } }); const t1 = mk('on', 'Ativas'), t2 = mk('done', 'Concluídas');
  win.body.append(h('div.tabs', null, t1, t2), list);
  const place = (npc) => { const p = npcPlace(npc); return NPCS[npc].name + (p ? ', ' + ZONES[p.zone].name : ''); };
  function render() {
    const s = state.self; if (!s || !win.isOpen()) return; dirty = false;
    const act = activeQuests(s), done = doneQuests(s); t1.textContent = `Ativas (${act.length})`; t2.textContent = `Concluídas (${done.length})`;
    t1.classList.toggle('on', tab === 'on'); t2.classList.toggle('on', tab === 'done'); const top = list.scrollTop; list.textContent = '';
    if (tab === 'done') {
      if (!done.length) list.append(h('p.empty', { text: 'Nenhuma missão concluída ainda.' }));
      for (const q of done) list.append(h('div.jq.done', null, h('div.jq-h', { html: `<span class="jq-m">${ico('check')}</span><b>${esc(q.name)}</b>` }), h('p.jq-o', { text: '“' + q.outro + '”' })));
    } else {
      if (!act.length) list.append(h('p.empty', { text: 'Seu diário está vazio. Procure quem tem um “!” sobre a cabeça.' }));
      for (const { q, ready } of act) {
        const op = openId === q.id;
        list.append(h('div.jq' + (op ? '.open' : '') + (ready ? '.ready' : ''), null,
          h('button.jq-h', { 'aria-expanded': String(op), html: `<span class="jq-m">?</span><b>${esc(q.name)}</b><small>${ready ? 'Pronta para entregar' : 'Nível ' + q.level}</small>${ico('down')}`, onclick: () => { openId = op ? null : q.id; U.sound('click'); render(); } }),
          op ? h('div.jq-b', null, h('p.jq-o', { text: '“' + q.intro + '”' }), h('div', { html: objectivesHTML(s, q) }), h('p.jq-w', { html: `Entregar para <b>${esc(place(q.turnin))}</b>` }), rewardsEl(U, q),
            h('div.row', null, h('button.btn', { text: 'Ver no mapa', onclick: () => U.open('map') }), h('button.btn.danger', { text: 'Abandonar', onclick: () => U.wm.confirm(`Abandonar “${q.name}”? O progresso será perdido.`, 'Abandonar', () => { U.send('QUEST_ABANDON', { id: q.id }); U.sound('click'); }) }))) : null));
      }
      const av = availableQuests(s); if (av.length) list.append(h('h4.jl-t', { text: 'Quem procurar' }), av.map((q) => h('div.jq.hint', { html: `<div class="jq-h"><span class="jq-m">!</span><b>${esc(q.name)}</b></div><p class="jq-w">${esc(place(q.giver))}</p>` })));
    }
    list.scrollTop = top;
  }
  bus.on('s:self', (m) => { if (m.patch.quests || m.patch.inv || m.patch.level) dirty = true; });
  return { win, update() { if (dirty && win.isOpen()) render(); } };
}
