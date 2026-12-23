// HUD: retrato e barras do jogador, quadro do alvo, barra do chefe, buffs, barra de habilidades.
import { h, Bar, setText, setClass, setVar, pulse, num, esc } from './dom.js';
import { art, ico, bust, mobFace } from './icons.js';
import { SKILLS, CLASSES, BUFFS } from '../../shared/data/classes.js';
import { MONSTERS } from '../../shared/data/monsters.js';
import { NPCS } from '../../shared/data/npcs.js';
import { FLAG_COMBAT } from '../../shared/protocol.js';
import { bestPotion, countHealPotions } from './data.js';
import { portrait } from './preview.js';

/** Fundo do botão por natureza da habilidade. */
const TONES = { cleave: 'blood', charge: 'gold', whirl: 'gold', warcry: 'gold', execute: 'blood', m_basic: 'gold', blood_lance: 'blood', veil_step: 'void', thorn_crown: 'gold', gilded_veil: 'gold', eclipse: 'blood', a_basic: 'void', twin_fang: 'blood', shadowstep: 'void', knife_fan: 'gold', vanish: 'void', thousand_cuts: 'blood', potion: 'blood' };

// ------------------------------------------------------------------ buffs
class BuffRow {
  constructor(cls) { this.el = h('div.buffs.' + cls); this.map = new Map(); }
  update(buffs, now) {
    for (const [id, b] of this.map) if (!buffs || !(buffs[id] > now)) { b.el.remove(); this.map.delete(id); }
    if (!buffs) return;
    for (const id in buffs) {
      const left = buffs[id] - now; if (left <= 0) continue;
      let b = this.map.get(id);
      if (!b) {
        const d = BUFFS[id] || { name: id, icon: 'bf_stun', good: true };
        const t = h('b'); b = { el: h('div.buff.' + (d.good ? 'good' : 'bad'), { title: d.name, html: art(d.icon) }, t), t };
        this.map.set(id, b); this.el.append(b.el);
      }
      setText(b.t, left > 90000 ? '' : left > 9500 ? Math.round(left / 1000) + 's' : (left / 1000).toFixed(left < 3000 ? 1 : 0).replace('.', ','));
      setClass(b.el, 'ending', left < 3000);
    }
  }
}

