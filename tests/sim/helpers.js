// Cliente de teste: usa o MESMO redutor de estado do jogo (client/state.js), então valida também o contrato das mensagens.
import { createState } from '../../game/src/client/state.js';
import { createSim } from '../../game/src/shared/sim/sim.js';
import { ZONES } from '../../game/src/shared/data/zones.js';
import { createNav } from '../../game/src/shared/sim/nav.js';

export { createSim };
export function assertClean(m, path = m.t) { // nada de NaN/Infinity/undefined em mensagem alguma
  for (const [k, v] of Object.entries(m)) {
    if (typeof v === 'number' && !Number.isFinite(v)) throw new Error(`${path}.${k} = ${v}`);
    if (v === undefined || typeof v === 'function') throw new Error(`${path}.${k} indefinido`);
    if (v && typeof v === 'object') assertClean(v, `${path}.${k}`);
  }
}
export class Client {
  constructor(sim, opts = {}) {
    this.sim = sim; this.state = createState(); this.log = []; this.keep = opts.keep ?? true; this.on = {};
    this.conn = sim.connect((m) => { assertClean(m); const c = structuredClone(m); this.state.apply(c); if (this.keep) this.log.push(c); this.on[m.t]?.(c); this.sync(c); });
    this.x = this.z = this.rot = 0;
  }
  sync(m) { if (m.t === 'zone' || (m.t === 'move' && m.id === this.conn.id)) { this.x = m.x; this.z = m.z; this.rot = m.rot; } }
  send(t, o = {}) { this.conn.receive({ t, ...o }); }
  join(o = {}) { this.send('join', { name: 'Testador', look: { skin: 1, hair: 1, hairStyle: 1, primary: 0, secondary: 1, gear: {} }, save: null, ...o }); return this; }
  get self() { return this.state.self; }
  got(t, f = () => true) { return this.log.filter((m) => m.t === t && f(m)); }
  clear() { this.log.length = 0; }
  mobs(def) { return [...this.state.ents.values()].filter((e) => e.kind === 'mob' && !e.dead && (!def || e.def === def)); }
}
export const run = (sim, ms, each) => { for (let t = 0; t < ms; t += 50) { sim.tick(50); if (each && each() === true) return t; } return ms; };
/** Atalho de teste: põe o jogador num lugar sem andar até lá. */
export function place(sim, c, x, z, zone) {
  const p = sim._debug.world.players.get(c.conn.id);
  if (zone && p.zone !== zone) { const po = ZONES[p.zone].portals.find((q) => q.to === zone); run(sim, 1100); p.x = po.x; p.z = po.z; c.send('travel', { portal: po.id }); }
  p.x = c.x = x; p.z = c.z = z; p.lockUntil = 0; p.protectUntil = 0; return p;
}
/** Tira todos os sólidos da zona: testes de regra não podem depender da decoração do mapa. */
export function openField(sim, zone = 'bosque') { const Z = sim._debug.world.zones[zone]; Z.nav = createNav(Z.def, []); return Z; }
export const navOf = (cache, zone) => (cache[zone] ||= createNav(ZONES[zone]));
