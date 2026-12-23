// Mecânicas do mago e do assassino, itens por classe e especiais do Morvak.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Client, createSim, openField, place, run } from './helpers.js';
import { CLASSES, SKILLS } from '../../game/src/shared/data/classes.js';
import { ITEMS, resolveItem } from '../../game/src/shared/data/items.js';
import { ZONES } from '../../game/src/shared/data/zones.js';
import { QUESTS } from '../../game/src/shared/data/quests.js';
import { createNav } from '../../game/src/shared/sim/nav.js';
import { inTele } from '../../game/src/shared/sim/mobs.js';

const save = (cls, level = 8, o = {}) => ({ v: 1, name: 'Teste', cls, look: {}, level, xp: 0, gold: 0, inv: [], equip: {}, quests: {}, ...o });
/** Jogador numa clareira vazia do bosque + `n` monstros `def`, parados e dóceis a `d` m. */
function arena(cls, def = 'treant', { n = 1, d = 8, level = 8, seed = 3, atk = 1 } = {}) {
  const sim = createSim({ seed, bots: 0 }), c = new Client(sim).join({ save: save(cls, level) }), W = sim._debug.world, Z = openField(sim), l = Z.mobs.filter((m) => m.def === def).slice(0, n);
  const p = place(sim, c, 20, -135, 'bosque'); for (const m of Z.mobs) if (!l.includes(m)) m.dead = true;
  l.forEach((m, i) => { m.x = m.hx = m.wx = 20 + i * 1.5; m.z = m.hz = m.wz = -135 + d; m.rot = 0; m.atk = atk; m.hp = m.maxHp = 1e6; m.thinkAt = m.wanderAt = Infinity; }); p.rot = 0; p.crit = 0; run(sim, 50); c.clear();
  return { sim, c, p, W, Z, m: l[0], l, hits: (k) => c.got('hit', (h) => h.skill === k && h.src === p.id && h.kind !== 'miss'), cast: (slot, o) => { p.mp = p.maxMp; p.gcdUntil = 0; p.cds[slot] = 0; c.send('skill', { slot, ...o }); } };
}
const target = (a, m = a.m) => a.c.send('target', { id: m.id });

test('JOIN por classe: ficha, equipamento inicial e identidade', () => {
  const j = (o) => new Client(createSim({ bots: 0 })).join(o).self, k = j({ cls: 'knight' }), m = j({ cls: 'mage' }), a = j({ cls: 'assassin' });
  assert.deepEqual([k.cls, m.cls, a.cls], ['knight', 'mage', 'assassin']); assert.equal(m.equip.weapon.item, 'staff_ash'); assert.equal(a.look.gear.weapon, 'dagger_rust');
  assert.ok(k.maxHp > a.maxHp && a.maxHp > m.maxHp); assert.ok(m.maxMp > k.maxMp); assert.ok(a.speed > k.speed && a.crit > k.crit); assert.equal(j({ cls: 'ninja' }).cls, 'knight');
});

test('save: antigo sem classe vira cavaleiro; itens extintos são convertidos; classe do save vale', () => {
  const j = (s, cls) => new Client(createSim({ bots: 0 })).join({ cls, save: s }).self;
  const o = j({ v: 1, name: 'V', level: 5, inv: [{ item: 'axe_bone', qty: 1 }, { item: 'chest_leather', qty: 1 }, { item: 'nada', qty: 2 }], equip: { weapon: 'axe_bone', chest: 'chest_leather', helm: 'sumiu' } }, 'mage');
  assert.equal(o.cls, 'knight'); assert.equal(o.equip.weapon.item, 'sword_knight'); assert.equal(o.equip.chest.item, 'chest_iron'); assert.equal(o.equip.helm, null); assert.deepEqual(o.inv.map((i) => i.item), ['sword_knight', 'chest_iron']);
  const lo = j({ v: 1, level: 1, inv: [], equip: { chest: 'chest_leather' } }); assert.equal(lo.equip.chest, null); assert.equal(lo.inv[0].item, 'chest_iron');
  const m = j(save('mage', 7, { equip: { weapon: 'greatsword_ember', chest: 'robe_gold' } }), 'knight'); assert.equal(m.cls, 'mage'); assert.equal(m.equip.weapon, null); assert.equal(m.equip.chest.item, 'robe_gold');
});

