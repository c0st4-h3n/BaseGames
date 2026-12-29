class_name PainelCaderno
extends VilaTela
## O caderno da vila. As abas saem do lado direito, uma embaixo da outra: e onde o polegar ja esta.

const ABAS := [[&"hoje", "Hoje", "vila_hoje", "f2b632"], [&"vizinhos", "Vizinhos", "vila_vizinhos", "f0694f"], [&"cartas", "Cartas", "vila_carta", "4a8cc9"],
	[&"terras", "Terras", "vila_terras", "5baa62"], [&"ano", "Ano", "vila_ano", "e08a3c"], [&"album", "Álbum", "vila_album", "9b6bc2"]]
const LARGURA := 156.0

var aba := &"hoje"
var abas: Dictionary[StringName, Button] = {}
var paginas: Dictionary[StringName, VilaPagina] = {
	&"hoje": VilaPagHoje.new(), &"vizinhos": VilaPagVizinhos.new(), &"cartas": VilaPagCartas.new(), &"terras": VilaPagTerras.new(), &"ano": VilaPagAno.new(), &"album": VilaPagAlbum.new()}
var fecha: Button
var _folha := Control.new()
var _cabeca := VilaPecas.linha(18)
var _rosto := CriarRetrato.new()                ## de quem e a fazenda: a cara da pessoa, do jeito que ela esta hoje
var _novas: PanelContainer                      ## quantas cartas por ler, na aba delas


func montar(de: Mundo) -> void:
	super(de)
	var lado := VilaPecas.coluna(8, BoxContainer.ALIGNMENT_CENTER)
	area.add_child(lado)
	lado.set_anchors_and_offsets_preset(Control.PRESET_RIGHT_WIDE)
	lado.offset_left = -LARGURA
	for x: Array in ABAS:
		var b := Estilo.com_som(Button.new(), "escolher")
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(LARGURA, 97)
		var c := VilaPecas.coluna(-10, BoxContainer.ALIGNMENT_CENTER)
		b.add_child(VilaPecas.cheio(c, Vector4(0, 0, 0, 4)))
		var i := Estilo.icone(x[2], 56)
		i.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		c.add_child(i)
		var t := VilaPecas.ao_meio(Estilo.rotulo(x[1], 25))
		t.name = "T"
		c.add_child(t)
		b.pressed.connect(func() -> void: trocar(x[0]))
		lado.add_child(b)
		abas[x[0]] = b
	_novas = VilaPecas.ficha("", 26, Color.WHITE, Estilo.CORAL)
	abas[&"cartas"].add_child(_novas)
	_novas.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_novas.offset_right = -8
	_novas.offset_top = 6
	_novas.grow_vertical = Control.GROW_DIRECTION_END

	var livro := VilaPecas.painel(Estilo.CREME, 0, 40, 11)
	area.add_child(VilaPecas.cheio(livro, Vector4(0, 0, LARGURA - 6, 0)))
	var dentro := MarginContainer.new()
	dentro.add_theme_constant_override(&"margin_left", 54)
	dentro.add_theme_constant_override(&"margin_right", 24)
	dentro.add_theme_constant_override(&"margin_top", 12)
	dentro.add_theme_constant_override(&"margin_bottom", 12)
	livro.add_child(dentro)
	var v := VilaPecas.coluna(12)
	dentro.add_child(v)
	var topo := VilaPecas.linha(16)
	topo.custom_minimum_size.y = 96
	v.add_child(topo)
	_rosto.montar(de, 96.0)
	topo.add_child(_rosto)
	topo.add_child(VilaPecas.esticar(_cabeca))
	fecha = VilaPecas.redondo("vila_fechar", Estilo.CORAL, 96, 0.46)
	fecha.pressed.connect(sair)
	topo.add_child(fecha)
	_folha.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(VilaPecas.esticar(_folha))
	for k in paginas:
		paginas[k].montar(de, self)
		paginas[k].cabeca = _cabeca
		_folha.add_child(VilaPecas.cheio(paginas[k]))
	area.add_child(VilaPecas.cheio(Espiral.new()))


## {aba, id: abre direto num vizinho, carta ou terra}
func abrir(d := {}) -> void:
	super(d)
	trocar(StringName(d.get("aba", aba)), str(d.get("id", "")))
	VilaPecas.entrar(area)


func trocar(qual: StringName, id := "") -> void:
	if not paginas.has(qual):
		qual = &"hoje"
	paginas[aba].limpar()
	paginas[aba].hide()
	VilaPecas.esvaziar(_cabeca)
	aba = qual
	_rosto.visible = qual == &"hoje"
	for x: Array in ABAS:
		var ligada: bool = x[0] == qual
		var cor := Estilo.CREME if ligada else Color(x[3]).lerp(Estilo.CREME, 0.35)
		for e: StringName in [&"normal", &"hover", &"pressed"]:
			var s := Estilo.caixa(cor, 30, 7, 0)
			s.corner_radius_top_left = 0
			s.corner_radius_bottom_left = 0
			s.expand_margin_left = 0.0 if not ligada else 8.0
			s.shadow_size = 0 if ligada else 5
			abas[x[0]].add_theme_stylebox_override(e, s)
		(abas[x[0]].get_child(0).get_node(^"T") as Label).add_theme_color_override(&"font_color", Estilo.TINTA)
	var p := paginas[qual]
	if id != "":
		p.abrir_em(id)
	p.show()
	p.encher()
	var n := mundo.vila.cartas.filter(func(c: Dictionary) -> bool: return not c.lida).size()
	_novas.visible = n > 0
	(_novas.get_node(^"T") as Label).text = str(n)


## Uma pagina mudou de assunto por dentro: enche de novo.
func reencher() -> void:
	VilaPecas.esvaziar(_cabeca)
	paginas[aba].limpar()
	paginas[aba].encher()


func limpar() -> void:
	super()
	VilaPecas.esvaziar(_cabeca)
	for p: VilaPagina in paginas.values():
		p.limpar()


func voltar() -> bool:
	if voo.get_child_count() > 0:
		VilaPecas.esvaziar(voo)
		return true
	if paginas[aba].voltar():
		return true
	return super()


## O arame do caderno.
class Espiral extends Control:
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var n := 9
		for i in n:
			var y := 44.0 + i * (size.y - 96.0) / (n - 1)
			draw_circle(Vector2(30, y), 10, Estilo.BORDA.darkened(0.25), true, -1, true)
			draw_line(Vector2(-8, y - 5), Vector2(30, y), Color("8b95a3"), 9, true)
			draw_circle(Vector2(-8, y - 5), 4.5, Color("8b95a3"), true, -1, true)
			draw_circle(Vector2(30, y), 4.5, Color("8b95a3"), true, -1, true)
			draw_line(Vector2(-7, y - 7), Vector2(27, y - 2), Color("c3cbd6"), 3, true)
