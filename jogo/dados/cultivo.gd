class_name Cultivo
extends Resource
## Uma planta: preco, tempo e a cara de cada idade. Os numeros ficam em dados/conteudo/cultivos.json.

@export var id := ""
@export var nome := ""
@export var plural := ""
@export var estacao := 0                        ## 0 primavera, 1 verao, 2 outono, 3 inverno
@export var semente := 2                        ## quanto custa plantar
@export var venda := 8
@export var dias := 1                           ## dias regados ate ficar pronto
@export var pecas: PackedStringArray            ## uma por idade: do dia em que plantou ate pronto (dias + 1)
@export var escalas: PackedFloat32Array         ## tamanho de cada peca
@export var colhido := ""                       ## o que aparece na mao
