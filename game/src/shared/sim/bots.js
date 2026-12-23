// Bots: jogadores controlados por IA. Usam EXATAMENTE as mesmas regras de combate, portais e poções dos humanos.
import { LOOK_SKIN, LOOK_HAIR, LOOK_DYE, HAIR_STYLES } from '../protocol.js';
import { MONSTERS } from '../data/monsters.js';
import { ITEMS } from '../data/items.js';
import { CLASSES, MAX_LEVEL, SKILLS } from '../data/classes.js';
import { dist, dist2, yawTo } from '../util.js';
import { after, on, pick, rand, randInt, removeEnt, stepTo, turnTo, zoneOf } from './world.js';
import { countOf, addItem, createPlayer, gearChanged } from './character.js';
import { buffMul, edgeDist, hostile, setAuto, useItem, useSkill } from './combat.js';
import { doEmote, enterZone, respawn, travel } from './players.js';
import { inTele } from './mobs.js';
import { BOT_NAMES } from './botdata.js';
import { createBotChat } from './botchat.js';
import { createRaids } from './raids.js';

const LEVELS = [6, 3, 7, 2, 8, 5, 7, 4, 6, 1, 9, 4, 8, 2];
const CLS = ['knight', 'mage', 'assassin']; // em rodízio com LEVELS: proporção igual em todas as faixas de nível
const HUB = 'bastiao', WILD = 'bosque', CAMP_GATE = [3, -150];
const XP_MUL = 0.15;
const POIS = [ // [x, z, raio, peso, tipo, olha para x,z]
  [0, 0, 9.5, 4, 'praca'], [-20.5, 6.5, 2.2, 2.4, 'forja', -24, 6], [20.5, -4, 2.2, 2, 'botica', 24, -4], [5, 8.5, 1.8, 1.4, 'ysolde', 7, 11],
  [-7.5, -18.5, 2, 1, 'corvo', -9, -22], [0, 36, 3.5, 0.8, 'portao', 0, 46], [27, 24, 0, 2.6, 'treino'],
];

