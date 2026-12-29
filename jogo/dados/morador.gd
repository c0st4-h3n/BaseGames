class_name Morador
extends Resource
## Um vizinho: quem e, o que faz pela vila e o que gosta. O que muda durante o jogo fica em regras/vila.gd.

@export var id := ""
@export var nome := ""                          ## o bicho
@export var chama := ""                         ## o nome de quem mora
@export var de := "do"                          ## "do Tatu", "da Capivara"
@export var oficio := ""
@export var produz := ""                        ## o item que deixa na banca
@export var especie := ""                       ## vaca, galinha ou ovelha: tem familia, e a producao soma por especie. Vazio nos outros
@export var chega: Dictionary[String, int] = {} ## dia, e soma dos niveis de amizade da vila
@export var ama: Array = []
@export var gosta: Array = []
@export var nao_curte: Array = []
@export var cor := ""
@export var altura := 1.2                       ## metros
@export var fala := ""                          ## o jeito, para quem escreve
