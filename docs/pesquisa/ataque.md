# Pesquisa: a noite de ataque

## Replay com o que a pessoa fez
- **Escolha:** continua sendo re-simulação. Guarda a foto do anoitecer, a semente e a lista `ajudas` (`[passo, tipo, x em mm, y em mm]`). A posição vai em milímetros inteiros, e a ajuda ao vivo já usa o número arredondado: o que valeu é o que ficou escrito.
- **Por quê:** é a receita que se repete (entrada por passo + semente, passo fixo e uma soma de conferência por passo para achar onde separou). `Ataque.impressao()` faz o papel da soma, e os testes comparam em cada passo.
- Links: [Determinismo entre plataformas em Frontier, GDC 2024](https://media.gdcvault.com/gdc2024/Slides/GDC+slide+presentations/Pollard_Bradley_CrossPlatformDeterminism+2024-03-26+09.34.19.pdf), [Osmos e o ponto flutuante](https://www.gamedeveloper.com/programming/osmos-updates-and-floating-point-determinism), [determinismo em GDScript](https://forum.godotengine.org/t/gdscript-determinism/108246), [replay que separa](https://bugnet.io/blog/how-to-fix-a-replay-system-that-desyncs) (deste só li o resumo da busca; a página não abriu).
- **Não confirmado:** a mesma noite com o mesmo resultado em arm64 e x86. As posições são `float`. O replay só tem garantia no aparelho (e na versão do jogo) em que a noite aconteceu.

## Caminho para muitos inimigos em celular
- **Escolha:** um campo de distância por jeito de andar, com filas por distância (Dial), porque os custos são inteiros pequenos. Quando some um alvo ou cai uma cerca, só o pedaço que dependia dele é refeito. Se mais de 1/8 do mapa ficou sem caminho, refaz inteiro, que sai mais barato. No começo da noite nasce um campo por passo.
- **Por quê:** o campo atende 1 ou 20 inimigos quase pelo mesmo preço, e refazer 64 × 48 a cada planta comida não cabia. O limite de 1/8 veio de medir: o conserto de quase tudo custava o triplo de refazer.
- Links: [campos para tower defense](https://www.redblobgames.com/pathfinding/tower-defense/index.html), [Warzone 2100: guardar por alvo, adiar e refazer em parte](https://github.com/Warzone2100/warzone2100/pull/3078), [Photon Quantum, flow fields](https://doc.photonengine.com/quantum/current/addons/flow-fields/overview), [listas empacotadas em Godot](https://forum.godotengine.org/t/typed-vs-packed-array/3619).
- **Medido neste computador** (menor de 7 repetições por passo, 4 bestas, 22 cercas): fazenda do começo, 0,08 a 0,15 ms por passo em média e pior de 1,8 ms; oito terras vivas, 0,11 a 0,19 ms e pior de 11 ms. Começar a noite: 2 a 4 ms. Um passo dura 100 ms.
- **Não confirmado:** o tempo num celular fraco. Não medi em aparelho nenhum, nem achei fonte com número para GDScript em aparelho barato.

## Ajudar sem combate
- **Escolha:** quatro ajudas com espera em vez de custo (só o apito gasta), sempre perto da coisa, sem mira e sem reflexo. Um botão grande com o melhor a fazer dali, e a frase do que impede.
- **Por quê:** espera curta mantém a pessoa andando e escolhendo; custo faz guardar para depois. E a defesa montada de dia tem que continuar sendo o principal.
- Links: [Defender's Quest: foco e pensar em vez de clicar rápido](https://gamedeveloper.com/design/optimizing-tower-defense-for-focus-and-thinking---defender-s-quest), [Kingdom Rush: habilidade com espera](https://www.gamedeveloper.com/design/kingdom-rush---the-wonderful-campaign-level-design), [Dungeon Defenders 2: consertar a defesa no meio da onda](https://wiki.dungeondefenders2.com/wiki/Defense).
- **Medido** (5 sementes × 10 semanas; planta 1, item 1, máquina 2): sem defesa 13,8 de estrago dormindo e 12,7 ajudando; uma besta só, 12,4 e 7,7; defesa cuidadosa, 2,8 e 1,0.
- A lanterna sozinha zerava o estrago nas primeiras contas. Por isso o mesmo inimigo só cai três vezes nela, e quem foge espera na beirada e volta.
- **Não confirmado:** se é gostoso de jogar. O ajudante automático anda reto e nunca erra o botão; uma pessoa deve render menos.
