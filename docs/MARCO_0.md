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
| Direcional | `VirtualJoystick`, que já vem na Godot, no modo que nasce onde o dedo encosta e fica lá até soltar (`JOYSTICK_DYNAMIC`; até o 0.3.2 era o `JOYSTICK_FOLLOWING`, que ia atrás do dedo) | [VirtualJoystick](https://docs.godotengine.org/en/4.8/classes/class_virtualjoystick.html) |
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

**Passou**, em 28/12/2026. Testado num celular intermediário-alto: GPU Mali-G720 MC8, Android 16, tela de 2756x1268 a 120 Hz.

| Situação | Quadros/s | Quadros lentos | Pior quadro | GPU |
|---|---:|---:|---:|---:|
| Fazenda calma, de dia | 92,8 | 0% | 20,0 ms | 9,3 ms |
| **Pior ataque, tudo ligado** | **72,7** | 0% | 26,1 ms | 12,2 ms |
| Sem desfoque | 85,0 | 0% | 24,9 ms | 8,7 ms |
| Sem brilho | 70,5 | 0% | 25,6 ms | 12,5 ms |
| Sem sombras | 73,4 | 0% | 18,4 ms | 11,8 ms |
| 3D a 80% | 80,6 | 0% | 25,2 ms | 9,9 ms |
| 80 Ressecados | 59,2 | 0% | 27,7 ms | 15,0 ms |
| Modo leve | 81,9 | 0% | 18,9 ms | 8,0 ms |
| **Pior ataque de novo, já quente** | **67,8** | 0% | 26,3 ms | 13,0 ms |

### O que isso diz

- **A massinha fica.** Dá para manter todos os efeitos neste celular, com mais que o dobro da meta no pior ataque.
- **Quem limita é a GPU.** No pior ataque ela usa 12,2 dos 13,8 ms de cada quadro. Regra, animação e inimigos quase não pesam.
- **O desfoque é o efeito mais caro:** 3,5 ms, perto de 30% da GPU. Sombra custa 0,4 ms, e o brilho não apareceu na conta. Se faltar velocidade, o desfoque sai primeiro e a sombra fica.
- **Inimigo é barato:** passar de 18 para 80 custou 2,8 ms.
- **Esquentar tirou 7%** em pouco mais de um minuto. Uma partida longa ainda não foi medida.

### O que muda no plano

1. **O jogo trava em 60 quadros por segundo.** O pior ataque passou de 60 mesmo quente, e correr atrás de 120 só gastaria bateria.
2. **Qualidade automática continua necessária para celular de entrada.** No 3DMark Wild Life, os números publicados dão uns [12 a 13 mil pontos para a família Mali-G720](https://www.notebookcheck.net/ARM-Immortalis-G720-MP7-Benchmarks-and-Specs.960074.0.html) e uns [1.200 para a Mali-G57 MC2](https://www.notebookcheck.net/Mali-G57-MP4-vs-Mali-G57-MP2_10599_10691.247598.0.html), comum em aparelho barato: perto de dez vezes menos. Nesses, a conta não fecha com tudo ligado. É estimativa: falta medir num de verdade.
3. **Teste de calor de 20 minutos** entra no Marco 3, quando existir ataque de verdade.

### Ainda sem resposta

A velocidade passou. Falta o gosto: andar *Liso* ou *Em passos*, quantas poses por segundo, e se o direcional responde bem no polegar.
