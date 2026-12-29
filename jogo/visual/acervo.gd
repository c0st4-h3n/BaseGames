class_name Acervo
extends RefCounted
## Todas as pecas soltas do jogo pelo nome, venham do arquivo que vierem, e a figura de cada coisa.
## Peca que ainda nao existe vira um cubo de massa cor-de-rosa: o jogo abre e o teste `acervo` acusa.

const ARQUIVOS: Array[String] = ["cenario", "fazenda", "maquinas", "plantas", "itens", "criacao", "defesas", "casas", "praca", "enfeites", "moveis", "estacoes", "terra_seca", "interior"]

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
	return _malhas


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
