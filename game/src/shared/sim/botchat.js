// Conversa dos bots: comentários espaçados, reações a acontecimentos e respostas simples ao jogador.
import { LINES } from './botdata.js';
import { after, on, pick, rand } from './world.js';
import { dist2 } from '../util.js';
import { sendChat } from './players.js';

const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const ENT = /\bents?\b|suplicante|treant/;
const WHERE = [['boss', /morvak|boss|chefe|coloss?o|trono/], ['ent', ENT], ['lobo', /\bca(o|es)\b|cachorro|lobo|couro|pele/], ['aranha', /aranha|tecel|dedos|\bfio|teia/], ['esqueleto', /armadura.? vazia|esquelet|lasca|cemiterio/], ['fatuo', /olhos? chor|chorao|lagrima|fatuo|charco/], ['ferreiro', /ferreir|brann|forja|arma/], ['pocao', /pocao|pocoes|mirela|botica/], ['portal', /portal|bosque|sair/], ['missao', /miss(ao|oes)|quest|ysolde/]];

/** `api`: {bots(): bot[], requestRaid(kind, human) → 'ok'|'dead'|'busy'|'low', helpHuman(bot, human)} */
export function createBotChat(W, api) {
  let nextWorld = W.time + rand(W, 12000, 25000), nextSay = W.time + rand(W, 5000, 12000), budgetAt = 0;
  const recent = []; // últimas falas ditas, para não repetir
  function line(pool, vars) {
    let t = pick(W, pool); for (let i = 0; i < 6 && recent.includes(t); i++) t = pick(W, pool);
    recent.push(t); if (recent.length > 24) recent.shift();
    return vars ? t.replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? '') : t;
  }
  /** Fala depois de um tempo "digitando". */
  function speak(bot, ch, pool, vars, min = 900, max = 2600) {
    if (!bot) return; const text = line(pool, vars);
    after(W, rand(W, min, max) + text.length * 45, () => { if (W.players.has(bot.id) && bot.zone) sendChat(W, bot, ch, text); });
  }
  /** Comentário espontâneo com limite global de cadência. */
  function react(bot, ch, pool, vars, chance, gap = 9000) {
    if (!bot || W.time < budgetAt || W.rng() > chance) return; budgetAt = W.time + gap; speak(bot, ch, pool, vars);
  }
  const alive = (f = () => true) => api.bots().filter((b) => !b.dead && b.zone && f(b));
  const oneOf = (l) => (l.length ? pick(W, l) : null);
  const nearTo = (p, r) => alive((b) => b !== p && b.zone === p.zone && dist2(b.x, b.z, p.x, p.z) < r * r);

  on(W, 'level', (p) => {
    if (p.bot) react(p, 'say', LINES.levelMe, { n: p.level }, 0.6);
    react(oneOf(nearTo(p, 30)), 'say', LINES.gz, { name: p.name }, p.bot ? 0.4 : 1, p.bot ? 9000 : 0);
    if (!p.bot && W.rng() < 0.5) speak(oneOf(nearTo(p, 45)), 'say', LINES.gz, { name: p.name }, 2500, 5000);
  });
  on(W, 'death', (p) => { if (p.bot) react(p, 'say', LINES.death, null, 0.35); });
  on(W, 'raredrop', (p, it) => { if (!p.bot) react(oneOf(nearTo(p, 40)), 'say', LINES.gratz, null, 0.7, 4000); });
  on(W, 'botdrop', (p, it) => { if (it.rarity !== 'common') react(p, W.rng() < 0.5 ? 'world' : 'say', LINES.drop, { item: it.name }, 0.5, 14000); });
  on(W, 'join', (p) => { if (p.bot) return; after(W, rand(W, 5000, 9000), () => { if (W.players.has(p.id)) speak(oneOf(nearTo(p, 60)) || oneOf(alive()), nearTo(p, 60).length ? 'say' : 'world', LINES.greetNew, { name: p.name }); }); });

  on(W, 'chat', (p, ch, text) => {
    if (p.bot) return;
    const t = norm(text), hear = ch === 'world' ? alive() : nearTo(p, 45);
    if (!hear.length) return;
    // quem foi citado pelo nome responde; senão, quem está mais perto
    const named = hear.find((b) => { const f = norm(b.name).split(/[ _.]/).filter((x) => x.length > 2); return f.some((x) => t.includes(x)); });
    const near = nearTo(p, 45).sort((a, b) => dist2(a.x, a.z, p.x, p.z) - dist2(b.x, b.z, p.x, p.z));
    const who = named || near[Math.min(near.length - 1, W.rng() < 0.7 ? 0 : 1)] || oneOf(hear), vars = { name: p.name, n: who.level };
    const other = oneOf(hear.filter((b) => b !== who));
    const say = (pool, c = ch) => speak(who, c, pool, vars);
    const boss = /morvak|\bboss\b|chefe|coloss?o/.test(t), ent = ENT.test(t);
    if (/\bbots?\b|\bnpc\b|robo\b|\bia\b/.test(t)) return say(LINES.rBot);
    if (/onde|aonde|cade|como (chego|vou)|qual lugar/.test(t)) { const w = WHERE.find(([, re]) => re.test(t)); return say([LINES.rWhere[w ? w[0] : 'generic']]); }
    if ((boss || ent) && /algue?m|bora|vamo|quem|ajuda|grupo|\blf\b|partiu|matar|\bpro\b|\bpra\b|\?/.test(t)) {
      const r = api.requestRaid(boss ? 'boss' : 'elite', p);
      if (r === 'dead') return say(LINES.rBossDead);
      if (r === 'low') return say(LINES.rBossLow);
      say(boss ? LINES.rBossYes : LINES.rEnt);
      if (other && r === 'ok') speak(other, ch, LINES.raidYes, vars, 2500, 5500);
      return;
    }
    if (/ajud|socorro|help|me salva/.test(t)) { api.helpHuman(who, p); return say(LINES.rHelp); }
    if (/tudo (bem|certo|bom|joia)|como (vai|ce ta|vc ta|voce esta)|beleza\?|blz\?/.test(t)) return say(LINES.rHow);
    if (/^(oi+|ola|opa|eae|e ai|eai|salve|hey|hi|hello|fala|bom dia|boa tarde|boa noite)\b/.test(t)) {
      say(LINES.rHello); if (other && W.rng() < 0.45) speak(other, ch, LINES.rHello, { name: p.name, n: other.level }, 2500, 5000);
      return;
    }
    if (/(qual|que|tua|sua).*(classe|char)|\b(mago|assassino|cavaleiro|guerreiro)\b.*\?/.test(t)) return say(LINES.rClass[who.cls]);
    if (/obrigad|valeu|\bvlw\b|\btmj\b/.test(t)) return say(LINES.rThanks);
    if (/k{3,}|haha|rsrs/.test(t)) return say(LINES.rLaugh);
    if (/\bgg\b|parabens|\bgz\b/.test(t)) return say(LINES.rGg);
    if (/tchau|\bflw\b|falou|ate mais|fui\b/.test(t)) return say(LINES.rBye);
    if (/\b(vendo|compro|troco|vende)\b/.test(t)) return say(LINES.rTrade);
    if (/(qual|que|seu|teu).*(nivel|level|lvl)/.test(t)) return say(LINES.rLevel);
    if (/merda|porra|lixo|noob|idiota|burr/.test(t)) return say(LINES.rRude);
    if (named || (ch === 'say' && W.rng() < 0.45)) say(LINES.rGeneric);
  });

  return {
    speak, react, line, LINES,
    tick() {
      if (W.time > nextWorld) {
        nextWorld = W.time + rand(W, 28000, 75000);
        const b = oneOf(alive()); if (b) speak(b, 'world', b.level >= 6 && W.rng() < 0.4 ? LINES.worldHigh : LINES.world);
      }
      if (W.time > nextSay) {
        nextSay = W.time + rand(W, 20000, 45000);
        const b = oneOf(alive((x) => W.zones[x.zone].players.some((h) => !h.bot && dist2(h.x, h.z, x.x, x.z) < 1600))); // só onde há gente para ouvir
        if (b) speak(b, 'say', b.zone === 'bastiao' ? LINES.sayHub : LINES.sayHunt);
      }
    },
  };
}
