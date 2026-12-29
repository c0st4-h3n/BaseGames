/* História: conversas, missões, bilhetes e textos.
   HIST.fala('quem') devolve a função usada em `falar` nos NPCs. Uma linha de conversa pode ser:
     'texto'                      fala do personagem
     '(texto)'                    narração, em itálico, sem voz
     { t, o: [[resposta, () => novas linhas | nada]], f() ao aparecer, g: 'gesto do NPC', e: 'careta' }   a careta das outras linhas vem da lista CARAS
   HIST.treino(passo) devolve { titulo, duque: [falas], texto, objetivo, elogio, deNovo } e vira o próprio texto quando usado como string. */
'use strict';
const HIST = (() => {
  const S = () => J.S, F = () => J.S.flags, liga = (k, v = 1) => { J.S.flags[k] = v; J.salva(); }, toque = () => J.I.toque;
  /* falas curtas em rodízio, uma por conversa */
  const vez = {}, roda = (k, l) => l[(vez[k] = (vez[k] ?? -1) + 1) % l.length];
  /* dá uma lasca de história uma vez só, mesmo que a zona também tente */
  const lascaUma = id => { if (F()['lasca:' + id]) return; liga('lasca:' + id); J.lasca(1); };
  const cobres = n => { J.ganha(n); UI.nota(`${n} cobres`); J.salva(); };
  const pao = (n = 1) => { const a = J.S.paes; J.S.paes = Math.min(J.S.paesMax, a + n); UI.nota(J.S.paes > a ? 'Um pão na sacola' : 'A sacola já está cheia'); J.salva(); };
  /* perguntas: até três por vez; as feitas somem da lista. l = [[pergunta, respostas, efeito]], tchau = [resposta, última fala] */
  const conversa = (chama, l, tchau, mais = 'Mais alguma coisa?') => { const v = l.filter(Boolean); return { t: chama, o: [...v.slice(0, 3).map(q => [q[0], () => { q[2]?.(); const r = typeof q[1] === 'function' ? q[1]() : q[1]; if (depois) return r; const resta = v.filter(x => x !== q); return resta.length ? [...r, conversa(mais, resta, tchau, mais)] : [...r, tchau[1]].filter(Boolean); }]), [tchau[0], () => tchau[1] ? [tchau[1]] : null]] }; };

  /* ------------------------------------------------------------ treino no canil (J.S.flags.treino de 0 a 5) */
  const TREINO = [
    { id: 'andar', titulo: 'Andar', duque: ['Levanta, Cria.', 'Vem até aqui. Devagar, que o chão é velho.'], tecla: 'W A S D andam. O mouse olha.', dedo: 'O polegar esquerdo anda. O direito olha.', objetivo: 'Vá até o duque', elogio: 'Veio. Bom.', deNovo: ['Vem.', 'Mais perto. Eu não mordo.'] },
    { id: 'leve', titulo: 'Golpe leve', duque: ['Aquele ali é de palha. Nunca me fez nada.', 'Cutuca.'], tecla: 'Botão esquerdo do mouse golpeia. Clique seguido emenda os golpes.', dedo: 'O botão do garfo golpeia. Toque seguido emenda os golpes.', objetivo: 'Acerte o espantalho três vezes', elogio: 'Isso. De novo.', deNovo: ['Ele não vai se ofender.', 'O garfo tem ponta. Usa a ponta.'] },
    { id: 'pesado', titulo: 'Golpe pesado', duque: ['Agora com raiva.', 'Não tem? Finge. Eu finjo há anos.'], tecla: 'Segure o botão esquerdo e solte. O golpe pesado quebra guarda, cadeado e porta fraca.', dedo: 'Segure o botão do golpe pesado e solte. Ele quebra guarda, cadeado e porta fraca.', objetivo: 'Dê um golpe pesado no espantalho', elogio: 'Palha até no lustre. Ótimo.', deNovo: ['Segura. Segura. Solta.', 'Pesado, Cria. Você já carregou balde mais bravo.'] },
    { id: 'bloqueio', titulo: 'Bloqueio', duque: ['Agora ele revida. Amarrei areia no braço dele.', 'Põe o cabo na frente. Dói menos no cabo.'], tecla: 'Segure o botão direito do mouse para bloquear. Bloquear gasta fôlego.', dedo: 'Segure o botão do escudo para bloquear. Bloquear gasta fôlego.', objetivo: 'Bloqueie duas pancadas do espantalho', elogio: 'Nem piscou. Quem te ensinou? Ah. Fui eu.', deNovo: ['Mais alto. Protege o que você usa para comer.', 'De novo. Tenho a noite toda.', 'Perdeu para a palha. Isso fica entre nós.'] },
    { id: 'esquiva', titulo: 'Esquiva', duque: ['Nem tudo se segura.', 'Quando o braço comprido cair, você já não está lá.'], tecla: 'Espaço esquiva para o lado em que você anda. No meio da esquiva, nada acerta.', dedo: 'O botão da bota esquiva para o lado em que você anda. No meio da esquiva, nada acerta.', objetivo: 'Esquive de dois golpes do espantalho', elogio: 'Rápido. Eu quase me orgulho.', deNovo: ['Sai da frente, Cria. É só isso.', 'Para o lado. Para trás todo mundo cai.'] },
    { id: 'sabujo', titulo: 'O sabujo', duque: ['Palha não morde. Este morde.', 'É do Barão. Fugiu para cá ontem. Não come desde então.', 'Um de vocês dois janta hoje.'], tecla: 'Q também dá o golpe pesado. R come um pão e fecha feridas.', dedo: 'O botão do pão fecha feridas. Coma longe dos dentes.', objetivo: 'Sobreviva ao sabujo', elogio: 'Quieto agora. Viu como é simples?', deNovo: ['Ele é que devia ter medo.'] }
  ];
  const treino = p => { const q = TREINO[Math.max(0, Math.min(TREINO.length - 1, p | 0))], texto = toque() ? q.dedo : q.tecla; return { ...q, passo: p, texto, falas: q.duque, fala: q.duque.join(' '), toString: () => texto }; };

  /* ------------------------------------------------------------ casas e selos */
  const CASAS = {
    javali: { nome: 'Casa do Javali', terra: 'A Coutada', lema: '“O que corre é meu.”', nobre: 'Barão Teobaldo Varrasco', guardiao: 'Montaria', tirou: 'a carne', texto: 'Cercou a floresta e chamou de coutada. Quem pegou coelho perdeu a mão. Quem pegou javali foi convidado para jantar, uma vez.', selo: { nome: 'Selo do Javali', poder: 'Investida', texto: 'Couro, cera e uma presa de ouro. Ainda está quente. Veste o braço direito como se tivesse sido medido para ele.', uso: 'F: investida. Atravessa inimigos e derruba barricadas.' } },
    sapo: { nome: 'Casa do Sapo', terra: 'O Brejo', lema: '“Tudo escorre para nós.”', nobre: 'Viscondessa Papada', guardiao: 'O Sapo-touro', tirou: 'a água', texto: 'Fechou as fontes e mandou engarrafar a chuva. O casarão afundou de tanto guardar.', selo: { nome: 'Selo do Sapo', texto: 'O prego espera.' } },
    coruja: { nome: 'Casa da Coruja', terra: 'A Torre dos Vitrais', lema: '“Vigiamos por você.”', nobre: 'Conde Estrige', guardiao: 'A Coruja sem Cabeça', tirou: 'a noite e o sono', texto: 'Cobra imposto por hora dormida. Os pobres cochilam em pé, atrás de portas, com recibo.', selo: { nome: 'Selo da Coruja', texto: 'O prego espera.' } },
    lampreia: { nome: 'Casa da Lampreia', terra: 'O Castelo Alagado', lema: '“Dê-nos os pequenos.”', nobre: 'Marquesa de Ventosa', guardiao: 'A Enguia de Malha', tirou: 'os filhos', texto: 'Recruta aos doze anos. Devolve aos treze, em carta. A letra é muito bonita.', selo: { nome: 'Selo da Lampreia', texto: 'O prego espera.' } },
    raspado: { nome: 'O Solar do Escudo Raspado', terra: 'O canil e a casa ao lado', lema: 'Lema raspado junto.', nobre: 'Duque Alarico', guardiao: 'Diz que não tem', tirou: 'nada, segundo ele', texto: 'O único nobre que recusou a Jura. Ele mesmo conta. Raspou o brasão a faca. A madeira por baixo tem quatro riscos fundos que faca nenhuma faz.', selo: null }
  };
  const ZONAS = {
    canil: { nome: 'O Canil do Duque', casa: 'Solar do Escudo Raspado', frase: 'Dez baias. Uma ocupada.' },
    vila: { nome: 'Vila de Poeira', casa: 'Terra de ninguém, com imposto', frase: 'A sopa do dia é a de ontem. A de ontem era água.' },
    coutada: { nome: 'A Coutada', casa: 'Casa do Javali', frase: 'É proibido caçar. É proibido correr. É proibido parecer comestível.' },
    pavilhao: { nome: 'O Pavilhão de Caça', casa: 'Casa do Javali', frase: 'As cabeças nas paredes olham para a porta. Elas também esperavam visita.' }
  };
  const ITENS = {
    forcado: { nome: 'Forcado de Estábulo', texto: 'Garfo de revirar feno. Dois dentes, um torto. Tem marca de mão pequena no cabo. A sua cresceu em cima dela.' },
    pao: { nome: 'Pão', texto: 'Casca dura, miolo teimoso. Fecha feridas, porque dá trabalho morrer mastigando.' },
    oleo: { nome: 'Óleo', texto: 'Alimenta a lanterna e os dentes acesos. Cheira a peixe. Não pergunte qual.' },
    cobre: { nome: 'Cobres', texto: 'Moeda do povo. Tem um buraco no meio, por onde o imposto passou.' },
    lasca: { nome: 'Lasca de brasão', texto: 'Pedaço de escudo nobre. Vibra perto da cera quente. O garfo tem fome disso.' },
    fragmento: { nome: 'Fragmento de lasca', texto: 'Três destes dão uma lasca. O Caranguejo jura que são legítimos. Jura baixo.' }
  };

  /* ------------------------------------------------------------ bilhetes. As zonas usam UI.abre('bilhete', 'id') ou HIST.leBilhete('id') */
  const bilhetes = [
    { id: 'contas', zona: 'canil', titulo: 'Livro de contas do canil', texto: 'Segunda. Piche, três barris. Tochas, doze.\nTerça. Nada a anotar.\nQuarta. Coleira de couro macio, tamanho pequeno. Leite, uma medida.\n\nO resto do mês é só leite.' },
    { id: 'tigela', zona: 'canil', titulo: 'Fundo de uma tigela', texto: 'A tigela é sua. Está escrito CRIA, a faca, em letra bonita.\n\nEmbaixo do nome há outro, raspado. Embaixo do raspado, mais um.\n\nA letra é sempre a mesma.' },
    { id: 'edital', zona: 'vila', titulo: 'Edital da Coutada', texto: 'Por ordem do Barão, fica proibido ao povo:\n· caçar cervo, lebre, perdiz e o que se mexer;\n· colher o que os bichos comeriam;\n· ter cachorro com mais de um palmo;\n· sentir cheiro de assado e comentar.\n\nMulta: a mão. Reincidência: a outra.' },
    { id: 'sopa', zona: 'vila', titulo: 'Sopa de pedra, por Ama Quitéria', texto: 'Uma pedra lisa. Água. Sal, se houver. Não há.\nFerver até a pedra desistir.\n\nSe aparecer carne na panela, agradecer e não perguntar.\n\nServe quatro. Agora serve um. Sobra muita sopa.' },
    { id: 'batedores', zona: 'coutada', titulo: 'Rol dos batedores, outono', texto: 'Convocados: trinta e um.\nDevolvidos: nove.\nDevolvidos inteiros: ver verso.\n\n(O verso está em branco.)\n\nObs.: os sacos na cabeça funcionam. Eles não veem o bicho chegar e trabalham mais contentes.' },
    { id: 'monteiro', zona: 'coutada', titulo: 'Caderno do monteiro', texto: 'Montaria está mal outra vez. Bate a testa nas pedras do círculo e fica tonta, coitada. É a única hora em que dá para chegar perto.\n\nCinco pedras. Já pedi mais.\n\nToda noite ela para diante da sela vazia e espera alguém subir. Ninguém sobe. O dono dela agora anda de quatro.' },
    { id: 'carta', zona: 'coutada', titulo: 'Carta que não foi enviada', texto: 'Meu senhor,\nespero que esteja bem de saúde. Eu fervo com frequência.\n\nOuvi que há luz no canil outra vez. Que a palha foi trocada. Fico contente. Mentira. Não fico.\n\nSe for criança, não ensine a dormir no chão. O chão a gente aprende depois, sem ajuda.\n\nAssino com o nome que o senhor me deu.\n\n(O nome está riscado com tanta força que o papel furou.)' },
    { id: 'vinho', zona: 'pavilhao', titulo: 'Carta do Barão, sem selo', texto: 'Alarico,\ndevolva o meu machado. E pare de contar nos jantares que ficou em casa naquela noite. Eu mesmo servi o seu vinho. Você repetiu.\n\nMeu focinho dói quando chove. O seu não dói? Que sorte. Sempre foi o mais discreto de nós.\n\nT. Varrasco' }
  ];
  for (const b of bilhetes) Object.defineProperty(bilhetes, b.id, { value: b });
  const achou = id => { if (bilhetes[id] && !F()['bilhete:' + id]) liga('bilhete:' + id); return bilhetes[id]; };
  const leBilhete = id => { const b = achou(id); if (b) UI.abre('bilhete', b); return b; };
  const bilhetesLidos = () => bilhetes.filter(b => F()['bilhete:' + b.id]);

  /* ------------------------------------------------------------ objetivo */
  const PORTAS = [['sapo', 'o Casarão da Sede'], ['coruja', 'a Torre da Vigília'], ['lampreia', 'o Castelo da Enchente']], faltam = () => PORTAS.filter(([k]) => !F()['cera:' + k]);
  function objetivo() {
    const f = F(); if (!f.treino_feito) return treino(f.treino ?? 0).objetivo; if (!f.duque_missao) return 'Fale com o duque';
    if (f.selo_entregue) { const l = faltam(); return l.length === 3 ? 'Leve a cera do Javali às outras três portas' : l.length ? 'Leve a cera do Javali a mais ' + (l.length > 1 ? 'duas portas: ' : 'uma porta: ') + l.map(q => q[1]).join(' e ') : 'As três portas já conhecem você. Descanse'; }
    if (f.barao_morto) return 'Leve o selo do Javali ao duque, no canil'; const d = onde();
    if (f.montaria_morta) return d === 'pavilhao' ? 'Mate o Barão Teobaldo Varrasco' : 'Siga a Alameda das Presas até o Pavilhão de Caça';
    if (d === 'coutada') return 'Atravesse a Coutada e derrube Montaria'; return f.falou_dita ? 'Siga a Estrada da Caça até a Coutada' : 'Procure a ferreira Dita, na Vila de Poeira';
  }
  /* em que área o jogador está pisando agora (null no campo aberto) */
  const onde = () => { const p = CARTA.eu(), q = p && MAPA.sitio(p.x, p.z); return q && q.w > .5 ? q.id : null; };
  /* onde fica o objetivo, em coordenadas do mundo, para a carta e a bússola. null = não há para onde apontar */
  function alvo() {
    const f = F(), p = CARTA.eu(); if (!p || !f.treino_feito) return null; const d = onde(), em = (s, x, z) => ({ x: MAPA.SITIOS[s].x + x, z: MAPA.SITIOS[s].z + z }), duque = em('canil', 2.9, -4), sai = q => d === 'canil' ? em('canil', -13.7, -4.7) : q;
    if (!f.duque_missao) return duque; if (f.selo_entregue) { const l = faltam().map(([k]) => MAPA.LUGARES.find(q => q.id === k)).sort((a, b) => Math.hypot(a.x - p.x, a.z - p.z) - Math.hypot(b.x - p.x, b.z - p.z)); return l.length ? sai({ x: l[0].x, z: l[0].z }) : null; }
    if (f.barao_morto) return d === 'pavilhao' ? em('pavilhao', 0, 29) : duque; if (f.montaria_morta) return d === 'pavilhao' ? em('pavilhao', 0, -28.6) : em('pavilhao', 0, 29);
    if (d === 'coutada') return em('coutada', 0, -64); return sai(f.falou_dita ? em('coutada', 20, 93) : em('vila', 14.3, 1.7));
  }
  /* lista do diário: [texto, feito] */
  function tarefas() {
    const f = F(), l = [['Aprender a usar o garfo', f.treino_feito]]; if (!f.treino_feito) return l; l.push(['Derrubar Montaria, a guardiã da Coutada', f.montaria_morta], ['Matar o Barão Teobaldo Varrasco', f.barao_morto]);
    if (f.barao_morto) l.push(['Entregar o selo do Javali ao duque', f.selo_entregue]); if (f.selo_entregue) l.push(['Levar a cera do Javali às outras três portas', !faltam().length]); if (f.missao_jonas || f.jonas_solto) l.push(['Tirar Jonas da gaiola, no canil de caça', f.jonas_solto]); if (f.jonas_solto) l.push(['Falar com Ama Quitéria', f.jonas_entregue]); if (f.chaleira_visto) l.push(['Duelar com o Cavaleiro Chaleira, na ponte', f.chaleira_vencido]); return l;
  }

  /* ------------------------------------------------------------ conversas. Cada uma devolve { l: linhas, fim } */
  const falas = {
    duque(n) {
      const f = F(), vai = ['Vou indo.', roda('dvai', ['Vai. E volta.', 'Não corra. Quem corre avisa.', 'Come antes. Depois, mata.'])];
      if (!f.treino_feito) {
        if (!f.duque_visto && !(f.treino > 0)) return { l: ['Acordou. Bom.', { t: 'Dormiu no seu canto? A palha é nova. Mandei trocar faz um ano.', g: 'luva' }, 'Dez anos de teto e sopa, Cria. E um garfo para revirar o feno.', 'Hoje o garfo vira de lado.', {
          t: 'Tem um homem de palha ali atrás. Comece por ele. Depois eu arranjo outros.', o: [
            ['Sim, senhor.', () => { liga('duque_tom', 'manso'); return ['Rápido. É assim que eu gosto.']; }], ['Por que eu?', () => { liga('duque_tom', 'arisco'); return ['Porque você vem quando eu chamo.', 'É mais raro do que parece.']; }], ['(Ficar em silêncio.)', () => { liga('duque_tom', 'quieto'); return ['Bom. Quem fala muito morde pouco.']; }]]
        }], fim: () => liga('duque_visto') };
        const t = treino(f.treino ?? 0); return { l: [roda('dt' + t.id, [...t.deNovo, t.duque[t.duque.length - 1]])] };
      }
      if (!f.duque_missao) return { l: [f.duque_tom === 'arisco' ? 'Chega de palha. E não me olhe assim. Você foi bem.' : 'Chega de palha. Você foi bem.', 'Escuta. Quatro casas comem o que é do povo. A carne. A água. O sono. Os filhos.', 'Os donos estão virando o bicho do próprio escudo. Ninguém nota diferença à mesa.', { t: 'Você começa pelo Javali. Barão Teobaldo Varrasco. Comeu uma floresta e reclamou do sal.', g: 'escudo' }, 'Passe pela vila. Entre na Coutada. Montaria guarda o caminho. Depois dela, ele.', {
        t: 'Traga o selo. Eu penduro ali, naquele prego.', o: [['E depois?', () => ['Depois tem mais três pregos.']], ['E se eu não voltar?', () => ['Você volta.', 'Sempre voltou.']], ['O que eu ganho?', () => { cobres(20); return ['Comida, teto e um nome. Já te dei os três.', 'Tome vinte cobres. Para a ferreira. Doce estraga os dentes.']; }]]
      }, { t: 'Leve também isto. Lasca de brasão. O Monge da vila amolece o ferro com ela.', f: () => lascaUma('duque') }, { t: 'E isto. A Carta das Terras. Era de um cobrador de talha. Ele não vai mais precisar.', f: () => { liga('carta'); UI.nota(toque() ? 'Toque na bússola para abrir a carta' : 'M abre a Carta das Terras'); } }, {
        t: 'O osso riscado vai junto. Aponta o norte. Era de um primo seu.', o: [['Falta um canto da carta.', () => ['Foi rato.', '(O rato usou faca.)']], ['Que letra bonita.', () => ['Gente caprichosa. Contava tudo duas vezes.', '(É a letra da sua tigela.)']], ['(Guardar a carta.)', () => ['Isso. Dobra com cuidado. Ela já foi muito dobrada.']]]
      }, 'As estradas estão abertas. As portas, não. Comece pelo Javali.'], fim: () => liga('duque_missao') };
      if (f.barao_morto && !f.selo_entregue) return { l: ['Deixa eu ver as mãos.', 'Couro de javali. Serviu. Eu sabia o número.', {
        t: 'Ele disse alguma coisa no fim? Eles sempre dizem.', o: [
          ['Perguntou quem segura a minha coleira.', () => { liga('contou_coleira'); return [{ t: '(O duque dobra um dedo da luva. Depois desdobra.)', g: 'luva' }, 'Moribundo fala de tudo. Um deles me pediu queijo.']; }],
          ['Nada.', () => { liga('mentiu_coleira'); return ['Bom.', 'Você mente mal, Cria. Mas mente olhando para baixo. Isso eu ensinei direito.']; }],
          ['O senhor conhecia bem o Barão?', () => ['De jantar. Ninguém se conhece em jantar.', 'Ele repetia. Eu não.']]]
      }, 'Agora o selo. Na minha mão. Isso.', 'Boa Cria.'], fim: () => { liga('selo_entregue'); final(); } };
      if (f.selo_entregue) return { l: [conversa(roda('dfim', ['Um prego cheio. Três vazios.', 'Descansou? Descanse mais.', 'Fique por perto.']), [['E agora?', ['Sapo. Coruja. Lampreia.', 'A estrada do brejo está debaixo d’água. A da torre, debaixo de guarda. A do castelo, só debaixo.', 'Eu aviso quando abrir. Fica.']], f.contou_coleira && ['O Barão falou de uma coleira.', ['Já falamos disso.', '(Ele sorri. A luva range.)']], ['O porão do solar está trancado.', ['Está.', 'É vinho. Azedou. Eu guardo por apego.']],
        ['Vi as outras portas.', ['Então viu os ninhos. Cada casa pede a cera das outras. Nobre não confia em nobre. É a única coisa sensata que eles fazem.', 'A do Javali ficou no seu braço. Encoste. Elas gostam de ser reconhecidas.', 'Abrir é outra conversa.']],
        S().achados?.sapo && ['A estrada do brejo está seca. Eu fui.', ['(O duque olha para as suas botas.)', 'Andou longe.', 'Eu disse debaixo d’água. Não disse quando.']], S().achados?.cardal ? ['Achei o canto raspado.', ['Achou o quê?', '(Ele continua sorrindo. A luva se fecha devagar.)', 'Ali não tem nada, Cria. Por isso o rato gostou.']] : ['Quem raspou a carta?', ['Rato. Já disse.', 'Eles gostam de couro velho. E de assunto encerrado.']]], ['Vou indo.', 'Não vá longe.'], 'Pergunta.')] };
      if (f.montaria_morta && !f.duque_montaria) return { l: ['Montaria caiu. Deu para ouvir daqui.', { t: 'Ela te estranhou, antes?', o: [['Ela me cheirou e parou.', () => ['…', 'Bicho velho. Cheira tudo antes de morrer.']], ['Não deu tempo.', () => ['Bom. Luta curta, história curta.']], ['Ela estava triste.', () => ['Todos estão. Não atrapalha a mira.']]] }, 'Falta o dono. O Pavilhão fica no fim da mata. Limpe os pés ao entrar. Ele odeia.'], fim: () => liga('duque_montaria') };
      return { l: [conversa(roda('dmeio', ['Ainda aqui, Cria?', 'Esqueceu alguma coisa? A coragem fica no garfo.', 'Voltou cedo. Está inteiro o bastante.']), [
        ['Quem é o Barão?', ['Um porco com talheres.', 'Caçamos juntos uma vez. Ele errou o cervo e acertou o criado. Pediu desculpas ao cavalo.']],
        ['E o brasão do seu escudo?', [{ t: 'Raspei.', g: 'escudo' }, 'Há trinta anos, na Jura, cada casa deu de comer ao próprio bicho. Eu disse não.', 'Sobrou madeira limpa. Durmo muito bem.']],
        ['De onde eu vim?', ['Cardal. Uma vila pequena. Queimou numa terça.', 'Cheguei na quarta. Só uma coisa se mexia, e era você.', 'Não agradeça. Coma.']],
        ['Por que não tira as luvas?', [{ t: 'Mordida antiga.', g: 'luva' }, 'A gente sempre erra a mão com o primeiro.']],
        S().achados?.cardal ? ['Achei o canto raspado.', ['Achou o quê?', '(Ele continua sorrindo. A luva se fecha devagar.)', 'Ali não tem nada, Cria. Por isso o rato gostou.']] : ['Quem raspou a carta?', ['Rato. Já disse.', 'Eles gostam de couro velho. E de assunto encerrado.']]
      ], vai, 'Pergunta.')] };
    },

    dita() {
      const f = F(), forja = () => UI.abre('loja', 'dita'), max = S().forja >= 3;
      if (!f.falou_dita) return { l: ['Se é para ferrar cavalo, não tem cavalo. Comeram.', 'Esse garfo é do canil. Então você é a tal Cria.', { t: 'Vai matar o Barão com isso?', o: [['Vou.', () => ['Com dente torto, não vai. Vergonha não sai pela minha porta.']], ['É o que tem.', () => ['É o que todo mundo tem. Por isso ninguém foi.']], ['Se der tempo.', () => ['Meu irmão também ia voltar para a janta.']]] }, 'Bento. Levaram no outono, de batedor. O Barão precisava de gente para espantar bicho.', 'Voltou o chapéu.', 'Eu bato no ferro, você bate no Barão. Cobre na bigorna.'], fim: () => { liga('falou_dita'); forja(); } };
      if (f.barao_morto && !f.dita_paga) return { l: ['Dizem que o porco berrou.', { t: 'Berrou?', o: [['Berrou.', () => ['Bom.', 'Bom.', '(Ela martela um ferro que já estava pronto.)']], ['Agradeceu, quase.', () => ['Que pena. Eu queria que ele não entendesse.']]] }, 'Toma. Era o dinheiro do enterro do Bento. Não teve corpo, não teve enterro.'], fim: () => { cobres(60); liga('dita_paga'); } };
      return { l: [conversa(roda('dita', max ? ['Esse garfo não melhora mais. Agora é com você.', 'Já fiz o que o ferro deixa.'] : ['Fala rápido. O ferro esfria.', 'Trouxe cobre ou trouxe conversa?', 'Se quebrou, foi você. Eu não faço coisa que quebra.']), [
        max ? null : ['Reforça o garfo.', ['Põe na bigorna. Sem beijar.'], () => { depois = forja; }],
        ['Como era o Bento?', ['Canhoto. Teimoso. Assobiava no serviço.', 'Eles põem saco na cabeça dos batedores. Se um deles assobiar, bata devagar.', 'Mas bata.']],
        ['O que você sabe do duque?', ['Paga em dia. Nunca entra.', 'Quando ele passa, os cachorros da rua param de latir. E deitam.', 'Com você eles fazem igual. Reparou?']],
        f.montaria_morta && ['Montaria morreu.', ['Vi a fumaça sair do lombo dela uma vez. Lança nossa. Todas com a minha marca.', 'Vendi por necessidade. Você devolveu por mim.']],
        ['Que torres são aquelas, lá longe?', ['A da serra é da Coruja. Fica acesa a noite toda, para a gente não poder apagar.', 'A do sul é da Lampreia. Fiz os ferrolhos daquela porta. Pediram para o lado de dentro.', 'Daqui parecem perto. Quem foi conferir também achou.']],
        ['As estradas são seguras?', ['Foram feitas para levar coisa embora. Nisso nunca falharam.', 'Fora delas tem batedor. Dentro também, mas com educação.']]
      ], ['Nada.', 'Então não tapa a luz.'], 'Que mais?')] };
    },

    quiteria() {
      const f = F();
      if (f.jonas_solto && !f.jonas_entregue) return { l: ['Ele já chegou. Entrou falando.', 'Contou que os sabujos cheiraram a sua mão e sentaram. Menino inventa.', { t: 'Eu não tenho com o que pagar uma coisa dessas.', o: [['Não precisa.', () => ['Precisa. Eu é que não tenho.']], ['A senhora prometeu sopa.', () => { pao(1); return ['Sopa é para quem senta. Leva pão.']; }], ['Deixa ele em casa.', () => ['Amarrei no banco. Com carinho e nó de marinheiro.']]] }, 'Isto caiu do casaco do homem que levou ele. O homem caiu primeiro.', { t: 'Fica para você. Brasão de rico não dá caldo.', f: () => lascaUma('quiteria') }], fim: () => liga('jonas_entregue') };
      if (f.jonas_entregue) {
        if (f.barao_morto && !f.quiteria_barao) return { l: ['Abriram a Coutada. O povo já está lá, catando cogumelo sem pedir licença.', 'Morreram dois. Cogumelo.', 'Mas morreram de barriga cheia. Isso é novo.'], fim: () => liga('quiteria_barao') };
        return { l: [conversa(roda('qfim', ['Ele não calou a boca desde ontem. Que coisa boa.', 'Entra. Não repara. Não tem no que reparar.', 'Você emagreceu. Ou é o garfo que engordou.']), [S().paes < S().paesMax && ['Tem pão?', () => ['É de ontem. De qual ontem, não garanto.'], () => pao(1)], cardal(), !S().achados?.cardal && ['Falta um canto na minha carta.', ['Falta mesmo. A estrada para lá saía do morro da forca.', 'Arrancaram a placa e jogaram mato por cima.', 'Estrada não morre disso.']], ['Aonde vai a estrada do sul?', ['Chamam de Caminho dos Filhos. Não gosto de dizer o nome com menino por perto.', 'Dá na porta da Marquesa. Pela beira tem botinha. Não conte.']], ['E o joelho?', ['Avisa chuva. Avisa imposto. Só não avisou os homens do Barão.']]], ['Até mais, Ama.', 'Vai com Deus. Com ele, não. Com cuidado.'], 'Diga.')] };
      }
      if (!f.missao_jonas) return { l: ['Não senta nessa cadeira. É do meu filho.', 'Jonas. Nove anos. Fala mais do que respira.', 'Os homens do Barão passaram na quinta. Faltava presa para a caçada. Menino corre bem, disseram.', {
        t: 'Eu ia lá com a colher de pau. Mas o joelho não dobra e a colher é a última.', o: [
          ['Eu trago o menino.', () => { liga('missao_jonas'); return ['Canil de caça, no meio da Coutada. Tem uma gaiola pendurada.', 'Você vai ouvir antes de ver.']; }], ['O que eu ganho?', () => { liga('missao_jonas'); return ['Sopa. E não ter que me explicar por que não foi.', 'Canil de caça, no meio da Coutada. Segue a voz.']; }], ['Agora não posso.', () => ['Ninguém pode. É assim que funciona.']]]
      }] };
      return { l: [conversa(roda('quit', ['Achou meu filho?', 'Está frio na mata. Ele saiu sem casaco.', 'Toda noite eu ponho o prato dele. Toda noite eu tiro.']), [['Como abro a gaiola?', ['Cadeado de ferro mole. Golpe pesado resolve.', 'O Jonas deve ter tentado com o dente.']], cardal(), !S().achados?.cardal && ['Falta um canto na minha carta.', ['Falta mesmo. A estrada para lá saía do morro da forca.', 'Arrancaram a placa e jogaram mato por cima.', 'Estrada não morre disso.']], ['Aonde vai a estrada do sul?', ['Chamam de Caminho dos Filhos. Não gosto de dizer o nome com menino por perto.', 'Dá na porta da Marquesa. Pela beira tem botinha. Não conte.']]], ['Estou procurando.', 'Procura mais alto.'], 'E o que mais?')] };
    },

    jonas(n) {
      const f = F(), casa = J.z?.id === 'vila';
      if (casa || f.jonas_entregue) return { l: [conversa(roda('jcasa', ['Você voltou! Eu falei que você voltava! Falei para todo mundo! Ninguém tinha perguntado!', 'A mãe me amarrou no banco! De brincadeira! O nó é de verdade!', 'Já decidi! Vou ser ferreiro! Ou monteiro! Ou caranguejo!']), [
        ['Conta da gaiola.', ['Balançava! E o moço do capuz de falcão me dava osso! Osso! Eu falei que eu era gente e ele falou “ainda”!']],
        ['Perdeu o medo?', ['Nunca tive! Só falo rápido porque é mais econômico!']],
        ['Você conhece as estradas?', ['Todas! A da Sede tem sapo! A da Vigília tem coruja! A dos Filhos eu não posso nem olhar!', 'E tem uma que ninguém diz o nome! Começa no morro da forca e some! Estrada não some! Some?']],
        ['Já viu o canil do duque?', ['De longe! Lá não late nada! Um canil que não late é o quê?', { t: 'Lá tem tigela com nome? No do Barão tinha! Cada bicho com o seu!', o: [['Tem uma.', () => ['Igual! Que nome?', '(Você não responde. Ele para de balançar os pés.)', 'Ah.']], ['Não sou cachorro.', () => ['Eu sei! Cachorro não usa garfo!']]] }]]
      ], ['Tchau, Jonas.', 'Tchau! Espera! Não, pode ir! Tchau!'], 'E o que mais? Pergunta! Pergunta!')] };
      if (!f.jonas_solto) return { l: [roda('jgaiola', ['Ei! Você! Com o garfo! Não o outro! Não tem outro! É você!', 'Ainda estou aqui! Não que eu tenha opção!', 'Eles voltam já! Ou não voltam! Ninguém me conta nada!']), 'Eu sou o Jonas! Me pegaram para ser presa! Presa pequena, falaram! Eu tenho NOVE anos!', { t: 'O cadeado é de ferro mole! Eu mordi! Dá para morder, mas demora!', o: [['Encosta no fundo.', () => ['Neste fundo? Naquele fundo? É redonda, não tem fundo!', 'Bate com força! Daquelas de segurar e soltar!']], ['Fala mais baixo.', () => ['ESTOU FALANDO BAIXO!']]] }] };
      return { l: ['PLIM! Fez PLIM e caiu! Você viu? Eu vi!', 'E os sabujos cheiraram a sua mão e pararam! Eles não param para ninguém! Nem para o moço da ração!', { t: 'Eu sei ir para casa! É só correr para o lado sem cachorro!', o: [['Corre.', () => ['Já estou correndo! Por dentro! Agora por fora!']], ['Vai com calma.', () => ['Calma é para quem não estava na gaiola!']], ['Leva um pão.', () => { if (S().paes < 1) return ['Está vazia a sua sacola! Coitado! Coitada! Eu divido o da minha mãe com você!']; S().paes--; liga('jonas_pao'); J.salva(); return ['Um inteiro? Só meu? Vou comer correndo! Dá para fazer os dois!']; }]] }] };
    },

    monge() {
      const f = F(), jura = ['O que foi a Jura?', () => ['Trinta anos. Fome. Os nobres juraram dar de comer aos bichos dos brasões.', 'Cinco nobres. Cinco velas. Eu acendi.', { t: 'Escorreu tudo.', o: [['Cinco? São quatro casas.', () => { liga('monge_cinco'); return ['São.', '(Uma gota de cera cai no altar.)', 'Eram cinco velas.']; }], ['E ninguém impediu?', () => ['O povo assoprou.', 'De longe.']]] }]];
      if (!f.monge_visto) return { l: ['Senta. Estou acabando.', 'Cada altar tem um pedaço meu. Descansa neles. Eu descanso de você.', 'Cobres fortalecem o corpo. Lascas amolecem o garfo.', 'O resto é pavio.'], fim: () => liga('monge_visto') };
      const c = f.barao_morto ? ['Uma vela a menos. Ainda vejo quatro.', 'O Barão apagou. Cheirou a bacon.'] : f.montaria_morta ? ['O pavio de Montaria apagou. Ela agradece. Eu também não ouvi.'] : ['Fale. Pouco.', 'Ainda aqui. Menos.', 'Cuidado com o vento.'];
      return { l: [conversa(roda('monge' + c.length + c[0].length, c), [jura, ['E o garfo?', ['Três dentes. Aço, ponta, chama.', 'Escolha um caminho. Ou se arrependa nos três.', 'As pontas pedem cera de outra casa. Ainda não.']], ['Dói?', ['Queimar, não.', 'Quando sopram, dói.']], ['Quem é você?', ['Fui sacristão. Fiquei muito perto.']],
        S().achados?.cardal && ['Estive em Cardal.', ['(A chama do Monge baixa até quase sumir.)', 'Não diga esse nome perto de vela.', { t: '(Ele espera. A cera endurece nos dedos dele.)', o: [['Quem acendeu?', () => ['Eu acendo muita coisa. Aquilo, não.', '(A chama só sobe quando você olha para outro lado.)']], ['Ainda tem brasa lá.', () => ['Eu sei.', 'É a única que não me conhece.']]] }]]], ['Descanse, Monge.', 'Falta pouco.'], 'Mais?')] };
    },

    caranguejo() {
      const f = F(), loja = () => UI.abre('loja', 'caranguejo');
      if (!f.caranguejo_visto) return { l: ['Umidade! Entra pela junta do telhado. Eu sou o telhado.', 'E o aluguel? Moro em mim mesmo e devo dois meses.', 'Vendo pão, óleo e coisa que caiu de brasão. Devolução, não. Garantia, não. Bom dia, também não.'], fim: () => { liga('caranguejo_visto'); loja(); } };
      return { l: [conversa(roda('car', [f.barao_morto ? 'Morreu o Barão? Então a carne barateia. E eu encareço, por luto.' : 'Olha a goteira. Está olhando? É no meu olho.', 'Encosta na torre não. A tinta é fresca. Desde a guerra.', 'Se veio chorar, chora para fora.']), [['Mostra o que tem.', ['Olha com o olho. O outro olho eu cobro.'], () => { depois = loja; }], ['Quem cobra o seu aluguel?', ['Eu. Sou um senhorio horrível.', 'Mês passado me despejei. Dormi na calçada, olhando para mim.']], ['O duque compra aqui?', ['Toda lua. Osso, escova e couro macio.', 'Para o cachorro, diz ele. Em trinta anos nunca vi o cachorro.', 'Deve ser tímido.']],
        ['Já andou por essas terras?', ['Todas. De lado, que é como se vê o mundo direito.', 'Cada estrada tem um pedágio e todas passam aqui na porta. Olha que azar.', 'Fora da estrada ninguém cobra. Só mordem.']]], ['Volto depois.', 'Volte seco.'], 'E?')] };
    },

    chaleira(n) {
      const f = F(), aceita = ['Obrigado. É raro pedirem com educação.', 'Se eu assobiar, afaste-se. Não é ameaça. É fervura.'], duelo = ['Aceito o duelo.', () => aceita, () => { depois = () => J.dueloChaleira?.(n); }];
      if (f.chaleira_vencido) return { l: [roda('cven', ['Um pouco amassado. Em paz, porém. Ferve menos.', 'A ponte é sua. Ela range. Finja que não ouviu, ela tem vergonha.', 'Quando ele disser “fica”, repare na sua perna. A minha parava sozinha.'])] };
      if (!f.chaleira_visto) return { l: ['Boa noite. Perdão pelo vapor.', 'Esta ponte é minha. Não está escrito em lugar nenhum, mas ninguém veio reclamar duas vezes.', {
        t: 'Esse garfo. Dente torto, cabo curto. Ainda fica pendurado no terceiro gancho?', o: [['Como você sabe?', () => ['Falei com o garfo. Ele não respondeu também.']], ['Você conhece o duque?', () => ['Servi chá a ele, muitos anos.', 'Ele nunca terminou uma xícara. Deixava esfriar e olhava.']], ['Sai da frente.', () => ['Direto. Eu também era.', 'Leva tempo aprender a ferver devagar.']]]
      }, { t: 'Gostaria de um duelo. Até o fim, se não for incômodo.', f: () => liga('chaleira_visto'), o: [[duelo[0], () => { duelo[2](); return duelo[1](); }], ['Agora não.', () => ['Claro. Eu fico.', 'É o que eu melhor sei fazer.']]] }], fim: () => liga('chaleira_visto') };
      return { l: [conversa(roda('cha', ['Voltou. A água ainda está quente.', 'Passe, se quiser. Ou lute, se puder.', 'Noite fria. Para os outros.']), [duelo, ['Chaleira é o seu nome?', ['É o que sobrou.', 'O outro eu devolvi. Era curto. Ele gosta de nome curto. Dá para gritar do portão.']], ['Por que esta ponte?', ['Daqui se vê a luz do canil.', 'Toda noite confiro se ele apagou. Toda noite, não apagou.']],
        ['E aquela estrada branca?', ['Vai do cruzeiro ao Solar. Varrem todo dia.', 'Eu nunca subi por ela. Entrava pelo canil.']]], ['Hoje não.', 'Quando quiser. Eu não esfrio.'], 'Pois não?')] };
    }
  };
  const cardal = () => ['A senhora conheceu Cardal?', ['Vendia nabo lá. Gente boa, nabo ruim.', 'Disseram que foi fogo de cozinha.', 'Fogo de cozinha começa num canto. Aquele começou nos quatro.']];
  let depois = null;      // o que abrir quando a conversa acabar (loja, forja, duelo)
  const fala = quem => n => { const c = falas[quem]?.(n); if (!c) { console.warn('sem conversa: ' + quem); return; } depois = null; UI.fala(n, c.l, () => { c.fim?.(); const d = depois; depois = null; d?.(); }); };

  /* ------------------------------------------------------------ cenas de texto */
  const abertura = fim => UI.cartoes([
    { t: 'Há trinta anos, faltou pão.', s: 'Os nobres acharam uma solução. Os nobres sempre acham.', cam: 'lua' },
    { t: 'Juraram, sobre os brasões, que os bichos pintados ali comeriam antes do povo.', s: 'Era para ser uma figura de linguagem.', arte: 'brasoes', cam: 'ceu' },
    { t: 'Os bichos ouviram. Saíram dos escudos.', s: 'Estão comendo até hoje.', arte: 'vazios', cam: 'ceu' },
    { t: 'Você nasceu em Cardal. Cardal pegou fogo numa terça.', s: 'Sobraram as chaminés.', cam: 'chamines' },
    { t: 'Na quarta, um homem de luvas parou na estrada. Olhou as cinzas. Olhou para você.', s: '— Vem.', cam: 'garfo' },
    { t: 'Dez anos de palha, sopa e garfo.', s: 'Hoje ele abriu a porta do canil.', cam: 'coleira' }
  ], fim, 'abertura');
  const final = fim => UI.cartoes([
    { t: 'O duque pendurou o selo na parede do canil.', s: 'Um prego. Três vazios.', arte: 'pregos' },
    { t: 'Passou a luva no couro do brasão, devagar, como quem acalma um bicho.', s: 'O brasão se acalmou.', arte: 'pregos' },
    { t: 'Naquela noite, ninguém trancou a porta do canil.', s: 'Você dormiu lá mesmo assim.' },
    { t: 'No escudo raspado, por baixo dos cortes de faca, há quatro riscos fundos.', s: 'Foram feitos pelo lado de dentro.', arte: 'raspado' },
    { t: 'Fim da primeira casa', s: 'Sapo, Coruja e Lampreia ainda jantam.', arte: 'conta', titulo: true }
  ], () => { J.salva(); fim?.(); }, 'final');

  /* ------------------------------------------------------------ morte e carregamento */
  const MORTES = {
    batedor: ['Morto por um homem com um saco na cabeça.', 'O batedor pediu desculpas. Você não ouviu.'], sabujo: ['O cão estava com fome. Agora não está.', 'Mordida no tornozelo. Um clássico.'], besteiro: ['Seta no peito. Boa pontaria, para quem usa capuz.', 'Havia uma árvore ótima bem ao lado.'], monteiro: ['A lança era comprida. O aviso também.', 'O monteiro limpou a lança em você.'],
    montaria: ['Um javali do tamanho de uma carroça. Quem diria.', 'Montaria te cheirou de novo. Depois se afastou.', 'Lembre das pedras. Ela esquece delas.'], barao: ['O Barão repetiu o prato.', 'Ele vai contar no jantar que foi difícil.', 'Que falta de modos, morrer no tapete.'], chaleira: ['Ele cobriu você com um guardanapo.', 'O apito era o aviso. Era bem alto.'],
    geral: ['A palha é nova. Volte para ela.', 'Já foi pior. Não muito.', 'O duque vai saber. Ele sempre sabe.', 'Levante. Ninguém vem buscar.']
  };
  const morte = i => { const l = MORTES[i?.de?.tipo] ?? MORTES.geral; return roda('m' + (i?.de?.tipo ?? ''), l); };
  const DICAS = ['O golpe pesado quebra a guarda do monteiro. O leve só o diverte.', 'Seus cobres ficam onde você cai. Uma vez.', 'Sabujo que recua está mentindo.', 'Todo golpe avisa. Os educados, com som.', 'Altar cura você e acorda os outros.', 'Montaria não enxerga pedra. Você enxerga.', 'Duas estocadas e um passo para trás valem mais que três estocadas.', 'Agachado, você faz menos barulho e parece menos gostoso.', 'Trompa chama amigo. Interrompa a trompa.', 'Sem ninguém atrás, correr não cansa. Aproveite, é raro.', 'Toda estrada da talha acaba numa porta. Toda porta quer cera.', 'Altar aceso leva a altar aceso. A cera conhece o caminho.', 'Na carta só aparece o que você já pisou. O resto é boato.'];
  const dica = () => roda('dica', DICAS);
  const LOJA = {
    caranguejo: { nome: 'Caranguejo-Torre', oi: ['Olhar é de graça. Encostar é metade.', 'Tudo fresco. Úmido, quero dizer.'], comprou: ['Bom gosto. Mau negócio.', 'Leva, leva. Não olha o fundo.', 'Isso paga a goteira. Uma das.'], pobre: ['Com isso eu não vendo nem a umidade.', 'Falta cobre. Sobra cara de pau.'], acabou: 'Acabou. Era o último. Era sempre o último.' },
    dita: { nome: 'Dita, a ferreira', oi: ['Põe o garfo aqui. A mão não.', 'Três têmperas. Mais que isso, vira vidro.'], comprou: ['Agora fura direito.', 'Ouviu o som? É assim que ferro bom reclama.', 'Pronto. Não me devolve sujo.'], pobre: ['Cobre primeiro. Pena depois.', 'Meu irmão trabalhava fiado. Olha no que deu.'], acabou: 'Esse ferro não aguenta mais uma. Nem eu.' }
  };
  const lojista = (q, k) => { const l = LOJA[q]?.[k]; return Array.isArray(l) ? roda('l' + q + k, l) : l ?? ''; };

  /* vozes: um sopro curto por letra, no tom de cada um */
  const VOZ = { duque: [104, 'triangle', .030], dita: [172, 'square', .014], quiteria: [150, 'triangle', .028], jonas: [330, 'square', .012], monge: [74, 'sine', .055], caranguejo: [118, 'sawtooth', .013], chaleira: [236, 'sine', .034], ninguem: [90, 'sine', .02] };
  const voz = q => { const [f, t, v] = VOZ[q] ?? VOZ.ninguem; SOM.tom?.(v, .004, .055, f * (1 + (Math.random() - .5) * .22), f * .86, t); };

  /* ------------------------------------------------------------ cara de cada fala, pelo começo do texto (web/rosto.js). Linha em objeto também aceita e: 'riso .6'. Sem etiqueta, o rosto adivinha pela pontuação. */
  const CARAS = {
    'riso .5': ['Veio. Bom', 'Cutuca.', 'Rápido. É assim', 'Você volta.', 'Boa Cria.', 'Deve ser tímido', 'Mas morreram de barriga', 'Igual!', 'Leva, leva'],
    'riso .9': ['Palha até no lustre', 'Um de vocês dois', 'Perdeu para a palha', 'Falta o dono', 'Você voltou!', 'PLIM!', 'Balançava!', 'Um inteiro?', 'Já decidi!', 'Dizem que o porco', 'Eu sei! Cachorro', 'O Barão apagou', 'Olha só. O jantar', 'Magro. Vai dar', 'Meninas!', 'Cuidado com a cabeça'],
    'orgulho': ['Isso. De novo', 'Nem piscou', 'Rápido. Eu quase', 'Ele repetia. Eu não', 'Raspei.', 'Sobrou madeira', 'Já fiz o que o ferro', 'Esse garfo não melhora', 'Se quebrou, foi você', 'Agora fura direito', 'Ouviu o som', 'Três têmperas', 'Em guarda', 'Nunca tive!', 'Esta ponte é minha'],
    'terno .8': ['Vem até aqui', 'Quieto agora', 'Não agradeça', 'Descansou?', 'Fique por perto', 'Toma. Era o dinheiro', 'Entra. Não repara', 'Vai com Deus', 'Sopa é para quem', 'Ele não calou a boca', 'Obrigado. É raro', 'A ponte é sua', 'Passe, se quiser', 'Boa noite. Perdão', 'Está vazia', 'Voltou. A água', 'Voltou cedo', 'Você emagreceu', 'Senta. Estou'],
    'ironia': ['Mais perto. Eu não', 'Aquele ali é de palha', 'Ele não vai se', 'Não tem? Finge', 'Mais alto. Protege', 'Para o lado', 'Ele é que devia', 'Dormiu no seu canto', 'É mais raro', 'Moribundo fala', 'De jantar. Ninguém', 'Um porco com', 'Caçamos juntos', 'É vinho', 'Pesado, Cria', 'Esqueceu alguma', 'Se é para ferrar', 'Põe na bigorna', 'Trouxe cobre', 'Então não tapa', 'Paga em dia', 'O Jonas deve', 'Avisa chuva', 'Vendia nabo', 'E o aluguel', 'Eu. Sou um senhorio', 'Olha com o olho', 'Toda lua', 'Se veio chorar', 'Vendo pão', 'Olhar é de graça', 'Tudo fresco', 'Bom gosto', 'Isso paga a goteira', 'Cobre primeiro', 'Falei com o garfo', 'Vem cá, vem', 'Contou até três', 'Come. Engorda', 'Muro. Anotado', 'Com licença', 'O povo assoprou'],
    'frio': ['Levanta, Cria', 'Vem.', 'O garfo tem ponta', 'Segura. Segura', 'De novo. Tenho', 'Sai da frente, Cria', 'Quando o braço', 'Palha não morde', 'Hoje o garfo vira', 'Bom. Quem fala muito', 'Porque você vem', 'Tem um homem de palha', 'Os donos estão virando', 'Você começa pelo', 'Traga o selo', 'Agora o selo', 'Couro de javali', 'Você mente mal', 'Bom.', 'Montaria caiu', 'Já falamos disso', 'Está.', 'Não vá longe', 'Não corra', 'Come antes', 'Vai. E volta', 'Mordida antiga', 'Chega de palha', 'Todos estão', 'Eles põem saco', 'Mas bata', 'Cobres fortalecem', 'Direto. Eu também', 'Lança é coisa', 'Boa caçada'],
    'raiva .7': ['Agora com raiva', 'Com dente torto', 'Não senta nessa', 'Os homens do Barão', 'Eu bato no ferro', 'Vendi por necessidade', 'Encosta na torre', 'Meu irmão também', 'Fogo de cozinha começa'],
    'triste': ['Voltou o chapéu', 'Bento. Levaram', 'Meu irmão trabalhava', 'Canhoto. Teimoso', 'Que pena. Eu queria', 'Eu ia lá com a colher', 'Toda noite eu ponho', 'Está frio na mata', 'Eu não tenho com o que', 'Precisa. Eu é que', 'Jonas. Nove anos', 'Achou meu filho', 'Ninguém pode', 'Escorreu tudo', 'Eram cinco velas', 'São.', 'Queimar, não', 'Quando sopram', 'Fui sacristão', 'De longe.', 'Ah.', 'Servi chá', 'Ele nunca terminou', 'É o que sobrou', 'O outro eu devolvi', 'Daqui se vê', 'Toda noite confiro', 'Quando ele disser', 'Uma vela a menos', 'O pavio de Montaria', 'E homem eu já fui', 'Quem... quem', 'Bicho velho'],
    'cansado': ['O resto é pavio', 'Cada altar tem', 'Ainda aqui. Menos', 'Falta pouco', 'Fale. Pouco', 'Trinta anos. Fome', 'Escuta. Quatro casas', 'Amarrei no banco', 'Mês passado', 'Umidade!', 'É o que todo mundo', 'Leva tempo', 'Um pouco amassado', 'Noite fria', 'Disseram que foi fogo', 'Falta cobre', 'Fala rápido. O ferro'],
    'medo .8': ['Eles voltam já', 'Eu sou o Jonas', 'Cuidado com o vento', 'E os sabujos cheiraram', 'Se eu assobiar', 'Ainda estou aqui'],
    'nojo .8': ['Isto caiu do casaco', 'Com isso eu não vendo', 'Morreram dois', 'Morreu o Barão'],
    'surpresa .8': ['Ei! Você!', 'Neste fundo?', 'ESTOU FALANDO', 'Tchau! Espera!', 'Lá tem tigela', 'De longe! Lá', 'Contou que os sabujos', 'Você vai ouvir', 'Olha a goteira', 'Perdão. Ferveu', 'Um momento. Prendeu'],
    'duvida': ['Ele disse alguma coisa', 'Deixa eu ver', 'Ela te estranhou', 'Agora ele revida', 'Ainda aqui, Cria', 'Pergunta.', 'Quem é', 'Vai matar o Barão', 'Berrou?', 'Quando ele passa', 'Com você eles', 'Que mais?', 'Esse garfo é do canil', 'Cinco nobres', 'Três dentes', 'As pontas pedem', 'Esse garfo. Dente', 'Pois não?', 'Para o cachorro', 'Mais?', 'E?'],
    'pensa': ['Nem tudo se segura', 'É do Barão. Fugiu', 'A gente sempre erra', 'Cardal. Uma vila', 'Cheguei na quarta', 'Há trinta anos, na Jura', '…', 'Eu aviso quando', 'Sapo. Coruja', 'Um prego cheio', 'Quando quiser']
  };
  const indice = {}; for (const [e, l] of Object.entries(CARAS)) for (const t of l) (indice[t.slice(0, 2)] ??= []).push([t, e]); for (const l of Object.values(indice)) l.sort((a, b) => b[0].length - a[0].length);
  const cara = t => indice[t.slice(0, 2)]?.find(q => t.startsWith(q[0]))?.[1] ?? null;

  /* uma frase por nó da árvore do garfo; a explicação e o efeito ficam em ARVORE */
  const NOS = {
    g1: 'A palha tinha dois motivos para temer. Agora tem três.', g2: 'Prender a arma do outro é falta de educação. Continue.', g3: 'Dói igual. Você é que parou de reclamar.', g4: 'Quem planta é o povo. Quem colhe, até hoje, era outro.', g5: 'O Sapo engole primeiro e pergunta depois. Não pergunta.',
    a1: 'Fino como conversa de herdeiro.', a2: 'A raposa não foge. Ela só nunca está.', a3: 'Garfo que perde dente ainda é garfo. Homem que perde dente é aviso.', a4: 'Você cresceu no canto escuro de um canil. Isto não é novidade.', a5: 'Quem dorme sob a Coruja não ouve a asa. Quem não dorme também não.',
    m1: 'O duque manda apagar toda chama verde. Nunca disse por quê.', m2: 'Coleira de luz. Desta vez, no pescoço dos outros.', m3: 'Em Cardal diziam que é gente procurando a porta de casa.', m4: 'Eles têm medo do escuro. Mostre o contrário.', m5: 'A Lampreia apagou todos os faróis da costa. Um a um, com a boca.'
  };
  return { nos: NOS, cara, fala, treino, TREINO, objetivo, alvo, tarefas, abertura, final, bilhetes, achou, leBilhete, bilhetesLidos, casas: CASAS, zonas: ZONAS, itens: ITENS, morte, dica, lojista, voz, falas };
})();
