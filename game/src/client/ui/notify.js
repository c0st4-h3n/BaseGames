// Avisos: ganhos (loot/XP), erros, missões, área/zona, nível novo, morte e cortina de transição.
import { h, setClass, pulse, esc, num } from './dom.js';
import { art, EYE } from './icons.js';
import { ITEMS } from '../../shared/data/items.js';
import { ZONES } from '../../shared/data/zones.js';
import { SKILLS, CLASSES } from '../../shared/data/classes.js';
import { QUESTS, NPCS } from '../../shared/questlogic.js';
import { rarityOf } from './data.js';

const TIPS = ['Saia do círculo vermelho antes que o golpe caia.', 'A Batedora Lin vende poções dentro do bosque.', 'Materiais que você não precisa valem ouro com qualquer mercador.', 'Longe do combate, sua vida se recupera sozinha.', 'As flores vermelhas crescem onde alguém parou de rezar.'];
const CLASS_TIPS = {
  knight: ['A Investida Sombria atordoa. Guarde para o ataque pesado do inimigo.', 'Julgamento Final causa o dobro em inimigos quase mortos.', 'O Brado do Bastião também fortalece aliados por perto.'],
  mage: ['O Passo do Véu tira você de dentro do círculo vermelho.', 'A Coroa de Espinhos retarda: prenda o inimigo e continue longe.', 'Erga o Véu Dourado antes do golpe, não depois.'],
  assassin: ['O Passo Sombrio leva às costas do alvo, com crítico garantido.', 'Suma e ataque: o primeiro golpe vale por dois e meio.', 'As Presas Gêmeas fazem sangrar. Reabra a ferida sempre que puder.'],
};
const ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'];