test('itens por classe: equipar, loja, recompensa de missão e drops', () => {
  for (const cls of Object.keys(CLASSES)) {
    const sim = createSim({ seed: 2, bots: 0 }), c = new Client(sim).join({ save: save(cls, 8, { gold: 5000, inv: Object.keys(CLASSES).map((k) => ({ item: resolveItem('@weapon3', k), qty: 1 })) }) }), p = place(sim, c, -23, 8);
    for (const i of [...c.self.inv]) { c.clear(); c.send('equip', { uid: i.uid }); if (ITEMS[i.item].cls === cls) assert.equal(c.self.equip.weapon.item, i.item); else assert.equal(c.got('err')[0].code, 'class'); }
    const helm = resolveItem('@helm2', cls), other = resolveItem('@helm2', cls === 'mage' ? 'knight' : 'mage');
    c.send('buy', { npc: 'brann', item: helm, qty: 1 }); c.send('buy', { npc: 'brann', item: '@chest2', qty: 1 }); assert.ok(c.self.inv.some((i) => i.item === helm) && c.self.inv.some((i) => i.item === resolveItem('@chest2', cls)));
    c.send('buy', { npc: 'brann', item: other, qty: 1 }); assert.equal(c.got('err').at(-1).code, 'shop'); c.send('buy', { npc: 'brann', item: '@weapon5', qty: 1 }); assert.equal(c.got('err').at(-1).code, 'shop');
    const y = ZONES.bastiao.npcs.find((n) => n.npc === 'ysolde'); place(sim, c, y.x, y.z - 2); p.quests.q_morvak = { state: 'active', prog: [1, 0] }; p.inv = [{ uid: 5000, item: 'morvak_heart', qty: 1 }]; c.clear();
    c.send('qturnin', { id: 'q_morvak' }); assert.equal(c.got('loot')[0].items[0].item, resolveItem(QUESTS.q_morvak.rewards.items[0].item, cls)); assert.equal(ITEMS[c.self.inv[0].item].cls, cls);
  }
  const a = arena('mage', 'morvak', { d: 6 }); let gear = 0; for (let i = 0; i < 12; i++) { a.m.dead = false; a.m.hp = 1; a.m.dmgBy.clear(); a.p.level = 8; target(a); a.cast(1); run(a.sim, 1000); } for (const l of a.c.got('loot')) for (const i of l.items) if (ITEMS[i.item].slot) { gear++; assert.equal(ITEMS[i.item].cls, 'mage'); } assert.ok(gear > 0);
});

test('mago: ataque básico e lança são projéteis que ferem na chegada', () => {
  const a = arena('mage', 'treant', { d: 12 }); a.c.send('attack', { id: a.m.id }); run(a.sim, SKILLS.m_basic.windup); assert.equal(a.c.got('proj').length, 1); assert.equal(a.hits('m_basic').length, 0);
  run(a.sim, SKILLS.m_basic.projMs + 50); assert.equal(a.hits('m_basic').length, 1); assert.equal(a.hits('m_basic')[0].kind, 'magic'); a.c.send('stop'); run(a.sim, 1000); a.c.clear();
  a.cast(1); run(a.sim, SKILLS.blood_lance.windup + 50); const pr = a.c.got('proj')[0]; assert.equal(pr.skill, 'blood_lance'); assert.equal(pr.dst, a.m.id); run(a.sim, pr.ms + 50); assert.equal(a.hits('blood_lance').length, 1);
  a.p.z -= 40; a.cast(1); assert.equal(a.c.got('err').at(-1).code, 'range');
});

