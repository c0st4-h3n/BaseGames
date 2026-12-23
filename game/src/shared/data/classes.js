// Classes e habilidades. ids são contrato (VFX, áudio, UI e sim dependem deles) — não renomear.
// Números de balanceamento podem ser ajustados pela simulação.

/**
 * Skill:
 *  id, name, desc, icon (id de ícone da UI), slot (0 = ataque básico)
 *  type: 'melee' | 'dash' | 'aoe_self' | 'buff' | 'ranged'
 *  range (m), cd (ms), mp, windup (ms antes do dano), power (multiplicador do atk)
 *  arc (graus, cone frontal p/ melee em área), radius (aoe), ticks, tickMs
 *  buff: {id, ms, atkMul?, defMul?, speedMul?}, stun (ms), execute: {below, bonus}
 *  anim: nome da animação do herói disparada no CAST
 */
export const SKILLS = {
  basic: {
    id: 'basic', slot: 0, name: 'Ataque', icon: 'sk_basic', type: 'melee',
    desc: 'Golpe básico com a arma.',
    range: 2.6, cd: 1300, mp: 0, windup: 280, power: 1.0, anim: 'attack1',
  },
  cleave: {
    id: 'cleave', slot: 1, name: 'Golpe Crescente', icon: 'sk_cleave', type: 'melee',
    desc: 'Corte em arco que atinge todos os inimigos à frente.',
    range: 3.2, cd: 4500, mp: 8, windup: 300, power: 1.5, arc: 130, anim: 'attack2',
  },
  charge: {
    id: 'charge', slot: 2, name: 'Investida Sombria', icon: 'sk_charge', type: 'dash',
    desc: 'Avança até o alvo num rastro de cinzas, causando dano e atordoando.',
    range: 16, minRange: 4, cd: 10000, mp: 12, windup: 250, power: 1.2, stun: 1500, anim: 'charge',
  },
  whirl: {
    id: 'whirl', slot: 3, name: 'Redemoinho de Cinzas', icon: 'sk_whirl', type: 'aoe_self',
    desc: 'Gira a lâmina três vezes, ferindo tudo ao redor.',
    range: 0, radius: 4.2, cd: 12000, mp: 22, windup: 200, power: 0.8, ticks: 3, tickMs: 350, anim: 'whirl',
  },
  warcry: {
    id: 'warcry', slot: 4, name: 'Brado do Bastião', icon: 'sk_warcry', type: 'buff',
    desc: 'Um grito que fortalece você e aliados próximos: +30% de dano por 10s.',
    range: 0, radius: 10, cd: 25000, mp: 18, windup: 300, power: 0,
    buff: { id: 'warcry', ms: 10000, atkMul: 1.3 }, anim: 'cast',
  },
  execute: {
    id: 'execute', slot: 5, name: 'Julgamento Final', icon: 'sk_execute', type: 'melee',
    desc: 'Golpe devastador. Causa o dobro em inimigos com menos de 30% de vida.',
    range: 3.0, cd: 20000, mp: 30, windup: 550, power: 3.2, execute: { below: 0.3, bonus: 2.0 }, anim: 'execute',
  },
};

export const CLASSES = {
  knight: {
    id: 'knight',
    name: 'Cavaleiro Cinzento',
    desc: 'Guerreiro juramentado à Chama Cinzenta. Resistente, brutal no corpo a corpo.',
    skills: ['basic', 'cleave', 'charge', 'whirl', 'warcry', 'execute'], // índice = slot
    unlock: [1, 1, 2, 3, 5, 7], // nível em que cada slot é liberado
    base: { hp: 120, mp: 50, atk: 12, def: 6, crit: 0.08, speed: 6.2 },
    perLevel: { hp: 22, mp: 6, atk: 3, def: 1.5 },
    startGear: { weapon: 'sword_rusty', helm: null, chest: 'chest_cloth' },
  },
};

export const MAX_LEVEL = 10;
/** XP necessário para ir do nível `level` ao próximo. */
export function xpForLevel(level) { return Math.round(50 * Math.pow(level, 1.7) + 30); }
export const GLOBAL_CD = 600; // ms entre habilidades
export const HP_REGEN_OOC = 0.04; // fração do maxHp por segundo fora de combate
export const MP_REGEN = 0.035;    // fração do maxMp por segundo
export const COMBAT_TIMEOUT = 6000;

// Buffs/debuffs conhecidos pelo cliente (ícone + nome). ids são contrato.
export const BUFFS = {
  warcry: { id: 'warcry', name: 'Brado do Bastião', icon: 'sk_warcry', good: true },
  stun: { id: 'stun', name: 'Atordoado', icon: 'bf_stun', good: false },
  poison: { id: 'poison', name: 'Veneno', icon: 'bf_poison', good: false },
  enrage: { id: 'enrage', name: 'Fúria', icon: 'bf_enrage', good: true },
  regen: { id: 'regen', name: 'Regeneração', icon: 'bf_regen', good: true },
};
