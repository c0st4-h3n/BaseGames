# Revisão da 0.4: o que foi lido e o que mudou

Lido pelo resumo da busca, sem abrir página por página. O que decidiu foi sempre o teste.

**Fechar e abrir não pode mudar a partida**

- Lido: jogos que refazem a partida comparam o estado inteiro a cada tantos passos e param no primeiro lugar em que difere; guardar, abrir, repetir e conferir é o teste mais usado. [Tickwise](https://docs.rs/crate/tickwise/0.1.0), [Archon, guardar e abrir](https://forgottenhistory.github.io/Archon-Engine/Docs/Engine/save-load-architecture.html), [Fortress Rollback](https://wallstop.github.io/fortress-rollback/specs/determinism-model)
- Mudou: `revisao_040_longa` compara o arquivo inteiro toda noite, por quatro caminhos (dormir, fechar e dormir, acordado passo a passo, fechar num passo sorteado), e diz o primeiro campo que difere.
- Vinte sortes de quarenta dias: nenhuma diferença.

**Arquivo estragado**

- Nada de útil na busca sobre estragar arquivo de jogo ao acaso.
- Feito assim mesmo: troca, apaga ou repete de um a seis lugares do arquivo, abre, guarda, abre de novo e dorme nas duas cópias. Ficou no mesmo teste.

**Memória que não volta**

- Lido: `RefCounted` em círculo não se solta sozinho; um dos lados tem de ser fraco ou ser desfeito à mão. [RefCounted](https://docs.godotengine.org/pt-br/4.x/classes/class_refcounted.html), [WeakRef](https://docs.godotengine.org/en/4.0/classes/class_weakref.html), [fórum](https://forum.godotengine.org/t/conditions-that-cause-memory-leaks/95406)
- Mudou: a vila viva desfaz o círculo dela quando sai da cena. O teste fecha a cena e pergunta a um `WeakRef` se o mundo se foi.

**Obra e dia de festa**

- Lido: em *Stardew Valley* a Robin não trabalha em dia de festa, e a obra leva um dia a mais. [Wiki, loja da Robin](https://stardewvalleywiki.com/Carpenter's_Shop), [GINX](https://www.ginx.tv/en/how-long-does-construction-take)
- Aqui o João também para na festa. A regra ficou; o que mudou foi a conta de "faltam 3 dias", que não pulava a festa.
- Não confirmado: como outros jogos mostram os dias que faltam.
