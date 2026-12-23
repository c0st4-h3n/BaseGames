// Grupos de bots para o chefe e os ents: chamar no chat → reunir na trilha → lutar → comemorar.
import { after, on, rand } from './world.js';
import { dist, dist2 } from '../util.js';
import { hostile } from './combat.js';

const WILD = 'bosque';
const KINDS = {
  boss: { monster: 'morvak', minLevel: 6, size: 6, need: 4, gather: [-10, 77], gather2: [0, 117] },
  elite: { monster: 'treant', minLevel: 5, size: 3, need: 2, gather: null },
};

export function createRaids(W, { bots, chat, goTo, freeBot }) {
  let raid = null, next = W.time + rand(W, 150000, 240000), checkAt = 0;
  const Z = W.zones[WILD];
  const findTarget = (kind, near) => {
    let best = null, bd = 1e9;
    for (const m of Z.mobs) if (!m.dead && m.def === KINDS[kind].monster) { const d = near ? dist2(m.x, m.z, near.x, near.z) : 0; if (d < bd) { bd = d; best = m; } }
    return best;
  };
  const free = (minLevel) => bots().filter((b) => !b.dead && !b.brain.raid && b.level >= minLevel);
  const members = () => bots().filter((b) => b.brain.raid === raid);
  const questing = (kind) => { const q = kind === 'boss' ? 'q_morvak' : 'q_ent'; for (const p of W.players.values()) if (!p.bot && p.quests[q]?.state === 'active') return p; return null; };

  function start(kind, target, human, called) {
    const K = KINDS[kind]; let pool = free(K.minLevel);
    if (pool.length < K.need) pool = free(K.minLevel - 1);
    if (pool.length < K.need) return false;
    pool.sort((a, b) => (b.zone === WILD) - (a.zone === WILD) || b.level - a.level); pool = pool.slice(0, K.size);
    raid = { kind, target: target.id, final: target.id, human, phase: 'gather', since: W.time, readyAt: 0, saidRage: false, gather: K.gather || gatherNear(target), size: pool.length, losses: 0 };
    const leader = pool[0], r = raid;
    if (!called) chat.speak(leader, 'world', chat.LINES.raidCall[kind], null, 300, 1000);
    pool.forEach((b, i) => {
      b.brain.raid = r; b.brain.escort = null;
      if (i && i <= 3 && !called) chat.speak(b, 'world', chat.LINES.raidYes, null, 3000 + i * 2200, 5000 + i * 2800);
      after(W, i ? rand(W, 2500, 9000) : 1500, () => { if (raid === r && b.brain.raid === r && !b.dead && r.phase === 'gather') sendToGather(b); });
    });
    return true;
  }
  function gatherNear(t) { for (let k = 0; k < 24; k++) { const a = Math.PI + (k % 2 ? 1 : -1) * k * 0.26, x = t.hx + Math.sin(a) * 19, z = t.hz + Math.cos(a) * 19; if (!Z.nav.solidAt(x, z, 1)) return [x, z]; } return [t.hx, t.hz - 19]; }
  function sendToGather(b) { const [x, z] = raid.gather, a = b.brain.slot; goTo(b, WILD, x + Math.sin(a) * 3.5, z + Math.cos(a) * 3.5, null); }
  function finish(win) {
    const r = raid, alive = members().filter((b) => !b.dead && b.zone === WILD); raid = null; next = W.time + rand(W, 300000, 540000);
    if (win) { alive.slice(0, r.kind === 'boss' ? 3 : 1).forEach((b, i) => chat.speak(b, i ? 'say' : r.kind === 'boss' ? 'world' : 'say', chat.LINES.raidWin[r.kind], null, 600 + i * 1200, 2000 + i * 1500)); }
    else if (r.phase === 'fight') chat.speak(bots().find((b) => b.brain.raid === r), 'world', chat.LINES.raidLose, null, 2000, 5000);
    for (const b of bots()) if (b.brain.raid === r) freeBot(b);
  }

  // um humano começou a luta: quem estiver por perto entra junto
  on(W, 'engage', (m) => {
    if (!m.m.boss && !m.m.elite) return;
    const starter = [...m.threat.keys()].map((id) => W.players.get(id)).find((p) => p && !p.bot); if (!starter) return;
    if (raid && raid.kind === (m.m.boss ? 'boss' : 'elite') && raid.phase === 'gather') { raid.target = raid.final = m.id; begin(true); return; }
    if (raid) return;
    const kind = m.m.boss ? 'boss' : 'elite', pool = free(kind === 'boss' ? 6 : 5).filter((b) => b.zone === WILD && dist2(b.x, b.z, m.x, m.z) < (kind === 'boss' ? 160 ** 2 : 70 ** 2)).sort((a, b) => dist2(a.x, a.z, m.x, m.z) - dist2(b.x, b.z, m.x, m.z)).slice(0, kind === 'boss' ? 5 : 1);
    if (!pool.length) return;
    raid = { kind, target: m.id, final: m.id, human: starter, phase: 'fight', since: W.time, fightAt: W.time, readyAt: 0, saidRage: false, gather: [m.hx, m.hz - 18], size: pool.length, losses: 0 };
    for (const b of pool) { b.brain.raid = raid; b.brain.escort = null; }
    chat.speak(pool[0], 'say', chat.LINES.rHelp.slice(1, 2).concat('tô chegando, segura ele', 'ajuda chegando!'), null, 300, 900);
  });
  on(W, 'death', (p) => { if (raid && p.bot && p.brain.raid === raid) raid.losses++; });

  /** Começa a luta. Rumo ao chefe, o ent que guarda a trilha cai primeiro. */
  function begin(now) {
    if (raid.kind === 'boss' && !now) { const [gx, gz] = raid.gather; for (const m of Z.mobs) if (!m.dead && m.m.elite && dist(m.x, m.z, gx, gz) < 30) raid.target = m.id; }
    if (raid.kind === 'boss' && raid.target === raid.final && !now && raid.gather !== KINDS.boss.gather2) return advance();
    raid.phase = 'fight'; raid.fightAt = W.time; const l = members().find((b) => !b.dead && b.zone === WILD);
    if (l) chat.speak(l, 'say', chat.LINES.raidGo, null, 0, 300);
  }

  /** Segunda reunião, já perto do Trono. */
  function advance() {
    raid.target = raid.final; raid.gather = KINDS.boss.gather2; raid.phase = 'gather'; raid.since = W.time; raid.readyAt = 0;
    for (const b of members()) if (!b.dead && b.zone === WILD) { b.brain.mob = 0; sendToGather(b); }
  }

  return {
    get current() { return raid; },
    /** Pedido do jogador no chat. */
    request(kind, human) {
      if (kind === 'boss' && human.level < 5) return 'low';
      const t = findTarget(kind, human.zone === WILD ? human : null); if (!t) return 'dead';
      if (raid) { if (raid.kind === kind) raid.human = human; return 'busy'; }
      return start(kind, t, human, true) ? 'ok' : 'busy';
    },
    onRespawn(b) { if (raid && b.brain.raid === raid) { if (raid.phase === 'fight' && W.rng() < 0.75) after(W, 1500, () => { if (raid && b.brain.raid === raid && !b.dead) sendToGather(b); }); else b.brain.raid = null; } },
    /** Decisão de um membro. true = o grupo está no comando (não caçar por conta própria). */
    think(b) {
      const r = b.brain.raid; if (!raid || r !== raid) { b.brain.raid = null; return false; }
      if (b.zone !== WILD) { if (b.brain.state === 'stay' && W.time > b.brain.until) sendToGather(b); return true; }
      const m = Z.ents.get(raid.target), br = b.brain;
      const foe = br.mob && Z.ents.get(br.mob);
      if (raid.phase === 'fight' && hostile(m) && m.mode !== 'return') {
        if (br.state === 'rest' && b.hp < b.maxHp * 0.55 && W.time < br.until - 18000 && !Z.mobs.some((o) => !o.dead && o.mode === 'chase' && o.target === b.id)) return true; // recupera o fôlego antes de voltar
        let want = m; // metade do grupo limpa os lacaios primeiro
        if (m.minions && (b.id & 1)) { const add = m.minions.find((o) => !o.dead); if (add) want = add; }
        if (dist2(b.x, b.z, want.x, want.z) > 55 * 55) { if (br.state !== 'go') sendToGather(b); return true; }
        if (br.mob !== want.id || br.state !== 'fight') engage(b, want);
        return false; // segue para as habilidades de luta
      }
      if (hostile(foe) && foe.mode === 'chase') return false;
      if (br.state === 'fight') { br.state = 'stay'; br.mob = 0; b.moving = false; }
      for (const o of Z.mobs) if (!o.dead && o.mode === 'chase' && o.target === b.id) return engage(b, o), false; // limpa o que perseguir
      if (br.state !== 'go' && dist(b.x, b.z, raid.gather[0], raid.gather[1]) > 9) sendToGather(b);
      else if (br.state === 'rest' || br.state === 'hunt') br.state = 'stay';
      if (br.state === 'stay') br.face = [raid.gather[0], raid.gather[1] + 20];
      return true;
    },
    tick() {
      if (W.time < checkAt) return; checkAt = W.time + 500;
      if (!raid) {
        if (W.time > next) {
          next = W.time + 60000; const kind = questing('boss') ? 'boss' : questing('elite') ? 'elite' : W.rng() < 0.65 ? 'boss' : 'elite';
          const t = findTarget(kind); if (t && t.mode === 'idle') start(kind, t, questing(kind), false);
        }
        return;
      }
      const m = Z.ents.get(raid.target);
      if ((!m || m.dead) && raid.target !== raid.final) return advance();
      if (!m || m.dead) return finish(raid.phase === 'fight');
      const mem = members(), h = raid.human && W.players.get(raid.human.id);
      if (!mem.length) return finish(false);
      if (raid.phase === 'gather') {
        const here = mem.filter((b) => !b.dead && b.zone === WILD && dist2(b.x, b.z, raid.gather[0], raid.gather[1]) < 150 && b.hp > b.maxHp * 0.7).length, K = KINDS[raid.kind];
        const enough = here >= mem.length || (here >= K.need && W.time - raid.since > (raid.gather === K.gather2 ? 30000 : 110000));
        if (enough && !raid.readyAt) raid.readyAt = W.time;
        const wait = h && !h.dead ? (dist2(h.x, h.z, raid.gather[0], raid.gather[1]) < 1200 && h.zone === WILD ? 3500 : raid.gather === K.gather2 ? 40000 : 120000) : 3500; // espera o jogador que chamou
        if (raid.readyAt && W.time - raid.readyAt > wait) begin();
        else if (W.time - raid.since > 330000) finish(false);
      } else {
        if (raid.kind === 'boss' && !raid.saidRage && m.buffs.some((b) => b.id === 'enrage')) { raid.saidRage = true; const b = mem.find((x) => !x.dead); chat.speak(b, 'say', chat.LINES.enrage, null, 200, 700); }
        const fighting = mem.some((b) => !b.dead && b.zone === WILD);
        if ((!fighting && (!h || h.dead || h.zone !== WILD)) || W.time - raid.fightAt > 480000) finish(false);
      }
    },
  };
  function engage(b, m) { const br = b.brain; br.state = 'fight'; br.mob = m.id; br.goal = br.path = null; br.stuckAt = W.time; br.sx = b.x; br.sz = b.z; b.target = m.id; b.sitting = false; }
}
