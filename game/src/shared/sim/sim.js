// Simulação autoritativa de Véu de Cinzas. Ver docs/CONTRACTS.md e shared/protocol.js.
//   createSim({seed, bots}) → { time, connect(send) → {id, receive(msg), close()}, tick(dtMs) }
// Sem DOM, sem Node, sem relógio real: tudo deriva de `seed` + sequência de receive()/tick().
import { SNAP_HZ } from '../protocol.js';
import { createWorld, runTimers, snapshot } from './world.js';
import { initSpawns, tickMob } from './mobs.js';
import { connect, flushPlayer, tickPlayer } from './players.js';
import { createBots } from './bots.js';

const STEP = 50, MAX_DT = 1000;

export function createSim({ seed = 1, bots = 14 } = {}) {
  const n = Math.max(0, Math.min(60, Math.floor(Number.isFinite(+bots) ? +bots : 14)));
  const W = createWorld({ seed: Number.isFinite(+seed) ? +seed : 1 });
  initSpawns(W);
  const ai = n ? createBots(W, n) : null;
  const zones = Object.values(W.zones);
  let snapAcc = 0;

  function step(dt) {
    W.time += dt;
    runTimers(W);
    if (ai) ai.tick(dt);
    for (const Z of zones) {
      if (!Z.players.length && !Z.mobs.some((m) => m.mode !== 'idle')) continue; // zona vazia dorme
      for (let i = Z.players.length - 1; i >= 0; i--) if (Z.players[i]) tickPlayer(W, Z, Z.players[i]);
      for (let i = Z.mobs.length - 1; i >= 0; i--) if (Z.mobs[i]) tickMob(W, Z, Z.mobs[i], dt);
    }
    snapAcc += dt;
    if (snapAcc >= 1000 / SNAP_HZ - 1) { snapAcc = 0; for (const Z of zones) snapshot(W, Z); }
    for (const p of W.players.values()) if (p.send) flushPlayer(W, p);
  }

  return {
    get time() { return W.time; },
    connect: (send) => connect(W, send),
    /** Avança o relógio. dt grandes são divididos em passos de 50 ms. */
    tick(dt) {
      if (!(dt > 0)) return;
      dt = Math.min(dt, MAX_DT);
      while (dt > STEP * 1.5) { step(STEP); dt -= STEP; }
      if (dt > 0) step(dt);
    },
    /** Acesso interno para testes/depuração; não faz parte do protocolo. */
    _debug: { world: W, ai },
  };
}
