// Regras de apresentação puras (sem DOM): textos, valores e "para onde ir" das missões.
import { ITEMS, SELL_RATIO, RARITY } from '../../shared/data/items.js';
import { MONSTERS } from '../../shared/data/monsters.js';
import { ZONES } from '../../shared/data/zones.js';
import { NPCS, QUESTS, canAccept, isComplete, objectiveProgress } from '../../shared/questlogic.js';

export const STAT_NAMES = { atk: 'Ataque', def: 'Defesa', hp: 'Vida', mp: 'Vigor', crit: 'Crítico' };
export const TYPE_NAMES = { weapon: 'Arma', helm: 'Elmo', chest: 'Peitoral', potion: 'Poção', material: 'Material' };
export const statVal = (k, v) => (k === 'crit' ? Math.round(v * 100) + '%' : String(Math.round(v)));
export const rarityOf = (it) => RARITY[it?.rarity] || RARITY.common;
export const sellPrice = (it) => Math.max(1, Math.floor((it.price || 0) * SELL_RATIO));
export const itemOf = (s) => (s ? ITEMS[s.item] : null);

/** Diferença de atributos em relação ao equipado: [[stat, delta], ...] */
export function compareStats(self, it) {
  const eq = itemOf(self.equip?.[it.slot]); const a = it.stats || {}, b = eq?.stats || {}, out = [];
  for (const k of Object.keys(STAT_NAMES)) { const d = (a[k] || 0) - (b[k] || 0); if (Math.abs(d) > 1e-6) out.push([k, d]); }
  return { eq, diffs: out };
}

/** Missões ativas/prontas do jogador, prontas primeiro. */
export function activeQuests(self) {
  const r = [];
  for (const id in self.quests) { const st = self.quests[id], q = QUESTS[id]; if (q && st.state !== 'done') r.push({ q, st, ready: st.state === 'ready' || isComplete(self, q) }); }
  return r.sort((a, b) => b.ready - a.ready);
}
export function doneQuests(self) { return Object.values(QUESTS).filter((q) => self.quests[q.id]?.state === 'done'); }
export function availableQuests(self) { return Object.values(QUESTS).filter((q) => canAccept(self, q) && !(q.repeatable && self.quests[q.id]?.state === 'done')); }

export function npcPlace(npc) {
  for (const z of Object.values(ZONES)) { const n = z.npcs.find((v) => v.npc === npc); if (n) return { zone: z.id, x: n.x, z: n.z, label: NPCS[npc].name }; }
  return null;
}
/** Destino da missão na zona atual: {x, z, label, r} ou null. Fora da zona, aponta para o portal. */
export function questGoal(self, q, zoneId, px, pz) {
  let best = null;
  if (isComplete(self, q)) best = npcPlace(q.turnin);
  else {
    let bd = Infinity;
    q.objectives.forEach((o, i) => {
      const [a, b] = objectiveProgress(self, q, i); if (a >= b || best?.obj < i) return;
      const mobs = o.type === 'kill' ? [o.monster] : Object.values(MONSTERS).filter((m) => m.drops.some((d) => d.item === o.item)).map((m) => m.id);
      for (const z of Object.values(ZONES)) for (const s of z.spawns) {
        if (!mobs.includes(s.monster)) continue;
        const d = z.id === zoneId ? Math.hypot(s.x - px, s.z - pz) : 1e6;
        if (d < bd) { bd = d; best = { zone: z.id, x: s.x, z: s.z, r: Math.max(8, s.r), label: MONSTERS[s.monster].name, obj: i }; }
      }
    });
  }
  return viaPortal(best, zoneId);
}
export function viaPortal(g, zoneId) {
  if (!g || g.zone === zoneId) return g;
  const po = ZONES[zoneId]?.portals.find((v) => v.to === g.zone);
  return po ? { zone: zoneId, x: po.x, z: po.z, label: 'Portal: ' + po.name, portal: true } : null;
}
export function bestPotion(self) {
  let best = null; const miss = self.maxHp - self.hp;
  for (const s of self.inv) {
    const it = ITEMS[s.item]; if (!it?.heal) continue;
    if (!best) { best = s; continue; }
    const b = ITEMS[best.item].heal; // a maior que não desperdiça; senão a menor
    if (it.heal <= miss ? (it.heal > b || b > miss) : (b > miss && it.heal < b)) best = s;
  }
  return best;
}
export const countHealPotions = (self) => self.inv.reduce((n, s) => n + (ITEMS[s.item]?.heal ? s.qty : 0), 0);
