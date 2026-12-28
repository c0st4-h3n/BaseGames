class_name Roupa
extends Resource
## Uma peca de roupa. Todas tomam uma das cores da paleta.

@export var id := ""
@export var nome := ""
@export var parte := ""                         ## cabeca, tronco, pernas, pes ou extra
@export var preco := 0
@export var custa: Dictionary[String, int] = {}
@export var morador := ""
@export var nivel := 0
@export var comeca := false                     ## ja vem no armario
@export var cobre_cabelo := false               ## com ela, o cabelo entra na versao achatada
@export var sem_pernas := false                 ## vestido: esconde a peca de baixo
