// Missões. ids são contrato.
/**
 * Quest: id, name, giver (npc que entrega), turnin (npc que recebe), level (mín.), requires (id de missão concluída) | null
 *  intro (fala ao oferecer), progress (fala enquanto ativa), outro (fala ao concluir)
 *  objectives: [{type:'kill', monster, count, text} | {type:'collect', item, count, text}]  (itens de 'collect' são consumidos na entrega)
 *  rewards: {xp, gold, items:[{item, qty}]}  (item pode ser '@weapon2' etc.: resolvido pela classe do jogador, ver resolveItem em items.js)
 *  repeatable?: bool
 */
export const QUESTS = {
  q_lobos: {
    id: 'q_lobos', name: 'Ganidos no Escuro', giver: 'ysolde', turnin: 'ysolde', level: 1, requires: null,
    intro: 'Cães sem olhos farejam a estrada do bosque e já levaram dois mensageiros. Atravesse o portão norte e reduza a matilha.',
    progress: 'A matilha ainda uiva. Termine o serviço.',
    outro: 'Bom. A estrada respira de novo. Você tem pulso — pegue isto e fale com a Batedora Lin no acampamento do bosque.',
    objectives: [{ type: 'kill', monster: 'wolf', count: 5, text: 'Cães Sem Olhos abatidos' }],
    rewards: { xp: 90, gold: 25, items: [{ item: 'potion_hp_s', qty: 3 }, { item: '@helm1', qty: 1 }] },
  },
  q_peles: {
    id: 'q_peles', name: 'Couro para a Forja', giver: 'brann', turnin: 'brann', level: 1, requires: null, repeatable: true,
    intro: 'Meus foles estão em frangalhos. Traga o couro pálido daqueles cães e eu pago bem.',
    progress: 'Sem couro, sem fole. Sem fole, sem aço.',
    outro: 'Isso serve. Tome, pelo trabalho.',
    objectives: [{ type: 'collect', item: 'wolf_pelt', count: 4, text: 'Couros Pálidos' }],
    rewards: { xp: 60, gold: 40, items: [] },
  },
  q_teias: {
    id: 'q_teias', name: 'Teias no Caminho', giver: 'lin', turnin: 'lin', level: 2, requires: 'q_lobos',
    intro: 'As Tecelãs fecharam o vale com fios. Elas andam sobre dedos, não olhe muito. Corte caminho e traga amostras — Mirela quer estudar o veneno.',
    progress: 'Ainda vejo teias daqui. Continue.',
    outro: 'Rápido e limpo. O vale está aberto… por enquanto.',
    objectives: [
      { type: 'kill', monster: 'spider', count: 6, text: 'Tecelãs de Dedos abatidas' },
      { type: 'collect', item: 'spider_silk', count: 3, text: 'Fio de Unha' },
    ],
    rewards: { xp: 180, gold: 50, items: [{ item: '@chest2', qty: 1 }, { item: 'potion_hp_s', qty: 2 }] },
  },
  q_ossos: {
    id: 'q_ossos', name: 'Ossos Inquietos', giver: 'ysolde', turnin: 'ysolde', level: 3, requires: 'q_lobos',
    intro: 'As armaduras dos nossos mortos se levantaram sem ninguém dentro. No Cemitério Esquecido elas marcham sem descanso. Desfaça-as.',
    progress: 'Eles foram dos nossos um dia. Não os deixe assim.',
    outro: 'Que a Chama os guarde agora. Você honrou a Vigília.',
    objectives: [{ type: 'kill', monster: 'skeleton', count: 7, text: 'Armaduras Vazias desfeitas' }],
    rewards: { xp: 320, gold: 90, items: [{ item: '@weapon2', qty: 1 }, { item: 'potion_mp_s', qty: 2 }] },
  },
  q_essencia: {
    id: 'q_essencia', name: 'Luzes Traiçoeiras', giver: 'mirela', turnin: 'mirela', level: 4, requires: 'q_teias',
    intro: 'Os Olhos Chorões do Charco derramam uma lágrima que não seca. Com ela posso preparar algo contra o que apodrece o bosque. Traga-me quatro.',
    progress: 'Não sustente o olhar. Só colha.',
    outro: 'Lindas, não? Tristes, também. Fique com estas poções — você vai precisar.',
    objectives: [{ type: 'collect', item: 'wisp_essence', count: 4, text: 'Lágrima do Olho' }],
    rewards: { xp: 420, gold: 120, items: [{ item: 'potion_hp_m', qty: 4 }, { item: 'potion_mp_s', qty: 3 }] },
  },
  q_ent: {
    id: 'q_ent', name: 'A Podridão Anda', giver: 'ysolde', turnin: 'ysolde', level: 5, requires: 'q_ossos',
    intro: 'O Suplicante bloqueia o caminho para o Trono. É feito de mãos em prece, é lento e mata com um golpe só — saia do círculo quando o chão avisar. Derrube-o.',
    progress: 'Ele ainda está de pé. Leve aliados, se achar algum com coragem.',
    outro: 'Então até a prece dele acabou. Resta o pior.',
    objectives: [{ type: 'kill', monster: 'treant', count: 1, text: 'O Suplicante derrubado' }],
    rewards: { xp: 600, gold: 160, items: [{ item: '@helm2', qty: 1 }, { item: 'potion_hp_m', qty: 3 }] },
  },
  q_morvak: {
    id: 'q_morvak', name: 'O Colosso Oco', giver: 'ysolde', turnin: 'ysolde', level: 6, requires: 'q_ent',
    intro: 'Morvak. O guardião sem rosto. No Trono, ao norte, ele espera sob o sol negro. Ninguém vence aquilo sozinho — junte quem puder e traga-me o coração oco.',
    progress: 'Enquanto aquele coração bater, o eclipse não passa.',
    outro: 'Pela Chama… você conseguiu. Brann forjou isto do que restou dele. Cinzalva lembra o seu nome.',
    objectives: [
      { type: 'kill', monster: 'morvak', count: 1, text: 'Morvak derrotado' },
      { type: 'collect', item: 'morvak_heart', count: 1, text: 'Coração Oco de Morvak' },
    ],
    rewards: { xp: 1500, gold: 500, items: [{ item: '@weapon5', qty: 1 }] },
  },
};
