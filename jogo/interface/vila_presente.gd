class_name VilaPresente
extends VilaBandeja
## Escolher o presente: tudo que a pessoa tem, com o que ja se sabe do gosto dele. Um por dia.

const MARCA := {&"ama": "vila_coracao", &"gosta": "vila_gosta", &"nao_curte": "vila_careta", &"normal": ""}
const DIZ := {&"ama": "Ama isto!", &"gosta": "Gosta disto.", &"normal": "Tanto faz.", &"nao_curte": "Não é muito fã.", &"": "Será que gosta?"}
const ORDEM := {&"ama": 0, &"gosta": 1, &"": 2, &"normal": 3, &"nao_curte": 4}

var casas: Dictionary[String, Button] = {}
var dar: Button
var escolhido := ""
var _foto: Control
var _nome: Label
var _diz: Label


func encher() -> void:
	limpar()
	escolhido = ""
	casas.clear()
	var m := mundo.ajustes.morador(quem)
	chamar("Presente para %s" % m.chama, "vila_presente")
	var tenho: Array[String] = []
	for id in mundo.ajustes.itens():
		if mundo.economia.total(id) > 0:
			tenho.append(id)
	if tenho.is_empty():
		vazio("mochila", "A mochila está vazia. Colha ou faça alguma coisa e volte aqui.")
		return
	var lugar := {}                             # quem ordena por conta igual nao pode embaralhar
	for i in tenho.size():
		lugar[tenho[i]] = ORDEM[_sei(tenho[i])] * 1000 + i
	tenho.sort_custom(func(a: String, b: String) -> bool: return lugar[a] < lugar[b])
	var g := HFlowContainer.new()
	g.add_theme_constant_override(&"h_separation", 12)
	g.add_theme_constant_override(&"v_separation", 12)
	corpo.add_child(VilaPecas.rolagem(g))
	for id in tenho:
		var b := VilaPecas.cartao(Vector2(132, 132))
		b.add_child(VilaPecas.cheio(VilaPecas.item(id, 96, "× %d" % mundo.economia.total(id)), Vector4(16, 12, 16, 20)))
		var s := _sei(id)
		var marca: String = "vila_pergunta" if s == &"" else MARCA[s]
		if marca != "":
			var i := Estilo.icone(marca, 50 if s == &"ama" else 38)
			i.position = Vector2(2, 1) if s == &"ama" else Vector2(6, 5)
			i.modulate.a = 0.75 if s == &"" else 1.0
			b.add_child(i)
		b.pressed.connect(escolher.bind(id))
		g.add_child(b)
		casas[id] = b
	var baixo := VilaPecas.mancha(VilaPecas.TRIGO, 30, 12)
	corpo.add_child(baixo)
	var l := VilaPecas.linha(18)
	l.custom_minimum_size.y = 108
	baixo.add_child(l)
	_foto = Control.new()
	_foto.custom_minimum_size = Vector2(108, 108)
	l.add_child(_foto)
	var d := VilaPecas.coluna(-6, BoxContainer.ALIGNMENT_CENTER)
	d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(d)
	_nome = Estilo.rotulo("Qual vai ser?", 34)
	d.add_child(_nome)
	_diz = Estilo.rotulo("", 27, Estilo.CLARO)
	d.add_child(_diz)
	dar = VilaPecas.botao("Dar", "vila_presente", Estilo.VERDE, 250, 36)
	dar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	VilaPecas.acender(dar, false, Estilo.VERDE)
	dar.pressed.connect(_dar)
	l.add_child(dar)


func _sei(id: String) -> StringName:
	return mundo.vila.gosto(quem, id) if mundo.vila.sabe_o_gosto(quem, id) else &""


func escolher(id: String) -> void:
	if casas.has(escolhido):
		VilaPecas.pintar_cartao(casas[escolhido], VilaPecas.TRIGO)
	escolhido = id
	VilaPecas.pintar_cartao(casas[id], VilaPecas.MEL, 26, Estilo.CORAL)
	VilaPecas.esvaziar(_foto)
	var i := Estilo.icone(id, 108)
	_foto.add_child(VilaPecas.cheio(i))
	VilaPecas.pular(i)
	_nome.text = mundo.ajustes.itens()[id].nome
	_diz.text = DIZ[_sei(id)]
	VilaPecas.acender(dar, true, Estilo.VERDE)


func _dar() -> void:
	if escolhido == "":
		VilaPecas.negar(dar)
		avisou.emit("Toque no que você quer dar.")
		return
	var b := casas[escolhido]
	var r := mundo.vila.presentear(quem, escolhido)
	if r.is_empty():                            # acabou enquanto a tela estava aberta
		VilaPecas.negar(dar)
		avisou.emit("Isso já não está mais na mochila.")
		encher()
		return
	Som.tocar("presente")
	acenou.emit(&"heroi", {gesto = &"entregar"})
	if r.reacao != &"":
		VilaPecas.voar(voo, escolhido, meio_de(b), onde_ele_esta(), 1, 130)
		acenou.emit(&"gesto", {id = quem, gesto = &"presente", item = escolhido})
	falou.emit(r)
	fechar()

