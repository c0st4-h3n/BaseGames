/* Crônica: o que se lê pelo mundo aberto. Um texto de chegada e uma ou mais leituras por lugar.
   CRONICA.lugar(id)    lugar com nome (MAPA.LUGARES ou área) -> { titulo, texto, ler: [{ dica, titulo, linhas }], cera? }
                        ler[0] fica na marca ler1 do modelo, ler[1] na ler2 e assim por diante. cera fica na marca 'cera' das quatro portas fechadas
   CRONICA.solto(q)     lugar sem nome (MAPA.daQuadra) -> { titulo, texto, ler }. O texto sai de q.sorte, sempre o mesmo no mesmo lugar
   CRONICA.terra(id)    nome e frase de uma terra (MAPA.TERRAS)
   CRONICA.abre(t, q)   abre uma leitura na tela de bilhete e guarda no diário o que é de lugar com nome
   CRONICA.lidos()      leituras guardadas, para o diário
   linhas pode mudar com a história (as portas olham o selo na hora), por isso é lido só ao abrir. */
'use strict';
const CRONICA = (() => {
  const F = () => J.S.flags, selo = c => !!J.S.selos?.[c], L = (dica, titulo, ...linhas) => ({ dica, titulo, linhas });
  /* batente das portas fechadas: ninhos de bronze à espera de cera. sem = antes do selo do Javali, com = depois */
  const porta = (id, sem, com) => ({ dica: 'Olhar o batente', titulo: 'O batente', porta: id, get linhas() { return selo('javali') ? com : sem; } });

  const TERRAS = {
    campo: ['Os Campos da Talha', 'O trigo apodrece em pé. Colher paga imposto.'],
    mata: ['A Mata do Javali', 'Aqui tudo que corre tem dono. Ande.'],
    serra: ['A Serra da Vigília', 'As pedras ficam acordadas. Não deram escolha a elas.'],
    solar: ['O Domínio do Duque', 'Álamos em fila. Mortos, mas aparados.'],
    cinza: ['A Terra Raspada', 'A estrada acaba. Os seus pés continuam.'],
    alagado: ['A Enchente', 'Só os telhados respiram. Alguém ainda varre um deles.'],
    brejo: ['O Brejo da Sede', 'Água por todo lado, e toda ela tem dona.']
  };

  /* ------------------------------------------------------------ lugares com nome */
  const LUGARES = {
    cruzeiro: { texto: 'O povo pendura dívida onde antes pendurava flor.', ler: [
      L('Ler as placas', 'Placas do cruzeiro', 'CANIL. SOLAR.', 'A terceira tábua foi raspada a faca. Com a unha ainda se sente um C.', 'Quem raspou não arrancou. Deixou apontando.'),
      L('Ler os talhos na pedra', 'Pé do cruzeiro', 'Talhos na pedra, de cinco em cinco. Cada casa conta do seu lado da cruz.', 'Do lado do Javali a conta parou, porque acabou a pedra.', 'No chão, onde a cruz não tem lado, alguém começou uma quinta conta.')] },
    solar: { texto: 'Cascalho branco, varrido hoje. Nenhuma pegada além da sua.', ler: [
      L('Ler a placa', 'Placa do Solar', 'NESTA CASA NÃO HÁ CÃES.', 'A tinta é nova. A tábua é velha e já disse outra coisa. Dá para ler o começo: CUIDADO COM.', 'Há arranhões na porta, na altura do seu joelho. Foram lixados com muito capricho.')],
      cera: porta('solar', ['Quatro ninhos de bronze, do tamanho de um selo. No de cima escorreu cera velha.', 'As lanças do portão apontam para dentro. Erro do ferreiro, com certeza.'],
        ['Você encosta o braço direito. A cera do Javali amolece, acha o molde e fica. Corre um ferrolho.', 'Sobram três ninhos. O portão nem se mexe.', 'Atrás do muro a janela acesa escurece. O vulto continua de pé.']) },
    coruja: { texto: 'Cem olhos de pedra. Um deles pisca fora de hora.', ler: [
      L('Ler a placa', 'Tabela do Conde', 'É PROIBIDO FECHAR OS OLHOS.', 'Cochilo, dois cobres.\nSono, cinco.\nSonho, a combinar.', 'Alguém escreveu a carvão: piscar conta?\n\nAlguém respondeu: conta.')],
      cera: porta('coruja', ['Dois ninhos de bronze. No fundo de um há um focinho, no do outro uma boca larga.', 'Visita, só com a palavra de duas casas. É preciso que alguém jure que você está acordado.'],
        ['O ninho do focinho engole a cera do seu braço. A torre inteira vira os olhos para você.', 'O outro ninho continua vazio. É o do Sapo.', 'Uma voz desce lá de cima, moída de cansaço: “Meio convite. Volte com a outra metade. Eu espero. É só o que eu faço.”']) },
    sapo: { texto: 'O casarão afundou até a janela. A fila dos baldes continua em pé.', ler: [
      L('Ler a placa', 'Placa da fonte', 'ÁGUA DA VISCONDESSA. BEBER É ROUBAR.', 'A fonte secou. As pontas da grade foram afiadas esta semana.'),
      L('Ler a placa do poço', 'Placa do poço', 'A SEDE TEM DONO.', 'O cadeado pesa mais que o balde cheio.', 'Encoste o ouvido na tampa. Tem água. Tem muita.')],
      cera: porta('sapo', ['Um ninho de bronze no batente, com um focinho gravado. A cera antiga escorreu e secou.', 'Do outro lado da comporta alguma coisa grande coaxa uma vez. Depois espera a resposta.'],
        ['Você encosta o braço e a cera serve. O ferro reconhece o Javali. A comporta sobe um dedo.', 'Pela fresta sai água verde e uma voz satisfeita: “O porco morreu? Que pena. Eu mando flores. Agora estou de digestão.”', '“A porta abre quando eu tiver lugar.”']) },
    lampreia: { texto: 'Há botas na estrada. Vão diminuindo até a porta.', ler: [
      L('Ler a placa', 'Régua da Marquesa', 'PASSOU DA MARCA, MARCHA.', 'A régua tem riscos de osso. O dos doze anos está gasto de tanta cabeça.', 'O dos onze também.')],
      cera: porta('lampreia', ['Três ninhos no batente. No meio da porta, os anéis giram um contra o outro, bem devagar.', 'São dentes.'],
        ['O primeiro ninho chupa a cera do seu braço. O anel de fora para.', 'Os de dentro continuam. Faltam um sapo e uma coruja.', 'Uma voz de criança lê em voz alta: “Convite incompleto.” Depois, bem mais baixo: “Vai embora. Por favor.”']) },
    cardal: { texto: 'Dez anos, e ainda tem brasa.', ler: [
      L('Olhar o garfo fincado', 'O garfo da praça', 'Um garfo de feno, fincado no meio da praça. Dois dentes, um torto. É irmão do seu.', 'No cabo pende uma coleira. A chapinha tem um escudo raspado a faca. O nome, no verso, também.', 'O couro está macio. Alguém vem passar óleo nele.'),
      L('Olhar o poço', 'O poço de Cardal', 'Cheio até a borda. Fica a dez passos da casa que queimou primeiro.', 'A manivela foi serrada. No corte, a ferrugem tem a idade da cinza.'),
      L('Olhar o berço', 'O berço', 'O berço balança. Não está ventando.', 'No chão, um cavalinho de madeira com três pernas.', 'Você dormiu dez anos ao lado de outro igual.'),
      L('Olhar as estacas', 'Três estacas de trela', 'Estacas de ferro, com corrente. A terra em volta está cavada de patas.', 'Os cães ficaram aqui, de frente para a vila, até o fim. Nenhum forçou a corrente.', 'Cão só espera assim quando mandam.')] },
    moinho: { texto: 'As pás rodam devagar. Não há vento.', ler: [
      L('Ler a porta', 'Porta do moinho', 'DE CADA DEZ, NOVE.', 'Pregado embaixo, um aviso: fechado por falta de vento.\n\nOutra letra completou: e de moleiro.', 'Colada ao lado, uma multa em nome do vento. Está vencida.')] },
    forca: { texto: 'Três cordas, cada uma com o seu motivo.', ler: [
      L('Ler as tábuas', 'As três tábuas', 'BEBEU. DORMIU. CAÇOU.', 'São tábuas pesadas. Mantêm a corda esticada entre um serviço e outro.', 'Embaixo há três banquinhos. Dois estão tombados. O terceiro está reservado.')] },
    ermida: { texto: 'Aqui se dormia de graça. Por isso não tem mais telhado.', ler: [
      L('Olhar a santa', 'A santa de olhos fechados', 'A santa dorme em pé. Os homens do Conde pintaram olhos nela duas vezes. Nas duas, alguém veio lavar.', 'Aos pés dela há moedas. Compravam uma noite.'),
      L('Ler a parede', 'Riscos na parede', 'Um risco por noite dormida. A fileira mais comprida tem quatro.', 'Ao lado, a carvão: se eu roncar, me acorde. Se eu não acordar, me deixe.')] },
    vigia: { texto: 'Lenha empilhada para dez invernos. O lenhador não passou do primeiro.', ler: [
      L('Olhar a escada', 'A escada da torre', 'Faltam os degraus do meio. Foram serrados por quem já tinha subido.', 'Lá em cima a lamparina continua acesa. Quem serrou não pensou na volta.', 'No pé da escada, a faca: “Daqui se vê o Barão correr de quatro, de madrugada. Ninguém me perguntou.”')] },
    menires: { texto: 'Sete pedras curvadas em volta de uma fogueira. A cinza está morna.', ler: [
      L('Olhar as pedras', 'As Sete Velhas', 'Contam que sete velhas esconderam um menino da Marquesa. Quando vieram medir, só acharam pedra.', 'São oito. A oitava é pequena e está encostada na saia da quarta.')] },
    celeiro: { texto: 'Saco até o teto. Podre desde a colheita.', ler: [
      L('Ler a porta', 'Porta do celeiro', 'DE CADA DEZ, NOVE.', 'O décimo saco é do povo. Está lá no fundo, embaixo dos outros.'),
      L('Olhar a balança', 'A balança', 'O prato do dono desce sozinho. Tem chumbo colado por baixo, pintado de latão.', 'No outro prato há farelo e um dente. Alguém tentou completar.')] },
    balsa: { texto: 'A corda entra na água e não aparece do outro lado.', ler: [
      L('Ler a placa', 'Placa da balsa', 'PASSAGEM: UM FILHO.', 'O verso diz a mesma coisa. A volta custa igual.', 'Há cinco botinhas penduradas na tábua. Nenhuma faz par.'),
      L('Olhar o guincho', 'O guincho', 'O tambor ainda gira. A corda está esticada para dentro da enchente.', 'De vez em quando ela dá um puxão. Era assim que o barqueiro pedia para voltar.')] },
    poco: { texto: 'Tampa de ferro, cadeado e um sapo de bronze sentado em cima.', ler: [
      L('Ler a placa', 'Placa do poço', 'A SEDE TEM DONO.', 'O sapo de bronze engordou desde que o puseram ali. O ferreiro jura que não foi ele.'),
      L('Olhar a tampa', 'Canudos', 'Enfiaram canudos de junco na fresta, emendados com cera.', 'Não chegam à água. No mais comprido há marca de dente de leite.')] },
    sinos: { texto: 'Arrancaram os badalos. Os sinos tocam assim mesmo.', ler: [
      L('Ler a placa', 'Placa dos sinos', 'É PROIBIDO FECHAR OS OLHOS.', 'Um sino para cada um que dormiu sem licença. Tocavam a noite toda, até o Conde reclamar do barulho.', 'Na borda do maior está gravado: quem me ouve está sonhando.')] },
    jaulas: { texto: 'Jaulas baixas, penduradas na altura de quem compra.', ler: [
      L('Ler a lousa', 'Lousa das jaulas', 'Bento, 11.\nLia, 10.\nTonho, 9.\nNino, 8.\nZefa, 7.', 'Só a Zefa não está riscada.', 'Uma das trancas foi roída por dentro. Os dentes eram pequenos.'),
      L('Ler a placa', 'Placa da marcha', 'PASSOU DA MARCA, MARCHA.', 'A marca fica na altura do seu cotovelo. Pelos furos no poste, já desceu duas vezes.')] }
  };

  /* ------------------------------------------------------------ lugares sem nome: [título, dica, textos]. Um texto por lugar, escolhido por q.sorte */
  const SOLTOS = {
    carroca: ['Carroça largada', 'Olhar a carroça', ['Os arreios estão roídos. Cavalo não rói arreio.', 'Mudança de família. Levaram a mesa. O berço ficou.', 'Na tábua de trás, a giz: FUI BUSCAR AJUDA.\n\nA data é de três anos atrás.', 'Carga de pedra, paga como pão. Está no recibo, com carimbo.']],
    espantalhos: ['Espantalhos', 'Olhar os espantalhos', ['Têm corvo no ombro e casaco de gente. O casaco é bom. Foi escovado.', 'Um deles usa aliança.', 'Estão todos virados para a estrada. Vento não faz isso.', 'No bolso do maior há um recibo: quitado, corpo presente.']],
    cruz: ['Cruz de beira', 'Ler a cruz', ['AQUI DESCANSA ODETE.\n\nEmbaixo, com outra tinta: sem licença.', 'Não tem nome. Tem a conta: devia doze.', 'A terra foi mexida. De baixo para cima.', 'MÃE.\n\nO resto não coube na tábua.']],
    curral: ['Cerca velha', 'Olhar a cerca', ['Um talho por ovelha em cada mourão. O último mourão está limpo.', 'Há um pedaço de manga preso na ponta. Quem pulou estava com pressa e só tinha uma camisa.', 'A cerca separa nada de coisa nenhuma. Os dois lados já trocaram de dono por causa dela.']],
    poco: ['Poço raso', 'Olhar o poço', ['Seco. No fundo há um balde e um sapo. O sapo olha o balde como quem é dono.', 'A corda foi cortada por cima. Alguém desceu e alguém ficou.', 'Jogue uma moeda e faça um pedido. Muita gente jogou. Depois desceram para buscar.']],
    casebre: ['Casebre', 'Olhar pela porta', ['Mesa posta para quatro. A poeira só cobriu três pratos.', 'No batente, riscos de altura de criança, com data. Param nos doze anos.', 'A tranca foi posta pelo lado de fora.', 'Serraram a cama ao meio. Metade era a multa.']],
    acampamento: ['Acampamento', 'Olhar o acampamento', ['A fogueira está morna. A sopa também. O dono da sopa, não.', 'Sete esteiras, seis pares de bota. Um deles saiu correndo ou chegou assim.', 'Um saco de batedor, lavado, pendurado para secar. Os furos dos olhos foram costurados.']],
    armadilhas: ['Armadilhas', 'Olhar as armadilhas', ['A isca é pão. Faz tempo que o Barão não caça coelho.', 'Uma delas fechou num tamanco. As pegadas seguem, de um pé só.', 'Está gravado no ferro: MODELO PEQUENO.\n\nA boca tem dois palmos.']],
    toras: ['Toras marcadas', 'Olhar as toras', ['Cortaram as árvores para cercar as árvores.', 'No meio da pilha há uma porta de casa. Também servia.', 'Cada tora leva o javali a fogo. Uma leva o javali e, por baixo, a palma de uma mão.']],
    menir: ['Pedra em pé', 'Olhar a pedra', ['Alguém gravou nomes na parte de baixo. Alguém mais alto gravou uma conta por cima.', 'A pedra está quente. Só do lado onde a lua não bate.', 'Deixaram leite numa tigela, ao pé da pedra. Está pela metade. A lambida é recente.']],
    totem: ['Totem de coruja', 'Olhar o totem', ['Os olhos são pintados. A pupila está molhada.', 'Na base, a tabela do Conde: bocejo em público, um cobre.\n\nCobrir a boca não dá desconto.', 'Vendaram a coruja com um pano. O nó é de criança.']],
    arco: ['Arco partido', 'Olhar o arco', ['Há cinco nichos no alto. Quatro têm bicho. O quinto foi picado a cinzel.', 'SEJA BEM-VINDO, diz a pedra.\n\nA outra metade da frase está no chão, virada para baixo.', 'O muro caiu e a porta ficou. O capim cresceu em volta e respeita a passagem.']],
    estatua: ['Cão de pedra', 'Olhar a estátua', ['Quebraram o focinho a martelo. O rabo, esqueceram.', 'A cabeça está lisa de tanto carinho. É a única parte sem musgo.', 'Na base sobrou uma palavra: BOM.\n\nO nome vinha depois.']],
    chamine: ['Chaminé', 'Olhar a chaminé', ['A porta queimada está caída no chão. A tranca ficava do lado de fora.', 'A panela ainda está no fogão. Queimou com a janta dentro.', 'A fuligem sobe pelos quatro cantos da casa, na mesma altura.', 'Um prego na parede, na altura de uma criança. Ali se pendurava um garfo pequeno.']],
    barco: ['Barco encalhado', 'Olhar o barco', ['O dono amarrou bem. A água é que foi embora.', 'Está cheio de garrafas vazias. O rótulo diz: CHUVA, SAFRA BOA.', 'Há marca de unha na borda, do lado de fora.']],
    telhado: ['Telhado', 'Olhar o telhado', ['A casa continua embaixo. De vez em quando a chaminé solta uma bolha.', 'Escreveram nas telhas, a carvão: NÃO ESTAMOS EM CASA.', 'Uma corda sai do buraco do telhado, com um sino na ponta. Está puxada até o fim.']],
    jaula: ['Jaula de recruta', 'Olhar a jaula', ['As barras foram afastadas por dentro, com mão pequena e muita paciência.', 'Nove riscos no ferro, um por dia. Depois dos riscos, o desenho de um barco.', 'A etiqueta diz DOZE ANOS. Nesta jaula não cabe um de sete.']]
  };

  /* cada leitura de lugar com nome ganha um código para o diário */
  const todas = []; for (const id in LUGARES) { const q = LUGARES[id], poe = (t, k) => { t.id = 'm:' + id + k; t.onde = id; todas.push(t); }; q.ler.forEach((t, i) => poe(t, i + 1)); if (q.cera) poe(q.cera, 'c'); }
  const nome = id => MAPA.LUGARES.find(q => q.id === id)?.nome ?? MAPA.SITIOS[id]?.nome ?? HIST.zonas[id]?.nome ?? id;
  const lugar = id => { const q = LUGARES[id]; if (q) return { titulo: nome(id), ...q }; const z = HIST.zonas[id]; return z ? { titulo: z.nome, texto: z.frase, ler: [] } : null; };
  const solto = q => { const s = SOLTOS[q?.peca]; if (!s) return null; const [titulo, dica, l] = s, texto = l[Math.floor((q.sorte * 137.31 % 1) * l.length)] ?? l[0]; return { titulo, texto, ler: [{ dica, titulo, linhas: texto.split('\n\n') }] }; };
  const terra = id => TERRAS[id] ? { titulo: TERRAS[id][0], texto: TERRAS[id][1] } : null;
  const junta = t => ({ titulo: t.titulo, texto: t.linhas.join('\n\n') });
  /* cera:<casa> fica marcada quando a porta reconhece o selo: é o que o objetivo procura depois do Barão */
  function abre(t) { if (!t) return; const f = F(), n = Object.keys(f).length; if (t.id) f['bilhete:' + t.id] = 1; if (t.porta && selo('javali')) f['cera:' + t.porta] = 1; if (Object.keys(f).length > n) J.salva(); UI.abre('bilhete', { ...junta(t), solto: !t.id }); }
  const lidos = () => todas.filter(t => F()['bilhete:' + t.id]).map(t => ({ id: t.id, onde: nome(t.onde), ...junta(t) }));
  return { lugar, solto, terra, abre, lidos, get total() { return todas.length; }, LUGARES, SOLTOS };
})();
window.CRONICA = CRONICA;