export function createHud(U) {
  const { ctx, state, layers } = U;
  // ---------------------------------------------------------------- jogador
  const hp = new Bar('hp'), mp = new Bar('mp'), xp = new Bar('xp', { text: false });
  const pName = h('span.pf-name'), pLvl = h('b.pf-lvl'), pXp = h('span.pf-xp'), face = h('div.pf-face');
  const pBuffs = new BuffRow('mine');
  const pf = h('div.pf', null,
    h('button.pf-medal', { 'aria-label': 'Abrir inventário e personagem', onclick: () => U.toggle('inventory') }, face, pLvl),
    h('div.pf-bars', null, h('div.pf-top', null, pName, pXp), hp.el, mp.el, xp.el), pBuffs.el);
  layers.hud.append(pf);
  const lowhp = h('div.lowhp'); layers.fx.append(lowhp);

  // ------------------------------------------------------------------ alvo
  const tBar = new Bar('hp'), tName = h('span.tf-name'), tLvl = h('b.tf-lvl'), tKind = h('span.tf-kind'), tFace = h('div.tf-face');
  const tBuffs = new BuffRow('theirs');
  const tf = h('div.tf', null, tFace, h('div.tf-main', null, h('div.tf-top', null, tLvl, tName), tBar.el, h('div.tf-sub', null, tKind, tBuffs.el)),
    h('button.tf-x', { 'aria-label': 'Limpar alvo', html: ico('close'), onclick: () => U.clearTarget() }));
  layers.hud.append(tf);

  // ----------------------------------------------------------------- chefe
  const bBar = new Bar('boss'), bName = h('div.bb-name'), bPct = h('span.bb-pct'), bBuffs = new BuffRow('theirs');
  const bb = h('div.bb', null, h('div.bb-face', null, h('div.bb-pic')), h('div.bb-main', null, h('div.bb-top', null, bName, bPct), bBar.el, bBuffs.el));
  layers.hud.append(bb);
  let bossId = 0, tId = 0;

  function setTarget(e) {
    const m = e.kind === 'mob' ? MONSTERS[e.def] : null;
    tName.textContent = e.name; portrait(tFace, m ? { mob: e.def } : { look: e.look }, m ? mobFace(e.def) : bust(e.look));
    tf.classList.toggle('foe', e.kind === 'mob'); tf.classList.toggle('friend', e.kind !== 'mob'); tf.classList.toggle('elite', !!m?.elite);
    tf.classList.toggle('npc', e.kind === 'npc');
    tKind.textContent = e.kind === 'npc' ? (NPCS[e.def]?.title || 'Vigia') : e.kind === 'player' ? CLASSES[e.cls]?.name || 'Aventureiro' : m?.boss ? 'Chefe' : m?.elite ? 'Elite' : m?.immortal ? 'Treino' : 'Criatura';
    pulse(tf, 'in');
  }
  function findBoss(t) {
    if (t && !t.dead && MONSTERS[t.def]?.boss) return t;
    const me = state.me(); if (!me) return null;
    for (const e of state.ents.values()) if (e.kind === 'mob' && !e.dead && MONSTERS[e.def]?.boss && (e.flags & FLAG_COMBAT) && Math.hypot(e.x - me.x, e.z - me.z) < 42) return e;
    return null;
  }

  // ------------------------------------------------------------ habilidades
  const btns = []; let cls = 'knight';
  /** Botão de habilidade; usado pela barra do PC e pelo cluster de toque. kind: 'skill' | 'attack' | 'potion' */
  function skillButton(kind, slot, key) {
    const cd = h('i.sk-cd'), t = h('b.sk-t'), cnt = h('b.sk-n'), lock = h('span.sk-lock', { html: ico('lock') }, h('b'));
    const el = h('button.sk.' + kind, { 'aria-label': 'Poção de vida', 'data-tone': 'blood', html: art('it_potion_red') }, cd, t, cnt, lock, key ? h('kbd', { text: key }) : null, h('i.sk-flash'));
    const b = { el, cd, t, cnt, lock, kind, slot, sk: null, was: false, frac: -1 };
    el.addEventListener('pointerdown', (e) => { if (e.button > 0) return; e.preventDefault(); use(b); });
    if (!state.isTouch) { el.addEventListener('pointerenter', () => U.tip?.showSkill(el, b)); el.addEventListener('pointerleave', () => U.tip?.hide()); }
    btns.push(b); if (kind !== 'potion') dress(b); return el;
  }
  /** Veste o botão com a habilidade da classe atual. */
  function dress(b) {
    const sk = SKILLS[(CLASSES[cls] || CLASSES.knight).skills[b.slot]]; if (!sk || b.sk === sk) return; b.sk = sk;
    b.el.setAttribute('aria-label', sk.name); b.el.dataset.skill = sk.id; b.el.dataset.tone = TONES[sk.id] || ''; b.el.querySelector('.art').outerHTML = art(sk.icon);
  }
  function setClassOf(c) { if (!c || c === cls || !CLASSES[c]) return; cls = c; layers.root.dataset.cls = c; for (const b of btns) if (b.kind !== 'potion') dress(b); }
  const unlockOf = (slot) => (CLASSES[state.self?.cls] || CLASSES.knight).unlock[slot] || 1;
  function use(b) {
    const s = state.self; if (!s || s.dead) return;
    pulse(b.el, 'press');
    if (b.kind === 'attack') return ctx.actions?.attack?.();
    if (b.kind === 'potion') return usePotion();
    if (s.level < unlockOf(b.slot)) { U.sound('error'); return U.notify.error(`${b.sk.name}: disponível no nível ${unlockOf(b.slot)}`); }
    if (ctx.actions?.useSkill) ctx.actions.useSkill(b.slot); else U.send('SKILL', { slot: b.slot });
  }
  function usePotion() {
    const s = state.self; if (!s || s.dead) return;
    const p = bestPotion(s);
    if (!p) { U.sound('error'); return U.notify.error('Você está sem poções de vida'); }
    if (s.hp >= s.maxHp) return U.notify.error('Sua vida já está cheia');
    const c = state.cds.potion; if (c && c.end > performance.now()) return U.notify.error('A poção ainda está em recarga');
    U.send('USE', { uid: p.uid }); U.sound('potion');
  }
  function press(slot) { const b = btns.find((v) => v.kind === 'skill' && v.slot === slot); if (b) use(b); }
  function pressAttack() { const b = btns.find((v) => v.kind === 'attack'); if (b) use(b); }
  function pressPotion() { const b = btns.find((v) => v.kind === 'potion'); if (b) use(b); }

  if (!state.isTouch) {
    layers.hud.append(h('div.bar-dock', null, skillButton('attack', 0, 'Espaço'), h('span.sep'),
      [1, 2, 3, 4, 5].map((i) => skillButton('skill', i, String(i))), h('span.sep'), skillButton('potion', 'potion', 'Q')));
  }

  function updateSkills(now, slow) {
    const s = state.self; if (!s) return;
    const g = state.cds[0];
    for (const b of btns) {
      let c = state.cds[b.slot]; let real = !!(c && c.end > now) && b.kind !== 'attack';
      if (b.kind === 'skill' && !real && g && g.end > now) c = g;
      const left = c && b.kind !== 'attack' ? c.end - now : 0;
      const frac = left > 0 ? Math.ceil(left / (c.end - c.start) * 60) / 60 : 0;
      if (frac !== b.frac) { b.frac = frac; b.cd.style.setProperty('--f', frac * 360 + 'deg'); setClass(b.el, 'cooling', frac > 0); }
      setText(b.t, real && left > 0 ? (left > 3000 ? String(Math.ceil(left / 1000)) : (left / 1000).toFixed(1).replace('.', ',')) : '');
      if (b.was && !real) pulse(b.el, 'ready');
      b.was = real;
      if (!slow) continue;
      if (b.kind === 'skill') { const u = unlockOf(b.slot), lk = s.level < u; setClass(b.el, 'locked', lk); if (lk) setText(b.lock.lastChild, 'Nv ' + u); setClass(b.el, 'nomp', !lk && s.mp < b.sk.mp); }
      else if (b.kind === 'attack') setClass(b.el, 'auto', s.auto);
      else { const n = countHealPotions(s); setText(b.cnt, String(n)); setClass(b.el, 'empty', !n); setClass(b.el, 'urge', n > 0 && s.hp / s.maxHp < .35 && !s.dead); }
    }
  }

  let slowT = 0, faceKey = '';
  function update(dt, now) {
    const s = state.self; if (!s) return; if (s.cls !== cls) setClassOf(s.cls);
    hp.set(s.hp, s.maxHp, `${num(s.hp)} / ${num(s.maxHp)}`);
    mp.set(s.mp, s.maxMp, `${num(s.mp)} / ${num(s.maxMp)}`);
    const e = state.target();
    if ((e ? e.id : 0) !== tId) { tId = e ? e.id : 0; if (e) setTarget(e); }
    if (e) tBar.set(e.hp, e.maxHp, e.kind === 'mob' && MONSTERS[e.def]?.immortal ? '∞' : `${num(e.hp)} / ${num(e.maxHp)}`);
    const boss = bossId ? state.ents.get(bossId) : null;
    if (boss) { bBar.set(boss.hp, boss.maxHp, `${num(boss.hp)} / ${num(boss.maxHp)}`); setText(bPct, Math.ceil(boss.hp / boss.maxHp * 100) + '%'); }
    slowT -= dt; const slow = slowT <= 0;
    updateSkills(now, slow);
    if (!slow) return;
    slowT = 0.12;
    xp.set(s.xp, s.xpNext); setText(pXp, s.level >= 10 ? 'Nível máximo' : `${num(s.xp)} / ${num(s.xpNext)} XP`);
    setText(pName, s.name); setText(pLvl, String(s.level));
    const look = state.me()?.look || s.look, k = JSON.stringify(look);
    if (k !== faceKey) { faceKey = k; portrait(face, { look }, bust(look)); }
    pBuffs.update(state.me()?.buffs, now);
    const b2 = findBoss(e);
    if ((b2 ? b2.id : 0) !== bossId) {
      bossId = b2 ? b2.id : 0;
      if (b2) { portrait(bb.firstChild.firstChild, { mob: b2.def }, mobFace(b2.def)); const [n, epi] = state.isTouch ? b2.name.split(/,\s*/) : [b2.name]; bName.innerHTML = `<b>${esc(n)}</b><span>${epi ? esc(epi) + ' · ' : ''}Chefe · Nível ${b2.level}</span>`; }
      bb.classList.toggle('show', !!b2); layers.root.classList.toggle('boss-on', !!b2);
    }
    if (bossId) { const bo = state.ents.get(bossId); bBuffs.update(bo?.buffs, now); setClass(bb, 'rage', !!bo && bo.hp / bo.maxHp < .3); }
    const showT = !!e && e.id !== bossId;
    setClass(tf, 'show', showT);
    if (showT) {
      setText(tLvl, String(e.level)); setClass(tf, 'dead', e.dead); setClass(tf, 'hard', e.kind === 'mob' && e.level >= s.level + 3);
      tBuffs.update(e.buffs, now);
    }
    const r = s.maxHp ? s.hp / s.maxHp : 1;
    setClass(lowhp, 'on', r < .3 && !s.dead); setClass(pf, 'danger', r < .3); setClass(pf, 'combat', ((state.me()?.flags || 0) & FLAG_COMBAT) !== 0);
  }
  return { update, skillButton, press, pressAttack, pressPotion, btns, unlockOf };
}