test('mago: Passo do Véu teleporta na direção do olhar, respeita colisores e o POS atrasado', () => {
  const a = arena('mage'); const x0 = a.p.x, z0 = a.p.z; a.cast(2, { rot: Math.PI }); run(a.sim, 200);
  const m = a.c.got('move')[0]; assert.equal(m.kind, 'teleport'); assert.equal(m.skill, 'veil_step'); const d = Math.hypot(m.x - x0, m.z - z0); assert.ok(Math.abs(d - 9) < 0.05, 'distância ' + d); assert.ok(m.z < z0);
  a.c.send('pos', { x: x0, z: z0, rot: 0, moving: true }); assert.ok(Math.abs(a.p.z - m.z) < 0.02); run(a.sim, 600); a.c.send('pos', { x: m.x, z: m.z + 0.5, rot: 0, moving: true }); assert.equal(a.c.got('move').length, 1, 'sem correção depois');
  // blink curto (árvore no caminho): o POS antigo, mesmo a menos de 3,5 m, também não desfaz o teleporte
  const b = arena('mage'); b.Z.nav = createNav(b.Z.def, [{ x: b.p.x, z: b.p.z - 3.5, r: 0.8 }]); const bz = b.p.z; b.cast(2, { rot: Math.PI }); run(b.sim, 200); const s = b.c.got('move')[0]; assert.ok(bz - s.z >= 1.5 && bz - s.z < 2.5, 'parou antes da árvore: ' + (bz - s.z));
  b.c.send('pos', { x: b.p.x, z: bz, rot: 0, moving: true }); assert.ok(Math.abs(b.p.z - s.z) < 0.02);
  // contra a muralha do bastião nunca passa para o outro lado
  const sim = createSim({ seed: 1, bots: 0 }), c = new Client(sim).join({ save: save('mage') }), p = sim._debug.world.players.get(c.conn.id), nav = sim._debug.world.zones.bastiao.nav; let tried = 0;
  for (let k = 0; k < 40; k++) { const an = k * 0.157; if (Math.abs(Math.sin(an)) < 0.35 && Math.cos(an) > 0) continue; place(sim, c, Math.sin(an) * 41, Math.cos(an) * 41); if (nav.solidAt(p.x, p.z, 0.4)) continue; p.mp = 99; p.cds[2] = p.gcdUntil = 0; c.send('skill', { slot: 2, rot: an }); run(sim, 200); assert.ok(Math.hypot(p.x, p.z) < 47, `atravessou a muralha em ${an}`); assert.ok(!nav.solidAt(p.x, p.z, 0.3)); tried++; }
  assert.ok(tried > 5);
});

test('mago: Coroa de Espinhos fere em área com aviso amigável e retarda; Eclipse pulsa três vezes', () => {
  const a = arena('mage', 'wolf', { n: 3, d: 9 }); target(a); a.cast(3); const t = a.c.got('tele')[0]; assert.equal(t.friendly, true); assert.equal(t.src, a.p.id); assert.equal(t.r, SKILLS.thorn_crown.radius); run(a.sim, t.ms + 50);
  assert.equal(a.hits('thorn_crown').length, 3); assert.equal(a.c.got('buff', (b) => b.buff === 'slow' && b.ms > 0).length, 3); assert.equal(a.c.self.hp, a.c.self.maxHp, 'não fere o próprio mago');
  a.p.x += 18; run(a.sim, 600); const z0 = a.m.z, x0 = a.m.x; run(a.sim, 1000); const slow = Math.hypot(a.m.x - x0, a.m.z - z0); assert.ok(slow > 0.5 && slow < a.m.m.speed * 0.6, 'andou ' + slow);
  const b = arena('mage', 'treant', { d: 10 }); target(b); b.cast(5); b.c.send('stop'); run(b.sim, 2400); assert.equal(b.hits('eclipse').length, 3);
});

test('mago: Véu Dourado absorve 40% da vida e avisa quando quebra', () => {
  const a = arena('mage', 'wolf', { d: 2, atk: 40 }); a.cast(4); run(a.sim, 250); const b = a.c.got('buff', (x) => x.buff === 'gilded_veil')[0], cap = Math.round(a.p.maxHp * 0.4); assert.equal(b.shield, cap);
  a.m.wake = true; a.m.threat.set(a.p.id, 5); a.m.thinkAt = 0; run(a.sim, 7000, () => a.p.hp < a.p.maxHp); const h = a.c.got('hit', (x) => x.dst === a.p.id && x.kind !== 'miss'); assert.ok(h[0].abs > 0 && h[0].dmg === 0 && h[0].hp === a.p.maxHp);
  assert.equal(h.reduce((s, x) => s + (x.abs || 0), 0), cap); assert.equal(a.c.got('buff', (x) => x.buff === 'gilded_veil' && x.ms === 0).length, 1);
});

test('assassino: Presas Gêmeas dá dois golpes e deixa sangrando', () => {
  const a = arena('assassin', 'treant', { d: 3.4 }); target(a); a.cast(1); a.c.send('stop'); run(a.sim, 500); assert.equal(a.hits('twin_fang').length, 2); assert.ok(a.c.got('buff', (b) => b.id === a.m.id && b.buff === 'bleed' && b.ms > 0).length);
  run(a.sim, 4300); const bl = a.c.got('hit', (h) => h.kind === 'bleed'); assert.equal(bl.length, 4); assert.ok(Math.abs(bl[0].dmg - a.p.atk * 0.25) <= 1); assert.ok(a.c.got('buff', (b) => b.id === a.m.id && b.buff === 'bleed' && b.ms === 0).length);
});

