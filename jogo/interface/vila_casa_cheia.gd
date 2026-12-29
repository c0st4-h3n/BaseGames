class_name VilaCasaCheia
extends VilaBandeja
## A bandeja da familia, na conversa com a Filo, a Mimosa e a Dalva, e com o Joao quando se escolhe uma casa: a mesma VilaFamilia do caderno.

var familia := VilaFamilia.new()


func montar(de: Mundo, camada: Control) -> void:
	super(de, camada)
	corpo.add_child(familia)
	familia.montar(de, camada)
	familia.pediu.connect(pediu.emit)
	familia.avisou.connect(avisou.emit)


func encher() -> void:
	var m := mundo.ajustes.morador(quem)
	chamar("A família %s %s" % [m.de, m.chama], "familia")
	bolsa(["moeda"])
	familia.mostrar(quem)


func limpar() -> void:
	familia.limpar()
	VilaPecas.esvaziar(_bolsa)
