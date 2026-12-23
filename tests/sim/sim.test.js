import test from 'node:test';
import assert from 'node:assert/strict';
import { Client, createSim, openField, place, run } from './helpers.js';
import { CLASSES, SKILLS } from '../../game/src/shared/data/classes.js';
import { ITEMS, resolveItem } from '../../game/src/shared/data/items.js';
import { MONSTERS } from '../../game/src/shared/data/monsters.js';
import { QUESTS } from '../../game/src/shared/data/quests.js';
import { ZONES } from '../../game/src/shared/data/zones.js';
import { BAG_SIZE, C } from '../../game/src/shared/protocol.js';
import { makeRng } from '../../game/src/shared/util.js';

const solo = (o = {}, seed = 3) => { const sim = createSim({ seed, bots: 0 }); const c = new Client(sim).join(o); return { sim, c, p: sim._debug.world.players.get(c.conn.id), W: sim._debug.world }; };
const save = (o = {}) => ({ v: 1, name: 'Salvo', cls: 'knight', look: {}, level: 1, xp: 0, gold: 0, inv: [], equip: { weapon: 'sword_rusty', helm: null, chest: 'chest_cloth' }, quests: {}, ...o });
/** isola um monstro: remove os demais da zona e o põe perto do jogador */
function arena(sim, c, def, n = 1, d = 2.5) {
  const Z = openField(sim), l = Z.mobs.filter((m) => m.def === def).slice(0, n);
  place(sim, c, 20, -135, 'bosque');
  for (const m of [...Z.mobs]) if (!l.includes(m)) { m.dead = true; }
  l.forEach((m, i) => { m.x = m.hx = 20 + Math.cos(i * 2.1) * d; m.z = m.hz = -135 + Math.sin(i * 2.1) * d; m.wx = m.x; m.wz = m.z; }); run(sim, 150);
  return l;
}

test('JOIN: WELCOME, ZONE completa, ficha inicial e SAVE', () => {
  const { sim, c } = solo({ name: '  <b>Zé   da Cinza</b> que nome enorme ' });
  assert.equal(c.log[0].t, 'welcome'); assert.equal(c.log[1].t, 'zone'); assert.equal(c.log[1].zone, 'bastiao');
  assert.ok(c.self.name.length <= 16 && !/[<>]/.test(c.self.name));
  for (const k of ['name', 'cls', 'look', 'level', 'xp', 'xpNext', 'hp', 'maxHp', 'mp', 'maxMp', 'atk', 'def', 'crit', 'speed', 'gold', 'inv', 'equip', 'quests', 'dead', 'auto']) assert.ok(k in c.self, k);
  assert.equal(c.state.me().look.gear.weapon, 'sword_rusty');
  assert.equal(c.log[1].ents.filter((e) => e.kind === 'npc').length, ZONES.bastiao.npcs.length);
  run(sim, 2000); assert.equal(c.got('save').length, 1);
});

test('JOIN com SaveData: restaura, e valida lixo', () => {
  const a = solo({ save: save({ level: 5, xp: 100, gold: 77, inv: [{ item: 'wolf_pelt', qty: 60 }, { item: '__proto__', qty: 1 }, { item: 'constructor', qty: 2 }], equip: { weapon: 'blade_morvak', helm: 'chest_iron', chest: 'chest_iron' }, quests: { q_lobos: { state: 'done', prog: [5] }, toString: { state: 'active', prog: [] }, q_ossos: { state: 'active', prog: [3] } } }) }).c.self;
  assert.equal(a.level, 5); assert.equal(a.gold, 77); assert.deepEqual(a.inv.map((i) => i.qty), [50, 10]);
  assert.equal(a.equip.weapon, null, 'nível insuficiente'); assert.equal(a.equip.helm, null, 'slot errado'); assert.equal(a.equip.chest.item, 'chest_iron');
  assert.deepEqual(Object.keys(a.quests).sort(), ['q_lobos', 'q_ossos']); assert.deepEqual(a.quests.q_ossos.prog, [3]);
  for (const s of [5, 'x', [], { v: 1 }, { v: 1, level: NaN, inv: 'a', quests: [null], equip: 7, look: 3 }, { v: 99, level: 10 }]) assert.ok(solo({ save: s }).c.self.level === 1);
});

