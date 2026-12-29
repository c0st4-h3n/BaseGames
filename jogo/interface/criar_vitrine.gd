class_name CriarVitrine
extends Node
## As amostras da tela de criar: o proprio boneco da pessoa com cada opcao, fotografado uma vez a cada troca.
## Um mundo so, oito cameras, e mais uma para cada opcao que passar disso (chapeu tem dez). Depois da foto nada disto desenha nem se mexe.
## Na primeira vez que uma peca e desenhada, a Godot 4.8 (Mobile) ainda esta compilando o programa de video dela e a pele sai sem o sol.
## Por isso cada foto e refeita um pouco depois (REVER), sem ninguem pedir.
## Os bonecos nascem com a tela aberta, um por quadro para ninguem sentir, e `soltar` os libera quando ela fecha.

const LUGARES := 8                              ## os que nascem com a tela
const REVER: Array[float] = [0.4, 1.5]           ## segundos depois do ultimo pedido
const LADO := 216                               ## pontos da foto
## parte -> [altura do meio, metros de alto, giro do boneco]
const FOTO := {"corpo": [0.98, 2.15, 0.0], "olhos": [1.21, 1.14, 0.0], "marca": [1.12, 0.92, 0.0], "cabelo": [1.24, 1.60, 0.5], "cabeca": [1.40, 1.42, 0.35], "tronco": [0.70, 1.10, 0.25],
	"pernas": [0.42, 0.98, 0.25], "pes": [0.17, 0.80, 0.45], "extra": [1.02, 1.16, 0.25], "rosto": [1.28, 1.34, 0.18], "costas": [0.76, 1.50, 2.75], "peito": [0.72, 1.12, 0.25]}

var _mundo := World3D.new()
var _vps: Array[SubViewport] = []
var _bonecos: Array[Boneco] = []
var _cameras: Array[Camera3D] = []
var _ar := Environment.new()
var _espera := 0.0                              ## quanto falta para rever as fotos
var _revistas := REVER.size()                   ## quantas vezes ja reviu
var _pedidos: Dictionary[int, Array] = {}       ## lugar -> [ficha, FOTO da parte], a espera do boneco


func montar(lugares := LUGARES) -> void:
	_ar.background_mode = Environment.BG_COLOR
	_ar.background_color = Color(0.98, 0.9, 0.78, 0.0)
	_ar.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_ar.ambient_light_color = Color("ffeedb")
	_ar.ambient_light_energy = 0.72
	_ar.tonemap_mode = Environment.TONE_MAPPER_AGX
	_ar.tonemap_agx_contrast = 1.45
	for i in lugares:
		_abrir_lugar()
	set_process(false)


func _abrir_lugar() -> void:
	var vp := SubViewport.new()
	vp.world_3d = _mundo
	vp.transparent_bg = true
	vp.size = Vector2i(LADO, LADO)
	vp.msaa_3d = Viewport.MSAA_4X
	vp.positional_shadow_atlas_size = 0
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	if _vps.is_empty():
		var sol := DirectionalLight3D.new()
		sol.look_at_from_position(Vector3.ZERO, Vector3(0.50, -0.66, -0.68))
		sol.light_color = Color("fff1dc")
		sol.light_energy = 1.35
		vp.add_child(sol)
	var c := Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.near = 1.0
	c.far = 20.0
	c.environment = _ar
	vp.add_child(c)
	_vps.append(vp)
	_cameras.append(c)


## Fotografa cada ficha (o formato de `Boneco.vestir`) olhando para `parte`, ou para a de `cada` uma. Devolve uma figura por ficha, na ordem.
func tirar(fichas: Array, parte: String, cada: Array = []) -> Array[Texture2D]:
	var r: Array[Texture2D] = []
	for i in fichas.size():
		if i == _vps.size():
			_abrir_lugar()
		_pedidos[i] = [fichas[i], FOTO[parte if cada.is_empty() else cada[i]]]
		r.append(_vps[i].get_texture())
	while not _pedidos.is_empty() and _pedidos.keys().min() < _bonecos.size():
		_foto(_pedidos.keys().min())
	_revistas = 0
	_espera = REVER[0]
	set_process(true)
	return r


func _process(delta: float) -> void:
	if _pedidos.is_empty():
		_espera -= delta
		if _espera <= 0.0:
			for i in _bonecos.size():
				_vps[i].render_target_update_mode = SubViewport.UPDATE_ONCE
			_revistas += 1
			_espera = REVER[_revistas] - REVER[_revistas - 1] if _revistas < REVER.size() else 0.0
			set_process(_revistas < REVER.size())
		return
	var i := _bonecos.size()
	var b := Boneco.new()
	b.position = Vector3(i * 6.0, 0, 0)         # longe um do outro: cada camera so ve o seu
	_vps[i].add_child(b)
	b.montar()
	_bonecos.append(b)
	if _pedidos.has(i):
		_foto(i)


func _foto(i: int) -> void:
	var f: Array = _pedidos[i][1]
	_bonecos[i].vestir(_pedidos[i][0])
	_bonecos[i].rosto()
	_bonecos[i].rotation.y = f[2]
	_pedidos.erase(i)
	var c := _cameras[i]
	c.size = f[1]
	c.position = Vector3(i * 6.0, f[0], 0) + Vector3(0, sin(0.16), cos(0.16)) * 8.0
	c.rotation.x = -0.16
	_vps[i].render_target_update_mode = SubViewport.UPDATE_ONCE


func soltar() -> void:
	_pedidos.clear()
	_revistas = REVER.size()
	for b in _bonecos:
		b.queue_free()
	_bonecos.clear()
	set_process(false)
