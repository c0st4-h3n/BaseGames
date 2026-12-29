# Forcado: contrato entre os módulos

Leia primeiro o `DESIGN.md` (o que o jogo é). Este arquivo diz **como** as peças se encaixam. O código-fonte do núcleo é curto e comentado: na dúvida, leia.

## Donos dos arquivos

Cada arquivo tem um dono. **Não edite arquivo dos outros.** Precisou de algo no núcleo? Resolva no seu arquivo pelos ganchos (`J.on`, `J.filtros`, `J.estados`, `k.estados`, `J.quadros`). Se achar um **erro** no núcleo, faça a menor correção possível com a ferramenta de edição exata e cite no relatório final.

| Arquivos | Dono |
|---|---|
| `web/engine.js nucleo.js jogador.js inimigo.js som.js sons.js`, `blender/kit.py anima.py cena.py mats.py`, `ferramentas/`, `*.md` | núcleo |
| `web/bracos.js golpes.js` | combate do jogador |
| `blender/bracos.py g_*.py`, `web/assets/g_* bracos*` | arsenal |
| `web/inimigos/X.js`, `blender/X.py`, `web/assets/X.*` | quem faz o inimigo X |
| `web/npcs.js`, `blender/{duque,dita,quiteria,jonas,monge,caranguejo,chaleira}.py`, `web/inimigos/chaleira.js` | NPCs |
| `web/zonas/Z.js`, `blender/z_Z.py`, texturas novas `t_*` | quem faz a zona Z |
| `web/index.html ui.js historia.js` | interface e história |
| `web/mapa.js mundo.js pecas.js`, `blender/z_pecas.py z_horizonte.py`, `web/assets/{mundo,horizonte,chao_sitios}.json` | mundo aberto |
| `web/lugares.js`, `blender/z_lugares.py z_foras.py`, `web/assets/m_*.json` | lugares com nome e a parte de fora das áreas |
| `web/carta.js cronica.js` | o mapa que se abre com M e tudo o que se lê no mundo |
| `web/rosto.js`, `blender/caretas.py` | rostos |

Pinturas (`@painter`) e texturas novas ficam no seu próprio script. **Não rode git.** Não apague nada que não criou.

## Estilo (vale para tudo)

Fantasia sombria de PS2, 1999 a 2001. As referências estão em `$FERR/ref_1.jpg … ref_8.jpg` (abra pelo menos duas antes de modelar).

- Malha facetada de silhueta forte e estranha, com 1.500 a 3.500 triângulos (chefe até 6.000). Proporções tortas: mãos grandes, cabeça grande, ombros caídos.
- Textura pequena (512, chefe 768) pintada pelo kit com fotos e **manchas de alto contraste**; nada liso, nada neon. Pretos esmagados. Olhos que brilham com `glow`.
- A luz do jogo já pinta verde pela esquerda e violeta pela direita. Não pinte essas luzes na textura; use cores próprias (couro, osso, ferrugem, lã).
- Tecido fosco com cara de lã; metal enferrujado; ouro velho e sujo.
- JSON de personagem até uns 500 KB.

Referência de cores: quadro final com luminância mediana .14 a .19. Se o personagem aparecer claro demais, baixe `expo` no `build`.

## Coordenadas

| | Blender (kit) | Jogo |
|---|---|---|
| Personagem olha para | -Y | +Z com `yaw = 0` |
| Direita do personagem (`.R`) | x negativo | x negativo |
| Conversão | (x, y, z) | (x, z, -y) |
| Câmera do jogador | | `yaw = 0` olha para -Z |

Metros e segundos. Jogador: olhos a 1,52 m, raio .42, anda 3,9 m/s, corre 5,9, esquiva 2,2 m com .30 s invulnerável.

## Núcleo (`J`)

