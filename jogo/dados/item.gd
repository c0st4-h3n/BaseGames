class_name Item
extends Resource
## Uma coisa que se carrega: colheita, criacao, derivado, o que a vila faz, ou raspa.

@export var id := ""
@export var nome := ""
@export var plural := ""
@export var grupo := ""                         ## roca, criacao, feito, vila ou outro
@export var venda := 0                          ## 0 = nao se vende
@export var porcoes := 0                        ## quantos comem disto na mesa da vila. 0 = nao e comida
@export var de := ""                            ## morador que faz
@export var para := ""                          ## para que serve, em uma frase
@export var peca := ""                          ## a malha na esteira e na mao
