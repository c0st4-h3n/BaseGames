// Monstros. ids são contrato: o modelo é game/assets/models/mob_<model>.glb.
// Balanceamento (hp/atk/xp/drops) pode ser ajustado pela simulação.

/**
 * Monster:
 *  id, name, model, level, hp, atk, def, speed (m/s), xp, gold:[min,max]
 *  aggro (raio de detecção, 0 = passivo), leash (distância máx. do ponto de origem)
 *  attack: {range, cd, windup, kind:'phys'|'magic', ranged?:bool, projMs?, poison?:{dmg,ticks,tickMs}}
 *  scale (escala visual), height (altura aprox. em m, para barra de vida), radius (colisão/seleção)
 *  elite / boss, respawn (ms)
 *  specials: ataques em área telegrafados [{id, cd, shape, r, angle, w, windup, power, range, hpBelow?, summon?}]
 *  drops: [{item, chance, min, max}]  (item pode ser '@weapon2' etc.: resolvido pela classe de quem recebe, ver resolveItem em items.js)
 *  sfx: família de som ('beast'|'bone'|'insect'|'spirit'|'wood'|'giant')
 */
export const MONSTERS = {
  dummy: {
    id: 'dummy', name: 'Efígie de Treino', model: 'dummy', level: 1, hp: 99999, atk: 0, def: 0, speed: 0,
    xp: 0, gold: [0, 0], aggro: 0, leash: 0, attack: null, scale: 1, height: 2.2, radius: 0.7,
    respawn: 3000, drops: [], sfx: 'wood', passive: true, immortal: true,
  },
  wolf: {
    id: 'wolf', name: 'Cão Sem Olhos', model: 'wolf', level: 1, hp: 95, atk: 6, def: 1, speed: 5.5,
    xp: 14, gold: [1, 4], aggro: 9, leash: 28,
    attack: { range: 2.0, cd: 1500, windup: 300, kind: 'phys' },
    scale: 1, height: 1.2, radius: 0.8, respawn: 9000, sfx: 'beast',
    drops: [{ item: 'wolf_pelt', chance: 0.6, min: 1, max: 1 }, { item: 'potion_hp_s', chance: 0.12, min: 1, max: 1 }, { item: '@helm1', chance: 0.04, min: 1, max: 1 }],
  },
  spider: {
    id: 'spider', name: 'Tecelã de Dedos', model: 'spider', level: 2, hp: 150, atk: 11, def: 2, speed: 4.6,
    xp: 20, gold: [2, 5], aggro: 8, leash: 26,
    attack: { range: 2.1, cd: 1700, windup: 320, kind: 'phys', poison: { dmg: 3, ticks: 4, tickMs: 1000 } },
    scale: 1, height: 1.0, radius: 0.9, respawn: 10000, sfx: 'insect',
    drops: [{ item: 'spider_silk', chance: 0.55, min: 1, max: 2 }, { item: 'potion_hp_s', chance: 0.12, min: 1, max: 1 }, { item: '@chest2', chance: 0.04, min: 1, max: 1 }],
  },
  skeleton: {
    id: 'skeleton', name: 'Armadura Vazia', model: 'skeleton', level: 4, hp: 260, atk: 19, def: 4, speed: 4.2,
    xp: 34, gold: [4, 9], aggro: 10, leash: 30,
    attack: { range: 2.4, cd: 1900, windup: 420, kind: 'phys' },
    scale: 1, height: 1.9, radius: 0.6, respawn: 12000, sfx: 'bone',
    drops: [{ item: 'bone_shard', chance: 0.6, min: 1, max: 2 }, { item: '@weapon2', chance: 0.05, min: 1, max: 1 }, { item: '@helm2', chance: 0.04, min: 1, max: 1 }, { item: 'potion_mp_s', chance: 0.1, min: 1, max: 1 }],
  },
  wisp: {
    id: 'wisp', name: 'Olho Chorão', model: 'wisp', level: 5, hp: 230, atk: 20, def: 2, speed: 3.6,
    xp: 42, gold: [5, 11], aggro: 13, leash: 30,
    attack: { range: 11, cd: 2300, windup: 500, kind: 'magic', ranged: true, projMs: 450 },
    scale: 1, height: 1.6, radius: 0.6, respawn: 12000, sfx: 'spirit', floats: true,
    drops: [{ item: 'wisp_essence', chance: 0.55, min: 1, max: 1 }, { item: 'potion_mp_s', chance: 0.15, min: 1, max: 1 }, { item: '@weapon3', chance: 0.04, min: 1, max: 1 }],
  },
  treant: {
    id: 'treant', name: 'O Suplicante', model: 'treant', level: 6, hp: 2600, atk: 34, def: 8, speed: 3.2,
    xp: 160, gold: [20, 40], aggro: 11, leash: 30, elite: true,
    attack: { range: 3.4, cd: 2200, windup: 550, kind: 'phys' },
    specials: [{ id: 'treant_slam', cd: 9000, shape: 'circle', r: 5.5, windup: 1500, power: 3.2, range: 5 }],
    scale: 1, height: 4.0, radius: 1.5, respawn: 45000, sfx: 'wood',
    drops: [{ item: 'rotten_bark', chance: 1, min: 1, max: 2 }, { item: '@chest2', chance: 0.2, min: 1, max: 1 }, { item: '@weapon3', chance: 0.12, min: 1, max: 1 }, { item: 'potion_hp_m', chance: 0.5, min: 1, max: 2 }],
  },
  morvak: {
    id: 'morvak', name: 'Morvak, o Colosso Oco', model: 'morvak', level: 8, hp: 98000, atk: 60, def: 10, speed: 3.6,
    xp: 900, gold: [120, 180], aggro: 16, leash: 34, boss: true,
    attack: { range: 4.6, cd: 2400, windup: 600, kind: 'phys' },
    specials: [
      { id: 'morvak_slam', cd: 11000, shape: 'circle', r: 7.5, windup: 1700, power: 2.4, range: 8 },
      { id: 'morvak_sweep', cd: 8000, shape: 'cone', r: 10, angle: 100, windup: 1300, power: 1.9, range: 9 },
      { id: 'morvak_roots', cd: 16000, shape: 'circle', r: 3.5, windup: 1400, power: 1.6, range: 22, multi: 4 }, // 4 círculos sob alvos aleatórios
      { id: 'morvak_summon', cd: 30000, hpBelow: 0.6, summon: { monster: 'wisp', count: 2 }, windup: 1200 },
      { id: 'morvak_enrage', cd: 999999, hpBelow: 0.3, buff: { id: 'enrage', ms: 600000, atkMul: 1.35, speedMul: 1.2 }, windup: 1500 },
    ],
    scale: 1, height: 6.5, radius: 2.4, respawn: 120000, sfx: 'giant',
    drops: [{ item: 'morvak_heart', chance: 1, min: 1, max: 1 }, { item: '@weapon4', chance: 0.35, min: 1, max: 1 }, { item: '@helm3', chance: 0.3, min: 1, max: 1 }, { item: '@chest3', chance: 0.3, min: 1, max: 1 }, { item: 'potion_hp_m', chance: 1, min: 2, max: 3 }],
  },
};
