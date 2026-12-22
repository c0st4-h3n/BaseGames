# Suggestion

Padrão "Sugestão do Animô": um traço tracejado na folha que mostra o que o app propõe (o formato da boca, a pose do braço, o contorno de uma parte) para o usuário desenhar por cima.

- Traço `suggestion-ink`, tracejado 7/6, 3 px, com `opacity-suggestion` (0.4). Fica acima da referência e abaixo do desenho atual.
- Na etapa Rosto o tamanho e o lugar vêm da boca (ou do olho) que a pessoa já desenhou. **Usar a sugestão** transforma o tracejado em traço, na cor e na grossura do desenho dela; **Completar as que faltam** faz isso com todas de uma vez. Dá para desfazer.
- Controlado por um Toggle no palco: "Sugestão do Animô".
- Some sozinho quando o usuário termina o traço sobre ela, ou ao trocar de passo do guia.
- A sugestão nunca entra no arquivo final nem na exportação. É só um guia, como o papel vegetal.
- Ao separar uma parte, a linha que ela levou da parte de baixo (a linha do ombro, quando sai o braço) aparece tracejada no lugar dela; **Completar** devolve essa linha para a parte de baixo.
