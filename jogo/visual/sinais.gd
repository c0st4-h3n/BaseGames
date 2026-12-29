class_name Sinais
extends Node3D
## O que avisa antes do ataque: pegadas secas na beirada e o cata-vento, que balanca na vespera e no dia aponta de onde eles vem.

const ALTO := 3.85                              ## metros: em cima do galo

var _pegadas := Lotes.new()
var _alerta := Sprite3D.new()
var _catavento: Catavento
var _n := 0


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


func mostrar(sinal: Dictionary, terras: Terras = null) -> void:
	_pegadas.comecar()
	for l: int in sinal.get("lados", []):
		var vao := Rect2(Mapa.vao(l, terras))
		var de := vao.get_center() - Vector2(Grade.FAZENDA) * 0.5
		var para := -Mapa.RUMO[l]
		var lado := Vector2(-para.y, para.x)
		for i in 30:
			var h := hash([l, i])
			var fila := i % 5 - 2
			var p := de + para * (1.6 + i / 5 * 0.75 + (h % 40) * 0.006) + lado * (fila * 0.62 + (h / 40 % 40) * 0.006) + lado * (0.09 if i / 5 % 2 == 0 else -0.09)
			if h / 1600 % 5 == 0:
				continue
			_pegadas.por("Pegada", Transform3D(Basis(Vector3.UP, atan2(para.x, para.y) + (h % 100 - 50) * 0.005), Vector3(p.x, 0.03, p.y)))
	_pegadas.terminar()
	var hoje: bool = sinal.get("quando", "") == "hoje"
	_alerta.visible = hoje
	_catavento.avisar(sinal.get("quando", ""), sinal.get("lados", []))