test('assassino: Passo Sombrio surge às costas com crítico garantido', () => {
  for (const rot of [0, 1.5, -2.4]) { const a = arena('assassin', 'treant', { d: 9 }); a.m.rot = rot; target(a); a.cast(2); a.c.send('stop'); const mv = a.c.got('move')[0]; assert.equal(mv.kind, 'dash'); assert.equal(mv.skill, 'shadowstep'); const f = (mv.x - a.m.x) * Math.sin(rot) + (mv.z - a.m.z) * Math.cos(rot); assert.ok(f < -1.5, 'atrás: ' + f); run(a.sim, 400); assert.equal(a.hits('shadowstep')[0].crit, true); assert.ok(a.p.crit === 0); }
});

test('assassino: Leque de Lâminas é um cone à distância', () => {
  const a = arena('assassin', 'wolf', { n: 3, d: 7 }); a.l[2].x = 20; a.l[2].z = -141; a.p.rot = 0; a.cast(3); run(a.sim, 300); const ids = a.hits('knife_fan').map((h) => h.dst); assert.deepEqual(ids.sort(), [a.l[0].id, a.l[1].id].sort(), 'quem está atrás não é atingido');
});

test('assassino: Mil Cortes dá seis golpes e o último é o mais forte', () => {
  const a = arena('assassin', 'treant', { d: 3.5 }); target(a); a.cast(5); a.c.send('stop'); run(a.sim, 1100); const h = a.hits('thousand_cuts').map((x) => x.dmg); assert.equal(h.length, 6); assert.ok(h[5] > Math.max(...h.slice(0, 5)) * 1.5, h.join());
});

test('assassino: Sumir faz os monstros esquecerem, acelera, quebra ao atacar e multiplica só o primeiro golpe', () => {
  const a = arena('assassin', 'wolf', { d: 2 }), sp = a.c.self.speed; a.c.send('attack', { id: a.m.id }); run(a.sim, 1500); assert.equal(a.m.target, a.p.id);
  a.cast(4); run(a.sim, 200); assert.equal(a.p.hidden, true); assert.equal(a.c.self.auto, false); assert.equal(a.m.target, 0); assert.ok(Math.abs(a.c.self.speed - sp * 1.3) < 0.02); const hp = a.m.hp; a.c.clear();
  run(a.sim, 3000); assert.equal(a.m.target, 0); assert.equal(a.m.mode, 'chase', 'procura, não volta curado'); assert.equal(a.c.got('hit', (h) => h.dst === a.p.id && h.dmg > 0).length, 0); assert.ok(a.m.hp <= hp);
  a.c.send('attack', { id: a.m.id }); run(a.sim, 1300); const h = a.hits('a_basic').map((x) => x.dmg); assert.equal(h.length, 2); assert.ok(h[0] > h[1] * 1.9, h.join()); assert.equal(a.p.hidden, false); assert.equal(a.c.self.speed, sp); assert.equal(a.m.target, a.p.id);
  a.cast(4); run(a.sim, 9000); assert.equal(a.p.hidden, false, 'expira'); assert.equal(a.m.mode === 'chase' && a.m.target === 0, false, 'desiste depois de procurar');
});

test('assassino: Sumir cancela o golpe em andamento em vez de quebrar a furtividade', () => {
  for (let wait = 0; wait <= 800; wait += 50) { // qualquer fase do ciclo do golpe básico
    const a = arena('assassin', 'treant', { d: 3.4 }); a.c.send('attack', { id: a.m.id }); run(a.sim, 1000 + wait); a.cast(4); run(a.sim, 150); assert.equal(a.p.hidden, true); a.c.clear(); run(a.sim, 2000); assert.equal(a.p.hidden, true, 'quebrou com espera ' + wait); assert.equal(a.hits('a_basic').length, 0);
  }
  const b = arena('assassin', 'treant', { d: 3.4 }); target(b); b.cast(5); run(b.sim, 400); b.cast(4); run(b.sim, 150); b.c.clear(); run(b.sim, 1500); assert.equal(b.p.hidden, true); assert.equal(b.hits('thousand_cuts').length, 0);
});

test('quem está oculto não puxa monstros ao passar', () => {
  const a = arena('assassin', 'wolf', { d: 3 }); a.cast(4); run(a.sim, 150); a.m.thinkAt = 0; run(a.sim, 2000); assert.equal(a.m.mode, 'idle'); run(a.sim, 4000); assert.equal(a.m.mode, 'chase');
});

