# V1: contratos da tela (segunda leva)

> 28/12/2026. Continua [V1.md](V1.md). Aqui está quem mostra o quê e como as partes se falam, para seis frentes trabalharem ao mesmo tempo sem se atropelar. `principal.gd` é da sessão principal: os encaixes já estão lá. Faltou um? Escreva no relatório o trecho exato.

## Como as partes se falam

- **Tela só lê o mundo e chama comando do mundo.** Nenhuma regra em tela. Quem precisa de alguém de fora emite `pediu(o_que, dados)`, e a principal resolve.
- Toda tela nova é filha de `Painel` (`interface/painel.gd`): `montar(mundo)` uma vez, `abrir(dados)` toda vez, `fechou`, `voltar() -> bool` para o botão do celular.
- `pediu` aceita: `&"tela" {qual, …}` · `&"recado" {frase}` · `&"gesto" {id, gesto, item?}` (vizinho faz) · `&"heroi" {gesto, alvo?, mao?}` · `&"camera" {onde, largura}` (`{}` devolve) · `&"construir" {onde?, aba?, id?}`.
- O jogo para enquanto uma tela está aberta, menos as animações (`Compasso`).
- Ações do botão grande: as da roça, mais `conversar`, `mesa`, `banca`, `carinho`, `laboratorio`, `dormir`; dentro de casa `dormir`, `vestir`, `arrumar`, `sair`. O **botão pequeno** (`hud.mostrar_segunda`) traz a segunda coisa do mesmo alvo: `presentear`, `carinho`, `entrar`.
- 12 poses por segundo para tudo que é de massa (`Compasso.bateu`); câmera, dedo e painel são lisos.
- Texto: português do Brasil, frase curta, sem gênero para quem joga. Toque mínimo 96 pontos em tela de 1600 × 720; nada importante a menos de 48 pontos da borda nem embaixo do recorte.

## As seis frentes

| Frente | Arquivos | O que entrega |
|---|---|---|
| **Vizinhos** | `visual/{vila_viva,morador}.gd`, `testes/vizinhos.gd` | Os 12 na rua: rotina, andar, trabalhar, gestos, conversa, festa, chegada no portão |
| **Lugar vivo** | `visual/{cenario,ambiente,roca,oficina,lotes,acervo,efeitos,materiais,sinais}.gd`, `*.gdshader`, `testes/lugar.gd` | Estações, terra seca que revive, máquinas e bichos da criação, enfeites que mexem, cor, luz, peso |
| **Telas da vila** | `interface/painel_{conversa,mesa,caderno}.gd`, `testes/telas_vila.gd` | Conversa, presente, pedido, mesa, banca, cartas, vizinhos, terras, calendário, álbum |
| **Telas da fazenda** | `interface/{hud,estilo,painel_caixote,painel_construir,painel_laboratorio,painel_manha,painel_pausa}.gd`, `construir.gd`, `interface/icones/`, `interface/fotos/`, `testes/{telas,telas_fazenda}.gd`, `jogo/ferramentas/fotografar.gd` | Barra por estação, vender/sementes/loja/cidade, 110 peças para construir, foto de cada peça |
| **Personagem e casa** | `interface/painel_criar.gd`, `por_dentro.gd`, `visual/personagem.gd`, `visual/boneco.gd`, `testes/casa_na_tela.gd` | Criar o personagem, guarda-roupa, quarto por dentro, arrumar móveis |
| **Noite** | `assistir.gd`, `interface/painel_assistir.gd`, `visual/{invasao,ressecados}.gd`, `testes/noite.gd` | Ajudar sem lutar, inimigos novos, Grandão, replay com a sua ajuda |

## Encaixes (nomes que não mudam)

- `VilaViva`: `montar(mundo, cenario, ambiente, efeitos)`, `perto(lugar, frente) -> {id, onde}`, `reagir(id, gesto, item)`, `encarar(id, lugar)` (`""` solta todos), `onde(id)`, `refazer()`, `recolher(sim)`.
- `PorDentro`: `montar(mundo, ambiente, efeitos)`, `entrar(heroi)`, `sair()`, `perto(lugar, frente) -> ação`, `seguir(quem, delta)`, `arrumar()`, `aberto`, sinal `saiu`.
- `telas`: `&"conversa" {id, presente: bool}` · `&"mesa" {aba: &"mesa"|&"banca"}` · `&"caderno" {aba?}` · `&"criar" {primeira: bool}`.
- `ambiente.chegar_perto(onde, largura)`; `Acervo.figura(id)` para todo ícone ou foto.
- `construir.abrir(onde, aba, id)`: já com uma peça na mão (pôr a casa de quem chegou: `aba "vila"`, `id "casa_<morador>"`).

## Conferência
Cada tela e cada bicho: foto em 1600 × 720 e em 2400 × 1080 com recorte, olhada de verdade; teste com toque na posição certa (`_apertar`, `_dedo` em `testes/telas.gd`); nada cortado nem por cima de outro; texto cabe; abrir e fechar 30 vezes não junta nó.
