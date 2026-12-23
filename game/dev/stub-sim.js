// Simulação PROVISÓRIA mínima, só para os módulos do cliente testarem o protocolo antes da simulação real ficar pronta.
// Use com ?sim=stub... (na prática: shared/sim/index.js reexporta este arquivo até ser substituído).
import { C, S } from '../src/shared/protocol.js';
import { ZONES, START_ZONE } from '../src/shared/data/zones.js';
import { MONSTERS } from '../src/shared/data/monsters.js';
import { NPCS } from '../src/shared/data/npcs.js';
import { CLASSES, SKILLS, xpForLevel } from '../src/shared/data/classes.js';
import { makeRng, dist, yawTo } from '../src/shared/util.js';

export function createSim({ seed = 1 } = {}) {
  const rng = makeRng(seed);
  let nextId = 1, time = 0, snapAcc = 0;
  const zones = {};
  for (const z of Object.values(ZONES)) {
    const ents = new Map();
    for (const n of z.npcs) { const d = NPCS[n.npc]; const id = nextId++; ents.set(id, { id, kind: 'npc', def: d.id, name: d.name, look: d.look, x: n.x, z: n.z, rot: n.rot, hp: 1, maxHp: 1, level: 1, dead: false }); }
    for (const s of z.spawns) {
      const m = MONSTERS[s.monster];
      const pts = s.fixed || Array.from({ length: s.count }, () => { const a = rng() * 6.283, r = Math.sqrt(rng()) * s.r; return [s.x + Math.cos(a) * r, s.z + Math.sin(a) * r]; });
      for (const [x, zz] of pts) { const id = nextId++; ents.set(id, { id, kind: 'mob', def: m.id, name: m.name, x, z: zz, rot: rng() * 6.283, hp: m.hp, maxHp: m.hp, level: m.level, dead: false, hx: x, hz: zz, tx: x, tz: zz, wait: rng() * 4000, respawnAt: 0, dirty: false }); }
    }
    zones[z.id] = ents;
  }
  const conns = [];
  const pub = (e) => ({ id: e.id, kind: e.kind, def: e.def, name: e.name, look: e.look, cls: e.cls, x: e.x, z: e.z, rot: e.rot, hp: e.hp, maxHp: e.maxHp, level: e.level, dead: e.dead });
  const toZone = (zone, msg) => { for (const c of conns) if (c.p && c.p.zone === zone) c.send(msg); };

  function enter(c, zone, x, z, rot) {
    const p = c.p; if (p.zone) { zones[p.zone].delete(p.id); toZone(p.zone, { t: S.LEAVE, id: p.id }); }
    p.zone = zone; p.x = x; p.z = z; p.rot = rot; zones[zone].set(p.id, p);
    for (const o of conns) if (o !== c && o.p && o.p.zone === zone) o.send({ t: S.ENTER, e: pub(p) });
    c.send({ t: S.ZONE, zone, x, z, rot, ents: [...zones[zone].values()].map(pub) });
  }

  return {
    get time() { return time; },
    connect(send) {
      const c = { send, p: null };
      conns.push(c);
      return {
        get id() { return c.p ? c.p.id : 0; },
        close() { const i = conns.indexOf(c); if (i > -1) conns.splice(i, 1); },
        receive(m) {
          const p = c.p;
          if (m.t === C.JOIN) {
            const cls = CLASSES.knight; const id = nextId++;
            const look = { ...m.look, gear: { weapon: 'sword_rusty', helm: null, chest: 'chest_cloth' } };
            c.p = { id, kind: 'player', name: m.name, cls: 'knight', look, hp: cls.base.hp, maxHp: cls.base.hp, level: 1, dead: false, x: 0, z: 0, rot: 0, target: 0, auto: false, nextAtk: 0 };
            c.self = { name: m.name, cls: 'knight', look, level: 1, xp: 0, xpNext: xpForLevel(1), hp: cls.base.hp, maxHp: cls.base.hp, mp: cls.base.mp, maxMp: cls.base.mp, atk: 15, def: 6, crit: 0.08, speed: cls.base.speed, gold: 25,
              inv: [{ uid: 1, item: 'potion_hp_s', qty: 3 }, { uid: 2, item: 'wolf_pelt', qty: 2 }, { uid: 3, item: 'sword_iron', qty: 1 }], equip: { weapon: { uid: 4, item: 'sword_rusty', qty: 1 }, helm: null, chest: { uid: 5, item: 'chest_cloth', qty: 1 } }, quests: {}, dead: false, auto: false };
            send({ t: S.WELCOME, id, time, self: c.self });
            const z = ZONES[START_ZONE]; enter(c, z.id, z.spawn.x, z.spawn.z, z.spawn.rot);
            send({ t: S.CHAT, ch: 'system', id: 0, name: '', text: 'Bem-vindo ao Véu de Cinzas (simulação provisória).' });
            return;
          }
          if (!p) return;
          if (m.t === C.POS) { p.x = m.x; p.z = m.z; p.rot = m.rot; p.moving = m.moving; p.dirty = true; }
          else if (m.t === C.TARGET) p.target = m.id;
          else if (m.t === C.ATTACK) { p.target = m.id; p.auto = true; send({ t: S.SELF, patch: { auto: true } }); }
          else if (m.t === C.STOP) { p.auto = false; send({ t: S.SELF, patch: { auto: false } }); }
          else if (m.t === C.SKILL) {
            const sk = SKILLS[CLASSES.knight.skills[m.slot]]; const tg = zones[p.zone].get(p.target);
            if (!sk) return;
            toZone(p.zone, { t: S.CAST, src: p.id, skill: sk.id, dst: tg ? tg.id : 0, x: p.x, z: p.z, ms: sk.windup });
            send({ t: S.CD, slot: m.slot, ms: sk.cd });
            if (tg && tg.kind === 'mob' && !tg.dead && dist(p.x, p.z, tg.x, tg.z) < Math.max(sk.range, sk.radius || 0) + 1) hit(p, tg, sk, c);
          }
          else if (m.t === C.TRAVEL) { const po = ZONES[p.zone].portals.find((q) => q.id === m.portal); if (po) enter(c, po.to, po.tx, po.tz, po.trot); }
          else if (m.t === C.CHAT) toZone(p.zone, { t: S.CHAT, ch: 'say', id: p.id, name: p.name, text: String(m.text).slice(0, 120) });
        },
      };
    },
    tick(dt) {
      time += dt; snapAcc += dt;
      for (const [zid, ents] of Object.entries(zones)) {
        for (const e of ents.values()) {
          if (e.kind !== 'mob') continue;
          if (e.dead) { if (time > e.respawnAt) { e.dead = false; e.hp = e.maxHp; e.x = e.hx; e.z = e.hz; toZone(zid, { t: S.ENTER, e: pub(e) }); } continue; }
          const m = MONSTERS[e.def]; if (!m.speed) continue;
          e.wait -= dt;
          if (e.wait <= 0) { const a = rng() * 6.283; e.tx = e.hx + Math.cos(a) * 6; e.tz = e.hz + Math.sin(a) * 6; e.wait = 3000 + rng() * 5000; }
          const d = dist(e.x, e.z, e.tx, e.tz);
          if (d > 0.3) { const st = Math.min(d, m.speed * 0.4 * dt / 1000); e.rot = yawTo(e.x, e.z, e.tx, e.tz); e.x += Math.sin(e.rot) * st; e.z += Math.cos(e.rot) * st; e.dirty = true; e.moving = true; } else if (e.moving) { e.moving = false; e.dirty = true; }
        }
      }
      for (const c of conns) { const p = c.p; if (!p || !p.auto) continue; const tg = zones[p.zone].get(p.target); if (tg && tg.kind === 'mob' && !tg.dead && time >= p.nextAtk && dist(p.x, p.z, tg.x, tg.z) < 3.2) { p.nextAtk = time + SKILLS.basic.cd; toZone(p.zone, { t: S.CAST, src: p.id, skill: 'basic', dst: tg.id, x: p.x, z: p.z, ms: 280 }); hit(p, tg, SKILLS.basic, c); } }
      if (snapAcc >= 100) {
        snapAcc = 0;
        for (const [zid, ents] of Object.entries(zones)) { const a = []; for (const e of ents.values()) if (e.dirty) { a.push(e.id, +e.x.toFixed(2), +e.z.toFixed(2), +e.rot.toFixed(2), e.moving ? 1 : 0); e.dirty = false; } if (a.length) toZone(zid, { t: S.SNAP, time, a }); }
      }
    },
  };

  function hit(p, tg, sk, c) {
    const m = MONSTERS[tg.def]; const crit = rng() < 0.15; const dmg = Math.round(15 * (sk.power || 1) * (crit ? 1.75 : 1) * (0.9 + rng() * 0.2));
    if (!m.immortal) tg.hp = Math.max(0, tg.hp - dmg);
    toZone(p.zone, { t: S.HIT, src: p.id, dst: tg.id, skill: sk.id, dmg, crit, kind: 'phys', hp: tg.hp });
    if (tg.hp <= 0) { tg.dead = true; tg.respawnAt = time + 6000; toZone(p.zone, { t: S.DIE, id: tg.id, killer: p.id }); c.send({ t: S.XP, amount: m.xp, from: tg.id }); c.send({ t: S.LOOT, from: tg.id, gold: 3, items: m.drops.slice(0, 1).map((d) => ({ item: d.item, qty: 1 })) }); setTimeout(() => {}, 0); const id = tg.id; const z = p.zone; const at = time + 4000; const iv = setInterval(() => { if (time >= at) { clearInterval(iv); toZone(z, { t: S.LEAVE, id }); } }, 200); }
  }
}
