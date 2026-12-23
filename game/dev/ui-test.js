// Monta um ctx falso com estado cheio e injeta eventos do protocolo para exercitar todas as telas.
import { createBus } from '../src/client/bus.js';
import { createState } from '../src/client/state.js';
import { assets } from '../src/client/assets.js';
import * as ui from '../src/client/ui/index.js';
import { ZONES } from '../src/shared/data/zones.js';
import { NPCS } from '../src/shared/data/npcs.js';
import { MONSTERS } from '../src/shared/data/monsters.js';
import { QUESTS } from '../src/shared/data/quests.js';
import { ITEMS, resolveItem } from '../src/shared/data/items.js';
import { xpForLevel } from '../src/shared/data/classes.js';
import { S, C } from '../src/shared/protocol.js';

const P = new URLSearchParams(location.search), scene = P.get('scene') || 'hud';
const bus = createBus(), state = createState();
state.isTouch = matchMedia('(pointer: coarse)').matches || P.has('touch');
const cv = document.getElementById('game');
const log = []; window.__log = log;
const ctx = { bus, state, assets, params: P, canvas: cv, uiRoot: document.getElementById('ui-root'), cam: { yaw: 0 },
  input: { setJoystick: (x, y) => { window.__joy = [x, y]; } },
  net: { send: (m) => { log.push(m); sim(m); } } };
window.__game = ctx;
const emit = (m) => { state.apply(m); bus.emit('s:' + m.t, m); };
ctx.actions = { attack() { log.push('attack'); emit({ t: S.SELF, patch: { auto: true } }); }, useSkill(n) { log.push('skill' + n); emit({ t: S.CD, slot: 0, ms: 600 }); emit({ t: S.CD, slot: n, ms: [0, 4500, 10000, 12000, 25000, 20000][n] }); }, setTarget(id) { state.targetId = id; }, targetNearest() { log.push('next'); }, interact() { const e = [...state.ents.values()].find((v) => v.kind === 'npc' && Math.hypot(v.x - state.me().x, v.z - state.me().z) < 8); if (e) bus.emit('npc:interact', { id: e.id, npc: e.def }); }, emote(n) { log.push('emote ' + n); } };

function sim(m) { // respostas mínimas
  const s = state.self;
  if (m.t === C.EQUIP) { const i = s.inv.findIndex((v) => v.uid === m.uid), it = ITEMS[s.inv[i].item], inv = s.inv.slice(), old = s.equip[it.slot]; const [n] = inv.splice(i, 1); if (old) inv.splice(i, 0, old); emit({ t: S.SELF, patch: { inv, equip: { ...s.equip, [it.slot]: n } } }); }
  if (m.t === C.UNEQUIP) emit({ t: S.SELF, patch: { inv: [...s.inv, s.equip[m.slot]], equip: { ...s.equip, [m.slot]: null } } });
  if (m.t === C.SELL) emit({ t: S.SELF, patch: { inv: s.inv.map((v) => (v.uid === m.uid ? { ...v, qty: v.qty - m.qty } : v)).filter((v) => v.qty > 0), gold: s.gold + 5 } });
  if (m.t === C.BUY) emit({ t: S.SELF, patch: { inv: [...s.inv, { uid: 900 + log.length, item: m.item, qty: m.qty }], gold: s.gold - ITEMS[m.item].price * m.qty } });
  if (m.t === C.QUEST_ACCEPT) { emit({ t: S.SELF, patch: { quests: { ...s.quests, [m.id]: { state: 'active', prog: [0, 0] } } } }); emit({ t: S.QUEST, id: m.id, kind: 'accepted', text: '' }); }
  if (m.t === C.QUEST_TURNIN) { emit({ t: S.SELF, patch: { quests: { ...s.quests, [m.id]: { state: 'done', prog: [] } } } }); emit({ t: S.QUEST, id: m.id, kind: 'done', text: '' }); }
  if (m.t === C.CHAT) emit({ t: S.CHAT, ch: m.text.startsWith('/m ') ? 'world' : 'say', id: state.selfId, name: s.name, text: m.text.replace(/^\/m /, '') });
  if (m.t === C.RESPAWN) emit({ t: S.SELF, patch: { dead: false, hp: s.maxHp } });
}

function paintBack() { // fundo que imita o jogo, para julgar contraste
  const w = cv.width = innerWidth, h = cv.height = innerHeight, g = cv.getContext('2d'); const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#170b0b'); gr.addColorStop(.42, '#5a2418'); gr.addColorStop(.46, '#2a1f1b'); gr.addColorStop(1, '#120c0a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  let s = 3; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 60; i++) { const d = r(), y = h * (.44 + d * .5), k = .4 + d * 1.6, x = r() * w; g.fillStyle = `rgb(${14 + 44 * (1 - d)},${10 + 18 * (1 - d)},${9 + 14 * (1 - d)})`; g.beginPath(); g.moveTo(x - 34 * k, y); g.lineTo(x, y - 170 * k); g.lineTo(x + 34 * k, y); g.fill(); }
  g.fillStyle = '#c9bfa8'; g.fillRect(w / 2 - 14, h * .5, 28, 70); g.beginPath(); g.arc(w / 2, h * .48, 15, 0, 7); g.fill();
}
paintBack(); addEventListener('resize', paintBack);