test('ida e volta do SAVE preserva o progresso', () => {
  const { sim, c } = solo({ save: save({ level: 4, xp: 50, gold: 500, inv: [{ item: 'potion_hp_s', qty: 7 }] }) }); run(sim, 1500);
  const s = c.got('save').at(-1).data, d = solo({ save: s }).c.self;
  for (const k of ['level', 'xp', 'gold', 'maxHp', 'atk']) assert.equal(d[k], c.self[k]); assert.equal(d.inv[0].qty, 7);
});

test('POS: aceita movimento normal, corrige teleporte e respeita limites', () => {
  const { sim, c, p } = solo(); run(sim, 2000); let z = p.z;
  for (let i = 0; i < 20; i++) { z += 0.6; run(sim, 100); c.send('pos', { x: 0, z, rot: 0, moving: true }); }
  assert.ok(Math.abs(p.z - z) < 1e-6); assert.equal(c.got('move').length, 0);
  c.send('pos', { x: 60, z: 60, rot: 0, moving: true }); assert.ok(Math.abs(p.z - z) < 1e-6);
  assert.equal(c.got('move', (m) => m.kind === 'teleport').length, 1);
  run(sim, 1000); assert.equal(p.moving, false, 'cliente parou de falar');
  let dist = 0; for (let i = 0; i < 50; i++) { const x0 = p.x; run(sim, 100); c.send('pos', { x: p.x + 1.4, z: p.z, rot: 0, moving: true }); dist += p.x - x0; } // 14 m/s
  assert.ok(dist < 5 * p.speed * 1.25 + 12, 'velocidade limitada: ' + dist);
});

test('lobo morre em ~4–6 s sem risco; ataque automático e golpe crescente', () => {
  for (const seed of [1, 2, 3, 4, 5]) {
    const { sim, c } = solo({}, seed); const [w] = arena(sim, c, 'wolf'); c.clear(); c.send('attack', { id: w.id });
    const t = run(sim, 15000, () => { if (!w.dead) c.send('skill', { slot: 1 }); return w.dead; });
    assert.ok(t >= 2800 && t <= 6500, `tempo ${t}`); assert.ok(c.self.hp / c.self.maxHp > 0.6, `vida ${c.self.hp}`);
    run(sim, 100); assert.equal(c.got('xp').length, 1); assert.equal(c.self.auto, false); assert.ok(c.got('loot').length <= 1);
    run(sim, 5000); assert.ok(!c.state.ents.has(w.id), 'cadáver some');
  }
});

test('três cães são perigosos para um novato, mas dá para vencer', () => {
  const N = 20;
  for (const cls of ['knight', 'mage', 'assassin']) for (const potions of [false, true]) {
    let lost = 0, dead = 0, used = 0;
    for (let seed = 1; seed <= N; seed++) {
      const { sim, c, p } = solo({ cls }, seed), l = arena(sim, c, 'wolf', 3);
      run(sim, 60000, () => {
        const w = l.find((m) => !m.dead); if (!w || c.self.dead) return true;
        if (!c.self.auto) c.send('attack', { id: w.id }); if (p.cds[1] <= sim.time) c.send('skill', { slot: 1 });
        const pot = potions && p.hp < p.maxHp / 2 && p.potUntil <= sim.time && c.self.inv.find((i) => i.item === 'potion_hp_s'); if (pot) { c.send('use', { uid: pot.uid }); used++; }
      });
      lost += 1 - c.self.hp / c.self.maxHp; dead += c.self.dead ? 1 : 0;
    }
    if (potions) assert.ok(dead <= 1 && used >= N, `${cls} com as poções iniciais: ${dead}/${N} mortes, ${used} poções`); // perigo real, mas vencível
    else { assert.ok(lost / N > 0.5, `${cls} perda média ${lost / N}`); if (cls === 'knight') assert.ok(dead <= N * 0.25, `cavaleiro sem poção: ${dead}/${N}`); }
  }
});

