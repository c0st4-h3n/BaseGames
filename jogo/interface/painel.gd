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


## BASE: a tela que ainda nao existe mostra o nome e um botao de fechar.
func provisoria(nome: String) -> void:
	var p := Estilo.painel(40)
	p.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	p.grow_horizontal = Control.GROW_DIRECTION_BOTH
	p.grow_vertical = Control.GROW_DIRECTION_BOTH
	var l := VBoxContainer.new()
	l.add_child(Estilo.rotulo(nome, 40))
	var b := Estilo.botao("Fechar", Estilo.VERDE)
	b.pressed.connect(fechou.emit)
	l.add_child(b)
	p.add_child(l)
	add_child(p)
