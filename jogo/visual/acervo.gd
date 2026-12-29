class_name Acervo
extends RefCounted
## Todas as pecas soltas do jogo pelo nome, venham do arquivo que vierem, e a figura de cada coisa.
## `caixa` e `caber` dizem o tamanho dela.
## Peca que ainda nao existe vira um cubo de massa cor-de-rosa: o jogo abre e o teste `acervo` acusa.

const ARQUIVOS: Array[String] = ["cenario", "fazenda", "maquinas", "plantas", "itens", "criacao", "trabalho", "defesas", "casas", "praca", "enfeites", "moveis", "estacoes", "terra_seca", "interior"]

static var _malhas: Dictionary[String, Mesh] = {}
static var _pecas: Dictionary[String, String] = {}
static var _figuras: Dictionary[String, Texture2D] = {}
static var faltaram: Dictionary[String, bool] = {}


static func malhas() -> Dictionary[String, Mesh]:
	if _malhas.is_empty():
		for a in ARQUIVOS:
			var c := "res://arte/%s.glb" % a
			if ResourceLoader.exists(c):
				_malhas.merge(Materiais.malhas(c), true)
		_malhas["Balao"] = _balao(16, 5)
		_malhas["Balao_bolha"] = _balao(8, 3)
	return _malhas


## O tamanho da peca. A malha guarda a conta, entao pode perguntar sempre.
static func caixa(peca: String) -> AABB:
	return malha(peca).get_aabb()


## Quanto encolher (ou esticar) a peca para o lado maior dela medir tantos metros.
static func caber(peca: String, metros: float) -> float:
	return metros / maxf(caixa(peca).get_longest_axis_size(), 0.01)


## Uma bolacha de massa cor de creme, de frente para +Z e com um metro de altura: o balaozinho de quem precisa de alguma coisa.
static func _balao(gomos: int, aneis: int) -> Mesh:
	var bola := SphereMesh.new()
	bola.radius = 0.5
	bola.height = 1.0
	bola.radial_segments = gomos
	bola.rings = aneis
	var partes := bola.get_mesh_arrays()
	var lugar: PackedVector3Array = partes[Mesh.ARRAY_VERTEX]
	var normal: PackedVector3Array = partes[Mesh.ARRAY_NORMAL]
	var cor := PackedColorArray()
	for k in lugar.size():
		var v := lugar[k]
		var plano := Vector2(v.x, v.y)
		if plano.length() > 0.001:              # mais quadrada que redonda, como uma almofada
			plano *= minf(1.12, pow(plano.length() / 0.5, -0.35))
		lugar[k] = Vector3(plano.x, plano.y, v.z * 0.16)
		normal[k] = Vector3(v.x * 0.5, v.y * 0.5, signf(v.z) * 0.35 + v.z).normalized()
		cor.append(Color("fff6e6").srgb_to_linear() if v.z > -0.05 else Color("e2cba6").srgb_to_linear())
	partes[Mesh.ARRAY_VERTEX] = lugar
	partes[Mesh.ARRAY_NORMAL] = normal
	partes[Mesh.ARRAY_COLOR] = cor
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes)
	return m


## A malha de uma construcao, pelo id dela.
static func peca_de(construcao: String) -> String:
	if _pecas.is_empty():
		for c: Dictionary in Ajustes.tabela("construcoes"):
			_pecas[c.id] = c.get("peca", (c.id as String).capitalize())
	return _pecas.get(construcao, construcao.capitalize())


static func tem(peca: String) -> bool:
	return malhas().has(peca)


static func malha(peca: String) -> Mesh:
	if not malhas().has(peca):
		faltaram[peca] = true
		var b := BoxMesh.new()
		b.size = Vector3(0.6, 0.6, 0.6)
		_malhas[peca] = b
	return _malhas[peca]


## A figura de um item, construcao, roupa ou morador: a foto da peca em interface/fotos. Do que e so um sinal, o desenho em interface/icones.
static func figura(id: String) -> Texture2D:
	if not _figuras.has(id):
		for c: String in ["res://interface/fotos/%s.png" % id, "res://interface/icones/%s.svg" % id]:
			if ResourceLoader.exists(c):
				_figuras[id] = load(c)
				break
		if not _figuras.has(id):
			faltaram["figura:" + id] = true
			_figuras[id] = load("res://interface/icones/mao.svg")
	return _figuras[id]
