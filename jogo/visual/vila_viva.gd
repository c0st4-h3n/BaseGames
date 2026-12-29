class_name VilaViva
extends Node3D
## Os vizinhos na tela: onde cada um esta, andando, trabalhando, conversando. Le `mundo.vila` e nunca muda nada nela.
## BASE: o contrato esta em docs/V1_TELAS.md; o corpo e da frente dos vizinhos.

var mundo: Mundo


func montar(de: Mundo, _cenario: Cenario, _ambiente: Ambiente, _efeitos: Efeitos) -> void:
	mundo = de


## Quem esta ao alcance da conversa: {id, onde: Vector2}. Vazio quando ninguem.
func perto(_lugar: Vector2, _frente: Vector2) -> Dictionary:
	return {}


## Faz um gesto uma vez (acenar, presente, conversar, comer, dancar, assustar, comemorar), com o item na mao se tiver.
func reagir(_id: String, _gesto: StringName, _item := "") -> void:
	pass


## Para o que esta fazendo e olha para `lugar`. `Vector2.INF` solta.
func encarar(_id: String, _lugar: Vector2) -> void:
	pass


## Onde a camera e as setas acham o vizinho. `Vector2.INF` se nao esta na rua.
func onde(_id: String) -> Vector2:
	return Vector2.INF


## Poe todo mundo no lugar da hora, de uma vez: abriu o jogo, dormiu, voltou do replay.
func refazer() -> void:
	pass


## Na noite de ataque, e no replay, todos entram em casa.
func recolher(_sim: bool) -> void:
	pass