test('habilidades: nível, vigor, recarga, alcance, investida, redemoinho, brado, execução', () => {
  const lo = solo(); lo.c.send('skill', { slot: 2 }); assert.equal(lo.c.got('err').at(-1).code, 'level');
  const { sim, c, p } = solo({ save: save({ level: 8, equip: { weapon: 'sword_knight', helm: null, chest: 'chest_iron' } }) });
  const [m] = arena(sim, c, 'treant', 1, 10); c.send('target', { id: m.id });
  c.send('skill', { slot: 5 }); assert.equal(c.got('err').at(-1).code, 'range');
  c.clear(); c.send('skill', { slot: 2 });
  const mv = c.got('move')[0]; assert.equal(mv.kind, 'dash'); assert.equal(c.got('cast')[0].skill, 'charge'); assert.ok(Math.hypot(mv.x - m.x, mv.z - m.z) < 4);
  assert.deepEqual(c.got('cd').map((x) => x.slot).sort(), [0, 2]);
  c.send('pos', { x: 20, z: -135, rot: 0, moving: true }); assert.ok(Math.abs(p.x - mv.x) < 0.02, 'POS atrasado durante a investida é ignorado');
  run(sim, 500); assert.equal(c.got('hit', (h) => h.skill === 'charge').length, 1); assert.equal(c.got('buff', (b) => b.buff === 'stun' && b.id === m.id).length, 1);
  c.send('skill', { slot: 2 }); assert.equal(c.got('err').at(-1).code, 'cd');
  run(sim, 300); c.clear(); c.send('skill', { slot: 3 }); run(sim, 1200); assert.equal(c.got('hit', (h) => h.skill === 'whirl').length, 3);
  c.send('skill', { slot: 4 }); run(sim, 700); assert.ok(p.buffs.some((b) => b.id === 'warcry'));
  p.mp = 0; c.send('skill', { slot: 1 }); assert.equal(c.got('err').at(-1).code, 'mana');
  const ex = (hp) => { p.mp = 90; p.crit = 0; p.cds[5] = 0; p.auto = false; m.hp = hp; c.clear(); c.send('skill', { slot: 5 }); c.send('stop'); run(sim, 1000); return c.got('hit', (h) => h.skill === 'execute')[0].dmg; };
  m.maxHp = 1e6; m.atk = 1; p.hp = p.maxHp; const full = ex(9e5), low = ex(2e5); assert.ok(low > full * 1.6, `${low} vs ${full}`);
});

test('morte e RESPAWN no santuário', () => {
  const { sim, c, p } = solo(); const [w] = arena(sim, c, 'wolf'); p.hp = 3; run(sim, 5000, () => c.self.dead);
  assert.ok(c.self.dead); assert.equal(c.got('die', (d) => d.id === p.id)[0].killer, w.id);
  c.send('skill', { slot: 1 }); assert.equal(c.got('err').at(-1).code, 'dead'); c.send('travel', { portal: 'to_bastiao' });
  c.send('respawn'); assert.equal(c.state.zone, 'bastiao'); assert.equal(c.self.dead, false); assert.equal(c.self.hp, c.self.maxHp); assert.equal(c.state.me().dead, false);
  run(sim, 15000); assert.equal(w.mode, 'idle'); assert.equal(w.hp, w.maxHp);
});

test('leash: monstro desiste longe de casa e volta curado', () => {
  const { sim, c, p } = solo(); const [w] = arena(sim, c, 'wolf'); c.send('attack', { id: w.id }); run(sim, 2500); assert.ok(w.hp < w.maxHp); c.send('stop'); p.armor = 9999;
  for (let i = 0; i < 80 && w.mode !== 'return'; i++) { p.x += 0.6; p.z += 0.3; run(sim, 100); } assert.equal(w.mode, 'return');
  run(sim, 15000); assert.equal(w.mode, 'idle'); assert.equal(w.hp, w.maxHp); assert.ok(Math.hypot(w.x - w.hx, w.z - w.hz) < 7);
});

