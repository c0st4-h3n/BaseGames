// Módulo de áudio: tudo sintetizado (Web Audio). Ver docs/CONTRACTS.md → "audio preenche ctx.audio".
//   instruments.js/sfxgen.js (DSP) → bank.js (amostras, num worker) → mixer.js (mesa) → music.js/sfx.js/ambience.js ← events.js
import { ZONES } from '../../shared/data/zones.js';
import { Bank } from './bank.js';
import { needsFor } from './bank-jobs.js';
import { Mixer } from './mixer.js';
import { Music } from './music.js';
import { SfxPlayer } from './sfx.js';
import { Ambience } from './ambience.js';
import { wireEvents } from './events.js';

let ctx = null, ac = null, bank = null, mixer = null, music = null, sfx = null, amb = null, ev = null, failed = false;
let place = 'title', cls = 'knight', nearBoss = false, t0 = 0, firstMusic = 0; // o que manter na memória
let zoneMood = 'title', override = null, bossQuietUntil = 0, inArena = false; // clima musical
let combatT = -1e9, lightCombat = false, combat = false, pollT = 0, lookahead = 0.45, lookT = 0;
const ear = { x: 0, z: 0, rx: -1, rz: 0 };

/** Ouvinte = posição do jogador; direita = eixo X da câmera. */
function listener() {
  const me = ctx?.state.me?.(); if (!me || !Number.isFinite(me.x + me.z)) return null; ear.x = me.x; ear.z = me.z; const m = ctx.camera?.matrixWorld?.elements;
  if (m && Number.isFinite(m[0] + m[2])) { const l = Math.hypot(m[0], m[2]) || 1; ear.rx = m[0] / l; ear.rz = m[2] / l; } else { const y = ctx.cam?.yaw || 0; ear.rx = -Math.cos(y); ear.rz = Math.sin(y); } return ear;
}
const isLow = () => !!ctx.state.isTouch || ctx.state.quality === 'low' || ctx.state.settings?.quality === 'low';

function ensure() {
  if (failed) return false;
  if (!ac) {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) { failed = true; return false; }
    try {
      ac = new AC({ latencyHint: 'interactive' }); const low = bank.low;
      mixer = new Mixer(ac, { low, getIR: (n, sr) => bank.ir(n, sr) }); sfx = new SfxPlayer(mixer, bank, { low, listener }); music = new Music(mixer, bank, { low }); amb = new Ambience(mixer, bank, sfx, listener); setVolumes(); mixer.setSpace('cathedral'); applyMood();
      ctx.audio.context = ac;
    } catch (e) { failed = true; console.warn('[audio] indisponível:', e.message); return false; }
  }
  if (ac.state !== 'running' && !document.hidden) ac.resume?.().catch?.(() => {}); return true;
}
function setVolumes() { if (mixer) mixer.setVolumes(ctx.state.settings.music ?? 0.6, ctx.state.settings.sfx ?? 0.8); }
/** Diz ao banco o que este momento exige; ele sintetiza o que falta e libera o resto. */
function plan() { bank.setNeeds(needsFor({ place, cls, boss: nearBoss }, bank.low)); }
function applyMood() { if (!music) return; let m = override || (inArena && performance.now() > bossQuietUntil ? 'boss' : zoneMood); music.setMood(m); amb.setMood(inArena ? 'boss' : zoneMood); }

/** Está dentro de uma área com clima próprio? (com folga na saída, para não oscilar na borda) */
function checkArena() {
  const z = ZONES[ctx.state.zone], me = ctx.state.me?.(); let inside = false; if (z && me) for (const a of z.areas) if (a.mood && a.mood !== z.mood) { const d = Math.hypot(me.x - a.x, me.z - a.z); if (d < a.r + (inArena ? 8 : 0)) inside = a.mood === 'boss'; } inArena = inside;
  const A = ZONES.bosque?.areas.find((a) => a.mood === 'boss'), nb = place === 'forest' && !!me && !!A && Math.hypot(me.x - A.x, me.z - A.z) < A.r + (nearBoss ? 85 : 60); if (nb !== nearBoss) { nearBoss = nb; if (bank.low) plan(); } applyMood();
}