export function createBots(W, count) {
  const bots = [], usedNames = new Set(), spots = [];
  let pathBudget = 0;
  const api = { bots: () => bots, requestRaid: (kind, human) => raids.request(kind, human), helpHuman };
  const chat = createBotChat(W, api);
  const raids = createRaids(W, { bots: () => bots, chat, goTo, freeBot });

  // ------------------------------------------------------------ criação
  function pickName() {
    const free = BOT_NAMES.filter((n) => !usedNames.has(n)); const n = free.length ? pick(W, free) : 'Vigia ' + randInt(W, 100, 9999);
    usedNames.add(n); return n;
  }
  /** Peça típica do nível para a classe; lag = quantos tiers atrás. */
  function gearFor(cls, slot, level, lag) { const l = Object.values(ITEMS).filter((i) => i.slot === slot && i.cls === cls && i.level <= level && (i.tier < 5 || level > 8)).sort((a, b) => a.tier - b.tier); const i = l.length - 1 - lag; return i >= 0 ? l[i].id : slot === 'helm' ? null : l[0].id; }
  function spawnBot(level, cls, first) {
    const look = { skin: randInt(W, 0, LOOK_SKIN.length - 1), hair: randInt(W, 0, LOOK_HAIR.length - 1), hairStyle: randInt(W, 0, HAIR_STYLES - 1), primary: randInt(W, 0, LOOK_DYE.length - 1), secondary: randInt(W, 0, LOOK_DYE.length - 1) };
    const eq = {}; for (const s of ['weapon', 'helm', 'chest']) eq[s] = gearFor(cls, s, level, W.rng() < 0.45 ? 1 : 0);
    const p = createPlayer(W, { name: pickName(), look, bot: true, save: { v: 1, cls, level, xp: randInt(W, 0, 60), gold: 100, inv: [], equip: eq, quests: {} } });
    p.xpMul = XP_MUL; p.speed *= rand(W, 0.93, 1); restock(p);
    p.brain = {
      state: 'stay', until: 0, kiteUntil: 0, path: null, pi: 0, goal: null, then: null, thinkAt: W.time + rand(W, 0, 300), skillAt: 0, holdUntil: 0, stuckAt: W.time, sx: 0, sz: 0, fails: 0,
      camp: null, mob: 0, kills: 0, wantKills: 0, dodge: null, raid: null, escort: null, slot: rand(W, -Math.PI, Math.PI), skill: rand(W, 0.72, 0.95), upgrade: false, activities: randInt(W, 1, 4),
      bye: W.time + rand(W, 25, 70) * 60000, baseLevel: level, deadFor: 0, face: null,
    };
    W.players.set(p.id, p); bots.push(p);
    if (first && W.rng() < 0.45) { // já começa caçando
      const c = pickCamp(p), a = rand(W, 0, 6.28); enterZone(W, p, WILD, c.x + Math.cos(a) * (c.r * 0.6), c.z + Math.sin(a) * (c.r * 0.6), a);
      startHunt(p, c);
    } else if (first) { const [x, z] = randomIn(0, 0, 14, 5); enterZone(W, p, HUB, x, z, rand(W, -3, 3)); stay(p, rand(W, 500, 9000)); }
    else { enterZone(W, p, HUB, rand(W, -4, 4), rand(W, -13, -8), 0); stay(p, rand(W, 1500, 5000)); }
    return p;
  }
  function restock(p) { for (const it of p.level >= 5 ? ['potion_hp_m', 'potion_mp_s'] : ['potion_hp_s', 'potion_mp_s']) { const n = 6 - countOf(p, it); if (n > 0) addItem(p, it, n); } }
  const randomIn = (x, z, r, min = 0) => { const a = rand(W, 0, Math.PI * 2), d = min + Math.sqrt(W.rng()) * (r - min); return [x + Math.cos(a) * d, z + Math.sin(a) * d]; };
  function wear(p, itemId) { const it = ITEMS[itemId]; if (!it?.slot || it.level > p.level) return; p.equip[it.slot] = { uid: p.nextUid++, item: itemId, qty: 1 }; gearChanged(W, p); }
  const worth = (p, it) => it.price > (p.equip[it.slot] ? ITEMS[p.equip[it.slot].item].price : 0);

  // ------------------------------------------------------------ estados
  function stay(p, ms, face = null) { const b = p.brain; b.state = 'stay'; b.until = W.time + ms; b.goal = b.path = null; b.face = face; p.moving = false; }
  /** Vai até (x,z) da zona `zone` (atravessando portais se preciso) e então chama then(). */
  function goTo(p, zone, x, z, then) {
    const b = p.brain; setAuto(p, false); b.mob = 0; b.path = null; b.fails = 0; b.state = 'go'; b.dest = { zone, x, z, then }; p.sitting = false;
    if (p.zone !== zone) { const po = zoneOf(W, p).def.portals.find((q) => q.to === zone); b.goal = { x: po.x + rand(W, -1.2, 1.2), z: po.z + rand(W, -1, 1), portal: po.id }; } else b.goal = { x, z };
  }
  function arrived(p) {
    const b = p.brain, d = b.dest, portal = b.goal.portal; b.goal = b.path = null; p.moving = false;
    if (portal) { if (travel(W, p, portal) === null) { b.wait = W.time + rand(W, 200, 900); goTo(p, d.zone, d.x, d.z, d.then); } else stay(p, 1000); return; }
    stay(p, 1500); if (d.then) d.then();
  }
  function freeBot(p) { const b = p.brain; b.raid = null; if (p.dead) return; if (p.zone === WILD) { if (W.rng() < 0.5) rest(p); else startHunt(p, pickCamp(p)); } else stay(p, 2000); }

  // --- cidade ---
  function hubLife(p) {
    const b = p.brain;
    if (p.level >= MAX_LEVEL && b.bye > W.time) b.bye = W.time + 120000;
    if (W.time > b.bye && !b.raid && !b.escort) return logout(p);
    if (b.activities-- <= 0) { b.activities = randInt(W, 2, 5); restock(p); return startHunt(p, pickCamp(p)); }
    if (b.upgrade && W.rng() < 0.7) return visit(p, POIS[1]);
    let total = 0; for (const o of POIS) total += o[3]; let r = W.rng() * total;
    for (const o of POIS) { r -= o[3]; if (r <= 0) return visit(p, o); }
  }
  function visit(p, o) {
    if (o[4] === 'treino') { const d = pick(W, W.zones[HUB].mobs); if (!d) return stay(p, 3000); const [x, z] = randomIn(d.x, d.z, p.cls === 'mage' ? 9 : 2.4, p.cls === 'mage' ? 7 : 2.2); return goTo(p, HUB, x, z, () => { p.brain.state = 'train'; p.brain.mob = d.id; p.brain.until = W.time + rand(W, 9000, 26000); }); }
    const [x, z] = randomIn(o[0], o[1], o[2], o[4] === 'praca' ? 5 : 0);
    goTo(p, HUB, x, z, () => {
      const kind = o[4], face = o[5] !== undefined ? [o[5], o[6]] : W.rng() < 0.7 ? [0, 0] : null;
      stay(p, rand(W, 5000, 20000), face);
      if (kind === 'forja' && p.brain.upgrade) after(W, rand(W, 2500, 5000), () => upgrade(p));
      if (kind === 'botica') restock(p);
      if (kind === 'praca' && W.rng() < 0.4) { p.brain.until += rand(W, 10000, 40000); after(W, 900, () => { if (p.brain.state === 'stay' && !p.dead && p.zone === HUB) doEmote(W, p, 'sit'); }); }
      else if (W.rng() < 0.22) after(W, rand(W, 1200, 4000), () => { if (p.brain.state === 'stay' && !p.dead) doEmote(W, p, W.rng() < 0.65 ? 'wave' : 'cheer'); });
    });
  }
  function upgrade(p) {
    if (p.dead || p.zone !== HUB) return;
    for (const s of ['weapon', 'chest', 'helm']) { const id = gearFor(p.cls, s, p.level, 0); if (id && ITEMS[id].tier < 5 && worth(p, ITEMS[id])) { wear(p, id); return; } }
    p.brain.upgrade = false;
  }
  function logout(p) {
    bots.splice(bots.indexOf(p), 1); removeEnt(W, zoneOf(W, p), p); W.players.delete(p.id); p.dead = true; p.gone = true; usedNames.delete(p.name);
    after(W, rand(W, 4000, 20000), () => spawnBot(p.brain.baseLevel, p.cls, false));
  }

  // --- caça ---
  function pickCamp(p) {
    const opts = W.zones[WILD].def.spawns.filter((s) => { const m = MONSTERS[s.monster]; return !m.boss && !m.elite && m.level <= p.level + (p.level > 3 ? 0 : 1) && m.level >= Math.min(4, p.level - 3); });
    const w = opts.map((s) => 1 / (1 + 2.5 * bots.filter((b) => b.brain && b.brain.camp === s).length)); let r = W.rng() * w.reduce((a, b) => a + b, 0);
    for (let i = 0; i < opts.length; i++) { r -= w[i]; if (r <= 0) return opts[i]; }
    return opts[opts.length - 1];
  }
  function startHunt(p, camp) {
    const b = p.brain; b.camp = camp; b.kills = 0; b.wantKills = randInt(W, 6, 16);
    const [x, z] = randomIn(camp.x, camp.z, camp.r * 0.7);
    goTo(p, WILD, x, z, () => { b.state = 'hunt'; b.until = 0; });
  }
  function rest(p) { const b = p.brain; setAuto(p, false); b.mob = 0; b.state = 'rest'; b.until = W.time + 30000; b.goal = b.path = null; p.moving = false; if (W.rng() < 0.75) doEmote(W, p, 'sit'); }
  function goHome(p) { p.brain.camp = null; const [x, z] = randomIn(0, 0, 12, 6); goTo(p, HUB, x, z, () => { restock(p); stay(p, rand(W, 2000, 8000)); }); }
  function flee(p) {
    const b = p.brain, f = nearestFoe(p, 14), yaw = f ? yawTo(f.x, f.z, p.x, p.z) : rand(W, -3, 3);
    chat.react(p, 'say', chat.LINES.low, null, 0.3);
    const run = b.raid ? 15 : 24, bias = b.raid ? 0 : 0.15;
    const x = p.x + Math.sin(yaw) * run + (CAMP_GATE[0] - p.x) * bias, z = p.z + Math.cos(yaw) * run + (CAMP_GATE[1] - p.z) * bias;
    goTo(p, WILD, x, z, () => rest(p)); b.state = 'flee';
  }
  const nearestFoe = (p, r) => { let best = null, bd = r * r; for (const m of zoneOf(W, p).mobs) { if (m.dead || m.mode !== 'chase') continue; const d = dist2(m.x, m.z, p.x, p.z); if (d < bd) { bd = d; best = m; } } return best; };
  const attackerOf = (p) => { let best = null, bd = 1e9; for (const m of zoneOf(W, p).mobs) { if (m.dead || m.mode !== 'chase' || m.target !== p.id) continue; const d = dist2(m.x, m.z, p.x, p.z); if (d < bd) { bd = d; best = m; } } return best; };
  const attackersCount = (p) => { let n = 0; for (const m of zoneOf(W, p).mobs) if (!m.dead && m.mode === 'chase' && m.target === p.id) n++; return n; };
  function nextPrey(p) {
    const c = p.brain.camp, Z = zoneOf(W, p); let best = null, bd = 1e9;
    for (const m of Z.mobs) {
      if (m.dead || m.def !== c.monster || m.mode === 'return' || dist2(m.x, m.z, c.x, c.z) > (c.r + 12) ** 2) continue;
      if (m.mode === 'chase' && m.target !== p.id) continue; // não rouba luta alheia
      let d = dist2(m.x, m.z, p.x, p.z);
      for (const o of Z.players) if (o !== p && !o.dead && (o.target === m.id || (!o.bot && dist2(o.x, o.z, m.x, m.z) < 100))) d += 2500; // deixa espaço para os outros
      if (d < bd) { bd = d; best = m; }
    }
    return bd > 2400 && W.rng() < 0.8 ? null : best;
  }
  /** Alguém por perto precisa de ajuda? Devolve o monstro a atacar. */
  function someoneInNeed(p) {
    const Z = zoneOf(W, p); let best = null, bd = 24 * 24;
    for (const m of Z.mobs) {
      if (m.dead || m.mode !== 'chase' || m.target === p.id || m.level > p.level + 1 || (m.m.boss && !p.brain.raid)) continue;
      const v = W.players.get(m.target); if (!v || v === p) continue;
      const d = dist2(m.x, m.z, p.x, p.z); if (d > bd) continue;
      const f = v.hp / v.maxHp;
      if (v.bot ? f < 0.4 : f < 0.6 || m.m.elite || attackersCount(v) >= 2) { bd = d; best = m; }
    }
    return best;
  }
  function helpHuman(p, human) { if (p.brain.raid || p.dead) return; p.brain.escort = { id: human.id, until: W.time + 80000 }; p.brain.thinkAt = 0; }

  // ------------------------------------------------------------ decisão (a cada ~250 ms)
  function think(p) {
    const b = p.brain, Z = zoneOf(W, p), hpf = p.hp / p.maxHp;
    if (Z.id === HUB) {
      if (b.escort) { const h = W.players.get(b.escort.id); if (!h || W.time > b.escort.until || h.zone === HUB) b.escort = null; else if (b.state !== 'go') return goTo(p, h.zone, CAMP_GATE[0], CAMP_GATE[1], null); }
      if (b.raid) return raids.think(p);
      if (b.state === 'stay' && W.time > b.until) return hubLife(p);
      if (b.state === 'train') { if (W.time > b.until) { setAuto(p, false); stay(p, rand(W, 800, 2500)); } else fightSkills(p, Z.ents.get(b.mob)); return; }
      return;
    }
    // --- bosque ---
    if (p.combatUntil > W.time && p.potUntil < W.time) {
      const i = hpf < 0.45 ? p.inv.findIndex((s) => ITEMS[s.item].heal) : p.mp < 12 ? p.inv.findIndex((s) => ITEMS[s.item].mana) : -1; if (i >= 0) useItem(W, p, i);
    }
    const foe = attackerOf(p);
    if (foe && p.cls === 'mage' && hpf < 0.3 && !p.buffs.some((x) => x.id === 'gilded_veil')) useSkill(W, p, 4);
    if (b.state === 'flee') { if (!foe && (b.raid || p.combatUntil < W.time + 2500)) rest(p); return; }
    if (hpf < (b.raid ? 0.22 : 0.26) && foe && W.rng() < b.skill) return flee(p);
    if (b.raid && raids.think(p)) return;
    let m = Z.ents.get(b.mob);
    if (hostile(m) && m.mode !== 'return') { if (foe && foe !== m && !m.m.elite && !m.m.boss && m.target !== p.id && b.state === 'fight') b.mob = foe.id; return fightSkills(p, Z.ents.get(b.mob)); }
    if (b.state === 'fight') { b.kills++; setAuto(p, false); b.mob = 0; b.state = b.camp || b.escort ? 'hunt' : 'stay'; b.until = W.time + rand(W, 300, 1800); p.moving = false; return; }
    if (foe && (b.state !== 'go' || p.combatUntil > W.time + 5000)) return fight(p, foe);
    if (b.escort) {
      const h = W.players.get(b.escort.id);
      if (!h || h.dead || h.zone !== p.zone || W.time > b.escort.until) { b.escort = null; b.state = 'hunt'; } else {
        const hm = attackerOf(h) || (h.auto && Z.ents.get(h.target)); if (hostile(hm) && hm.kind === 'mob' && dist(p.x, p.z, hm.x, hm.z) < 30) return fight(p, hm);
        if (dist(p.x, p.z, h.x, h.z) > 7 && (b.state !== 'go' || W.time > b.rePath)) { b.rePath = W.time + 1500; const a = b.slot; goTo(p, p.zone, h.x + Math.sin(a) * 3, h.z + Math.cos(a) * 3, () => { b.state = 'hunt'; b.until = W.time + 1000; }); }
        return;
      }
    }
    if (b.state === 'rest') { if (hpf > 0.92 || W.time > b.until) { p.sitting = false; b.state = 'hunt'; b.until = W.time + 400; } return; }
    if (b.state === 'go') return;
    const need = someoneInNeed(p); if (need && hpf > 0.5) return fight(p, need);
    if (W.time < b.until) return;
    if (hpf < 0.55) return rest(p);
    if (!b.camp) { if (W.rng() < 0.5) return goHome(p); b.camp = pickCamp(p); }
    if (b.kills >= b.wantKills || countOf(p, p.level >= 5 ? 'potion_hp_m' : 'potion_hp_s') === 0) { b.kills = 0; if (W.rng() < 0.6 || b.upgrade) return goHome(p); return startHunt(p, pickCamp(p)); }
    const prey = nextPrey(p); if (prey) return fight(p, prey);
    const [x, z] = randomIn(b.camp.x, b.camp.z, b.camp.r * 0.8); goTo(p, WILD, x, z, () => { b.state = 'hunt'; b.until = W.time + rand(W, 500, 4000); });
  }

  // ------------------------------------------------------------ luta
  function fight(p, m) { const b = p.brain; b.state = 'fight'; b.mob = m.id; b.goal = b.path = null; b.stuckAt = W.time; b.sx = p.x; b.sz = p.z; p.target = m.id; p.sitting = false; b.skillAt = Math.max(b.skillAt, W.time + rand(W, 100, 500)); }
  function fightSkills(p, m) {
    const b = p.brain; if (!hostile(m) || W.time < b.skillAt || b.dodge) return;
    p.target = m.id; const e = edgeDist(p, m), basic = SKILLS[CLASSES[p.cls].skills[0]], reach = e <= basic.range + 0.3;
    if (reach && !p.hidden) setAuto(p, true);
    if (p.gcdUntil > W.time || p.busyUntil > W.time) return;
    b.skillAt = W.time + rand(W, 250, 900);
    let around = 0; for (const o of zoneOf(W, p).mobs) if (!o.dead && dist(o.x, o.z, m.x, m.z) - o.m.radius < 4) around++;
    const slot = TACTICS[p.cls]({ p, m, e, reach, around, big: m.m.boss || m.m.elite, calm: !zoneOf(W, p).teles.length, hunted: m.target === p.id && m.mode === 'chase', low: m.hp / m.maxHp < 0.3,
      ready: (s) => { const sk = SKILLS[CLASSES[p.cls].skills[s]]; return p.level >= CLASSES[p.cls].unlock[s] && p.cds[s] <= W.time && p.mp >= sk.mp; } });
    if (slot) useSkill(W, p, slot, slot === 2 && p.cls === 'mage' ? yawTo(m.x, m.z, p.x, p.z) : undefined);
  }
  /** Tática mínima por classe: devolve o slot a usar (0 = nenhum). */
  const TACTICS = {
    knight({ p, m, e, reach, around, big, calm, low, ready }) {
      if (e > 4 && e < 14 && ready(2) && calm && (m.m.boss || m.mode === 'chase' || W.rng() < 0.7)) return 2;
      if (!reach) return 0;
      if (ready(5) && (big ? low || p.mp > 60 : m.hp > p.atk * 2.5)) return 5;
      if (big && ready(4) && !p.buffs.some((x) => x.id === 'warcry')) return 4;
      if ((around >= 2 || big) && ready(3)) return 3;
      return ready(1) && (big || around > 1 || m.hp > p.atk) ? 1 : 0;
    },
    mage({ p, m, e, around, big, calm, hunted, ready }) {
      if (hunted && e < 3.5 && calm && ready(2)) return 2; // foge pelo véu, de costas para o monstro
      if (ready(4) && p.hp < p.maxHp * 0.75 && (hunted || big && !calm)) return 4;
      if (e > 15) return 0;
      if (ready(5) && (big || around >= 3)) return 5;
      if (ready(3) && (around >= 2 || big || hunted && e < 6)) return 3;
      return ready(1) && m.hp > p.atk ? 1 : 0;
    },
    assassin({ p, m, e, reach, around, big, calm, hunted, ready }) {
      if (hunted && ready(4) && p.hp < p.maxHp * 0.5) return 4; // apanhando: some e volta pelas costas
      if (e < 13 && (e > 1.5 || big || p.hidden) && ready(2) && (calm || !big)) return 2;
      if (!reach) return 0;
      if (ready(5) && (big || m.hp > p.atk * 4)) return 5;
      if (ready(3) && (around >= 2 || big)) return 3;
      return ready(1) && m.hp > p.atk ? 1 : 0;
    },
  };
  function fightMove(p, Z, m, dt) {
    const b = p.brain, mage = p.cls === 'mage', want = m.m.radius + (mage ? 10 : 1.7), e = edgeDist(p, m);
    let tx = m.x, tz = m.z;
    if (m.m.boss || m.m.elite) { tx += Math.sin(b.slot) * want; tz += Math.cos(b.slot) * want; if (dist2(tx, tz, p.x, p.z) < 0.6 || (mage ? e > 7 && e < 13 : e < 2.1 && p.auto && !crowded(p, Z))) return face(p, m, dt); } // cerca o bicho
    else if (mage) {
      if (m.mode === 'chase' && m.target === p.id && e < 5 && !m.m.attack.ranged && W.time < b.kiteUntil) { const a = yawTo(m.x, m.z, p.x, p.z) + 0.5 * (p.id & 1 ? 1 : -1); p.moving = true; stepTo(Z, p, p.x + Math.sin(a) * 4, p.z + Math.cos(a) * 4, p.speed, dt, 0.45); return; } // recua, mas não para sempre
      if (e <= 12) { if (e > 6) b.kiteUntil = W.time + 2500; return face(p, m, dt); }
    } else if (e <= 1.7) return face(p, m, dt);
    if (Z.teles.length) { const d = dist(p.x, p.z, tx, tz) || 1, nx = p.x + (tx - p.x) / d * 1.2, nz = p.z + (tz - p.z) / d * 1.2; if (danger(Z, nx, nz, 0.5) && !danger(Z, p.x, p.z, 0)) return face(p, m, dt); }
    if (b.path) { if (follow(p, Z, dt)) b.path = null; return; }
    p.moving = true; const left = stepTo(Z, p, tx, tz, p.speed * buffMul(p, 'speedMul'), dt, 0.45);
    if (W.time - b.stuckAt > 900) {
      if (dist2(p.x, p.z, b.sx, b.sz) < 1 && left > 2.5) { if (pathBudget > 0) { pathBudget--; b.path = Z.nav.path(p.x, p.z, tx, tz); b.pi = 0; if (!b.path || ++b.fails > 4) { b.fails = 0; b.mob = 0; b.path = null; b.state = 'hunt'; b.until = W.time + 1500; p.moving = false; } } }
      b.stuckAt = W.time; b.sx = p.x; b.sz = p.z;
    }
  }
  const crowded = (p, Z) => Z.players.some((o) => o !== p && !o.dead && o.id < p.id && dist2(o.x, o.z, p.x, p.z) < 0.8);
  function face(p, m, dt) { p.moving = false; turnTo(p, yawTo(p.x, p.z, m.x, m.z), dt); }
  const danger = (Z, x, z, pad) => { for (const a of Z.teles) if (inTele(a, x, z, pad)) return true; return false; };
  /** Aviso de área: a maioria reage e corre para o ponto seguro mais próximo. */
  on(W, 'tele', (Z) => {
    for (const p of Z.players) {
      if (!p.bot || p.dead || !danger(Z, p.x, p.z, 0.5) || W.rng() > p.brain.skill) continue;
      let best = null, bs = 1e9;
      for (let k = 0; k < 16; k++) for (let r = 1.5; r <= 12; r += 1.5) {
        const a = k * Math.PI / 8, x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r;
        if (r >= bs) break; if (danger(Z, x, z, 0.9) || Z.nav.solidAt(x, z, 0.5)) continue;
        bs = r; best = [x, z]; break;
      }
      if (best) p.brain.dodge = { x: best[0], z: best[1], from: W.time + rand(W, 220, 620), until: W.time + 2600 };
    }
  });

  // ------------------------------------------------------------ movimento
  /** Segue o caminho; true quando chegou. */
  function follow(p, Z, dt) {
    const b = p.brain, last = b.pi >= b.path.length - 1, w = b.path[b.pi]; p.moving = true;
    const left = stepTo(Z, p, w[0], w[1], p.speed, dt, 0.45);
    if (left < (last ? 0.35 : 1.1)) { b.pi++; if (b.pi >= b.path.length) return true; }
    return false;
  }
  function move(p, Z, dt) {
    const b = p.brain; if (!b.goal || (b.wait && W.time < b.wait)) { p.moving = false; return; }
    if (!b.path) {
      if (pathBudget <= 0) { p.moving = false; return; }
      pathBudget--; b.path = Z.nav.path(p.x, p.z, b.goal.x, b.goal.z) || [[b.goal.x, b.goal.z]]; b.pi = 0; b.stuckAt = W.time; b.sx = p.x; b.sz = p.z;
    }
    if (follow(p, Z, dt)) return arrived(p);
    if (W.time - b.stuckAt > 1500) {
      if (dist2(p.x, p.z, b.sx, b.sz) < 1.5) { b.path = null; if (++b.fails > 3) { b.fails = 0; const portal = b.goal.portal; if (portal && dist(p.x, p.z, b.goal.x, b.goal.z) > 6) { b.wait = W.time + 1000; p.side = -(p.side || 1); } else arrived(p); return; } }
      b.stuckAt = W.time; b.sx = p.x; b.sz = p.z;
    }
  }

  function tickBot(p, dt) {
    const b = p.brain;
    if (p.dead) { b.dodge = null; if (!b.deadFor) b.deadFor = rand(W, 4000, 9000); if (W.time - p.deadAt > b.deadFor) { b.deadFor = 0; b.mob = 0; b.escort = null; respawn(W, p); stay(p, rand(W, 1500, 5000)); raids.onRespawn(p); } return; }
    if (W.time < b.holdUntil || W.time < p.stunUntil) return;
    if (b.dodge) {
      const d = b.dodge, Z = zoneOf(W, p);
      if (W.time > d.until || !Z.teles.length) b.dodge = null;
      else if (W.time >= d.from) { p.moving = stepTo(Z, p, d.x, d.z, p.speed, dt, 0.45) > 0.3; if (!p.moving) { const m = Z.ents.get(b.mob); if (m) face(p, m, dt); } return; }
    }
    if (W.time >= b.thinkAt) { b.thinkAt = W.time + 220 + W.rng() * 80; think(p); if (p.gone || p.dead) return; }
    const Z = zoneOf(W, p);
    if (b.state === 'go' || b.state === 'flee') return move(p, Z, dt);
    if (b.state === 'fight') { const m = Z.ents.get(b.mob); if (hostile(m)) fightMove(p, Z, m, dt); else p.moving = false; return; }
    if (b.state === 'train') { const m = Z.ents.get(b.mob); if (m) face(p, m, dt); return; }
    if (b.state === 'stay' && b.face) turnTo(p, yawTo(p.x, p.z, b.face[0], b.face[1]), dt, 5);
  }

  // ------------------------------------------------------------ reações
  on(W, 'level', (p) => { if (p.bot) p.brain.upgrade = true; });
  on(W, 'botdrop', (p, it) => { if (it.level <= p.level && worth(p, it)) after(W, rand(W, 1500, 4000), () => { if (!p.dead && !p.gone && worth(p, it)) wear(p, it.id); }); });
  const greeter = (h) => bots.filter((o) => !o.dead && o.zone === h.zone && o.brain.state === 'stay' && dist2(o.x, o.z, h.x, h.z) < 200).sort((a, c) => dist2(a.x, a.z, h.x, h.z) - dist2(c.x, c.z, h.x, h.z));
  const waveAt = (h, n, min, max) => { for (const o of greeter(h).slice(0, n)) after(W, rand(W, min, max), () => { if (o.brain.state === 'stay' && !o.dead && o.zone === h.zone && !h.gone) { o.brain.face = [h.x, h.z]; o.brain.until = Math.max(o.brain.until, W.time + 3500); doEmote(W, o, 'wave'); } }); };
  on(W, 'join', (h) => { if (!h.bot) after(W, 2500, () => { if (!h.gone) waveAt(h, 2, 200, 2500); }); });
  on(W, 'emote', (h, name) => { if (!h.bot && name === 'wave') waveAt(h, 3, 500, 2200); });

  const order = LEVELS; for (let i = 0; i < count; i++) spots.push(order[i % order.length]);
  spots.forEach((lv, i) => spawnBot(lv, CLS[i % 3], true));
  W.zones[WILD].nav.warm(); W.zones[HUB].nav.warm(); // monta as grades de A* já na criação, não no meio do jogo

  return {
    list: bots, raids, chat,
    tick(dt) { pathBudget = 1; for (let i = bots.length - 1; i >= 0; i--) if (bots[i]) tickBot(bots[i], dt); raids.tick(); chat.tick(); },
  };
}
