# Dialog

Janela que pede uma decisão ou poucos dados (criar projeto, renomear, confirmar apagar).

- Véu `scrim` atrás; cartão `surface`, borda `line`, raio `radius-lg`, `shadow-popover`, padding `space-6`, até 440 px de largura.
- Título `title-lg` em forma de pergunta ou de ação ("Novo projeto", "Apagar “X”?"); texto em `ink-muted` dizendo a consequência.
- Ações à direita: secundária "Cancelar" primeiro, a ação depois. Ação destrutiva é `danger` com ícone e palavra, nunca o accent.
- Fecha com "Cancelar", com o botão voltar do Android e tocando no véu (menos em confirmações de apagar). O foco vai para o primeiro campo ou para "Cancelar".
