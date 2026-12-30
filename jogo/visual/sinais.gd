class_name Sinais
extends Node3D
## O que avisa antes do ataque: pegadas secas na beirada e o cata-vento, que balanca na vespera e no dia aponta de onde eles vem.
##
## mostrar(sinal, mundo)      as pegadas desviam do que a pessoa fez: obra, caminho e canteiro
## mexeram(retangulo)         construiram ali: se foi em cima de uma pegada, a trilha se ajeita

const ALTO := 3.85                              ## metros: em cima do galo
const FILEIRAS: Array[int] = [0, 1, 2, 3, 4, 5, -1, -2, -3, -4, -5] ## passos do bando para dentro; se la nao cabe, do vao para fora
const PEGADAS := 24                             ## de cada bando
const ABRE := 2                                 ## para cada lado do meio
const PRACA := 4.4                              ## metros em volta do meio dela

var _pegadas := Lotes.new()
var _alerta := Sprite3D.new()
var _catavento: Catavento
var _n := 0
var _sinal := {}
var _mundo: Mundo


func montar(catavento: Catavento) -> void:
	_catavento = catavento
	_pegadas.malhas = Materiais.malhas("res://arte/maquinas.glb")
	_pegadas.sombra = false
	add_child(_pegadas)
	_alerta.texture = load("res://interface/icones/alerta.svg")
	_alerta.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_alerta.pixel_size = 0.9 / _alerta.texture.get_width()
	_alerta.no_depth_test = true
	_alerta.position = _catavento.position + Vector3(0, ALTO, 0)
	_alerta.hide()
	add_child(_alerta)
	Compasso.bateu.connect(func(n: int) -> void:
		_n = n
		_alerta.position.y = ALTO + (0.1 if n / 4 % 2 == 0 else 0.0))


func mostrar(sinal: Dictionary, mundo: Mundo) -> void:
	_sinal = sinal
	_mundo = mundo
	_pisar()
	_alerta.visible = sinal.get("quando", "") == "hoje"
	_catavento.avisar(sinal.get("quando", ""), sinal.get("lados", []))


func mexeram(r: Rect2) -> void:
	if _mundo != null and _pegadas.copias("Pegada").any(func(c: Array) -> bool: return r.grow(0.3).has_point(Vector2(c[0].origin.x, c[0].origin.z))):
		_pisar()


## Fileira por fileira, so onde o chao esta livre.
func _pisar() -> void:
	_pegadas.comecar()
	for l: int in _sinal.get("lados", []):
		var de := Rect2(Mapa.vao(l, _mundo.terras)).get_center() - Vector2(Grade.FAZENDA) * 0.5
		var para := -Mapa.RUMO[l]
		var lado := Vector2(-para.y, para.x)
		var faltam := PEGADAS
		for i in FILEIRAS:
			for fila in range(-ABRE, ABRE + 1):
				var h := hash([l, i, fila])
				var p := de + para * (1.6 + i * 0.75 + (h % 40) * 0.006) + lado * (fila * 0.62 + (h / 40 % 40) * 0.006 + (0.09 if i % 2 == 0 else -0.09))
				if faltam == 0 or h / 1600 % 6 == 0 or not _livre(p):
					continue
				faltam -= 1
				_pegadas.por("Pegada", Transform3D(Basis(Vector3.UP, atan2(para.x, para.y) + (h % 100 - 50) * 0.005), Vector3(p.x, 0.03, p.y)))
	_pegadas.terminar()


func _livre(p: Vector2) -> bool:
	var praca: Array = Mapa.ler("res://arte/fazenda.json").lugares.praca
	if p.distance_to(Vector2(praca[0], praca[1])) < PRACA:
		return false
	for d: Vector2 in [Vector2.ZERO, Vector2(0.22, 0.22), Vector2(-0.22, 0.22), Vector2(0.22, -0.22), Vector2(-0.22, -0.22)]:
		var q := Grade.quadrado(p + d)
		if _mundo.cultivos.tem(q) or not _mundo.obras.em(q).is_empty() or (_mundo.terras.viva(q) and not _mundo.chao.livre(q)):
			return false
	return true
