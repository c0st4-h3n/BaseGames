class_name VilaBandeja
extends Control
## Uma bandeja na direita, com o vizinho a vista na esquerda: presente, loja, feira, encomendas, tinta.
## Cada uma enche `corpo` em encher() e nunca muda nada sem um comando do mundo.

signal voltou
signal pediu(o_que: StringName, dados: Dictionary) ## vai para outra tela
signal acenou(o_que: StringName, dados: Dictionary) ## um gesto: a tela continua aqui
signal falou(fala: Dictionary)                  ## um comando devolveu uma fala: a conversa mostra
signal avisou(frase: String)

const LARGURA := 1080.0

var mundo: Mundo
var quem := ""                                  ## o vizinho dono desta bandeja
var voo: Control                                ## a camada do que voa, da tela
var painel: PanelContainer
var corpo := VilaPecas.coluna(12)
var titulo: Label
var _icone: TextureRect
var _bolsa := VilaPecas.linha(10)


func montar(de: Mundo, camada: Control) -> void:
	mundo = de
	voo = camada
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	hide()
	painel = VilaPecas.painel(Estilo.CREME, 24, 40, 10)
	add_child(painel)
	painel.anchor_left = 1.0
	painel.anchor_right = 1.0
	painel.anchor_bottom = 1.0
	var v := VilaPecas.coluna(12)
	painel.add_child(v)
	var topo := VilaPecas.linha(12)
	v.add_child(topo)
	_icone = Estilo.icone("vila_loja", 64)
	topo.add_child(_icone)
	titulo = Estilo.rotulo("", 40)
	titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	titulo.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	topo.add_child(titulo)
	topo.add_child(_bolsa)
	var x := VilaPecas.redondo("vila_fechar", Estilo.CORAL, 96, 0.46)
	x.name = "Voltar"
	x.pressed.connect(fechar)
	topo.add_child(x)
	v.add_child(VilaPecas.esticar(corpo))
	resized.connect(arrumar)


func arrumar() -> void:
	painel.offset_left = -minf(size.x * 0.78, LARGURA)
	painel.offset_right = 0.0


func chamar(nome: String, figura: String) -> void:
	titulo.text = nome
	_icone.texture = Acervo.figura(figura)


func abrir(id: String) -> void:
	quem = id
	arrumar()
	encher()
	VilaPecas.entrar(painel)
	show()


func fechar() -> void:
	if not visible:
		return
	VilaPecas.sair(painel, func() -> void:
		hide()
		painel.show()
		limpar()
		voltou.emit())


## Refaz o que se ve. Chamado ao abrir e depois de cada comando.
func encher() -> void:
	pass


func limpar() -> void:
	VilaPecas.esvaziar(corpo)
	VilaPecas.esvaziar(_bolsa)


## O que a pessoa tem para gastar aqui: "moeda" ou um item.
func bolsa(coisas: Array) -> void:
	VilaPecas.esvaziar(_bolsa)
	for id: String in coisas:
		var p := VilaPecas.mancha(VilaPecas.TRIGO, 26, 8)
		var l := VilaPecas.linha(6)
		p.add_child(l)
		l.add_child(Estilo.icone(id, 44))
		var n := Estilo.rotulo(FazendaFolha.milhar(mundo.economia.moedas if id == "moeda" else mundo.economia.total(id)), 32)
		n.custom_minimum_size.x = 30
		l.add_child(n)
		p.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_bolsa.add_child(p)


## Nada para mostrar: uma figura grande, uma frase e, se der, o que fazer.
func vazio(figura: String, frase: String, faca := "", acao := Callable()) -> void:
	var v := VilaPecas.coluna(14, BoxContainer.ALIGNMENT_CENTER)
	corpo.add_child(VilaPecas.esticar(v))
	var i := Estilo.icone(figura, 190)
	i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(i)
	var t := VilaPecas.ao_meio(VilaPecas.texto(frase, 32, Estilo.CLARO, 620))
	t.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(t)
	if faca != "":
		var b := VilaPecas.botao(faca, "", Estilo.VERDE, 340)
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(acao)
		v.add_child(b)


func meio_de(c: Control) -> Vector2:
	return c.get_global_rect().get_center()


## Onde esta o vizinho na tela, mais ou menos: na frente da bandeja.
func onde_ele_esta() -> Vector2:
	return Vector2(global_position.x + (size.x + painel.offset_left) * 0.5, global_position.y + size.y * 0.42)
