class_name Construcao
extends Resource
## Uma peca que da para por na grade.

@export var id := ""
@export var nome := ""
@export_multiline var texto := ""
@export var tipo := "producao"                  ## producao, defesa, enfeite, chao (caminho: se pisa), vila (casa, mesa, banca) ou movel (so dentro de casa)
@export var grupo := ""                         ## a aba dos enfeites: plantas, caminhos, sentar, luz, agua, bichos, brincar, placas, festa, casa
@export var preco := 0
@export var custa: Dictionary[String, int] = {} ## itens, alem das moedas
@export var lote := 1                           ## quantas pecas vem em cada compra
@export var lado := 1                           ## quantos quadrados de lado. 0 = nao vai na grade, vale para tudo
@export var pesquisa := ""                      ## o que precisa saber antes
@export var morador := ""                       ## quem libera
@export var nivel := 0                          ## com quanta amizade
@export var riscar := false                     ## poe varias arrastando o dedo
@export var peca := ""                          ## a malha
@export var cores := false                      ## da para pintar (a parte clara da malha toma a cor)
@export var luz := false                        ## acende a noite
@export var plano := false                      ## tapete: da para pisar e por coisa em cima
@export var parede := false                     ## so na parede do fundo, dentro de casa
@export var unica := false                      ## so existe uma
@export var mora := ""                          ## casa de quem
@export var trabalho := ""                      ## a especie que trabalha aqui: galinha, vaca ou ovelha (familias.json)
@export var estacao := -1                       ## so se compra nesta estacao (0 primavera, 1 verao, 2 outono, 3 inverno). -1 = o ano todo
@export var festa := ""                         ## premio de qual festa: nao se compra
