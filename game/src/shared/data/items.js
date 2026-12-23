// Itens. ids são contrato. `visual` = nome da malha de equipamento em hero.glb (ver docs/ART.md).
// `icon` = id de ícone desenhado pela UI.

export const RARITY = {
  common: { id: 'common', name: 'Comum', color: '#a89d8a' },
  uncommon: { id: 'uncommon', name: 'Incomum', color: '#d8c48e' },
  rare: { id: 'rare', name: 'Raro', color: '#f0b030' },
  epic: { id: 'epic', name: 'Épico', color: '#e6384a' },
  legendary: { id: 'legendary', name: 'Lendário', color: '#fff4d6' },
};

/**
 * Item: id, name, desc, type:'weapon'|'helm'|'chest'|'potion'|'material', rarity, icon, price (compra; venda = 25%)
 *  equipáveis: slot ('weapon'|'helm'|'chest'), cls (classe que pode usar), tier (1..5), visual, level (mín.), stats:{atk,def,hp,mp,crit}
 *  poções: heal / mana (valor), cd (ms, recarga compartilhada de poções)
 *  stack: tamanho máx. da pilha (1 para equipamentos)
 */
export const ITEMS = {
  // --- Cavaleiro Oco ---
  sword_rusty: { id: 'sword_rusty', name: 'Espada Lascada', type: 'weapon', slot: 'weapon', cls: 'knight', tier: 1, visual: 'sword_rusty', rarity: 'common', icon: 'it_sword', level: 1, price: 10, stack: 1, stats: { atk: 3 }, desc: 'Já viu dias melhores. E noites piores.' },
  sword_iron: { id: 'sword_iron', name: 'Espada do Vigia', type: 'weapon', slot: 'weapon', cls: 'knight', tier: 2, visual: 'sword_iron', rarity: 'uncommon', icon: 'it_sword', level: 2, price: 90, stack: 1, stats: { atk: 8 }, desc: 'Aço negro com fio de ouro velho.' },
  sword_knight: { id: 'sword_knight', name: 'Lâmina do Juramento', type: 'weapon', slot: 'weapon', cls: 'knight', tier: 3, visual: 'sword_knight', rarity: 'rare', icon: 'it_sword', level: 4, price: 380, stack: 1, stats: { atk: 15, hp: 20 }, desc: 'Cada cavaleiro grava nela o próprio voto.' },
  greatsword_ember: { id: 'greatsword_ember', name: 'Montante do Sol Negro', type: 'weapon', slot: 'weapon', cls: 'knight', tier: 4, visual: 'greatsword_ember', rarity: 'epic', icon: 'it_greatsword', level: 7, price: 1200, stack: 1, stats: { atk: 26, crit: 0.06 }, desc: 'Um veio de sangue corre pela lâmina.' },
  blade_morvak: { id: 'blade_morvak', name: 'Cinzalâmina, Fim do Colosso', type: 'weapon', slot: 'weapon', cls: 'knight', tier: 5, visual: 'blade_morvak', rarity: 'legendary', icon: 'it_greatsword', level: 8, price: 3000, stack: 1, stats: { atk: 34, crit: 0.1, hp: 60 }, desc: 'Forjada do coração oco de Morvak.' },
  helm_leather: { id: 'helm_leather', name: 'Capuz do Penitente', type: 'helm', slot: 'helm', cls: 'knight', tier: 1, visual: 'helm_leather', rarity: 'common', icon: 'it_hood', level: 1, price: 40, stack: 1, stats: { def: 2, hp: 10 }, desc: 'Esconde o rosto e o medo.' },
  helm_iron: { id: 'helm_iron', name: 'Elmo Sem Rosto', type: 'helm', slot: 'helm', cls: 'knight', tier: 2, visual: 'helm_iron', rarity: 'uncommon', icon: 'it_helm', level: 3, price: 150, stack: 1, stats: { def: 5, hp: 25 }, desc: 'Liso como um espelho escuro.' },
  helm_knight: { id: 'helm_knight', name: 'Coroa do Vigia', type: 'helm', slot: 'helm', cls: 'knight', tier: 3, visual: 'helm_knight', rarity: 'epic', icon: 'it_helm', level: 6, price: 800, stack: 1, stats: { def: 9, hp: 60, crit: 0.03 }, desc: 'Um halo de lâminas douradas.' },
  chest_cloth: { id: 'chest_cloth', name: 'Hábito de Recruta', type: 'chest', slot: 'chest', cls: 'knight', tier: 1, visual: 'chest_cloth', rarity: 'common', icon: 'it_tunic', level: 1, price: 8, stack: 1, stats: { def: 1 }, desc: 'Pano negro com o selo da Chama.' },
  chest_iron: { id: 'chest_iron', name: 'Cota Enegrecida', type: 'chest', slot: 'chest', cls: 'knight', tier: 2, visual: 'chest_iron', rarity: 'uncommon', icon: 'it_armor', level: 3, price: 240, stack: 1, stats: { def: 9, hp: 40 }, desc: 'Pesa nos ombros, alivia nas costelas.' },
  chest_knight: { id: 'chest_knight', name: 'Armadura do Juramento', type: 'chest', slot: 'chest', cls: 'knight', tier: 3, visual: 'chest_knight', rarity: 'epic', icon: 'it_armor', level: 6, price: 1100, stack: 1, stats: { def: 15, hp: 90 }, desc: 'Aço negro, filigrana de ouro, forro de sangue.' },
  // --- Arauto do Eclipse ---
  staff_ash: { id: 'staff_ash', name: 'Cajado de Cinza', type: 'weapon', slot: 'weapon', cls: 'mage', tier: 1, visual: 'staff_ash', rarity: 'common', icon: 'it_staff', level: 1, price: 10, stack: 1, stats: { atk: 3 }, desc: 'Um galho queimado que ainda sussurra.' },
  staff_bone: { id: 'staff_bone', name: 'Cajado de Falanges', type: 'weapon', slot: 'weapon', cls: 'mage', tier: 2, visual: 'staff_bone', rarity: 'uncommon', icon: 'it_staff', level: 2, price: 90, stack: 1, stats: { atk: 8, mp: 10 }, desc: 'Dedos entrelaçados em prece.' },
  staff_gold: { id: 'staff_gold', name: 'Cetro do Vidente', type: 'weapon', slot: 'weapon', cls: 'mage', tier: 3, visual: 'staff_gold', rarity: 'rare', icon: 'it_staff', level: 4, price: 380, stack: 1, stats: { atk: 15, mp: 25 }, desc: 'O olho na ponta nunca pisca.' },
  staff_eye: { id: 'staff_eye', name: 'Báculo do Sol Negro', type: 'weapon', slot: 'weapon', cls: 'mage', tier: 4, visual: 'staff_eye', rarity: 'epic', icon: 'it_staff', level: 7, price: 1200, stack: 1, stats: { atk: 27, crit: 0.05, mp: 30 }, desc: 'Um eclipse preso num aro de ouro.' },
  staff_morvak: { id: 'staff_morvak', name: 'Coração-Cetro de Morvak', type: 'weapon', slot: 'weapon', cls: 'mage', tier: 5, visual: 'staff_morvak', rarity: 'legendary', icon: 'it_staff', level: 8, price: 3000, stack: 1, stats: { atk: 36, crit: 0.08, mp: 60 }, desc: 'Ainda bate. Devagar.' },
  hood_cloth: { id: 'hood_cloth', name: 'Capuz do Noviço', type: 'helm', slot: 'helm', cls: 'mage', tier: 1, visual: 'hood_cloth', rarity: 'common', icon: 'it_hood', level: 1, price: 40, stack: 1, stats: { def: 1, mp: 10 }, desc: 'Sombra suficiente para não ver demais.' },
  circlet_thorn: { id: 'circlet_thorn', name: 'Diadema de Espinhos', type: 'helm', slot: 'helm', cls: 'mage', tier: 2, visual: 'circlet_thorn', rarity: 'uncommon', icon: 'it_circlet', level: 3, price: 150, stack: 1, stats: { def: 3, mp: 20, hp: 10 }, desc: 'Dói pensar. Literalmente.' },
  crown_halo: { id: 'crown_halo', name: 'Auréola Partida', type: 'helm', slot: 'helm', cls: 'mage', tier: 3, visual: 'crown_halo', rarity: 'epic', icon: 'it_circlet', level: 6, price: 800, stack: 1, stats: { def: 5, mp: 40, crit: 0.04 }, desc: 'Um halo dourado rachado ao meio.' },
  robe_novice: { id: 'robe_novice', name: 'Manto do Noviço', type: 'chest', slot: 'chest', cls: 'mage', tier: 1, visual: 'robe_novice', rarity: 'common', icon: 'it_robe', level: 1, price: 8, stack: 1, stats: { def: 1 }, desc: 'Negro, simples, um pouco chamuscado.' },
  robe_cult: { id: 'robe_cult', name: 'Vestes do Vidente', type: 'chest', slot: 'chest', cls: 'mage', tier: 2, visual: 'robe_cult', rarity: 'uncommon', icon: 'it_robe', level: 3, price: 240, stack: 1, stats: { def: 5, hp: 25, mp: 20 }, desc: 'Bordadas com olhos que seguem você.' },
  robe_gold: { id: 'robe_gold', name: 'Paramento do Eclipse', type: 'chest', slot: 'chest', cls: 'mage', tier: 3, visual: 'robe_gold', rarity: 'epic', icon: 'it_robe', level: 6, price: 1100, stack: 1, stats: { def: 9, hp: 55, mp: 45 }, desc: 'Ouro e sangue sobre o vazio.' },
  // --- Lâmina do Silêncio ---
  dagger_rust: { id: 'dagger_rust', name: 'Adagas Cegas', type: 'weapon', slot: 'weapon', cls: 'assassin', tier: 1, visual: 'dagger_rust', rarity: 'common', icon: 'it_dagger', level: 1, price: 10, stack: 1, stats: { atk: 3 }, desc: 'Cortam mais por insistência que por fio.' },
  dagger_iron: { id: 'dagger_iron', name: 'Adagas do Velório', type: 'weapon', slot: 'weapon', cls: 'assassin', tier: 2, visual: 'dagger_iron', rarity: 'uncommon', icon: 'it_dagger', level: 2, price: 90, stack: 1, stats: { atk: 7, crit: 0.02 }, desc: 'Finas, negras, silenciosas.' },
  dagger_fang: { id: 'dagger_fang', name: 'Presas Douradas', type: 'weapon', slot: 'weapon', cls: 'assassin', tier: 3, visual: 'dagger_fang', rarity: 'rare', icon: 'it_dagger', level: 4, price: 380, stack: 1, stats: { atk: 13, crit: 0.04 }, desc: 'Arrancadas de algo que sorria demais.' },
  dagger_gold: { id: 'dagger_gold', name: 'Gêmeas do Eclipse', type: 'weapon', slot: 'weapon', cls: 'assassin', tier: 4, visual: 'dagger_gold', rarity: 'epic', icon: 'it_dagger', level: 7, price: 1200, stack: 1, stats: { atk: 23, crit: 0.08 }, desc: 'Uma bebe luz. A outra, sangue.' },
  dagger_morvak: { id: 'dagger_morvak', name: 'Espinhos do Colosso', type: 'weapon', slot: 'weapon', cls: 'assassin', tier: 5, visual: 'dagger_morvak', rarity: 'legendary', icon: 'it_dagger', level: 8, price: 3000, stack: 1, stats: { atk: 30, crit: 0.14, hp: 40 }, desc: 'Lascas do trono de Morvak.' },
  mask_cloth: { id: 'mask_cloth', name: 'Véu de Luto', type: 'helm', slot: 'helm', cls: 'assassin', tier: 1, visual: 'mask_cloth', rarity: 'common', icon: 'it_mask', level: 1, price: 40, stack: 1, stats: { def: 1, hp: 10 }, desc: 'Ninguém pergunta quem morreu.' },
  mask_porcelain: { id: 'mask_porcelain', name: 'Máscara de Porcelana', type: 'helm', slot: 'helm', cls: 'assassin', tier: 2, visual: 'mask_porcelain', rarity: 'uncommon', icon: 'it_mask', level: 3, price: 150, stack: 1, stats: { def: 4, hp: 20, crit: 0.02 }, desc: 'Um rosto calmo, rachado, sem olhos.' },
  mask_gold: { id: 'mask_gold', name: 'Rosto Dourado', type: 'helm', slot: 'helm', cls: 'assassin', tier: 3, visual: 'mask_gold', rarity: 'epic', icon: 'it_mask', level: 6, price: 800, stack: 1, stats: { def: 7, hp: 45, crit: 0.06 }, desc: 'Chora uma lágrima de sangue.' },
  garb_rags: { id: 'garb_rags', name: 'Trapos do Velório', type: 'chest', slot: 'chest', cls: 'assassin', tier: 1, visual: 'garb_rags', rarity: 'common', icon: 'it_tunic', level: 1, price: 8, stack: 1, stats: { def: 1 }, desc: 'Faixas negras e poeira de túmulo.' },
  garb_leather: { id: 'garb_leather', name: 'Couro do Silêncio', type: 'chest', slot: 'chest', cls: 'assassin', tier: 2, visual: 'garb_leather', rarity: 'uncommon', icon: 'it_armor', level: 3, price: 240, stack: 1, stats: { def: 7, hp: 30 }, desc: 'Não range. Nunca.' },
  garb_shadow: { id: 'garb_shadow', name: 'Manto da Última Hora', type: 'chest', slot: 'chest', cls: 'assassin', tier: 3, visual: 'garb_shadow', rarity: 'epic', icon: 'it_armor', level: 6, price: 1100, stack: 1, stats: { def: 12, hp: 70, crit: 0.03 }, desc: 'Fivelas de ouro, forro carmesim.' },
  // --- poções ---
  potion_hp_s: { id: 'potion_hp_s', name: 'Poção de Vida Menor', type: 'potion', rarity: 'common', icon: 'it_potion_red', price: 15, stack: 20, heal: 60, cd: 8000, desc: 'Restaura 60 de vida.' },
  potion_hp_m: { id: 'potion_hp_m', name: 'Poção de Vida', type: 'potion', rarity: 'uncommon', icon: 'it_potion_red', price: 45, stack: 20, heal: 160, cd: 8000, desc: 'Restaura 160 de vida.' },
  potion_mp_s: { id: 'potion_mp_s', name: 'Poção de Vigor', type: 'potion', rarity: 'common', icon: 'it_potion_blue', price: 18, stack: 20, mana: 40, cd: 8000, desc: 'Restaura 40 de vigor.' },
  // --- materiais ---
  wolf_pelt: { id: 'wolf_pelt', name: 'Couro Pálido', type: 'material', rarity: 'common', icon: 'it_pelt', price: 12, stack: 50, desc: 'Frio como quem o usava.' },
  spider_silk: { id: 'spider_silk', name: 'Fio de Unha', type: 'material', rarity: 'common', icon: 'it_silk', price: 16, stack: 50, desc: 'Tecido por dedos que não descansam.' },
  bone_shard: { id: 'bone_shard', name: 'Lasca Dourada', type: 'material', rarity: 'common', icon: 'it_bone', price: 20, stack: 50, desc: 'Pedaço de armadura sem dono.' },
  wisp_essence: { id: 'wisp_essence', name: 'Lágrima do Olho', type: 'material', rarity: 'uncommon', icon: 'it_essence', price: 36, stack: 50, desc: 'Vermelha, morna, e ainda olhando.' },
  rotten_bark: { id: 'rotten_bark', name: 'Dedo do Suplicante', type: 'material', rarity: 'uncommon', icon: 'it_bark', price: 60, stack: 50, desc: 'Ainda tenta se juntar em prece.' },
  morvak_heart: { id: 'morvak_heart', name: 'Coração Oco de Morvak', type: 'material', rarity: 'legendary', icon: 'it_heart', price: 500, stack: 5, desc: 'Bate devagar, sem sangue algum.' },
};

export const SELL_RATIO = 0.25;

/**
 * Referência de equipamento por classe: '@weapon2' = arma de tier 2 da classe do jogador.
 * Usada em drops de monstros, recompensas de missão e lojas. Qualquer outra string é um id de item direto.
 * @returns {string|null} id do item resolvido (ou null se a classe não tem aquele tier)
 */
export function resolveItem(ref, cls) {
  if (typeof ref !== 'string' || ref[0] !== '@') return ITEMS[ref] ? ref : null;
  const m = /^@(weapon|helm|chest)(\d)$/.exec(ref); if (!m) return null;
  const tier = Number(m[2]);
  for (const it of Object.values(ITEMS)) if (it.slot === m[1] && it.cls === cls && it.tier === tier) return it.id;
  return null;
}
/** O jogador da classe `cls` pode equipar o item? */
export function canEquip(item, cls) { return !!item && !!item.slot && (!item.cls || item.cls === cls); }