// ------------------------------------------------------------------ Morvak
function boss(only, { d = 7, hpf = 1, players = 1 } = {}) {
  const a = arena('knight', 'morvak', { d, atk: 60 }), i = a.m.m.specials.findIndex((s) => s.id === only); a.m.hp = a.m.maxHp * hpf; a.p.maxHp = a.p.hp = 1e5;
  const others = []; for (let k = 1; k < players; k++) { const c = new Client(a.sim).join({ save: save('mage') }), p = place(a.sim, c, 20 + k * 6, -132, 'bosque'); p.maxHp = p.hp = 1e5; others.push(p); }
  a.m.threat.set(a.p.id, 1e9); a.m.wake = true; a.m.thinkAt = 0; run(a.sim, 50); a.m.nextAtk = Infinity; a.m.spAt = a.m.spAt.map((_, k) => (k === i ? a.sim.time + 50 : Infinity)); a.c.clear(); return { ...a, others, s: a.m.m.specials[i] };
}
test('Morvak: varrida em cone acerta à frente, poupa as costas e empurra', () => {
  const a = boss('morvak_sweep'); run(a.sim, 200); const t = a.c.got('tele')[0]; assert.equal(t.shape, 'cone'); assert.equal(t.angle, 100); assert.ok(inTele(t, a.p.x, a.p.z)); run(a.sim, t.ms + 50); assert.equal(a.c.got('hit', (h) => h.skill === 'morvak_sweep' && h.dst === a.p.id).length, 1); assert.equal(a.c.got('move', (m) => m.kind === 'knock').length, 1);
  const b = boss('morvak_sweep'); run(b.sim, 200); const u = b.c.got('tele')[0]; b.p.x = b.m.x - Math.sin(u.rot) * 5; b.p.z = b.m.z - Math.cos(u.rot) * 5; run(b.sim, u.ms + 50); assert.equal(b.c.got('hit', (h) => h.skill === 'morvak_sweep').length, 0);
});
test('Morvak: raízes abrem quatro círculos, um sob cada alvo', () => {
  const a = boss('morvak_roots', { players: 3 }); run(a.sim, 200); const t = a.c.got('tele'); assert.equal(t.length, 4); assert.ok(t.every((x) => x.skill === 'morvak_roots' && x.shape === 'circle' && x.r === 3.5)); for (const p of [a.p, ...a.others]) assert.ok(t.some((x) => Math.hypot(x.x - p.x, x.z - p.z) < 0.1));
  a.p.x -= 14; run(a.sim, t[0].ms + 50); const hit = a.c.got('hit', (h) => h.skill === 'morvak_roots').map((h) => h.dst); assert.ok(!hit.includes(a.p.id)); for (const p of a.others) assert.equal(hit.filter((i) => i === p.id).length, 1, 'uma vez por alvo');
});
test('Morvak: invoca dois Olhos abaixo de 60% de vida, e eles somem com ele', () => {
  const hi = boss('morvak_summon', { hpf: 0.8 }); run(hi.sim, 2500); assert.equal(hi.c.got('cast', (m) => m.skill === 'morvak_summon').length, 0);
  const a = boss('morvak_summon', { hpf: 0.5 }); run(a.sim, 1600); const e = a.c.got('enter', (m) => m.e.def === 'wisp'); assert.equal(e.length, 2); assert.ok(a.m.minions.every((o) => o.mode === 'chase' && o.target === a.p.id));
  a.m.hp = 1; a.c.send('attack', { id: a.m.id }); a.p.x = a.m.x; a.p.z = a.m.z - 3; run(a.sim, 1500, () => a.m.dead); assert.ok(a.m.dead); for (const x of e) assert.ok(a.c.got('die', (m) => m.id === x.e.id).length);
});
test('Morvak: entra em fúria uma única vez abaixo de 30% e bate mais forte; é imune a controle', () => {
  const a = boss('morvak_enrage', { hpf: 0.25 }); run(a.sim, 2000); assert.equal(a.c.got('buff', (b) => b.buff === 'enrage' && b.ms > 0).length, 1); assert.ok(a.m.buffs.find((b) => b.id === 'enrage').atkMul > 1.3); run(a.sim, 20000); assert.equal(a.c.got('cast', (m) => m.skill === 'morvak_enrage').length, 1);
  const b = arena('mage', 'morvak', { d: 9 }); target(b); b.cast(3); run(b.sim, 800); assert.ok(b.hits('thorn_crown').length); assert.ok(!b.m.buffs.some((x) => x.id === 'slow'));
});
