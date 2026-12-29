class_name CriarVitrine
extends Node
## As amostras da tela de criar: o proprio boneco da pessoa com cada opcao, fotografado uma vez a cada troca.
## Um mundo so, oito cameras. Depois da foto nada disto desenha nem se mexe.

const LUGARES := 8
const LADO := 216                               ## pontos da foto
## parte -> [altura do meio, metros de alto, giro do boneco]
const FOTO := {"corpo": [0.98, 2.15, 0.0], "olhos": [1.21, 1.14, 0.0], "marca": [1.12, 0.92, 0.0], "cabelo": [1.24, 1.60, 0.5], "cabeca": [1.40, 1.42, 0.35], "tronco": [0.70, 1.10, 0.25],
	"pernas": [0.42, 0.98, 0.25], "pes": [0.17, 0.80, 0.45], "extra": [1.02, 1.16, 0.25], "rosto": [1.28, 1.34, 0.18]}

var _mundo := World3D.new()
var _vps: Array[SubViewport] = []
var _bonecos: Array[Boneco] = []
var _cameras: Array[Camera3D] = []


func montar(lugares := LUGARES) -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.98, 0.9, 0.78, 0.0)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("ffeedb")
	e.ambient_light_energy = 0.72
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_agx_contrast = 1.45
	for i in lugares:
		var vp := SubViewport.new()
		vp.world_3d = _mundo
		vp.transparent_bg = true
		vp.size = Vector2i(LADO, LADO)
		vp.msaa_3d = Viewport.MSAA_4X
		vp.positional_shadow_atlas_size = 0
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		add_child(vp)
		if i == 0:
			var sol := DirectionalLight3D.new()
			sol.look_at_from_position(Vector3.ZERO, Vector3(0.50, -0.66, -0.68))
			sol.light_color = Color("fff1dc")
			sol.light_energy = 1.35
			vp.add_child(sol)
		var b := Boneco.new()
		b.position = Vector3(i * 6.0, 0, 0)     # longe um do outro: cada camera so ve o seu
		vp.add_child(b)
		b.montar()
		var c := Camera3D.new()
		c.projection = Camera3D.PROJECTION_ORTHOGONAL
		c.near = 1.0
		c.far = 20.0
		c.environment = e
		vp.add_child(c)
		_vps.append(vp)
		_bonecos.append(b)
		_cameras.append(c)


## Fotografa cada ficha (o formato de `Boneco.vestir`) olhando para `parte`. Devolve uma figura por ficha, na ordem.
func tirar(fichas: Array, parte: String) -> Array[Texture2D]:
	var r: Array[Texture2D] = []
	var f: Array = FOTO[parte]
	for i in fichas.size():
		var b := _bonecos[i]
		b.vestir(fichas[i])
		b.rosto()
		b.rotation.y = f[2]
		var c := _cameras[i]
		c.size = f[1]
		c.position = Vector3(i * 6.0, f[0], 0) + Vector3(0, sin(0.16), cos(0.16)) * 8.0
		c.rotation.x = -0.16
		_vps[i].render_target_update_mode = SubViewport.UPDATE_ONCE
		r.append(_vps[i].get_texture())
	return r
