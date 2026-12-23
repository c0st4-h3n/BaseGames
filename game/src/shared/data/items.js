// Itens. ids são contrato. `visual` = nome da malha de equipamento em hero.glb (ver docs/ART.md).
// `icon` = id de ícone desenhado pela UI.

export const RARITY = {
  common: { id: 'common', name: 'Comum', color: '#b9bcc4' },
  uncommon: { id: 'uncommon', name: 'Incomum', color: '#5fd37a' },
  rare: { id: 'rare', name: 'Raro', color: '#4aa3ff' },
  epic: { id: 'epic', name: 'Épico', color: '#b667ff' },
  legendary: { id: 'legendary', name: 'Lendário', color: '#ffb23e' },
};

/**
 * Item: id, name, desc, type:'weapon'|'helm'|'chest'|'potion'|'material', rarity, icon, price (compra; venda = 25%)
 *  equipáveis: slot, visual, level (mín.), stats:{atk,def,hp,mp,crit}
 *  poções: heal / mana (valor), cd (ms, recarga compartilhada de poções)
 *  stack: tamanho máx. da pilha (1 para equipamentos)
 */
export const ITEMS = {
  // --- armas ---
  sword_rusty: { id: 'sword_rusty', name: 'Espada Enferrujada', type: 'weapon', slot: 'weapon', visual: 'sword_rusty', rarity: 'common', icon: 'it_sword', level: 1, price: 10, stack: 1, stats: { atk: 3 }, desc: 'Já viu dias melhores. E batalhas piores.' },
  sword_iron: { id: 'sword_iron', name: 'Espada de Ferro', type: 'weapon', slot: 'weapon', visual: 'sword_iron', rarity: 'uncommon', icon: 'it_sword', level: 2, price: 90, stack: 1, stats: { atk: 8 }, desc: 'Forjada no Bastião. Confiável.' },
  axe_bone: { id: 'axe_bone', name: 'Machado de Ossos', type: 'weapon', slot: 'weapon', visual: 'axe_bone', rarity: 'rare', icon: 'it_axe', level: 4, price: 260, stack: 1, stats: { atk: 13, crit: 0.05 }, desc: 'Entalhado de algo que não queria morrer.' },
  sword_knight: { id: 'sword_knight', name: 'Lâmina do Juramento', type: 'weapon', slot: 'weapon', visual: 'sword_knight', rarity: 'rare', icon: 'it_sword', level: 5, price: 420, stack: 1, stats: { atk: 17, hp: 20 }, desc: 'Cada cavaleiro grava nela o próprio voto.' },
  greatsword_ember: { id: 'greatsword_ember', name: 'Montante da Brasa Morta', type: 'weapon', slot: 'weapon', visual: 'greatsword_ember', rarity: 'epic', icon: 'it_greatsword', level: 7, price: 1200, stack: 1, stats: { atk: 26, crit: 0.06 }, desc: 'Ainda guarda o calor do coração do Colosso.' },
  blade_morvak: { id: 'blade_morvak', name: 'Cinzalâmina, Fim do Colosso', type: 'weapon', slot: 'weapon', visual: 'blade_morvak', rarity: 'legendary', icon: 'it_greatsword', level: 8, price: 3000, stack: 1, stats: { atk: 34, crit: 0.1, hp: 60 }, desc: 'Forjada do coração oco de Morvak.' },
  // --- elmos ---
  helm_leather: { id: 'helm_leather', name: 'Capuz de Couro', type: 'helm', slot: 'helm', visual: 'helm_leather', rarity: 'common', icon: 'it_hood', level: 1, price: 40, stack: 1, stats: { def: 2, hp: 10 }, desc: 'Esconde o rosto e o medo.' },
  helm_iron: { id: 'helm_iron', name: 'Elmo de Ferro', type: 'helm', slot: 'helm', visual: 'helm_iron', rarity: 'uncommon', icon: 'it_helm', level: 3, price: 150, stack: 1, stats: { def: 5, hp: 25 }, desc: 'Amassado, mas inteiro.' },
  helm_knight: { id: 'helm_knight', name: 'Elmo do Vigia Cinzento', type: 'helm', slot: 'helm', visual: 'helm_knight', rarity: 'epic', icon: 'it_helm', level: 6, price: 800, stack: 1, stats: { def: 9, hp: 60, crit: 0.03 }, desc: 'Os chifres apontam para a Chama.' },
  // --- peitorais ---
  chest_cloth: { id: 'chest_cloth', name: 'Túnica de Recruta', type: 'chest', slot: 'chest', visual: 'chest_cloth', rarity: 'common', icon: 'it_tunic', level: 1, price: 8, stack: 1, stats: { def: 1 }, desc: 'Pano grosso com o brasão do Bastião.' },
  chest_leather: { id: 'chest_leather', name: 'Gibão de Couro', type: 'chest', slot: 'chest', visual: 'chest_leather', rarity: 'common', icon: 'it_armor', level: 1, price: 70, stack: 1, stats: { def: 4, hp: 15 }, desc: 'Leve e resistente.' },
  chest_iron: { id: 'chest_iron', name: 'Cota de Placas', type: 'chest', slot: 'chest', visual: 'chest_iron', rarity: 'uncommon', icon: 'it_armor', level: 3, price: 240, stack: 1, stats: { def: 9, hp: 40 }, desc: 'Pesa nos ombros, alivia nas costelas.' },
  chest_knight: { id: 'chest_knight', name: 'Armadura do Juramento', type: 'chest', slot: 'chest', visual: 'chest_knight', rarity: 'epic', icon: 'it_armor', level: 6, price: 1100, stack: 1, stats: { def: 15, hp: 90 }, desc: 'Aço escurecido pela cinza de cem vigílias.' },
  // --- poções ---
  potion_hp_s: { id: 'potion_hp_s', name: 'Poção de Vida Menor', type: 'potion', rarity: 'common', icon: 'it_potion_red', price: 15, stack: 20, heal: 60, cd: 8000, desc: 'Restaura 60 de vida.' },
  potion_hp_m: { id: 'potion_hp_m', name: 'Poção de Vida', type: 'potion', rarity: 'uncommon', icon: 'it_potion_red', price: 45, stack: 20, heal: 160, cd: 8000, desc: 'Restaura 160 de vida.' },
  potion_mp_s: { id: 'potion_mp_s', name: 'Poção de Vigor', type: 'potion', rarity: 'common', icon: 'it_potion_blue', price: 18, stack: 20, mana: 40, cd: 8000, desc: 'Restaura 40 de vigor.' },
  // --- materiais ---
  wolf_pelt: { id: 'wolf_pelt', name: 'Pele de Lobo', type: 'material', rarity: 'common', icon: 'it_pelt', price: 12, stack: 50, desc: 'Úmida de névoa.' },
  spider_silk: { id: 'spider_silk', name: 'Seda Sombria', type: 'material', rarity: 'common', icon: 'it_silk', price: 16, stack: 50, desc: 'Gruda nos dedos e nos pesadelos.' },
  bone_shard: { id: 'bone_shard', name: 'Lasca de Osso', type: 'material', rarity: 'common', icon: 'it_bone', price: 20, stack: 50, desc: 'Ainda treme de vez em quando.' },
  wisp_essence: { id: 'wisp_essence', name: 'Essência Fátua', type: 'material', rarity: 'uncommon', icon: 'it_essence', price: 36, stack: 50, desc: 'Uma luz fria presa num frasco.' },
  rotten_bark: { id: 'rotten_bark', name: 'Casca Apodrecida', type: 'material', rarity: 'uncommon', icon: 'it_bark', price: 60, stack: 50, desc: 'Cheira a séculos.' },
  morvak_heart: { id: 'morvak_heart', name: 'Coração Oco de Morvak', type: 'material', rarity: 'legendary', icon: 'it_heart', price: 500, stack: 5, desc: 'Bate devagar, sem sangue algum.' },
};

export const SELL_RATIO = 0.25;
