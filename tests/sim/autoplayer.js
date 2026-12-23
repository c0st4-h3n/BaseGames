// "Jogador automático": joga a cadeia de missões pela interface pública (protocolo), com atrasos humanos.
import { Client, createSim, navOf } from './helpers.js';
import { ZONES } from '../../game/src/shared/data/zones.js';
import { QUESTS } from '../../game/src/shared/data/quests.js';
import { NPCS } from '../../game/src/shared/data/npcs.js';
import { MONSTERS } from '../../game/src/shared/data/monsters.js';
import { ITEMS } from '../../game/src/shared/data/items.js';
import { canAccept, countItem } from '../../game/src/shared/questlogic.js';
import { inTele } from '../../game/src/shared/sim/mobs.js';
import { makeRng } from '../../game/src/shared/util.js';

const D = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const npcPos = (id) => { for (const z of Object.values(ZONES)) for (const n of z.npcs) if (n.npc === id) return { zone: z.id, x: n.x, z: n.z }; };

/** skill 0..1: 1 = desvia sempre e reage rápido. talk = ms parado em cada conversa. */
export function autoplay({ seed = 1, bots = 14, skill = 0.75, talk = 9000, stopAt = 'q_morvak', maxMin = 90, askHelp = true, hook = null } = {}) {
  const sim = createSim({ seed, bots }), c = new Client(sim, { keep: false }).join({ name: 'Automático' }), rng = makeRng(seed + 99), navs = {};
  const T = { events: [], fights: [], deaths: 0, potions: 0, levels: {}, quests: {}, corrections: 0, minHpWolf: 1 };
  let path = null, goal = null, idle = 0, thinkAt = 0, target = 0, fight = null, dodge = null, posAt = 0, teles = [], asked = 0, resting = false;
  const now = () => sim.time, min = () => +(now() / 60000).toFixed(1);
  c.on.levelup = (m) => { if (m.id === c.conn.id) T.levels[m.level] = min(); };
  c.on.quest = (m) => { if (m.kind === 'accepted' || m.kind === 'done') { (T.quests[m.id] ||= {})[m.kind] = min(); } };
  c.on.die = (m) => { if (m.id === c.conn.id) { T.deaths++; T.events.push(`${min()} morreu para ${c.state.ents.get(m.killer)?.name}`); idle = now() + 5000; } };
  c.on.move = (m) => { if (m.id === c.conn.id) { path = null; if (m.kind === 'teleport') T.corrections++; } };
  c.on.zone = () => { path = null; target = 0; fight = null; teles = []; };
  c.on.tele = (m) => {
    const a = { ...m, end: now() + m.ms }; teles.push(a);
    if (!inTele(a, c.x, c.z, 0.4) || rng() > skill) return;
    for (let r = 1; r < 13; r += 1) for (let k = 0; k < 16; k++) { const x = c.x + Math.sin(k * 0.3927) * r, z = c.z + Math.cos(k * 0.3927) * r; if (!teles.some((t) => t.end > now() && inTele(t, x, z, 0.9)) && !navOf(navs, c.state.zone).solidAt(x, z, 0.5)) { dodge = { x, z, from: now() + 300 + rng() * 350, until: a.end }; return; } }
  };
  const walk = (dt, x, z) => { const nav = navOf(navs, c.state.zone), d = Math.hypot(x - c.x, z - c.z), st = Math.min(d, c.self.speed * dt / 1000); if (d < 0.05) return 0; c.rot = Math.atan2(x - c.x, z - c.z); const q = nav.collide(c.x + (x - c.x) / d * st, c.z + (z - c.z) / d * st, 0.4); c.x = q.x; c.z = q.z; c.moving = true; return d - st; };
  function go(dt, zone, x, z, near = 0.6) { // true ao chegar
    let gx = x, gz = z, portal = null;
    if (c.state.zone !== zone) { portal = ZONES[c.state.zone].portals.find((p) => p.to === zone); gx = portal.x; gz = portal.z; near = 2; }
    if (Math.hypot(gx - c.x, gz - c.z) <= near) { if (portal) c.send('travel', { portal: portal.id }); return !portal; }
    const key = `${c.state.zone}:${gx.toFixed(0)}:${gz.toFixed(0)}`;
    if (!path || goal !== key) { path = navOf(navs, c.state.zone).path(c.x, c.z, gx, gz) || [[gx, gz]]; goal = key; }
    const w = path[0]; if (walk(dt, w[0], w[1]) < 0.6) { path.shift(); if (!path.length) path = null; } return false;
  }
  const inBag = (f) => c.self.inv.find((s) => f(ITEMS[s.item]));
  function gearUp() { for (const s of c.self.inv) { const it = ITEMS[s.item]; if (it.slot && it.level <= c.self.level && (!c.self.equip[it.slot] || it.price > ITEMS[c.self.equip[it.slot].item].price)) { c.send('equip', { uid: s.uid }); return; } } }
  function shop(npc) {
    for (const s of [...c.self.inv]) { const it = ITEMS[s.item]; const need = Object.values(QUESTS).some((q) => c.self.quests[q.id]?.state !== 'done' && q.objectives.some((o) => o.item === s.item)); if ((it.type === 'material' && !need) || it.slot) c.send('sell', { uid: s.uid, qty: s.qty }); }
    if (npc === 'brann') for (const id of [...NPCS.brann.shop].sort((a, b) => ITEMS[b].price - ITEMS[a].price)) { const it = ITEMS[id], cur = c.self.equip[it.slot]; if (it.level <= c.self.level && it.price <= c.self.gold - 40 && (!cur || it.price > ITEMS[cur.item].price)) { c.send('buy', { npc, item: id, qty: 1 }); gearUp(); } }
    else { const id = c.self.level >= 5 && npc === 'mirela' ? 'potion_hp_m' : 'potion_hp_s'; const n = 6 - countItem(c.self, id); if (n > 0) c.send('buy', { npc, item: id, qty: Math.max(1, Math.min(n, Math.floor(c.self.gold / ITEMS[id].price))) }); }
  }
  const visited = {};
  function visit(dt, npc, act) { const n = npcPos(npc); if (go(dt, n.zone, n.x, n.z, 3.5)) { act(); idle = now() + talk * (0.7 + rng() * 0.6); visited[npc] = now(); return true; } return false; }

  function nextTask() {
    const s = c.self, qs = Object.values(QUESTS).filter((q) => q.id !== 'q_peles' || true);
    const ready = qs.filter((q) => s.quests[q.id]?.state === 'ready'), here = (q, k) => npcPos(q[k]).zone === c.state.zone;
    const avail = qs.filter((q) => canAccept(s, q) && !(q.repeatable && s.quests[q.id]));
    const active = qs.filter((q) => s.quests[q.id]?.state === 'active' && !(q.repeatable && qs.some((o) => !o.repeatable && s.quests[o.id]?.state === 'active')));
    const talkHere = ready.find((q) => here(q, 'turnin')); if (talkHere) return { npc: talkHere.turnin, act: () => c.send('qturnin', { id: talkHere.id }) };
    const takeHere = avail.find((q) => here(q, 'giver')); if (takeHere) return { npc: takeHere.giver, act: () => c.send('qaccept', { id: takeHere.id }) };
    if (c.state.zone === 'bastiao') { for (const n of ['brann', 'mirela']) if (!visited[n] || now() - visited[n] > 240000) if (s.gold > 90) return { npc: n, act: () => shop(n) }; }
    const hunt = active.filter((q) => !(q.id === 'q_morvak' && s.level < 6)).map((q) => ({ q, i: q.objectives.findIndex((o, i) => s.quests[q.id].prog[i] < o.count) })).find((o) => o.i >= 0);
    if (hunt) { const o = hunt.q.objectives[hunt.i]; return { mob: o.monster || Object.values(MONSTERS).find((m) => m.drops.some((d) => d.item === o.item)).id }; }
    if (ready.length) return { npc: ready[0].turnin, act: () => c.send('qturnin', { id: ready[0].id }) };
    if (avail.length) return { npc: avail[0].giver, act: () => c.send('qaccept', { id: avail[0].id }) };
    return { mob: s.level < 3 ? 'spider' : s.level < 5 ? 'skeleton' : 'wisp' };
  }
  function useSkills(e, d) {
    const s = c.self, m = MONSTERS[e.def], edge = d - m.radius, un = [1, 1, 2, 3, 5, 7], cd = (k) => (cds[k] || 0) <= now();
    if (now() < gcd) return; const use = (k) => { c.send('skill', { slot: k }); gcd = now() + 700 + rng() * 500; };
    if (edge > 4 && d > 4.2 && edge < 14 && s.level >= 2 && cd(2) && s.mp >= 12) return use(2);
    if (edge > 2.6) return;
    if (s.level >= 7 && cd(5) && s.mp >= 30 && (e.hp / e.maxHp < 0.3 || s.mp > 60) && e.hp > s.atk * 2) return use(5);
    if (s.level >= 5 && cd(4) && s.mp >= 40 && m.elite | m.boss) return use(4);
    if (s.level >= 3 && cd(3) && s.mp >= 22 && (m.elite || m.boss || c.mobs().filter((o) => D(o, c) < 4).length > 1)) return use(3);
    if (cd(1) && s.mp >= 8) return use(1);
  }
  const cds = {}; let gcd = 0; c.on.cd = (m) => { cds[m.slot] = now() + m.ms; };

  function step(dt) {
    const s = c.self; c.moving = false; for (const e of c.state.ents.values()) if (e.id !== c.conn.id) { e.x = e.sx; e.z = e.sz; }
    if (s.dead) { if (now() > idle) c.send('respawn'); return; }
    if (now() < idle) return;
    if (dodge) { if (now() > dodge.until) dodge = null; else if (now() > dodge.from) { walk(dt, dodge.x, dodge.z); return; } }
    if (s.hp / s.maxHp < 0.45 && (cds.potion || 0) <= now() && c.state.me().flags & 2) { const p = inBag((i) => i.heal); if (p) { c.send('use', { uid: p.uid }); T.potions++; } }
    // luta em andamento
    let e = target && c.state.ents.get(target);
    if (e && e.dead) { if (fight) { T.fights.push({ def: e.def, ms: now() - fight.at, lost: +(fight.hp - s.hp / s.maxHp).toFixed(2), level: s.level }); } target = 0; fight = null; idle = now() + 500 + rng() * 900; gearUp(); return; }
    if (!e) { target = 0; fight = null; }
    if (e) {
      const m = MONSTERS[e.def], d = D(e, c);
      if (!fight && d < 6) fight = { at: now(), hp: s.hp / s.maxHp };
      teles = teles.filter((t) => t.end > now());
      if (d - m.radius > 2.0 && !teles.some((t) => inTele(t, c.x + (e.x - c.x) / d * 1.5, c.z + (e.z - c.z) / d * 1.5, 0.3))) { if (d > 12) go(dt, c.state.zone, e.x, e.z, 1); else { path = null; walk(dt, e.x, e.z); } }
      if (!s.auto) c.send('attack', { id: e.id });
      useSkills(e, d); return;
    }
    const inCombat = c.state.me().flags & 2, near = c.mobs().filter((o) => o.flags & 2 && D(o, c) < 7).sort((a, b) => D(a, c) - D(b, c))[0];
    if (near && inCombat) { target = near.id; return; }
    if (resting) { if (s.hp / s.maxHp > 0.9) resting = false; else return; }
    if (!inCombat && s.hp / s.maxHp < 0.55) { resting = true; return; }
    const t = nextTask();
    if (t.npc) return void visit(dt, t.npc, t.act);
    if (c.state.zone !== 'bosque') return void go(dt, 'bosque', 0, 0);
    const big = t.mob === 'morvak' || t.mob === 'treant';
    if (big && askHelp && t.mob === 'morvak' && now() - asked > 240000) { asked = now(); c.send('chat', { text: '/mundo alguém pro boss?' }); T.events.push(`${min()} pediu ajuda para ${t.mob}`); }
    const list = c.mobs(t.mob).filter((o) => !(o.flags & 2) || big).sort((a, b) => D(a, c) - D(b, c));
    if (t.mob === 'morvak') {
      // espera o grupo na trilha, ajuda contra o ent e só então segue para o Trono
      const busy = c.mobs().filter((o) => (o.def === 'morvak' || o.def === 'treant') && o.flags & 2 && D(o, c) < 60).sort((a, b) => D(a, c) - D(b, c))[0];
      if (busy) { target = busy.id; path = null; return; }
      const north = [...c.state.ents.values()].filter((o) => o.bot && !o.dead && o.z > 105 && Math.abs(o.x) < 15).length >= 3;
      go(dt, 'bosque', north ? 0 : -10, north ? 113 : 74, 3); return;
    }
    if (list.length) { if (D(list[0], c) > 25) go(dt, 'bosque', list[0].x, list[0].z, 3); else { target = list[0].id; path = null; } } else { const sp = ZONES.bosque.spawns.find((o) => o.monster === t.mob); go(dt, 'bosque', sp.x, sp.z - 14, 4); }
  }
  hook?.(sim, c, T);
  let t0 = performance.now(), n = 0;
  while (now() < maxMin * 60000 && c.self?.quests[stopAt]?.state !== 'done') {
    sim.tick(50); n++; step(50);
    if (now() >= posAt && !c.self.dead) { posAt = now() + 100; c.send('pos', { x: c.x, z: c.z, rot: c.rot, moving: !!c.moving }); }
  }
  return { ...T, minutes: min(), level: c.self.level, gold: c.self.gold, equip: Object.values(c.self.equip).map((i) => i?.item), done: c.self.quests[stopAt]?.state === 'done', sim, client: c, msPerTick: (performance.now() - t0) / n };
}
export function summary(r) {
  const by = {}; for (const f of r.fights) (by[f.def] ||= []).push(f);
  return { minutos: r.minutes, nivel: r.level, mortes: r.deaths, pocoes: r.potions, correcoes: r.corrections, ouro: r.gold, equip: r.equip, niveis: r.levels, missoes: Object.fromEntries(Object.entries(r.quests).map(([k, v]) => [k, `${v.accepted}→${v.done ?? '…'}`])), lutas: Object.fromEntries(Object.entries(by).map(([k, l]) => [k, `n=${l.length} tempo=${(l.reduce((a, f) => a + f.ms, 0) / l.length / 1000).toFixed(1)}s vida perdida=${Math.round(l.reduce((a, f) => a + f.lost, 0) / l.length * 100)}%`])), eventos: r.events };
}
if (typeof process !== 'undefined' && process.argv[1]?.endsWith('autoplayer.js')) { // node tests/sim/autoplayer.js [seed] [bots] [skill]
  const [seed = 1, bots = 14, skill = 0.75] = process.argv.slice(2).map(Number); console.log(JSON.stringify(summary(autoplay({ seed, bots, skill })), null, 1));
}
