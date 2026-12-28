class_name Construcao
extends Resource
## Uma peca que da para por na grade.

@export var id := ""
@export var nome := ""
@export_multiline var texto := ""
@export_enum("producao", "defesa", "enfeite") var tipo := "producao"
@export var preco := 0
@export var lote := 1                           ## quantas pecas vem em cada compra
@export var lado := 1                           ## quantos quadrados de lado. 0 = nao vai na grade, vale para tudo
@export var pesquisa := ""                      ## o que precisa saber antes
@export var riscar := false                     ## poe varias arrastando o dedo