export async function init(c) {
  ctx = c; bank = new Bank({ low: isLow() });
  ctx.audio = {
    sfx: (name, o) => sfx?.play(name, o) ?? null, uiSound: (name) => ev?.ui(name), setVolumes, setMood: (m) => { override = m || null; applyMood(); },
    stinger: (name) => music?.stinger(name), ready: null, context: null, get mixer() { return mixer; },
    /** depuração */ stats: () => ({ state: ac?.state ?? 'none', bankMB: +(bank.bytes / 1e6).toFixed(1), peakMB: +(bank.peak / 1e6).toFixed(1), irMB: +((mixer?.irBytes || 0) / 1e6).toFixed(1), samples: bank.made, queue: bank.queue.length + bank.busy.size, firstMusicMs: Math.round(firstMusic), place, bankMode: bank.mode, low: bank.low, piece: music?.cur?.name ?? null, section: music?.cur ? music.cur.form[music.cur.si][0].name : null, combat, sfxVoices: sfx?.voices.length ?? 0, musicVoices: music?.cur ? music.cur.base.active + music.cur.cmb.active : 0, time: ac?.currentTime ?? 0 }),
  };
  t0 = performance.now(); plan(); bank.start(); ctx.audio.ready = bank.idle();
  ev = wireEvents({ ctx, mixer: () => mixer, sfx: () => (ac?.state === 'running' ? sfx : null), music: () => (ac?.state === 'running' ? music : null), bossDown: () => { bossQuietUntil = performance.now() + 100000; combatT = -1e9; applyMood(); }, combat: (dummy) => { combatT = performance.now(); lightCombat = !!dummy; } });
  // na tela de título o laço do jogo ainda não roda: um temporizador mantém a música andando
  setInterval(() => { if (performance.now() - lastTick > 250) update(0.25); }, 250);
  const { bus } = ctx; const unlock = () => { ensure(); };
  // no toque, só o fim do gesto (pointerup/touchend/click) destrava o áudio em alguns navegadores
  for (const t of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown']) window.addEventListener(t, unlock, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (!ac) return; if (document.hidden) ac.suspend?.().catch?.(() => {}); else ac.resume?.().catch?.(() => {}); });
  bus.on('game:start', (m) => { cls = m?.save?.cls || m?.cls || 'knight'; place = 'bastion'; plan(); unlock(); }); bus.on('settings:changed', setVolumes);
  bus.on('zone:loading', (m) => { const p = ZONES[m?.zone]?.mood; if (p) { place = p === 'forest' ? 'forest' : 'bastion'; nearBoss = false; if (ctx.state.self?.cls) cls = ctx.state.self.cls; plan(); }
    lookahead = 2.2; lookT = 4; if (ac?.state === 'running') music.update(2.2); }); // carga pesada: agenda mais à frente para a música não falhar
  bus.on('zone:ready', (m) => { zoneMood = ZONES[m?.zone]?.mood || 'bastion'; inArena = false; combatT = -1e9; checkArena(); });
  bus.on('area:enter', () => checkArena());
  bus.on('quality:changed', () => { if (music && isLow()) { music.opts.low = true; if (music.cur) music.cur.low = true; sfx.max = 14; } });
}

let warned = false, lastTick = 0;
/** Nunca derruba o laço do jogo: um erro de áudio vira um único aviso. */
export function update(dt) {
  if (!ac || ac.state !== 'running') return;
  lastTick = performance.now(); try { tick(dt); } catch (e) { if (!warned) { warned = true; console.warn('[audio] erro no quadro:', e); } }
}
function tick(dt) {
  if (lookT > 0 && (lookT -= dt) <= 0) lookahead = 0.45;
  if ((pollT -= dt) <= 0) {
    pollT = 0.25; const now = performance.now(), st = ctx.state; checkArena(); const tg = st.target?.();
    if (st.self?.auto && !st.self.dead && tg && !tg.dead && tg.kind === 'mob') { const me = st.me(); if (me && Math.hypot(me.x - tg.x, me.z - tg.z) < 9) { combatT = now; lightCombat = tg.def === 'dummy'; } }
    const on = now - combatT < (lightCombat ? 3000 : 5500) && !st.self?.dead;
    if (on !== combat) { combat = on; music.setCombat(on); amb.combat = on; if (on && !lightCombat) { const d = bank.drum('odaiko'); if (d) { const t = ac.currentTime + 0.01; music.st.note('d:odaiko', 60, t, 1, 0.8); music.st.note('d:odaiko', 57, t + 0.22, 1, 0.95); } } }
  }
  ev.poll(); music.update(lookahead); if (!firstMusic && music.cur) firstMusic = performance.now() - t0; amb.update(dt);
}
