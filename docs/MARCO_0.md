# Marco 0: prova no celular

> Começou em 28/12/2026. Pergunta que este marco responde: **a massinha em stop motion roda bem num celular de verdade?**

## O que tem no APK

- Uma fazenda, o personagem que anda com o polegar, a vaca e os **Ressecados** indo atacar a plantação. Eles comem, desmontam e voltam pela borda, sem estragar nada de verdade.
- **Fazer o teste:** passa sozinho por 9 situações em 1 min 40 s e mostra o resultado. **Copiar relatório** deixa o texto pronto para colar na nossa conversa. Nada sai do aparelho sozinho.
- **Ajustes:** liga e desliga cada efeito, para você sentir a diferença na hora.

**Ainda não tem:** plantar, colher, construir, som, salvar. Também dá para atravessar os Ressecados andando. Isso é dos próximos marcos.

![A cena da prova rodando na Godot](imagens/marco0.jpg)

*Imagem tirada da Godot aqui no computador, no mesmo renderizador do celular. Mostra o visual, não a velocidade.*

## Como testar

1. Instalar o APK e abrir com o celular **deitado**.
2. Andar um pouco com o polegar na esquerda. Reparar se a resposta é na hora.
3. Tocar em **Fazer o teste** e não mexer até acabar.
4. Tocar em **Copiar relatório** e colar aqui.
5. Em **Ajustes**, comparar *Andar: Liso* com *Em passos* e as *Poses por segundo*. Essa parte é gosto, e quem decide é você.

Dica: teste sem o modo de economia de bateria, que limita a velocidade. Se sair do jogo ou puxar as notificações no meio, o teste para, e é só fazer de novo. O último relatório fica guardado em *Ajustes*.

**Passa se** o pior ataque (noite, 18 Ressecados, tudo ligado) segura 30 quadros por segundo no começo **e** de novo no fim, com o celular já quente. Segurar quer dizer:

- média de 30 quadros por segundo (29,5 já conta como 30);
- no máximo 1% de quadros lentos, que são os que passam de 37 ms. Um quadro certinho de 30 leva 33 ms, e perder uma troca de tela leva 42 ms ou mais;
- nenhum engasgo acima de 100 ms.

## O que escolhi na Godot, e por quê

Pesquisado antes de escrever o código, na documentação da 4.8.

| Assunto | Escolha | Referência |
|---|---|---|
| Direcional | `VirtualJoystick`, que já vem na Godot, no modo que nasce onde o dedo encosta | [VirtualJoystick](https://docs.godotengine.org/en/4.8/classes/class_virtualjoystick.html) |
| Poses do personagem | `AnimationMixer` em modo manual. Um relógio único bate 12 vezes por segundo e a animação pula para o meio da pose seguinte | [AnimationMixer](https://docs.godotengine.org/en/4.8/classes/class_animationmixer.html) |
| Poses dos inimigos | Cada pose é um modelo pronto, com um lote por pose. Inimigo a mais não aumenta o número de desenhos | [MultiMesh](https://docs.godotengine.org/en/4.8/tutorials/performance/using_multimesh.html) |
| Cenário | Lotes de até 9 metros, para sumirem da conta quando saem da tela | [Otimizar 3D](https://docs.godotengine.org/en/4.8/tutorials/performance/optimizing_3d_performance.html) |
| Material | Um só para tudo: cor no vértice e relevo de massa em textura repetida | [Shader espacial](https://docs.godotengine.org/en/4.8/tutorials/shaders/shader_reference/spatial_shader.html) |
| Sombra de contato | Pintada no modelo e no chão, porque o Mobile não tem SSAO | [Renderizadores](https://docs.godotengine.org/en/4.8/tutorials/rendering/renderers.html) |
| Bordas lisas | MSAA 2x, que suaviza justamente contorno de modelo | [Suavização](https://docs.godotengine.org/en/4.8/tutorials/3d/3d_antialiasing.html) |
| Nitidez do 3D | Escala simples (bilinear). O FSR pode custar mais do que economiza em celular fraco | [Escala de resolução](https://docs.godotengine.org/en/4.8/tutorials/3d/resolution_scaling.html) |
| Ritmo de quadros | Ajuste automático desligado neste APK. Por padrão a Godot rebaixa sozinha para 30 cravados quem roda entre 40 e 60, e o teste mostraria sempre 60 ou 30. No jogo final dá para religar | [Ajustes do projeto](https://docs.godotengine.org/en/4.8/classes/class_projectsettings.html) |
| Texturas do relevo | Compactadas e com versões menores para longe, senão o relevo cintila e pesa | [Importar imagens](https://docs.godotengine.org/en/4.8/tutorials/assets_pipeline/importing_images.html) |
| Engasgo na primeira vez | Nada extra: no Mobile a Godot já prepara os shaders antes. O teste ignora os 3 primeiros segundos de cada situação | [Compilação de shaders](https://docs.godotengine.org/en/4.8/tutorials/performance/pipeline_compilations.html) |

## Instalar o APK em 2027

Conferi de novo a regra do Google em 28/12/2026. Hoje a exigência de desenvolvedor verificado vale para as lojas participantes. A ampliação para todos os países e todas as formas de instalar [acontece ao longo de 2027](https://developer.android.com/developer-verification), a partir de janeiro. O Google não publicou o dia em que isso chega ao APK instalado direto no Brasil.

- **Agora:** é para instalar normal.
- **Se um dia bloquear:** existe a [conta gratuita de distribuição limitada](https://developer.android.com/developer-verification/guides/limited-distribution), para até 50 aparelhos. Quem cria é você.
- **O que já deixei pronto:** o nome do pacote (`jogo.massinha.fazenda`) e a chave de assinatura são os definitivos da V0, e são eles que a conta registra.

**A chave não está no repositório.** Quem perder a chave não consegue mais atualizar o app por cima do instalado.

## Como gerar de novo

`jogo/exportar.sh saida.apk` roda os testes, exporta e assina. O começo do arquivo diz o que precisa estar instalado. A arte sai de [`arte/exportar/`](../arte/exportar/README.md).

## Resultado

*Esperando o teste no celular.*