const rich = scene !== 'new', CLS = P.get('cls') || 'knight', gearOf = (t) => ({ weapon: resolveItem('@weapon' + t, CLS), helm: resolveItem('@helm' + (P.get('helm') || 9), CLS), chest: resolveItem('@chest' + Math.min(t, 3), CLS) });
const look = { skin: 1, hair: 5, hairStyle: 1, primary: 0, secondary: 7, gear: gearOf(3) };
const inv = ['potion_hp_s:12', 'potion_hp_m:4', 'potion_mp_s:7', '@weapon4', '@weapon5', '@helm3', '@chest3', '@helm2', '@helm1', '@weapon2', '@chest1', CLS === 'mage' ? 'dagger_gold' : 'staff_gold', CLS === 'knight' ? 'robe_cult' : 'chest_iron', 'wolf_pelt:23', 'spider_silk:2', 'bone_shard:9', 'wisp_essence:2', 'rotten_bark:3', 'morvak_heart'].map((v, i) => { const [ref, q] = v.split(':'), item = resolveItem(ref, CLS); return { uid: i + 1, item, qty: +(q || 1) }; }).filter((v) => v.item);
const self = { name: 'Kaelan', cls: CLS, look, level: 5, xp: 412, xpNext: xpForLevel(5), hp: 168, maxHp: 248, mp: 27, maxMp: 74, atk: 41, def: 21, crit: .13, speed: 6.2, gold: 387, inv, equip: { weapon: { uid: 90, item: resolveItem('@weapon3', CLS), qty: 1 }, helm: null, chest: { uid: 91, item: resolveItem('@chest2', CLS), qty: 1 } },
  quests: { q_lobos: { state: 'done', prog: [5] }, q_teias: { state: 'active', prog: [4, 0] }, q_ossos: { state: 'ready', prog: [7] }, q_peles: { state: 'ready', prog: [0] } }, dead: false, auto: true };
if (!rich) Object.assign(self, { level: 1, xp: 0, xpNext: xpForLevel(1), quests: {}, inv: inv.slice(0, 1), hp: 120, maxHp: 120, mp: 50, maxMp: 50, auto: false, gold: 25 });
if (scene === 'lowhp') self.hp = 40;

function world(zone) {
  const z = ZONES[zone]; let id = 10; const ents = [];
  const add = (o) => ents.push({ id: id++, rot: 0, hp: 1, maxHp: 1, level: 1, dead: false, ...o });
  for (const n of z.npcs) add({ kind: 'npc', def: n.npc, name: NPCS[n.npc].name, look: NPCS[n.npc].look, x: n.x, z: n.z });
  for (const s of z.spawns) { const m = MONSTERS[s.monster], pts = s.fixed || Array.from({ length: s.count }, (_, i) => [s.x + Math.cos(i * 2.4) * s.r * .7, s.z + Math.sin(i * 2.4) * s.r * .7]); for (const [x, zz] of pts) add({ kind: 'mob', def: m.id, name: m.name, x, z: zz, hp: m.hp * .62, maxHp: m.hp, level: m.level }); }
  const c = scene === 'boss' ? [4, 132] : zone === 'bosque' ? [-20, -44] : [4, 6];
  ents.push({ id: 1, kind: 'player', name: 'Kaelan', cls: CLS, look, x: c[0], z: c[1], rot: .7, hp: self.hp, maxHp: self.maxHp, level: 5, dead: false, flags: 2 });
  for (const [n, x, zz] of [['Ravena', c[0] + 9, c[1] + 5], ['Theron', c[0] - 14, c[1] - 9]]) add({ kind: 'player', cls: 'knight', name: n, look: { ...look, hair: 7, primary: 3 }, x, z: zz, hp: 90, maxHp: 120, level: 4 });
  return { t: S.ZONE, zone, x: c[0], z: c[1], rot: .7, ents };
}