- `J.P` jogador: `x z y yaw pitch vx vz vida vidaMax fol oleo est et g gt inv agachado`. Estados: `livre golpe carga bloqueio esquiva come ferido tonto morto` (+ os que você registrar em `J.estados`).
- `J.S` save: `nivel cobres lascas atr nos forma selos paes forja flags mortos pegos perdidos altar zona`. Guarde progresso só em `J.S.flags`. `J.salva()` grava.
- Eventos: `J.on(nome, f)`: `aperta solta golpe acertou acerto ferido bloqueou esquivou morreu morte abriu acordou ataque chefe entra sai pega nivel lasca cobres descansa forma recalcula cura`.
- Tempo: `J.depois(s, f)`, `J.quadros.push(dt => …)` (some ao trocar de zona), `J.t`, `J.dt`.
- Mundo: `J.alt(x, z)`, `J.vista(x0, z0, x1, z1)`, `J.empurra(p, raio)`, `J.obstaculo({x,z,r}|{seg:[x0,z0,x1,z1,w]})`, `J.semObstaculo(o)`, `J.quebravel({peca, seg, por, aviso, f})`, `J.gatilho({x,z,r,id,f})`, `J.interagivel({x,z,r,texto,f,se})`, `J.item({...})`, `J.marca('nome')`, `J.z.pecas['nome']`, `J.vaiPara(zona, marca)`, `J.luzes()`, `J.apaga(luz)`.
- Dano: `J.fere({dano, de, x, z, bloqueavel, empurra, nome})` no jogador; `J.acerta(inimigo, {dano, postura, tipo, dx, dz, quebra})` no inimigo.
- Efeitos: `J.faisca(x,y,z,n,cor,{v,g,s,l,up,dir})` luminoso, `J.poeira(x,y,z,n,{cor,s,v,l,a})` opaco, `J.onda({x,z,r1,dur,dano,de})` anel no chão, `J.projetil({...})`, `J.brilha(p,cor,raio,força,dur)`, `J.treme(k)`, `J.congela(s)`, `J.lento(k,s)`.
- Câmera: `J.quadro(npc)` retrato, `J.semQuadro()`, `J.filma([{p,a,vai,a2,fov,t}], fim)` cena curta.
- Som: `SOM.toca('nome', x, z)`. Registre os seus com `SOM.def('nome', v => { SOM.ruido(vol*v, ataque, queda, f0, f1, 'lowpass'|'bandpass', q); SOM.tom(vol*v, ataque, queda, f0, f1, 'sine'|'sawtooth'|'square'|'triangle', atraso); })`. **Cada golpe tem um som de aviso próprio**, para se reconhecer de ouvido.
- Interface: `UI.nota(texto)`, `UI.aviso(titulo, sub, s)`, `UI.fala(npc, linhas, fim)`, `UI.abre('altar'|'arvore'|'loja'|'pausa', dados)`, `UI.chefe(e, titulo)`.

## Inimigo

`web/inimigos/X.js`:

```js
J.tipo('batedor', {
  malha: 'batedor', nome: 'Batedor', vida: 38, postura: 24, firmeza: 8,          // firmeza: postura mínima de um golpe para interrompê-lo
  vel: 2.1, velCorre: 4.2, giro: 5, raio: .42, altura: 1.75, esc: 1, visao: 12, cobres: 8, mat: 'carne', cor: [1,.5,.2], po: [.3,.2,.1],
  opt: { warm: .1, key: 1, fill: 1 },                                             // luz do personagem
  molas: { trapo: { k: 60, a: 7, g: 0, max: 50 } },                               // física em ossos soltos: panos, orelhas, correntes, rabo
  prefere: 1.8, rec: [.6, 1.3], reacao: .25, chama: 7,
  golpes: {
    pancada: { anim: 'pancada', dur: 1.15, dano: 16, alcTotal: 2.6,
      hits: [{ t: [.62, .72], alc: 1.9, arco: 45 }],                              // também { alc, larg } linha ou { raio, frente, lado } círculo
      giroAte: .5, giro: 4, avanco: [[.5, .66, .8]],                              // [t0, t1, metros, desvio em graus]
      de: [0, 1.6], ang: 40, peso: 2, cd: 0, rec: [.6, 1.1], som: 'batedor_esforco', eventos: [[.55, 'varrida']],
      bloqueavel: true, armadura: false, segue: null }                            // segue: nome do próximo golpe ou função(e)
  },
  cerebro(e, dt) { … },        // opcional; padrão J.cerebro: aproxima, ronda esperando a vez, golpeia
  estados: { meu: { entra(e,d){}, quadro(e,dt){}, sai(e){}, firme: true } },      // e.muda('meu')
  aoLevar(e, i) {}, aoMorrer(e) {}, sempre(e, dt) {}, nasce(e) {}, defesa(e, i) { return 1; }
});
```

Métodos úteis: `e.golpeia(n) e.anim(n, o) e.vai(x, z, v, dt) e.ronda(r, v, dt) e.vira(v, dt) e.anda(v, dt, ang, clipe) e.sorteia([nomes]) e.abre(dur) e.muda(estado)`, `e.c.ponto('hand.R', [x,y,z])` (posição no mundo), `e.d` distância, `e.da` desvio da frente, `e.fase`, `e.mem`, `e.emGuarda = true` (bloqueia de frente). Chefe: `chefe: true, titulo: '…'`; mude `e.fase` em `aoLevar`.

