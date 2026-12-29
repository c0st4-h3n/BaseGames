class_name VilaPagina
extends Control
## Uma folha do caderno. Enche ao aparecer e esvazia ao sair: fechada, nao guarda nada.

var mundo: Mundo
var caderno: PainelCaderno
var cabeca: HBoxContainer                       ## a faixa de cima do caderno, ao lado do botao de fechar


func montar(de: Mundo, livro: PainelCaderno) -> void:
	mundo = de
	caderno = livro
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()


func encher() -> void:
	pass


## Abre direto num vizinho, numa terra, numa pagina do album.
func abrir_em(_id: String) -> void:
	pass


## Voltar um passo aqui dentro. Falso quando nao ha para onde.
func voltar() -> bool:
	return false


func limpar() -> void:
	VilaPecas.esvaziar(self)


func titulo(t: String, frase := "") -> void:
	var l := Estilo.rotulo(t, 44)
	cabeca.add_child(l)
	var f := VilaPecas.texto(frase, 27, Estilo.CLARO, -1)
	f.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	cabeca.add_child(f)


func recado(frase: String) -> void:
	caderno.pediu.emit(&"recado", {frase = frase})