await ui.init(ctx); if (P.has('models')) await Promise.all(['hero', 'gear_mage', 'gear_assassin', ...Object.keys(MONSTERS).map((m) => 'mob_' + m)].map((n) => assets.load(n)));
let last = performance.now(); (function loop(now) { requestAnimationFrame(loop); const dt = Math.min(.1, (now - last) / 1000); last = now; if (dt >= 0) ui.update(dt); })(last);
const save = { v: 1, name: 'Kaelan', cls: CLS, look, level: 5, xp: 0, gold: 387, inv: [], equip: {}, quests: {} };
if (scene === 'loading') bus.emit('load:progress', { p: .55, label: 'mob_wolf' });
else if (['title', 'continue', 'create'].includes(scene)) {
  await Promise.all(['hero', 'gear_mage', 'gear_assassin'].map((n) => assets.load(n))); bus.emit('load:progress', { p: 1, label: 'Pronto' }); ctx.ui.startScreen({ save: scene === 'continue' ? save : P.has('save') ? save : null }).then((v) => { window.__start = v; });
  if (scene === 'create') setTimeout(() => { [...document.querySelectorAll('.st-acts .btn')].at(-1).click(); if (P.get('cls')) document.querySelector(`.cc[data-cls=${P.get('cls')}]`).click(); if (P.has('step2')) document.querySelector('.cg-foot .primary').click(); }, 700);
} else {
  bus.emit('game:start', {}); emit({ t: S.WELCOME, id: 1, time: 0, self });
  const forest = ['hud', 'boss', 'map', 'toasts', 'levelup', 'lowhp', 'death'].includes(scene) && !P.has('hub'), zone = forest ? 'bosque' : 'bastiao';
  bus.emit('zone:loading', { zone }); if (scene === 'curtain') throw 0;
  const m = world(zone); state.apply(m); bus.emit('s:zone', m); bus.emit('zone:ready', { zone });
  const find = (d) => [...state.ents.values()].find((e) => e.def === d), npc = (d) => { const n = find(d), me = state.me(); me.x = n.x + 2; me.z = n.z - 2; bus.emit('npc:interact', { id: n.id, npc: d }); };
  const say = (ch, name, text, id = 0) => emit({ t: S.CHAT, ch, id, name, text });
  say('system', '', 'Bem-vindo ao Véu de Cinzas. Pressione H para ver os controles.'); say('world', 'Ravena', 'alguém pro Morvak? falta dois'); say('say', 'Theron', 'cuidado com as tecelãs ali na frente', 12); say('world', 'Maelis', 'alguém viu o Olho abrir agora?'); say('world', 'Kaelan', 'bora, tô no cemitério', 1); say('world', 'Osric', 'esse bosque me dá arrepio');
  if (forest && scene !== 'map') { state.targetId = find(scene === 'boss' ? 'morvak' : P.get('mob') || 'treant').id; emit({ t: S.BUFF, id: 1, buff: 'warcry', ms: 8000 }); emit({ t: S.BUFF, id: 1, buff: 'poison', ms: 4000 }); emit({ t: S.BUFF, id: state.targetId, buff: 'stun', ms: 9000 }); emit({ t: S.CD, slot: 1, ms: 6500 }); emit({ t: S.CD, slot: 2, ms: 14000 }); setInterval(() => { const e = state.target(); if (e) emit({ t: S.HP, id: e.id, hp: Math.max(1, e.hp - e.maxHp * .02), maxHp: e.maxHp }); }, 900); }
  await new Promise((r) => setTimeout(r, P.has('settle') ? 5200 : 700));
  if (['inventory', 'quests', 'map', 'settings', 'help'].includes(scene)) ctx.ui.open(scene);
  if (scene === 'card') { ctx.ui.open('inventory'); setTimeout(() => document.querySelectorAll('.grid .cell')[7].click(), 300); }
  if (scene === 'npc') npc(P.get('npc') || 'ysolde');
  if (scene === 'npcq') { state.self.quests = {}; npc('ysolde'); setTimeout(() => document.querySelector('.opt').click(), 100); }
  if (scene === 'npcready') npc('brann');
  if (scene === 'lore') { npc('corvo'); setTimeout(() => document.querySelector('.opt').click(), 100); }
  if (scene === 'shop' || scene === 'sell') { npc('mirela'); npc(P.get('npc') || 'brann'); setTimeout(() => { if (!document.querySelector('.opt.svc')) [...document.querySelectorAll('.w-npc .btn')].find((b) => b.textContent === 'Voltar').click(); document.querySelector('.opt.svc').click(); if (scene === 'sell') document.querySelectorAll('.w-shop .tab')[1].click(); }, 100); }
  if (scene === 'chat') (state.isTouch ? document.querySelectorAll('.mb')[2].click() : document.querySelector('.ch-form input').focus());
  if (scene === 'levelup') emit({ t: S.LEVELUP, id: 1, level: 5 });
  if (scene === 'death') { emit({ t: S.DIE, id: 1, killer: state.targetId }); }
  if (scene === 'toasts') { emit({ t: S.XP, amount: 160, from: 1 }); emit({ t: S.LOOT, from: 1, gold: 32, items: [{ item: 'rotten_bark', qty: 2 }, { item: resolveItem('@weapon3', CLS), qty: 1 }, { item: resolveItem('@weapon4', CLS), qty: 1 }] }); emit({ t: S.XP, amount: 34, from: 1 }); emit({ t: S.ERR, code: 'range', text: 'Alvo fora de alcance' }); emit({ t: S.QUEST, id: 'q_teias', kind: 'progress', text: 'Tecelãs de Dedos abatidas: 5/6' }); }
}