**O clipe roda no relógio do golpe**: o tempo do clipe é proporcional a `gt / dur`. Faça o clipe do Blender com a mesma duração de `dur` e o impacto visual exatamente em `hits[].t`.

Clipes que o núcleo procura: `idle walk corre lado ladoE re alerta dor aberto morre guarda` + os golpes. Todo inimigo precisa ter pelo menos idle, walk, alerta, dor, aberto, morre e um clipe por golpe.

## Animação: a queixa número um do protótipo foi "mal animado"

Use `blender/anima.py` (leia os comentários). O que cada clipe precisa ter:

1. **Fluxo**: `chaves()` sem `ease` atravessa as poses sem parar; use `acel` só na descida do golpe e `freia` na chegada.
2. **Antecipação em contramovimento** com o corpo todo: quadril, tronco, cabeça, braço. O peso muda de pé.
3. **Impacto rápido**: 2 a 4 quadros da preparação ao fim do arco. O golpe passa do ponto e volta.
4. **Pés firmes**: `planta()` nos golpes, `anda()` nas passadas (pé não escorrega; `vel` do clipe vai nos metadados).
5. **Atraso**: `arrasta()` em cabeça, mãos, antebraços; `molas` no JS para panos, correntes, orelhas.
6. **Duas mãos na arma**: `segura()`, com `cabo=(p0, p1)` para a mão escorregar pelo cabo em vez de soltar.
7. **Idle vivo e com personalidade**: respiração, peso trocando de lado, um tique próprio. 3 a 5 s de laço.
8. **Silhuetas de preparação diferentes** entre os golpes do mesmo inimigo.
9. Morte com peso, não só "deitar".

```python
from kit import *; from mats import *; from anima import *
bones = humanoid(...) + [('trapo', 'hips', (0, .1, .9), (0, .15, .4))]; E = Esq(bones)
idle = arrasta(lambda t: ({'chest': (2 * S(t / 3.2), 0, 1.5 * S(t / 3.2, .2)), 'head': (…)}, (0, 0, -.008 + .008 * S(t / 3.2))), {'head': .12}, dur=3.2)
walk = anda(E, 1.0, 1.4, lambda f: ({'hips': (4, 0, 7 * S(f)), 'chest': (5, 0, -9 * S(f))}, (.02 * S(f), 0, .02 * abs(S(f, .25)) - .03)))
panc = segura(E, planta(E, chaves([(0, {}), (.42, prep, (0, .08, -.04)), (.55, prep2, (0, .10, -.05)), (.66, golpe, (0, -.25, -.12), 'acel'), (.80, golpe2, (0, -.27, -.13), 'freia'), (1.15, {})]),
       {'foot.L': [(0, (0, 0), 0), (.45, (0, 0), 0), (.62, (0, -.35), 0), (.95, (0, -.35), 0), (1.15, (0, 0), 0)]}))
anims = {'idle': (3.2, 1, planta(E, idle)), 'walk': walk, 'pancada': (1.15, 0, panc), …}
if __name__ == '__main__': build('batedor', parts(), bones, 512, anims=anims)
```

## Zona

`blender/z_Z.py` usa `cena.py` (modelo pronto e curto: `blender/z_teste.py`). `web/zonas/Z.js`:

```js
J.zona('coutada', { nome: 'A Coutada', arquivo: 'z_coutada', frase: 'texto da tela de carregamento', interior: false,
  climas: [{ x, z, fog: [r,g,b], fog2, ceu, perto: 5, longe: 60, lua, amb, chao }], nevoa: [[x, z, raio]],
  personagens: ['sabujo'],                                     // malhas extras a carregar
  inimigos: [{ tipo: 'batedor', em: 'bat1', id: 'bat1', rota: ['r1', 'r2'], unico: false, se: S => true }],
  npcs: [{ ...NPCS.duque, em: 'duque', falar: HIST.fala('duque') }],
  altares: [{ em: 'altar', id: 'vila' }], itens: [{ id: 'l1', em: 'segredo1', lascas: 1, texto: 'Pegar a lasca' }],
  saidas: [{ em: 'saida', para: 'vila', chega: 'de_coutada', texto: 'Voltar à vila', auto: false }],
  gatilhos: [{ em: 'arena', r: 5, id: 'montaria', f() {…} }], entra() {…}, sai() {…}, quadro(dt) {…} });
```