export function createNotify(U) {
  const { state, bus, layers } = U;
  // ------------------------------------------------------------ ganhos (com fusão)
  const feed = h('div.feed'), notes = h('div.notes', { 'aria-live': 'polite' }), banner = h('div.banner'), lvl = h('div.lvlup'), death = h('div.death'), curtain = h('div.curtain');
  layers.note.append(feed, notes, banner, lvl); layers.over.append(death, curtain);
  let rows = [];
  function gain(key, qty, fmt, cls = '', rc, ttl = 3.6) {
    let r = rows.find((v) => v.key === key && v.t > 0);
    if (r) { r.n += qty; r.t = ttl; r.el.lastChild.innerHTML = fmt(r.n); pulse(r.el, 'more'); return; }
    const icon = cls === 'xp' ? '<span class="fx">XP</span>' : art(key === 'gold' ? 'coin' : ITEMS[key].icon);
    r = { key, n: qty, t: ttl, el: h('div.fd.' + (cls || 'it'), { style: rc ? { '--rc': rc, '--tint': rc } : null }, h('span.fd-i', { html: icon }), h('span', { html: fmt(qty) })) };
    rows.push(r); feed.append(r.el); const max = state.isTouch ? 3 : 6; while (rows.length > max) kill(rows[0]);
  }
  function kill(r) { rows.splice(rows.indexOf(r), 1); r.el.classList.add('out'); setTimeout(() => r.el.remove(), 260); }
  bus.on('s:xp', (m) => { if (m.amount > 0) gain('xp', m.amount, (n) => `+${num(n)} <small>de experiência</small>`, 'xp'); });
  bus.on('s:loot', (m) => { if (m.gold > 0) gain('gold', m.gold, (n) => `+${num(n)} <small>de ouro</small>`, 'gold'); for (const v of m.items || []) { const it = ITEMS[v.item]; if (it) gain(v.item, v.qty, (n) => `<em>${esc(it.name)}</em>${n > 1 ? ' ×' + n : ''}`, 'r-' + it.rarity, rarityOf(it).color, 5); } });

  // ------------------------------------------------------------ avisos centrais curtos
  let lines = [];
  function note(text, cls, ttl = 2.6) {
    const same = lines.find((l) => l.text === text); if (same) { same.t = ttl; pulse(same.el, 'again'); return; }
    if (cls === 'err') { const o = lines.find((l) => l.cls === 'err'); if (o) { o.text = text; o.t = ttl; o.el.textContent = text; pulse(o.el, 'again'); return; } }
    const l = { text, cls, t: ttl, el: h('p.nt.' + cls, { text }) }; lines.push(l); notes.append(l.el); while (lines.length > 3) drop(lines[0]);
  }
  function drop(l) { lines.splice(lines.indexOf(l), 1); l.el.classList.add('out'); setTimeout(() => l.el.remove(), 260); }
  const error = (t) => note(t, 'err', 2);
  bus.on('s:err', (m) => { if (m.code === 'cd') { if (performance.now() - (error.cd || 0) < 1200) return; error.cd = performance.now(); } error(m.text || 'Não foi possível'); U.sound('error'); });

  // ------------------------------------------------------------ faixa (área, zona, missão)
  let q = [], cur = 0, quietUntil = 0;
  function showBanner(b) { q.push(b); if (q.length > 3) q.shift(); }
  function nextBanner() { const b = q.shift(); if (!b) return; cur = b.ms / 1000; banner.className = 'banner ' + (b.cls || ''); banner.innerHTML = `${b.over ? `<small>${esc(b.over)}</small>` : ''}<b>${esc(b.title)}</b><i class="orn"></i>${b.sub ? `<span>${esc(b.sub)}</span>` : ''}`; banner.style.setProperty('--ms', b.ms + 'ms'); void banner.offsetWidth; banner.classList.add('show'); }
  bus.on('area:enter', (a) => { if (!a?.name || performance.now() < quietUntil) return; q = q.filter((v) => v.cls !== 'area'); showBanner({ title: a.name, cls: a.mood === 'boss' ? 'danger' : 'area', sub: a.mood === 'boss' ? 'Algo enorme respira aqui' : '', ms: 2600 }); });
  bus.on('s:quest', (m) => {
    const name = QUESTS[m.id]?.name || '';
    if (m.kind === 'accepted') showBanner({ over: 'Missão aceita', title: name, cls: 'quest', ms: 2400 });
    else if (m.kind === 'done') showBanner({ over: 'Missão concluída', title: name, cls: 'quest done', ms: 3000 });
    else if (m.kind === 'ready') { note(m.text || `${name}: volte e entregue para ${NPCS[QUESTS[m.id]?.turnin]?.name || 'quem pediu'}`, 'quest', 3.8); }
    else if (m.text) note(m.text, 'quest', 2.6);
  });

  // ------------------------------------------------------------ nível novo
  let lvlT = 0;
  bus.on('s:levelup', (m) => {
    if (m.id !== state.selfId) return;
    const c = CLASSES[state.self?.cls] || CLASSES.knight, i = c.unlock.findIndex((v, k) => k > 0 && v === m.level && m.level > 1), sk = i > 0 ? SKILLS[c.skills[i]] : null;
    lvl.innerHTML = `<i class="rays"></i><div class="lv-sun"><b>${ROMAN[m.level] || m.level}</b></div><small>Nível ${m.level}</small>${sk ? `<div class="lv-sk">${art(sk.icon)}<span><small>Nova habilidade</small>${esc(sk.name)}</span></div>` : '<span class="lv-t">Vida e vigor restaurados</span>'}`;
    pulse(lvl, 'show'); lvlT = sk ? 4.6 : 3.4; banner.classList.remove('show'); cur = 0;
  });

  // ------------------------------------------------------------ morte
  let killer = '';
  bus.on('s:die', (m) => { if (m.id === state.selfId) { const k = state.ents.get(m.killer); killer = k && k.id !== m.id ? k.name : ''; U.wm.closeAll(); setTimeout(showDeath, 900); } });
  function showDeath() {
    if (!state.self?.dead) return;
    death.innerHTML = `<div class="dt"><span class="dt-e">${EYE}</span><b>Você tombou</b><i class="orn"></i><p>${killer ? `Derrotado por <em>${esc(killer)}</em>.` : 'O Olho se fechou sobre você.'} A Chama ainda lembra o seu nome.</p></div>`;
    const b = h('button.btn.primary.big', { text: 'Renascer no Bastião', onclick: () => { U.send('RESPAWN', {}); U.sound('click'); b.disabled = true; setTimeout(() => { b.disabled = false; }, 2500); } }); death.firstChild.append(b); death.classList.add('on');
  }

  // ------------------------------------------------------------ cortina
  const tip = () => { const l = [...TIPS, ...(CLASS_TIPS[state.self?.cls] || [])]; return l[Math.floor(Math.random() * l.length)]; };
  let safety = 0;
  bus.on('zone:loading', ({ zone }) => { const z = ZONES[zone]; curtain.innerHTML = `<div class="ct"><span class="ct-f">${EYE}</span><b>${esc(z?.name || '')}</b><i class="orn"></i><p>${tip()}</p></div>`; curtain.classList.add('on'); safety = 25; U.wm.closeAll(); });
  bus.on('zone:ready', ({ zone }) => { safety = 0; setTimeout(() => curtain.classList.remove('on'), 420); const z = ZONES[zone]; q = []; quietUntil = performance.now() + 3500; if (z) showBanner({ title: z.name, sub: z.subtitle, cls: 'zone', ms: 4200 }); if (!state.self?.dead) death.classList.remove('on'); });

  function toast(text, kind = 'info') { if (kind === 'error') { error(text); U.sound('error'); } else note(text, kind === 'quest' ? 'quest' : 'info', 3); }
  return {
    toast, error, note,
    update(dt) {
      for (let i = rows.length - 1; i >= 0; i--) if ((rows[i].t -= dt) <= 0) kill(rows[i]);
      for (let i = lines.length - 1; i >= 0; i--) if ((lines[i].t -= dt) <= 0) drop(lines[i]);
      if (cur > 0) { if ((cur -= dt) <= 0) banner.classList.remove('show'); } else if (q.length && lvlT <= 0 && !curtain.classList.contains('on')) nextBanner();
      if (lvlT > 0 && (lvlT -= dt) <= 0) lvl.classList.remove('show');
      setClass(layers.root, 'hush', cur > 0 || lvlT > 0);
      if (safety > 0 && (safety -= dt) <= 0) curtain.classList.remove('on');
      if (death.classList.contains('on') && state.self && !state.self.dead) death.classList.remove('on');
    },
  };
}
