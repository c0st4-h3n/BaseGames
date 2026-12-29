class_name PorDentro
extends Node3D
## Dentro da casa: o quarto, os moveis, a cama e o guarda-roupa. O jogo segue o mesmo, so muda o lugar.
## BASE: o contrato esta em docs/V1_TELAS.md; o corpo e da frente da casa.

signal saiu

var mundo: Mundo
var ambiente: Ambiente
var aberto := false


func montar(de: Mundo, amb: Ambiente, _efeitos: Efeitos) -> void:
	mundo = de
	ambiente = amb
	hide()


## O personagem passa pela porta para dentro.
func entrar(_heroi: Personagem) -> void:
	aberto = false


func sair() -> void:
	aberto = false
	hide()
	saiu.emit()


## O que o botao grande faz aqui dentro: dormir, vestir, arrumar, sair ou nada.
func perto(_lugar: Vector2, _frente: Vector2) -> StringName:
	return &""


## A camera do quarto, no lugar de `ambiente.seguir`.
func seguir(_quem: Vector3, _delta: float) -> void:
	pass


## Mexer nos moveis com o dedo.
func arrumar() -> void:
	pass
