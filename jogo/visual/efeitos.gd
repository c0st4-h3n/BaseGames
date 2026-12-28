class_name Efeitos
extends Node3D
## Pedacinhos de massa que voam: terra, agua, moeda, coracao. Andam em poses, como tudo que e vivo.
## Tambem cuida da marca no chao, da seta da dica e do que foi colhido, acima da cabeca.

const MAXIMO := 40

var _lotes: Dictionary[String, MultiMesh] = {}
var _soltos: Array[Dictionary] = []             ## {peca, p, v, giro, vida, tamanho}
var _malhas: Dictionary[String, Mesh]
var _marca := MeshInstance3D.new()
var _seta := MeshInstance3D.new()
var _erguido := MeshInstance3D.new()
var _tempo_erguido := 0
var _n := 0


func montar() -> void:
	_malhas = Materiais.malhas("res://arte/fazenda.glb")
	for n: String in ["Bolinha", "Gota", "Moeda", "Coracao"]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = _malhas[n]
		mm.instance_count = MAXIMO
		mm.visible_instance_count = 0
		mm.custom_aabb = AABB(Vector3(-16, -0.2, -12), Vector3(32, 5, 24))
		var inst := MultiMeshInstance3D.new()
		inst.multimesh = mm
		inst.material_override = Materiais.fresca()
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(inst)
		_lotes[n] = mm
	for x: Array in [[_marca, "Mira"], [_seta, "Seta"], [_erguido, ""]]:
		var no: MeshInstance3D = x[0]
		no.material_override = Materiais.fresca()
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		no.mesh = _malhas.get(x[1])
		no.visible = false
		add_child(no)
	Compasso.bateu.connect(_bateu)


func soltar(peca: String, onde: Vector3, quantos: int, forca := 1.0) -> void:
	for i in quantos:
		var a := TAU * (i + randf() * 0.7) / quantos
		_soltos.append({peca = peca, p = onde, v = Vector3(cos(a) * randf_range(0.5, 1.1), randf_range(1.6, 2.8), sin(a) * randf_range(0.5, 1.1)) * forca,
			giro = randf() * TAU, vida = randi_range(5, 7), tamanho = randf_range(0.7, 1.15)})


## Agua saindo do regador ate o alvo.
func jorrar(de: Vector3, ate: Vector3) -> void:
	for i in 7:
		var t := 0.32 + 0.03 * i
		var v := (ate + Vector3(randf_range(-0.25, 0.25), 0, randf_range(-0.25, 0.25)) - de) / t
		v.y += 0.5 * 9.0 * t
		_soltos.append({peca = "Gota", p = de, v = v, giro = 0.0, vida = 4 + i / 3, tamanho = randf_range(0.7, 1.1)})


func marcar(onde: Vector2, ligada: bool) -> void:
	_marca.visible = ligada
	_marca.position = Vector3(onde.x, 0.05, onde.y)


func apontar(onde: Vector2, altura: float, ligada: bool) -> void:
	_seta.visible = ligada
	_seta.position = Vector3(onde.x, altura + (0.12 if _n / 4 % 2 == 0 else 0.0), onde.y)


func erguer(peca: String) -> void:
	_erguido.mesh = _malhas[peca]
	_tempo_erguido = 7


## Chamado todo quadro, para o que foi colhido acompanhar as maos. Some se elas forem fazer outra coisa.
func seguir(onde: Vector3, frente: Vector2, maos_livres: bool) -> void:
	if not maos_livres and _tempo_erguido <= 5:
		_tempo_erguido = 0
	_erguido.visible = _tempo_erguido > 0 and _tempo_erguido <= 5
	# na mao do personagem: um pouco a frente, senao entra na aba do chapeu; na pose seguinte as maos descem
	_erguido.position = onde + Vector3(frente.x * 0.27, 2.12 if _tempo_erguido == 5 else 1.95, frente.y * 0.27)


func _bateu(n: int) -> void:
	_n = n
	const DT := 1.0 / 12.0
	_marca.scale = Vector3.ONE * (1.0 if n / 5 % 2 == 0 else 0.95)
	if _tempo_erguido > 0:
		_tempo_erguido -= 1
		_erguido.rotation.y = n * 0.5
		_erguido.scale = Vector3.ONE * (0.5 if _tempo_erguido == 0 else 1.0)
	var usados := {}
	for s: Dictionary in _soltos:
		s.vida -= 1
		s.v.y -= 9.0 * DT
		s.p += s.v * DT
		if s.p.y < 0.06:
			s.p.y = 0.06
			s.v = Vector3(s.v.x * 0.3, 0.0, s.v.z * 0.3)
		var k: int = usados.get(s.peca, 0)
		if s.vida > 0 and k < MAXIMO:
			var e: float = s.tamanho * (0.6 if s.vida == 1 else 1.0)
			_lotes[s.peca].set_instance_transform(k, Transform3D(Basis(Vector3.UP, s.giro + n * 0.7).scaled(Vector3(e, e, e)), s.p))
			usados[s.peca] = k + 1
	_soltos = _soltos.filter(func(s: Dictionary) -> bool: return s.vida > 0)
	for peca in _lotes:
		_lotes[peca].visible_instance_count = usados.get(peca, 0)
