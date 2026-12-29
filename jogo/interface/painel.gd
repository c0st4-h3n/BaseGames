class_name Painel
extends Control
## A base das telas da V1. So mostra o mundo e chama os comandos dele. O que precisa de alguem de fora (a vila, a camera,
## outra tela) sai por `pediu`, e a principal resolve. Combinado em docs/V1_TELAS.md.

signal fechou                                   ## a pessoa saiu daqui
signal pediu(o_que: StringName, dados: Dictionary)

var mundo: Mundo


## Uma vez so, quando o jogo abre.
func montar(de: Mundo) -> void:
	mundo = de
	set_anchors_preset(Control.PRESET_FULL_RECT)
	hide()


## Toda vez que aparece. `dados` depende da tela.
func abrir(_dados := {}) -> void:
	show()


## O botao de voltar do celular. Verdadeiro se a tela resolveu sozinha (fechou uma aba de dentro, por exemplo).
func voltar() -> bool:
	return false