`em` é o nome de uma `marca()` do cenário. Marcas de chegada usam `rot` olhando para dentro da zona, na convenção de personagem.

**Marcas combinadas** (quem faz a zona cria; os outros contam com elas):

- `canil`: inicio, espantalho, duque, sabujo_treino, saida, de_vila
- `vila`: de_canil, de_coutada, altar, monge, dita, quiteria, caranguejo, saida_canil, saida_coutada, segredo1, segredo2
- `coutada`: de_vila, de_pavilhao, altar_acampamento, jonas, chaleira, montaria (centro da arena), entrada_montaria, saida_vila, saida_pavilhao, segredo1 a 3; peças: barricada_atalho, barricada_segredo, portao_montaria, pedra1 a pedra5 (na arena), gaiola
- `pavilhao`: de_coutada, altar, barao (centro da sala), entrada_barao, saida_coutada, segredo1; peças: porta_barao, lustre1, lustre2

## História e estado

`HIST.fala('quem')` devolve a função usada em `falar`. `HIST.objetivo()` devolve o texto do objetivo. Flags em `J.S.flags`:
`treino` (0 a 5), `treino_feito`, `falou_dita`, `missao_jonas`, `jonas_solto`, `jonas_entregue`, `chaleira_visto`, `chaleira_vencido`, `montaria_morta`, `barao_morto`, `selo_entregue`, `atalho_aberto`.
Selo: `J.S.selos.javali = 1` ao vencer o Barão. NPCs: `NPCS.{duque, dita, quiteria, jonas, monge, caranguejo}` em `web/npcs.js`, cada um com `malha nome chamo quadro opt raio esc`.

## Ferramentas (rode de qualquer pasta)

Há uma fila para a máquina toda (4 núcleos): 2 Blenders e 2 navegadores por vez. Espere a vez; não a contorne.

| Comando | Para quê |
|---|---|
| `ferramentas/bl.sh nome` | roda `blender/nome.py` e grava em `web/assets/` |
| `ferramentas/filme.sh inimigo TIPO CLIPE saida.jpg [quadros] [ângulo] [0.3-0.8]` | folha de contato do clipe |
| `ferramentas/filme.sh golpe TIPO GOLPE saida.jpg` | o golpe visto pelos olhos do jogador; quadros de acerto marcados |
| `ferramentas/filme.sh mao CLIPE saida.jpg [forma]` | clipe dos braços |
| `ALVO=tipo ferramentas/filme.sh jogada atk,atk,pesado+ saida.jpg [forma] [nos]` | sequência real do jogador |
| `ferramentas/foto.sh 960x540 "arena=tipo" "saida.png=>código JS"` | foto depois de rodar código (`J`, `n(quadros)`, `toca('atk')`, `aperta/solta`) |
| `ferramentas/robo.sh TIPO [pessoas] [forma] [nos] [nivel] [novato\|medio\|bom]` | jogadores simulados com reação humana: tentativas até vencer e dano por golpe |

| `ferramentas/mundo.sh 800x450 PASTA "nome:x,z,giro[,inclina]" ...` | fotos do mundo aberto em qualquer coordenada (`SEMMAO=1` esconde os braços) |
| `ferramentas/anda.sh "canil,coutada:-1"` | percorre estradas a pé e acusa buraco no chão, degrau, obstáculo e quadro lento |
| `ferramentas/t_mundo.sh` | regras do mundo: morrer longe, recuperar cobres, altares, viagem, continuar do ponto exato |
| `ferramentas/pesa.sh` | triângulos e chamadas de desenho em pontos do mundo |
| `ferramentas/jornada.sh RAMO PERFIL ATÉ SALTO` | um robô joga a história; dá para rodar as partes ao mesmo tempo |
| `ferramentas/t_zonas.sh` | marcas alcançáveis em cada área |
| `ferramentas/t_paredes.sh` | empurra o jogador contra toda parede: com a trava (`J.cruzou`), zero travessias |
| `ferramentas/letras.py`, `ferramentas/pacote.sh saida.zip` | embute as letras; monta o zip completo do projeto |

Salve imagens de teste no seu diretório: `$FERR/<seu nome>/`. Olhe as folhas de contato com a ferramenta de leitura de imagem: **ninguém julga animação sem ver**.

## Pronto é quando