test('aranha envenena; fogo-fátuo dispara projétil', () => {
  const a = solo({ save: save({ level: 5 }) }); arena(a.sim, a.c, 'spider'); run(a.sim, 9000); assert.ok(a.c.got('hit', (h) => h.kind === 'poison').length >= 3); assert.ok(a.c.got('buff', (b) => b.buff === 'poison').length);
  const b = solo({ save: save({ level: 5 }) }); arena(b.sim, b.c, 'wisp', 1, 8); run(b.sim, 4000); assert.ok(b.c.got('proj').length); assert.ok(b.c.got('hit', (h) => h.kind === 'magic').length);
});

test('ent: aviso de área; sair do círculo evita o dano, ficar dói muito', () => {
  const play = (dodge) => {
    const { sim, c, p } = solo({ save: save({ level: 6, equip: { weapon: 'sword_knight', helm: 'helm_leather', chest: 'chest_iron' } }) }); const [m] = arena(sim, c, 'treant'); m.nextAtk = Infinity; let tele = null;
    c.on.tele = (t) => { tele ||= t; }; run(sim, 12000, () => !!tele); assert.ok(tele && tele.r > 0 && tele.ms > 0); m.nextAtk = Infinity; p.hp = p.maxHp; c.clear();
    if (dodge) { p.x = tele.x + tele.r + 1; p.z = tele.z; } run(sim, tele.ms + 100); return [c.got('hit', (h) => h.skill === 'treant_slam' && h.dst === p.id)[0]?.dmg || 0, p.maxHp];
  };
  assert.equal(play(true)[0], 0); const [d, hp] = play(false); assert.ok(d / hp > 0.15 && d / hp < 0.6, `${d}/${hp}`);
});

test('missão completa: aceitar, progresso, pronta, entregar; repetível e abandono', () => {
  const { sim, c, p, W } = solo(); c.send('qaccept', { id: 'q_lobos' }); assert.equal(c.got('err').at(-1).code, 'range');
  const at = (n) => { const o = ZONES.bastiao.npcs.find((x) => x.npc === n); place(sim, c, o.x, o.z - 2, 'bastiao'); };
  at('ysolde'); c.send('qaccept', { id: 'q_ossos' }); assert.equal(c.got('err').at(-1).code, 'level');
  c.send('qaccept', { id: 'q_lobos' }); assert.equal(c.self.quests.q_lobos.state, 'active'); c.send('qturnin', { id: 'q_lobos' }); assert.equal(c.got('err').at(-1).code, 'quest');
  p.quests.q_lobos.prog[0] = 4; const [w] = arena(sim, c, 'wolf'); w.hp = 1; c.send('attack', { id: w.id }); run(sim, 1500);
  assert.equal(c.self.quests.q_lobos.state, 'ready'); assert.deepEqual(c.got('quest').map((q) => q.kind), ['accepted', 'progress', 'ready']);
  at('ysolde'); const gold = c.self.gold; c.send('qturnin', { id: 'q_lobos' }); assert.equal(c.self.quests.q_lobos.state, 'done'); assert.equal(c.self.gold, gold + QUESTS.q_lobos.rewards.gold); assert.ok(c.self.inv.some((i) => i.item === 'helm_leather')); assert.equal(c.self.level, 2);
  assert.equal(c.got('levelup').length, 1); c.send('qaccept', { id: 'q_lobos' }); assert.equal(c.got('err').at(-1).code, 'quest');
  at('brann'); p.inv = [{ uid: 900, item: 'wolf_pelt', qty: 9 }]; for (let i = 0; i < 2; i++) { c.send('qaccept', { id: 'q_peles' }); assert.equal(c.self.quests.q_peles.state, 'ready'); c.send('qturnin', { id: 'q_peles' }); assert.equal(c.self.quests.q_peles.state, 'done'); }
  assert.equal(c.self.inv[0].qty, 1); c.send('qaccept', { id: 'q_peles' }); assert.equal(c.self.quests.q_peles.prog[0], 1);
  c.send('qabandon', { id: 'q_peles' }); assert.equal(c.self.quests.q_peles, undefined); assert.ok(W);
});

