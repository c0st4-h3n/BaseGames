import test from 'node:test';
import assert from 'node:assert/strict';
import { ITEMS } from '../../game/src/shared/data/items.js';
import { Client, createSim, place, run } from './helpers.js';

test('mundo vivo: bots passeiam, caçam, conversam sem spam e se movem suavemente', () => {
  const sim = createSim({ seed: 21, bots: 14 }), c = new Client(sim).join(), W = sim._debug.world, bots = sim._debug.ai.list;
  assert.equal(bots.length, 14); assert.ok(new Set(bots.map((b) => b.name)).size === 14); assert.ok(new Set(bots.map((b) => b.level)).size >= 6);
  for (const cls of ['knight', 'mage', 'assassin']) { const l = bots.filter((b) => b.cls === cls); assert.ok(l.length >= 4, cls); for (const b of l) for (const e of Object.values(b.equip)) if (e) assert.equal(ITEMS[e.item].cls, cls); }
  const used = new Set(); { const emit = W.zones.bosque.players; emit.push({ id: -1, dead: true, bot: true, brain: { state: 'x', skill: 0 }, buffs: [], dots: [], send: (m) => { if (m.t === 'cast') used.add(m.skill); }, dirty: new Set() }); }
  let kills = 0, jumps = 0, still = 0; const zones = new Set(), states = new Set(), prev = new Map(); (W.listeners.kill ||= []).push(() => kills++);
  c.on.move = (m) => prev.delete(m.id);
  const t0 = performance.now(), MIN = 10;
  run(sim, MIN * 60000, () => {
    for (const b of bots) {
      states.add(b.brain.state); if (b.zone) zones.add(b.id + b.zone);
      const p = prev.get(b.id); if (p && p.zone === b.zone && !p.dead && !b.dead && W.time > b.brain.holdUntil && W.time > b.lockUntil) { const d = Math.hypot(b.x - p.x, b.z - p.z); if (d > 0.75) jumps++; if (b.brain.state === 'go' && d < 0.01) still++; }
      prev.set(b.id, { x: b.x, z: b.z, zone: b.zone, dead: b.dead });
    }
  });
  const ms = (performance.now() - t0) / (MIN * 1200);
  assert.ok(ms < 1, `tick médio ${ms} ms`); assert.ok(kills > 100, `abates ${kills}`); assert.equal(jumps, 0); assert.ok(zones.size > 20); for (const s of ['stay', 'go', 'hunt', 'fight', 'train', 'rest']) assert.ok(states.has(s), s);
  for (const s of ['cleave', 'whirl', 'blood_lance', 'thorn_crown', 'veil_step', 'twin_fang', 'shadowstep']) assert.ok(used.has(s), 'bots usam ' + s);
  assert.ok(still / (MIN * 1200 * 14) < 0.05, 'bots travados');
  const chat = c.got('chat', (m) => m.id !== c.conn.id && m.ch !== 'system'); assert.ok(chat.length > 12 && chat.length < 90, `falas ${chat.length}`);
  assert.ok(c.got('emote').length > 3);
});

test('bots respondem ao jogador e admitem ser bots', () => {
  const sim = createSim({ seed: 4, bots: 14 }), c = new Client(sim).join(); run(sim, 12000);
  const ask = (text, re) => { c.clear(); c.send('chat', { text }); run(sim, 9000); const r = c.got('chat', (m) => m.id !== c.conn.id && m.ch !== 'system'); assert.ok(r.some((m) => re.test(m.text)), `${text} → ${r.map((m) => m.text)}`); };
  ask('/mundo oi', /opa|eae|salve|oi|fala/); ask('/mundo onde fica o ferreiro?', /Brann/); ask('/mundo você é bot?', /bot|bip/i); ask('/mundo alguém pro boss?', /upa|nível 6/);
});

test('bots ajudam o jogador em apuros e entram na luta do ent', () => {
  let helped = 0;
  for (let seed = 1; seed <= 6; seed++) {
    const sim = createSim({ seed, bots: 14 }), c = new Client(sim).join({ save: { v: 1, level: 6, inv: [], equip: { weapon: 'sword_iron' }, quests: {} } }), W = sim._debug.world; run(sim, 5000);
    const m = W.zones.bosque.mobs.find((e) => e.def === 'treant'), p = place(sim, c, m.x + 4, m.z, 'bosque'); p.armor = 500; c.send('attack', { id: m.id });
    run(sim, 60000, () => { if (!c.self.auto && !m.dead && !p.dead) c.send('attack', { id: m.id }); return [...m.dmgBy.keys()].length > 1; }); if (m.dmgBy.size > 1) helped++;
  }
  assert.ok(helped >= 3, `ajudaram em ${helped}/6`);
});

test('bots: 0 funciona', () => { const sim = createSim({ bots: 0 }); const c = new Client(sim).join(); run(sim, 1000); assert.equal([...c.state.ents.values()].filter((e) => e.bot).length, 0); });