- Você **olhou** folhas de contato de cada clipe e golpe, corrigiu o que estava duro, deslizando ou atravessando, e olhou de novo.
- `filme.sh golpe` mostra a preparação legível e o impacto visual no quadro marcado.
- `robo.sh` dentro da meta. Comum, sozinho, nível 1: o jogador médio vence na primeira e perde de 10 a 40 de vida. Guardião (nível 3): mediana de 2 a 3 tentativas. Barão (nível 5): mediana de 2 a 4. Nenhum golpe responde por mais de metade do dano. O robô é aproximado: use bom senso.
- Zero ERRO no console.
- Relatório final curto: o que fez, o que mediu, o que ficou devendo, mudanças no núcleo.

## Mundo aberto

`web/mapa.js` (**MAPA**, dados e contas, sem Three.js, roda também no Node) e `web/mundo.js` (**MUNDO**, malhas, colisão, encontros).

- **Mundo e área.** Coordenada do mundo = coordenada da área + `MAPA.SITIOS[id].{x,y,z}`. O jogo inteiro continua em **coordenadas da área ativa** (`J.z`): quem anda entre as áreas troca de área ativa sem perceber, e tudo que é móvel é deslocado de uma vez (`MUNDO.ativa`). Por isso as zonas, os chefes e as marcas não mudaram. Passar de um para o outro: `MUNDO.doMundo(x, z)` e `MUNDO.noMundo(x, z)`.
- **Chão.** `MAPA.chao(x, z, o)` devolve altura, trilha, calçada, rocha, tinta e pesos das terras. Emenda sozinho: terreno gerado, chão das áreas do Blender (`chao_sitios.json`, feito por `ferramentas/chao_sitios.py`), estradas e lugares aplainados.
- **Pedaços** de 24 m nascem à frente e somem atrás. Três níveis de malha. Plantas e pedras são instâncias.
- **Lugares.** `MAPA.LUGARES` (com nome) e `MAPA.daQuadra` (sorteados, um por quadra de 92 m). O campo `peca` é o modelo.
- **Peças.** `web/assets/mundo.json`: `{ pecas: { nome: { r, alto, col, seg, luz, g: { material: malha } } } }`. Origem no chão, frente para +Z do jogo. `col` [[x, z, raio]], `seg` [[x0, z0, x1, z1, meia largura]], `luz` igual à das zonas, `malha` igual à das zonas (`p` cm, `n` ×50, `uv` ×200, `c` sombra ×50, `i`), em listas ou em base64 como na Coutada. Lugares grandes ficam em arquivo próprio, `m_<peca>.json`, mesmo formato de uma peça, mais `marcas` e `pecas` móveis se precisar.
- **Save.** Mortos e itens do mundo ficam em `S.mortos.mundo` e `S.pegos['mundo:...']`. Lugares achados em `S.achados`, terreno visto em `S.visto`.
- **Estradas.** `MAPA.ESTRADAS`: `tipo` (talha, trilha ou apagada), `larg` e pontos `p`. A cor clara do leito e a beirada escura saem de `chao`; o capim que emoldura sai de `planta` em `mundo.js`. Mudou um traçado: rode `anda.sh` nos dois sentidos.

## Rostos

`web/rosto.js` (**ROSTO**) mexe a face de todos os personagens sozinho: pisca, olha para o jogador, reage a golpe. A boca acompanha as letras da fala, no ritmo em que o texto aparece.

- `ROSTO.diz(dono, texto, { e })` faz falar; `e` é a expressão. O diálogo da interface já chama.
- `ROSTO.cara(dono, 'riso .8', segundos)` força uma expressão. `ROSTO.cps(dono)` é a velocidade da boca, em letras por segundo.
- Personagem novo ganha rosto incluindo as caretas de `blender/caretas.py` no script dele. Veja `blender/dita.py`.

## Mapa e leituras

- `web/carta.js` (**CARTA**) pinta o mapa em pergaminho a partir de `MAPA` e só mostra o que foi visto (`S.visto`, `S.achados`).
- `web/cronica.js` (**CRONICA**) guarda os textos: `CRONICA.lugar(id).ler[i]` responde às marcas `ler1` a `ler4` do modelo, `CRONICA.solto(q)` escolhe o texto dos lugares sem nome.

## Casa nova, na ordem

1. `blender/z_<area>.py` e os inimigos, como nas áreas atuais.
2. Entrada em `MAPA.SITIOS` no ponto onde hoje está o portão da casa (`sapo`, `coruja` ou `lampreia` em `MAPA.LUGARES`), e `ferramentas/chao_sitios.py` para o chão.
3. `web/zonas/<area>.js`, falas em `historia.js`, script em `index.html`.
4. `anda.sh`, `t_mundo.sh` e `jornada.sh`.
