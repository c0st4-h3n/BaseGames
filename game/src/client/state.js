// Estado do jogo no cliente + redutor das mensagens da simulação.
// main.js chama state.apply(msg) e depois bus.emit('s:' + msg.t, msg).
import { S } from '../shared/protocol.js';

const SETTINGS_KEY = 'vdc.settings.v1';
const defaultSettings = { quality: 'auto', music: 0.6, sfx: 0.8, shake: true, dmgNumbers: true, showNames: true };

export function createState() {
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}'); } catch { /* sem storage */ }
  const state = {
    selfId: 0,
    /** @type {import('../shared/protocol.js').SelfState|null} */
    self: null,
    zone: null,            // id da zona atual
    /** Map<id, Ent>. Ent = EntFull + {sx,sz,srot: última posição do servidor; px,pz,prot: anterior; st: performance.now() do último snap; buffs:{[id]:fimEmPerfNow}}
     *  x,z,rot são a posição RENDERIZADA (escrita pelo core: interpolada; a do próprio jogador é local). */
    ents: new Map(),
    targetId: 0,
    time: 0,               // relógio da simulação (ms) do último snapshot
    cds: {},               // slot -> {start, end} em performance.now(); slot 0 = recarga global; 'potion' = poções
    settings: { ...defaultSettings, ...saved },
    /** qualidade efetiva resolvida pelo core: 'low' | 'medium' | 'high' */
    quality: 'medium',
    isTouch: false,

    me() { return this.ents.get(this.selfId) || null; },
    target() { return this.ents.get(this.targetId) || null; },
    saveSettings() { try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(this.settings)); } catch { /* ok */ } },

    apply(m) {
      const now = performance.now();
      switch (m.t) {
        case S.WELCOME: this.selfId = m.id; this.self = m.self; this.time = m.time; break;
        case S.ZONE: {
          this.zone = m.zone; this.ents.clear(); this.targetId = 0;
          for (const e of m.ents) this.ents.set(e.id, initEnt(e, now));
          const me = this.me(); if (me) { me.x = m.x; me.z = m.z; me.rot = m.rot; }
          break;
        }
        case S.ENTER: this.ents.set(m.e.id, initEnt(m.e, now)); break;
        case S.LEAVE: this.ents.delete(m.id); if (this.targetId === m.id) this.targetId = 0; break;
        case S.SNAP: {
          this.time = m.time; const a = m.a;
          for (let i = 0; i < a.length; i += 5) {
            const e = this.ents.get(a[i]); if (!e) continue;
            e.px = e.sx; e.pz = e.sz; e.prot = e.srot;
            e.sx = a[i + 1]; e.sz = a[i + 2]; e.srot = a[i + 3]; e.flags = a[i + 4]; e.st = now;
          }
          break;
        }
        case S.MOVE: { const e = this.ents.get(m.id); if (e) { e.sx = e.px = m.x; e.sz = e.pz = m.z; e.srot = e.prot = m.rot; e.st = now; } break; }
        case S.HP: { const e = this.ents.get(m.id); if (e) { e.hp = m.hp; e.maxHp = m.maxHp; if (m.hp > 0) e.dead = false; } if (m.id === this.selfId && this.self) { this.self.hp = m.hp; this.self.maxHp = m.maxHp; } break; }
        case S.HIT: { const e = this.ents.get(m.dst); if (e) e.hp = m.hp; if (m.dst === this.selfId && this.self) this.self.hp = m.hp; break; }
        case S.DIE: { const e = this.ents.get(m.id); if (e) { e.dead = true; e.hp = 0; } if (m.id === this.selfId && this.self) { this.self.dead = true; this.self.hp = 0; } break; }
        case S.BUFF: { const e = this.ents.get(m.id); if (e) { if (m.ms > 0) e.buffs[m.buff] = now + m.ms; else delete e.buffs[m.buff]; } break; }
        case S.LEVELUP: { const e = this.ents.get(m.id); if (e) e.level = m.level; break; }
        case S.LOOK: { const e = this.ents.get(m.id); if (e) e.look = m.look; break; }
        case S.SELF: if (this.self) Object.assign(this.self, m.patch); if (m.patch?.dead === false) { const me = this.me(); if (me) me.dead = false; } break;
        case S.CD: this.cds[m.slot] = { start: now, end: now + m.ms }; break;
        default: break;
      }
    },
  };
  return state;
}

function initEnt(e, now) {
  return { ...e, sx: e.x, sz: e.z, srot: e.rot, px: e.x, pz: e.z, prot: e.rot, st: now, flags: e.flags || 0, buffs: {} };
}
