// Regras de missão puras, usadas pela simulação, pela UI e pelos marcadores sobre NPCs.
import { QUESTS } from './data/quests.js';
import { NPCS } from './data/npcs.js';

/** O jogador (SelfState) pode aceitar a missão? */
export function canAccept(self, q) {
  const st = self.quests[q.id];
  if (st && st.state !== 'done') return false;
  if (st && st.state === 'done' && !q.repeatable) return false;
  if (self.level < q.level) return false;
  if (q.requires && self.quests[q.requires]?.state !== 'done') return false;
  return true;
}
/** Contagem de um item no inventário. */
export function countItem(self, itemId) { let n = 0; for (const s of self.inv) if (s.item === itemId) n += s.qty; return n; }
/** Progresso [atual, necessário] do objetivo i (coleta lê o inventário; abate lê prog). */
export function objectiveProgress(self, q, i) {
  const o = q.objectives[i];
  const cur = o.type === 'collect' ? countItem(self, o.item) : (self.quests[q.id]?.prog?.[i] || 0);
  return [Math.min(cur, o.count), o.count];
}
export function isComplete(self, q) { return q.objectives.every((_, i) => { const [a, b] = objectiveProgress(self, q, i); return a >= b; }); }
/**
 * Estado das missões de um NPC para o jogador:
 *  'ready' (tem missão para entregar) > 'available' (tem missão nova) > 'active' (em andamento) > null
 */
export function npcQuestStatus(self, npcId) {
  let res = null;
  for (const q of Object.values(QUESTS)) {
    const st = self.quests[q.id];
    if (q.turnin === npcId && st && st.state !== 'done' && isComplete(self, q)) return 'ready';
    if (q.giver === npcId && canAccept(self, q)) res = 'available';
    else if (q.turnin === npcId && st && st.state === 'active' && res !== 'available') res = 'active';
  }
  return res;
}
/** Listas para o diálogo do NPC. */
export function npcQuestLists(self, npcId) {
  const out = { ready: [], available: [], active: [] };
  for (const q of Object.values(QUESTS)) {
    const st = self.quests[q.id];
    if (q.turnin === npcId && st && st.state !== 'done') (isComplete(self, q) ? out.ready : out.active).push(q);
    else if (q.giver === npcId && canAccept(self, q)) out.available.push(q);
  }
  return out;
}
export { QUESTS, NPCS };
