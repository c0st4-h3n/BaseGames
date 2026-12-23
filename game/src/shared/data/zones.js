// Zonas: layout de JOGABILIDADE (spawns, NPCs, portais, áreas). A decoração visual (árvores, prédios)
// fica em shared/data/decor.js e deve respeitar estas posições. ids são contrato.

/**
 * Zone:
 *  id, name, subtitle, size (lado do quadrado; coordenadas em [-size/2, size/2]), safe (sem combate)
 *  bounds: {type:'circle', r} | {type:'rect', hx, hz}  limite caminhável (além do terreno/colisores)
 *  spawn: {x,z,rot} ponto de chegada padrão; shrine: ponto de renascimento (só no hub)
 *  mood: id de clima (céu/névoa/luz/música): 'bastion' | 'forest' | 'boss'
 *  portals: [{id, name, x, z, r, to, tx, tz, trot}]
 *  npcs: [{npc:npcId, x, z, rot}]
 *  spawns: [{id, monster, x, z, r, count}]  grupos de monstros (posição aleatória dentro do raio)
 *  areas: [{id, name, x, z, r, mood?}]  sub-regiões nomeadas (aviso na tela ao entrar; mood troca música/clima)
 *  roads: [[x,z],...] polilinhas das estradas (o terreno deve ser plano e limpo ao longo delas, largura ~5 m)
 */
export const ZONES = {
  bastiao: {
    id: 'bastiao', name: 'Bastião de Cinzalva', subtitle: 'O último fogo aceso', size: 180, safe: true, mood: 'bastion',
    bounds: { type: 'rect', hx: 84, hz: 84 },
    spawn: { x: 0, z: -9, rot: 0 },
    shrine: { x: 0, z: 0, r: 3.2 }, // a Chama Cinzenta, no centro da praça
    // Muralha circular de raio ~46 em volta da praça, com portão ao NORTE (z+) em (0,46). Fora do portão,
    // uma estrada desce até o portal do bosque.
    wall: { r: 46, gate: { x: 0, z: 46, w: 9 } },
    portals: [
      { id: 'to_bosque', name: 'Bosque dos Sussurros', x: 0, z: 74, r: 3.2, to: 'bosque', tx: 0, tz: -156, trot: 0 },
    ],
    npcs: [
      { npc: 'ysolde', x: 7, z: 11, rot: -2.6 },
      { npc: 'brann', x: -24, z: 6, rot: 1.6 },
      { npc: 'mirela', x: 24, z: -4, rot: -1.6 },
      { npc: 'corvo', x: -9, z: -22, rot: 0.4 },
      { npc: 'guarda_a', x: -6.5, z: 43, rot: 3.14 },
      { npc: 'guarda_b', x: 6.5, z: 43, rot: 3.14 },
    ],
    spawns: [
      { id: 'dummies', monster: 'dummy', fixed: [[26, 22], [31, 25], [24, 28]] },
    ],
    areas: [
      { id: 'praca', name: 'Praça da Chama', x: 0, z: 0, r: 16 },
      { id: 'forja', name: 'Forja de Brann', x: -26, z: 6, r: 9 },
      { id: 'botica', name: 'Botica de Mirela', x: 26, z: -4, r: 9 },
      { id: 'patio', name: 'Pátio de Treino', x: 27, z: 25, r: 9 },
    ],
    roads: [
      [[0, -30], [0, 46], [0, 74]],
      [[-24, 6], [0, 6], [24, -4]],
      [[0, 14], [27, 25]],
    ],
  },

  bosque: {
    id: 'bosque', name: 'Bosque dos Sussurros', subtitle: 'Onde o escuro lembra nomes', size: 380, safe: false, mood: 'forest',
    bounds: { type: 'rect', hx: 180, hz: 180 },
    spawn: { x: 0, z: -156, rot: 0 },
    portals: [
      { id: 'to_bastiao', name: 'Bastião de Cinzalva', x: 0, z: -170, r: 3.2, to: 'bastiao', tx: 0, tz: 66, trot: 3.14 },
    ],
    npcs: [
      { npc: 'lin', x: 7, z: -146, rot: -2.4 },
    ],
    spawns: [
      { id: 'wolves_a', monster: 'wolf', x: -38, z: -108, r: 26, count: 6 },
      { id: 'wolves_b', monster: 'wolf', x: 44, z: -92, r: 24, count: 5 },
      { id: 'spiders_a', monster: 'spider', x: -72, z: -30, r: 28, count: 6 },
      { id: 'spiders_b', monster: 'spider', x: 62, z: -18, r: 24, count: 5 },
      { id: 'skel_a', monster: 'skeleton', x: -34, z: 48, r: 28, count: 7 },
      { id: 'skel_b', monster: 'skeleton', x: 52, z: 58, r: 20, count: 4 },
      { id: 'wisps_a', monster: 'wisp', x: 96, z: 104, r: 26, count: 5 },
      { id: 'wisps_b', monster: 'wisp', x: -98, z: 98, r: 24, count: 4 },
      { id: 'treant_a', monster: 'treant', x: -8, z: 96, r: 4, count: 1 },
      { id: 'treant_b', monster: 'treant', x: 112, z: 14, r: 4, count: 1 },
      { id: 'boss', monster: 'morvak', x: 0, z: 150, r: 0, count: 1 },
    ],
    areas: [
      { id: 'acampamento', name: 'Acampamento da Batedora', x: 4, z: -148, r: 16, safe: true },
      { id: 'clareira', name: 'Clareira dos Cães', x: 0, z: -100, r: 55 },
      { id: 'teias', name: 'Vale das Teias', x: -5, z: -24, r: 80 },
      { id: 'cemiterio', name: 'Cemitério Esquecido', x: -34, z: 48, r: 32 },
      { id: 'charco', name: 'Charco das Lágrimas', x: 96, z: 104, r: 32 },
      { id: 'trono', name: 'Trono do Colosso', x: 0, z: 150, r: 28, mood: 'boss' },
    ],
    roads: [
      [[0, -170], [0, -140], [-8, -100], [4, -60], [-6, -20], [-20, 20], [-12, 70], [-8, 96], [0, 124], [0, 150]],
      [[4, -60], [44, -40], [62, -18], [100, 10]],
      [[-20, 20], [-34, 48]],
      [[-12, 70], [50, 60], [96, 104]],
    ],
  },
};

export const START_ZONE = 'bastiao';
