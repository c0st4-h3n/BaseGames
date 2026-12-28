class_name Ajustes
extends Resource
## Os numeros do jogo num lugar so: dados/ajustes.tres.

@export var cultivos: Array[Cultivo]
@export_group("Comeco")
@export var moedas := 90
@export var sementes := {"repolho": 6}
@export var canteiros := 12                     ## quantos a pessoa pode abrir
@export_group("Terra")
@export var lote := 6                           ## quantos canteiros vem em cada compra
@export var preco_lote := 20
@export var maximo := 36
@export_group("Tempo")
@export var dia := 240.0                        ## segundos
@export var noite := 60.0


func cultivo(id: String) -> Cultivo:
	for c in cultivos:
		if c.id == id:
			return c
	return null
