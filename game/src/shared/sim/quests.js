// Missões: aceitar, progresso, entregar, abandonar. Regras puras em shared/questlogic.js.
import { S } from '../protocol.js';
import { QUESTS } from '../data/quests.js';
import { resolveItem } from '../data/items.js';
import { NPCS } from '../data/npcs.js';
import { canAccept, isComplete, countItem } from '../questlogic.js';
import { own } from './world.js';
import { addGold, addItem, addXp, canFit, err, mark, takeItem, tell, wantSave } from './character.js';
import { nearNpc } from './players.js';

const say = (p, id, kind, text) => { mark(p, 'quests'); tell(p, { t: S.QUEST, id, kind, text }); };

/** Reavalia objetivos de coleta e o estado active/ready. `silent` não gera mensagens QUEST. */
export function questsChanged(W, p, silent = false) {
  for (const id of Object.keys(p.quests)) {
    const st = p.quests[id]; if (st.state === 'done') continue;
    const q = QUESTS[id];
    q.objectives.forEach((o, i) => {
      if (o.type !== 'collect') return;
      const n = Math.min(o.count, countItem(p, o.item)); if (n === st.prog[i]) return;
      const up = n > st.prog[i]; st.prog[i] = n; mark(p, 'quests');
      if (up && !silent) say(p, id, 'progress', `${o.text}: ${n}/${o.count}`);
    });
    const done = isComplete(p, q);
    if (done && st.state === 'active') { st.state = 'ready'; if (silent) mark(p, 'quests'); else say(p, id, 'ready', `${q.name}: volte e fale com ${NPCS[q.turnin].name}`); wantSave(W, p); }
    else if (!done && st.state === 'ready') { st.state = 'active'; mark(p, 'quests'); }
  }
}
export function questKill(W, p, monster) {
  let any = false;
  for (const id of Object.keys(p.quests)) {
    const st = p.quests[id]; if (st.state === 'done') continue;
    QUESTS[id].objectives.forEach((o, i) => {
      if (o.type !== 'kill' || o.monster !== monster || st.prog[i] >= o.count) return;
      st.prog[i]++; any = true; say(p, id, 'progress', `${o.text}: ${st.prog[i]}/${o.count}`);
    });
  }
  if (any) { questsChanged(W, p); wantSave(W, p); }
}
export function acceptQuest(W, p, id) {
  const q = own(QUESTS, id); if (!q) return err(p, 'quest', 'Missão desconhecida.');
  if (!nearNpc(W, p, q.giver)) return err(p, 'range', `Chegue mais perto de ${NPCS[q.giver].name}.`);
  const st = p.quests[id];
  if (st && st.state !== 'done') return err(p, 'quest', 'Você já aceitou esta missão.');
  if (st && !q.repeatable) return err(p, 'quest', 'Você já concluiu esta missão.');
  if (p.level < q.level) return err(p, 'level', `Requer nível ${q.level}.`);
  if (!canAccept(p, q)) return err(p, 'quest', 'Esta missão ainda não está disponível.');
  p.quests[id] = { state: 'active', prog: q.objectives.map((o) => (o.type === 'collect' ? Math.min(o.count, countItem(p, o.item)) : 0)) };
  say(p, id, 'accepted', `Missão aceita: ${q.name}`);
  questsChanged(W, p); wantSave(W, p); return null;
}
export function turnInQuest(W, p, id) {
  const q = own(QUESTS, id), st = q && p.quests[id];
  if (!st || st.state === 'done') return err(p, 'quest', 'Você não tem esta missão.');
  if (!nearNpc(W, p, q.turnin)) return err(p, 'range', `Chegue mais perto de ${NPCS[q.turnin].name}.`);
  if (!isComplete(p, q)) return err(p, 'quest', 'Os objetivos ainda não foram cumpridos.');
  const take = q.objectives.filter((o) => o.type === 'collect').map((o) => ({ item: o.item, qty: o.count }));
  const gifts = q.rewards.items.map((i) => ({ item: resolveItem(i.item, p.cls), qty: i.qty })).filter((i) => i.item);
  if (!canFit(p, gifts, take)) return err(p, 'bag', 'Mochila cheia. Libere espaço para a recompensa.');
  for (const t of take) takeItem(p, t.item, t.qty);
  st.state = 'done'; st.prog = q.objectives.map((o) => o.count);
  const items = gifts.map((i) => ({ item: i.item, qty: addItem(p, i.item, i.qty) }));
  addGold(p, q.rewards.gold);
  say(p, id, 'done', `Missão concluída: ${q.name}`);
  tell(p, { t: S.LOOT, from: 0, gold: q.rewards.gold, items });
  addXp(W, p, q.rewards.xp, 0);
  questsChanged(W, p); wantSave(W, p); return null;
}
export function abandonQuest(W, p, id) {
  const q = own(QUESTS, id), st = q && p.quests[id];
  if (!st || st.state === 'done') return err(p, 'quest', 'Você não tem esta missão.');
  delete p.quests[id];
  say(p, id, 'abandoned', `Missão abandonada: ${q.name}`); wantSave(W, p); return null;
}