test('loja, equipamento, poções e mochila cheia', () => {
  const { sim, c, p } = solo({ save: save({ level: 3, gold: 1000 }) }); c.send('buy', { npc: 'brann', item: 'sword_iron', qty: 1 }); assert.equal(c.got('err').at(-1).code, 'range');
  place(sim, c, -23, 8); c.send('buy', { npc: 'brann', item: 'potion_hp_s', qty: 1 }); assert.equal(c.got('err').at(-1).code, 'shop');
  c.send('buy', { npc: 'brann', item: 'sword_iron', qty: 1 }); assert.equal(c.self.gold, 1000 - ITEMS.sword_iron.price);
  const atk = c.self.atk, u = c.self.inv.find((i) => i.item === 'sword_iron').uid; c.send('equip', { uid: u }); assert.equal(c.self.atk, atk + 5); assert.equal(c.state.me().look.gear.weapon, 'sword_iron'); assert.ok(c.got('look').length);
  c.send('unequip', { slot: 'weapon' }); assert.equal(c.self.equip.weapon, null); c.send('sell', { uid: u }); assert.equal(c.self.gold, 1000 - 90 + 22);
  c.send('buy', { npc: 'brann', item: 'sword_knight', qty: 1 }); c.send('equip', { uid: c.self.inv.find((i) => i.item === 'sword_knight').uid }); assert.equal(c.got('err').at(-1).code, 'level');
  p.gold = 9999; c.send('buy', { npc: 'brann', item: 'helm_leather', qty: 99 }); assert.equal(c.self.inv.length, BAG_SIZE); assert.equal(c.got('err').at(-1).code, 'bag');
  place(sim, c, 23, -3); p.inv.pop(); c.send('buy', { npc: 'mirela', item: 'potion_hp_s', qty: 5 }); const pot = c.self.inv.find((i) => i.item === 'potion_hp_s'); p.hp = 20; p.combatUntil = 1e9; c.send('use', { uid: pot.uid }); assert.equal(c.self.hp, 80); assert.equal(c.got('cd', (m) => m.slot === 'potion').length, 1); p.hp = 20; c.send('use', { uid: pot.uid }); assert.equal(c.got('err').at(-1).code, 'cd');
});

test('dois humanos se veem, lutam juntos e ambos recebem recompensa; quem sai some', () => {
  const sim = createSim({ seed: 5, bots: 0 }), a = new Client(sim).join({ name: 'Ana' }), b = new Client(sim).join({ name: 'Beto' });
  assert.ok(a.state.ents.has(b.conn.id)); assert.ok(b.state.ents.has(a.conn.id)); assert.notEqual(a.conn.id, b.conn.id);
  const [m] = arena(sim, a, 'treant'); assert.ok(!b.state.ents.has(a.conn.id)); place(sim, b, 21, -134, 'bosque'); assert.ok(a.state.ents.has(b.conn.id));
  m.hp = 120; m.atk = 1; a.send('attack', { id: m.id }); b.send('attack', { id: m.id }); run(sim, 20000, () => m.dead); assert.ok(m.dead);
  m.maxHp = 1; for (const c of [a, b]) { assert.equal(c.got('xp').length, 1); assert.ok(c.got('loot')[0].items.some((i) => i.item === 'rotten_bark')); assert.ok(c.got('hit', (h) => h.src === a.conn.id).length && c.got('hit', (h) => h.src === b.conn.id).length); }
  a.send('chat', { text: 'oi' }); assert.equal(b.got('chat', (x) => x.name === 'Ana' && x.ch === 'say').length, 1); a.send('emote', { name: 'wave' }); assert.equal(b.got('emote').length, 1);
  a.conn.close(); assert.ok(!b.state.ents.has(a.conn.id)); run(sim, 2000); a.send('chat', { text: 'x' }); assert.equal(b.got('chat', (x) => x.name === 'Ana').length, 1);
});

test('chat: limite de cadência, tamanho e canal mundo entre zonas', () => {
  const sim = createSim({ seed: 5, bots: 0 }), a = new Client(sim).join({ name: 'Ana' }), b = new Client(sim).join({ name: 'Beto' }); place(sim, b, 0, -150, 'bosque');
  a.send('chat', { text: '/mundo olá\u0007 bosque' }); assert.equal(b.got('chat', (m) => m.ch === 'world')[0].text, 'olá bosque'); a.send('chat', { text: 'x'.repeat(999) }); assert.equal(a.got('chat').at(-1).text.length, 160); assert.equal(b.got('chat', (m) => m.ch === 'say').length, 0);
  for (let i = 0; i < 9; i++) a.send('chat', { text: 'spam' }); assert.equal(a.got('err').at(-1).code, 'chat');
});

