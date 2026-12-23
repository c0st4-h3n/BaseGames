// NPCs. ids são contrato. `look` segue o tipo Look do protocolo (o cliente monta o humanoide com hero.glb).

export const NPCS = {
  ysolde: {
    id: 'ysolde', name: 'Capitã Ysolde', title: 'Comandante da Vigília',
    look: { skin: 1, hair: 5, hairStyle: 2, primary: 0, secondary: 7, gear: { weapon: 'sword_knight', helm: null, chest: 'chest_knight' } },
    greet: 'A névoa engoliu mais uma patrulha. Se veio jurar à Chama, prove com aço.',
    quests: ['q_lobos', 'q_ossos', 'q_ent', 'q_morvak'],
  },
  brann: {
    id: 'brann', name: 'Brann Mão-de-Brasa', title: 'Ferreiro',
    look: { skin: 2, hair: 2, hairStyle: 1, primary: 4, secondary: 8, gear: { weapon: null, helm: null, chest: 'chest_leather' } },
    greet: 'Ferro bom não reclama do martelo. Do que precisa?',
    shop: ['sword_iron', 'axe_bone', 'sword_knight', 'helm_leather', 'helm_iron', 'chest_leather', 'chest_iron'],
    quests: ['q_peles'],
  },
  mirela: {
    id: 'mirela', name: 'Mirela Vesper', title: 'Alquimista',
    look: { skin: 4, hair: 7, hairStyle: 3, primary: 3, secondary: 6, gear: { weapon: null, helm: null, chest: 'chest_cloth' } },
    greet: 'Cuidado onde pisa, metade desses frascos morde. A outra metade cura.',
    shop: ['potion_hp_s', 'potion_hp_m', 'potion_mp_s'],
    quests: ['q_essencia'],
  },
  corvo: {
    id: 'corvo', name: 'Velho Corvo', title: 'Guardião das Histórias',
    look: { skin: 5, hair: 4, hairStyle: 1, primary: 8, secondary: 5, gear: { weapon: null, helm: 'helm_leather', chest: 'chest_cloth' } },
    greet: 'Antes da névoa havia um rei no bosque. Hoje só restam as raízes dele… e a fome.',
    lore: [
      'Cinzalva foi erguida em volta da última chama que a névoa não conseguiu apagar.',
      'Morvak era o guardião do bosque. Quando o coração dele secou, as raízes continuaram andando.',
      'Dizem que os fogos-fátuos são nomes esquecidos procurando quem os pronuncie.',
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
    look: { skin: 1, hair: 0, hairStyle: 3, primary: 2, secondary: 5, gear: { weapon: 'sword_iron', helm: 'helm_leather', chest: 'chest_leather' } },
    greet: 'Fale baixo. O bosque escuta — e responde.',
    shop: ['potion_hp_s', 'potion_mp_s'],
    quests: ['q_teias'],
  },
};
