# BucketOptions

Ajustes do balde, no mesmo popover do BrushSettings (abre ao tocar de novo no balde ativo). Responde à pergunta "quantos pixels ele pega" com quatro ajustes, em palavras do dia a dia.

- **Tolerância de cor** (0–100%): quanto a cor pode variar e ainda entrar. Extremos explicados no Slider: "Só a cor exata" · "Atravessa degradês".
- **Fechar falhas** (0–12 px): aberturas no contorno até esse tamanho seguram a cor.
- **Expandir por baixo da linha** (0–4 px): a cor entra um pouco embaixo do traço e some a borda branca.
- **O balde enxerga** (Segmented): "Esta camada" (só a linha da camada atual) ou "Todas as camadas".
- Padrão: 20%, 4 px, 2 px, Todas.
- A prévia aparece na folha enquanto o dedo ou a caneta estiver encostado; soltar pinta. Arrastar para outro lugar muda a área antes de soltar.
- Se a área encostar na borda da folha, aparece a nota `am-note` em `warning` dizendo o que fazer. A cor é aplicada mesmo assim (dá para desfazer).
- Embaixo, as mesmas cores do BrushSettings (paleta + "Outra cor"): o balde e o pincel usam a mesma cor atual.
- O balde numa camada de linha sem camada de cor cria a camada de cor sozinho e avisa num toast; a linha nunca é pintada.
- Paredes para fechar falhas: até o traço bem fraquinho (as pontas afinadas de um contorno) conta como parede, para um círculo feito num traço só segurar a cor no padrão.
