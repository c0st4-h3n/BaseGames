# Falas e sons da 0.4

Lido em dezembro de 2026, antes de escrever.

## O que li

- **João-de-barro.** O casal levanta o ninho junto, um de cada vez, com barro, palha e capim; leva cerca de um mês. Pode ter mais de um ninho ao mesmo tempo. [InfoEscola](https://www.infoescola.com/aves/joao-de-barro/)
- **A porta contra o vento é lenda.** Um estudo com ninhos numa cidade do Centro-Oeste não achou ligação entre a porta e o vento. [Iheringia](https://www.scielo.br/j/isz/a/RqFW4xhR7DwSkBXCz67vmHq/) (li o resumo da busca, não o artigo)
- **Canta em dueto com o par**, e o dueto serve para cuidar do lugar. [Estudo de campo](https://pmc.ncbi.nlm.nih.gov/articles/PMC6972807) (idem)
- **Fala curta que repete.** Melhor soar como o meio de uma conversa do que como aviso; manias leves, porque a exagerada cansa na terceira vez; ligar a fala ao que a pessoa está fazendo. [Game Developer](https://gamedeveloper.com/design/adding-life-to-worlds-with-dialogue-barks)
- **Árvore caindo.** Cinco tempos: estalo, rangido enquanto tomba, copa passando pelas folhas, um baque só, e farelo assentando. [Morphic](https://morphic.com/resources/sounds/tree-falling-sound-effects)
- **Som que repete.** A Godot tem o `AudioStreamRandomizer`, que evita tocar o mesmo duas vezes. [Godot 4.8](https://docs.godotengine.org/en/4.8/classes/class_audiostreamrandomizer.html)

## O que mudou na decisão

- **O assobio do Mestre João é a primeira voz de um dueto.** Ele deixa um espaço vazio, e a amizade é a história de quem canta a outra parte. O som `assobio_joao` para no ar do mesmo jeito.
- **Ele desmente a lenda do vento** ("Eu viro é para onde passa gente") em vez de repetir.
- **A pausa da Mimosa caiu pela metade.** A primeira versão tinha " ... " em 72 das 116 falas, e a mania engolia o texto. Ficaram 31 com a pausa no meio.
- **A obra tem 10 falas, e não 2.** Uma terra leva de 2 a 4 dias, e a pessoa passa por ele várias vezes.
- **`arvore_cai` tem 2,3 s e os cinco tempos;** o baque é de massa, sem estouro.
- **Três gravações por ferramenta, sem `AudioStreamRandomizer`.** O `Som.tocar` já sorteia por `VARIOS` e muda o tom de leve. Mais um jeito de fazer o mesmo não compensa.

## Escolhas de nome

- A bigorna do Seu Zeca se chamava **Dalva**. Agora é **Firmina**: Dalva é a fiandeira.
- "Bento", sugerido para parente da Mimosa, já é o Sapo. Os nove parentes têm nome de coisa ou de jeito, que serve a qualquer um: Canjica, Sossego, Pingo, Neném, Pipoca, Treze, Cochicho, Retalho e Fiapo.
- As falas novas dos doze de sempre entraram **no fim** de cada arquivo. O save guarda o número da linha já ouvida, e no meio ele passaria a apontar para outra.
