// NPCs. ids são contrato. `cls` (opcional) = classe cujo conjunto de animações/postura o NPC usa.
// `look` segue o tipo Look do protocolo (o cliente monta o humanoide com hero.glb).

export const NPCS = {
  ysolde: {
    id: 'ysolde', name: 'Capitã Ysolde', title: 'Comandante da Vigília',
    look: { skin: 1, hair: 5, hairStyle: 2, primary: 0, secondary: 7, gear: { weapon: 'sword_knight', helm: null, chest: 'chest_knight' } },
    greet: 'A névoa engoliu mais uma patrulha. Se veio jurar à Chama, prove com aço.',
    quests: ['q_lobos', 'q_ossos', 'q_ent', 'q_morvak'],
  },
  brann: {
    id: 'brann', name: 'Brann Mão-de-Brasa', title: 'Ferreiro',
    look: { skin: 2, hair: 2, hairStyle: 1, primary: 4, secondary: 8, gear: { weapon: null, helm: null, chest: 'chest_iron' } },
    greet: 'Ferro bom não reclama do martelo. Do que precisa?',
    shop: ['@weapon2', '@weapon3', '@helm1', '@helm2', '@chest2'], // '@...' = equipamento da classe do jogador (resolveItem)
    quests: ['q_peles'],
  },
  mirela: {
    id: 'mirela', name: 'Mirela Vesper', title: 'Alquimista',
    look: { skin: 4, hair: 7, hairStyle: 3, primary: 3, secondary: 6, gear: { weapon: 'staff_gold', helm: 'circlet_thorn', chest: 'robe_cult' } },
    greet: 'Cuidado onde pisa, metade desses frascos morde. A outra metade cura.',
    shop: ['potion_hp_s', 'potion_hp_m', 'potion_mp_s'],
    quests: ['q_essencia'],
  },
  corvo: {
    id: 'corvo', name: 'Velho Corvo', title: 'Guardião das Histórias',
    look: { skin: 5, hair: 4, hairStyle: 1, primary: 8, secondary: 5, gear: { weapon: 'staff_ash', helm: 'hood_cloth', chest: 'robe_novice' } },
    greet: 'Antes do eclipse havia um guardião no bosque. Hoje só resta o buraco onde ficava o rosto dele.',
    lore: [
      'Cinzalva foi erguida em volta da última chama que o sol negro não conseguiu apagar.',
      'Morvak era o guardião do bosque. Quando arrancaram o rosto dele, o corpo continuou andando.',
      'O olho no céu não é a lua. A lua nunca olhou de volta.',
    ],
    quests: [],
  },
  guarda_a: {
    id: 'guarda_a', name: 'Vigia do Portão', title: '',
    look: { skin: 0, hair: 0, hairStyle: 0, primary: 5, secondary: 7, gear: { weapon: 'sword_iron', helm: 'helm_iron', chest: 'chest_iron' } },
    greet: 'O bosque fica ao norte. Volte antes de a névoa fechar.',
    quests: [],
  },
  guarda_b: {
    id: 'guarda_b', name: 'Vigia do Portão', title: '',
    look: { skin: 3, hair: 0, hairStyle: 0, primary: 5, secondary: 7, gear: { weapon: 'sword_iron', helm: 'helm_iron', chest: 'chest_iron' } },
    greet: 'Ouviu os uivos ontem? Estão chegando mais perto.',
    quests: [],
  },
  lin: {
    id: 'lin', name: 'Batedora Lin', title: 'Olhos da Vigília',
    look: { skin: 1, hair: 0, hairStyle: 3, primary: 2, secondary: 5, gear: { weapon: 'dagger_iron', helm: 'mask_porcelain', chest: 'garb_leather' } },
    greet: 'Fale baixo. O bosque escuta — e responde.',
    shop: ['potion_hp_s', 'potion_mp_s'],
    quests: ['q_teias'],
  },
};
