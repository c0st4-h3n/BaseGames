class_name Pesquisa
extends Resource
## Um cartao do laboratorio.

@export var id := ""
@export var nome := ""
@export_multiline var texto := ""
@export var custo: Dictionary[String, int] = {}
@export var antes := ""                         ## outra pesquisa que vem primeiro
@export var icone := ""
