class_name PecaInteira
extends RefCounted
## Uma construcao inteira, com o que se mexe no lugar: serve para a foto e para a previa. As partes paradas vem de `Oficina.partes`;
## as que se mexem, dos pontos guardados junto da arte (maquinas, criacao, defesas e enfeites).

const DAS_MAQUINAS := {                         ## id -> [[malha, quem guarda o ponto, ponto]]
	"moinho": [["Moinho_pas", "Moinho", "pas"]], "irrigador": [["Irrigador_cabeca", "Irrigador", "cabeca"]],
	"besta": [["Besta_topo_0", "Besta", "topo"]], "catavento": [["Catavento_pas", "Catavento", "pas"]],
	"tacho": [["Tacho_colher", "Tacho", "colher"]], "queijeira": [["Queijeira_prensa", "Queijeira", "prensa"]], "tear": [["Tear_pente", "Tear", "pente"]]}

static var _pontos := {}


## Onde encaixa cada parte. Junta os arquivos da arte uma vez so.
static func pontos() -> Dictionary:
	if _pontos.is_empty():
		for a: String in ["maquinas", "criacao", "defesas", "enfeites"]:
			var d: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://arte/%s.json" % a))
			if d is Dictionary:
				_pontos.merge(d)
		var casas: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://arte/casas.json"))
		for id: String in (casas.casas if casas is Dictionary else {}):
			_pontos["Casa_" + id] = {cor = casas.casas[id].get("parede", "#FFFFFF")}
	return _pontos


static func _v(l: Variant) -> Vector3:
	return Vector3(l[0], l[1], l[2]) if l is Array else Vector3.ZERO


## [[malha, lugar]] de tudo, ja girado.
static func partes(id: String, giro := 0, lado := 1) -> Array:
	var r := Oficina.partes({id = id, q = Vector2i.ZERO, lado = Vector2i.ONE * lado, giro = giro, rachada = false})
	var gira := Transform3D(Basis(Vector3.UP, -giro * PI / 2), Vector3.ZERO)
	for x: Array in DAS_MAQUINAS.get(id, []):
		r.append([x[0], gira * Transform3D(Basis.IDENTITY, _v((pontos().get(x[1], {}) as Dictionary).get(x[2])))])
	var peca := Acervo.peca_de(id)
	var m: Variant = (pontos().get(peca, {}) as Dictionary).get("mexe")
	if m is Dictionary and m.peca != peca and not r.any(func(x: Array) -> bool: return x[0] == m.peca):
		r.append([m.peca, gira * Transform3D(Basis.IDENTITY, _v(m.ponto))])
	return r


## O bicho mora junto da casa dele, na foto e no palco: e o que diferencia o curral do cercado da ovelha de longe.
static func bicho(c: Construcao) -> Array:
	var qual: String = {"galinha": "Galinha_0", "vaca": "Vaquinha_0", "ovelha": "Ovelha_0"}.get(c.criacao, "")
	if qual == "":
		return []
	return [[qual, Transform3D(Basis(Vector3.UP, 0.5), _v((pontos().get(c.peca, {}) as Dictionary).get("anda")))]]


## A cor de fabrica da parte que se pinta. Branco quando nao tem.
static func cor(id: String) -> Color:
	return Color((pontos().get(Acervo.peca_de(id), {}) as Dictionary).get("cor", "#FFFFFF"))


## A cor de verdade: a da paleta, ou a de fabrica.
static func cor_da_obra(id: String, indice: int) -> Color:
	var cores: Array = Ajustes.aparencias().cores
	return Color(cores[indice]) if indice >= 0 and indice < cores.size() else cor(id)