test('mensagens malformadas nunca lançam nem corrompem o estado', () => {
  const sim = createSim({ seed: 9, bots: 6 }), c = new Client(sim, { keep: false }); const rng = makeRng(4), types = [...Object.values(C), 'x', '__proto__', 'constructor', 'toString', 5, null];
  const junk = [undefined, null, NaN, Infinity, -1, 0, 1, 2, 3.5, 1e308, '', 'a', '__proto__', 'constructor', 'weapon', 'brann', 'sword_iron', 'q_lobos', 'to_bosque', [], {}, [NaN], { a: 1 }, true, () => 1];
  const j = () => junk[Math.floor(rng() * junk.length)];
  for (const m of junk) c.conn.receive(m); c.conn.receive({ t: 'pos' }); c.conn.receive({ t: 'join', name: { a: 1 }, look: [1], cls: '__proto__', save: { v: 1, inv: [null, 5, { item: {}, qty: 'x' }], quests: { q_lobos: null, q_ossos: { state: 'ready', prog: 'abc' } } } });
  assert.equal(c.self.level, 1);
  for (let i = 0; i < 20000; i++) {
    c.conn.receive({ t: types[Math.floor(rng() * types.length)], id: j(), x: j(), z: j(), rot: j(), slot: j(), uid: j(), npc: j(), item: j(), qty: j(), portal: j(), text: j(), name: j(), moving: j() });
    if (i % 20 === 0) sim.tick(50);
  }
  for (const dt of [NaN, -5, 0, undefined, 'a']) sim.tick(dt); assert.ok(Number.isFinite(sim.time) && Number.isFinite(c.self.gold));
});

test('mensagens aleatórias com as três classes em combate não quebram nada', () => {
  for (const cls of ['knight', 'mage', 'assassin']) {
    const { sim, c } = solo({ save: save({ cls, level: 9, equip: {} }) }, 8); const l = arena(sim, c, 'treant', 2, 6), p = sim._debug.world.players.get(c.conn.id), rng = makeRng(77); p.maxHp = p.hp = 1e7;
    for (const m of l) m.hp = m.maxHp = 1e7;
    for (let i = 0; i < 4000; i++) { if (i % 60 === 0) { p.x = 20; p.z = -135; } p.mp = p.maxMp; p.cds.fill(0); if (rng() < 0.3) c.send('target', { id: l[i & 1].id }); c.send('skill', { slot: 1 + Math.floor(rng() * 5), rot: [undefined, NaN, 1e300, 'x', rng() * 9][i % 5] }); if (rng() < 0.1) c.send('stop'); sim.tick(50); }
    assert.ok(Number.isFinite(p.x + p.z + p.rot + p.hp)); assert.ok(c.got('hit').length > 200, `${cls}: ${c.got('hit').length} golpes, ${p.x},${p.z} ${p.zone}`);
  }
});

test('determinismo: mesma semente e mesmas entradas → mesmo registro', () => {
  const go = (seed) => { const sim = createSim({ seed, bots: 14 }), c = new Client(sim).join(); run(sim, 60000, () => { if (sim.time === 20000) c.send('chat', { text: 'oi' }); }); return JSON.stringify(c.log); };
  assert.equal(go(11), go(11)); assert.notEqual(go(11), go(12));
});

test('ids de skill/monstro usados existem nos dados', () => { for (const m of Object.values(MONSTERS)) for (const d of m.drops) for (const cls of Object.keys(CLASSES)) assert.ok(ITEMS[resolveItem(d.item, cls)], d.item + ' ' + cls); for (const q of Object.values(QUESTS)) for (const i of q.rewards.items) for (const cls of Object.keys(CLASSES)) assert.ok(resolveItem(i.item, cls), i.item); for (const c of Object.values(CLASSES)) assert.ok(c.skills.every((k) => SKILLS[k])); });
