# AudioRecorder

Grava a voz pelo microfone ou traz um áudio pronto (uma mensagem do WhatsApp, um arquivo). Fica no painel da etapa Rosto.

- **Vazio**: "Gravar a voz" (`primary`) e "Importar" (`secondary`).
- **Gravando** (`is-recording`): borda e onda em `accent`, ponto e "Gravando", o tempo e o limite ("0:03 de 1:00", `tabular-nums`) e **Parar**. Para sozinho no limite.
- **Sincronizando**: "Ajustando as bocas…" no lugar dos botões.
- **Pronto**: nome, duração, a onda, **Ouvir** (vira **Pausar**), gravar de novo, importar outro e apagar. Apagar dá para desfazer.
- O silêncio do começo e do fim sai sozinho.
- **Problema** (`problem`, em `warning`): diz o que houve e o que fazer ("O microfone está bloqueado. Libere em Ajustes do Android › Apps › Animô › Permissões."). Importar continua funcionando.
- **Grande** (`am-voice`): no modo guiado, um microfone redondo de 72 px (`am-mic`) e ao lado "Usar um áudio". Gravando, o microfone vira o quadrado de parar e a onda anda; depois, "Gravar de novo" e a onda da fala.
- O áudio nunca sai do tablet: gravação, sincronia e exportação rodam nele.
- A gravação é anunciada (`aria-live`) ao começar e ao parar; a onda é só visual.
