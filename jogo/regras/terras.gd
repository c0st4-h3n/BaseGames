class_name Terras
extends RefCounted
## Quais pedacos do mapa ja voltaram a vida. O do meio ("fazenda") e de nascenca; os outros sao terra seca ate a pessoa reviver.

const FAZENDA := "fazenda"
const VIZINHA := ["norte", "leste", "sul", "oeste"] ## a terra de cada Mapa.Lado

var vivas: Dictionary[String, bool] = {FAZENDA: true}
var _areas: Dictionary[String, Rect2i] = {FAZENDA: Rect2i(Vector2i.ZERO, Grade.FAZENDA)}
var _tabela: Dictionary[String, Dictionary] = {}


func _init() -> void:
	for t: Dictionary in Ajustes.terras():
		_tabela[t.id] = t
		_areas[t.id] = Rect2i(int(t.area[0]), int(t.area[1]), int(t.area[2]), int(t.area[3]))


## A linha de terras.json, ou vazio.
func dados(id: String) -> Dictionary:
	return _tabela.get(id, {})


func todas() -> Array[String]:
	return _tabela.keys()


func area(id: String) -> Rect2i:
	return _areas[id]


## De qual terra e este quadrado. Vazio fora do mapa.
func de(q: Vector2i) -> String:
	for id in _areas:
		if _areas[id].has_point(q):
			return id
	return ""


func viva(q: Vector2i) -> bool:
	if Rect2i(Vector2i.ZERO, Grade.FAZENDA).has_point(q):
		return true                             # o caso de sempre, sem procurar
	return vivas.has(de(q))


## A dois quadrados de terra seca ou do fim do mapa: fica livre para os ataques entrarem.
func beirada(q: Vector2i) -> bool:
	for d in Obras.DIRECOES:
		if not viva(q + d * 2) or not viva(q + d):
			return true
	return false


## Da para reviver agora? As de canto pedem as duas vizinhas antes.
func alcanca(id: String) -> bool:
	if not _tabela.has(id) or vivas.has(id):
		return false
	return (_tabela[id].get("antes", []) as Array).all(func(x: String) -> bool: return vivas.has(x))


## Quantos canteiros as terras revividas somam aos da fazenda.
func canteiros() -> int:
	var n := 0
	for id in vivas:
		n += int(dados(id).get("canteiros", 0))
	return n


## O retangulo que envolve tudo que esta vivo, em quadrados.
func contorno() -> Rect2i:
	var r := _areas[FAZENDA]
	for id in vivas:
		r = r.merge(_areas[id])
	return r
