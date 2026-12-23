// Classes e habilidades. ids são contrato (VFX, áudio, UI e sim dependem deles) — não renomear.
// Números de balanceamento podem ser ajustados pela simulação.

/**
 * Skill:
 *  id, name, desc, icon (id de ícone da UI), slot (0 = ataque básico)
 *  type: 'melee' | 'dash' | 'aoe_self' | 'buff' | 'ranged' (projétil no alvo; projMs) | 'blink' (teleporte de `dist` m na direção do movimento/olhar)
 *        | 'aoe_target' (área de `radius` centrada no alvo) | 'cone' (cone frontal de `range` m e `arc` graus, à distância) | 'multi' (`hits` golpes no alvo a cada `tickMs`)
 *  shield: fração do maxHp absorvida pelo buff | bleed: {dmg (mult. do atk), ticks, tickMs} | behind: true (dash termina ATRÁS do alvo) | guaranteedCrit: true
 *  stealth no buff: monstros perdem o alvo; quebra ao atacar; nextMul multiplica o primeiro golpe
 *  buff em 'aoe_target' = debuff aplicado nos inimigos atingidos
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
  // ---------- Mago: Arauto do Eclipse ----------
  m_basic: {
    id: 'm_basic', slot: 0, name: 'Centelha', icon: 'sk_m_basic', type: 'ranged',
    desc: 'Dispara uma centelha de ouro-velho no alvo.',
    range: 15, cd: 1500, mp: 0, windup: 300, projMs: 320, power: 1.0, kind: 'magic', anim: 'cast_bolt',
  },
  blood_lance: {
    id: 'blood_lance', slot: 1, name: 'Lança de Sangue', icon: 'sk_blood_lance', type: 'ranged',
    desc: 'Uma lança carmesim que perfura o alvo.',
    range: 16, cd: 4000, mp: 10, windup: 450, projMs: 260, power: 2.3, kind: 'magic', anim: 'cast_big',
  },
  veil_step: {
    id: 'veil_step', slot: 2, name: 'Passo do Véu', icon: 'sk_veil_step', type: 'blink',
    desc: 'Atravessa o véu e reaparece alguns passos adiante.',
    range: 0, dist: 9, cd: 9000, mp: 12, windup: 120, power: 0, anim: 'blink',
  },
  thorn_crown: {
    id: 'thorn_crown', slot: 3, name: 'Coroa de Espinhos', icon: 'sk_thorn_crown', type: 'aoe_target',
    desc: 'Espinhos dourados irrompem sob o alvo, ferindo e retardando tudo em volta.',
    range: 15, radius: 5, cd: 11000, mp: 22, windup: 600, power: 1.6, kind: 'magic', buff: { id: 'slow', ms: 3000, speedMul: 0.5 }, anim: 'nova',
  },
  gilded_veil: {
    id: 'gilded_veil', slot: 4, name: 'Véu Dourado', icon: 'sk_gilded_veil', type: 'buff',
    desc: 'Um véu de ouro absorve dano igual a 40% da sua vida por 8s.',
    range: 0, radius: 0, cd: 22000, mp: 18, windup: 200, power: 0,
    buff: { id: 'gilded_veil', ms: 8000, shield: 0.4 }, anim: 'ward',
  },
  eclipse: {
    id: 'eclipse', slot: 5, name: 'Eclipse', icon: 'sk_eclipse', type: 'aoe_target',
    desc: 'Invoca o sol negro sobre o alvo: três pulsos devastadores que retardam tudo numa grande área.',
    range: 16, radius: 7, cd: 28000, mp: 40, windup: 1100, power: 1.8, ticks: 3, tickMs: 500, kind: 'magic', buff: { id: 'slow', ms: 1200, speedMul: 0.5 }, anim: 'channel',
  },
  // ---------- Assassino: Lâmina do Silêncio ----------
  a_basic: {
    id: 'a_basic', slot: 0, name: 'Estocada', icon: 'sk_a_basic', type: 'melee',
    desc: 'Golpes rápidos com as adagas.',
    range: 2.3, cd: 800, mp: 0, windup: 160, power: 0.68, anim: 'stab1',
  },
  twin_fang: {
    id: 'twin_fang', slot: 1, name: 'Presas Gêmeas', icon: 'sk_twin_fang', type: 'multi',
    desc: 'Dois cortes cruzados que deixam o alvo sangrando.',
    range: 2.6, cd: 4000, mp: 8, windup: 180, power: 0.9, hits: 2, tickMs: 180, bleed: { dmg: 0.25, ticks: 4, tickMs: 1000 }, anim: 'twin',
  },
  shadowstep: {
    id: 'shadowstep', slot: 2, name: 'Passo Sombrio', icon: 'sk_shadowstep', type: 'dash',
    desc: 'Some e ressurge às costas do alvo com um golpe crítico garantido.',
    range: 14, minRange: 0, cd: 9000, mp: 12, windup: 200, power: 1.4, behind: true, guaranteedCrit: true, anim: 'shadowstep',
  },
  knife_fan: {
    id: 'knife_fan', slot: 3, name: 'Leque de Lâminas', icon: 'sk_knife_fan', type: 'cone',
    desc: 'Arremessa um leque de lâminas que atinge todos à frente.',
    range: 9, arc: 80, cd: 10000, mp: 18, windup: 250, power: 1.3, anim: 'throw',
  },
  vanish: {
    id: 'vanish', slot: 4, name: 'Sumir', icon: 'sk_vanish', type: 'buff',
    desc: 'Desaparece por 5s: inimigos esquecem você, você corre mais e o próximo golpe causa 250%.',
    range: 0, radius: 0, cd: 24000, mp: 15, windup: 100, power: 0,
    buff: { id: 'stealth', ms: 5000, speedMul: 1.3, stealth: true, nextMul: 2.5 }, anim: 'vanish',
  },
  thousand_cuts: {
    id: 'thousand_cuts', slot: 5, name: 'Mil Cortes', icon: 'sk_thousand_cuts', type: 'multi',
    desc: 'Uma rajada de seis cortes num piscar de olhos; o último rasga fundo.',
    range: 2.8, cd: 22000, mp: 32, windup: 200, power: 0.75, hits: 6, tickMs: 130, finisher: 2.2, anim: 'flurry',
  },
};

export const CLASSES = {
  knight: {
    id: 'knight',
    name: 'Cavaleiro Oco',
    desc: 'Guerreiro juramentado à Chama. Resistente, brutal no corpo a corpo.',
    skills: ['basic', 'cleave', 'charge', 'whirl', 'warcry', 'execute'], // índice = slot
    unlock: [1, 1, 2, 3, 5, 7], // nível em que cada slot é liberado
    base: { hp: 120, mp: 50, atk: 12, def: 6, crit: 0.08, speed: 6.2 },
    perLevel: { hp: 22, mp: 6, atk: 3, def: 1.5 },
    startGear: { weapon: 'sword_rusty', helm: null, chest: 'chest_cloth' },
  },
  mage: {
    id: 'mage',
    name: 'Arauto do Eclipse',
    desc: 'Conjurador que bebe do sol negro. Frágil, devastador à distância.',
    skills: ['m_basic', 'blood_lance', 'veil_step', 'thorn_crown', 'gilded_veil', 'eclipse'],
    unlock: [1, 1, 2, 3, 5, 7],
    base: { hp: 80, mp: 90, atk: 14, def: 3, crit: 0.08, speed: 6.0 },
    perLevel: { hp: 13, mp: 11, atk: 3.4, def: 0.8 },
    startGear: { weapon: 'staff_ash', helm: null, chest: 'robe_novice' },
  },
  assassin: {
    id: 'assassin',
    name: 'Lâmina do Silêncio',
    desc: 'Matador velado que ataca pelas costas. Rápido, letal, pouco resistente.',
    skills: ['a_basic', 'twin_fang', 'shadowstep', 'knife_fan', 'vanish', 'thousand_cuts'],
    unlock: [1, 1, 2, 3, 5, 7],
    base: { hp: 100, mp: 60, atk: 11, def: 4, crit: 0.18, speed: 6.8 },
    perLevel: { hp: 18, mp: 7, atk: 2.8, def: 1.1 },
    startGear: { weapon: 'dagger_rust', helm: null, chest: 'garb_rags' },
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
  slow: { id: 'slow', name: 'Lentidão', icon: 'bf_slow', good: false },
  bleed: { id: 'bleed', name: 'Sangramento', icon: 'bf_bleed', good: false },
  gilded_veil: { id: 'gilded_veil', name: 'Véu Dourado', icon: 'sk_gilded_veil', good: true },
  stealth: { id: 'stealth', name: 'Oculto', icon: 'sk_vanish', good: true },
};
