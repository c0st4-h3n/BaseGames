class_name Receita
extends Resource
## O que uma maquina (ou um bicho) transforma em que.

@export var maquina := ""
@export var entra: Dictionary[String, int] = {}
@export var sai := ""
@export var quantos_sai := 1
@export var segundos := 15.0
@export var morador := ""                       ## quem ensina. Vazio = todo mundo sabe
@export var nivel := 0                          ## com quanta amizade ele ensina
