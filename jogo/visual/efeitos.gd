class_name Efeitos
extends Node3D
## Pedacinhos de massa que voam: terra, agua, moeda, coracao. Andam em poses, como tudo que e vivo.
## Tambem cuida da marca no chao, da seta da dica e do que foi colhido, acima da cabeca.

var _lotes := Lotes.new()
var _soltos: Array[Dictionary] = []             ## {peca, p, v, giro, vida, tamanho}
var _malhas: Dictionary[String, Mesh]
var _marca := MeshInstance3D.new()
var _seta := MeshInstance3D.new()
var _erguido := MeshInstance3D.new()
var _tempo_erguido := 0
var _n := 0


func montar() -> void:
	_malhas = Materiais.malhas("res://arte/fazenda.glb")
	_malhas.merge(Materiais.malhas("res://arte/maquinas.glb"))
	_lotes.malhas = _malhas
	_lotes.sombra = false
	add_child(_lotes)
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


## Coisas indo em arco de um lugar para o outro: abastecer, pegar, guardar.
func voar(peca: String, de: Vector3, para: Vector3, quantos: int) -> void:
	for i in mini(quantos, 6):
		var t := 0.42
		var v := (para - de) / t
		v.y += 0.5 * 9.0 * t
		_soltos.append({peca = peca, p = de + Vector3(randf_range(-0.15, 0.15), 0.12 * i, randf_range(-0.1, 0.1)), v = v, giro = randf() * TAU, vida = 6, tamanho = 0.9})


## Uma bolinha de fumaca que sobe devagar.
func fumegar(onde: Vector3) -> void:
	_soltos.append({peca = "Fumaca", p = onde, v = Vector3(randf_range(0.05, 0.25), 0.7, 0.0), giro = randf() * TAU, vida = 12, tamanho = randf_range(0.8, 1.2), leve = true})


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
	_lotes.comecar()
	for s: Dictionary in _soltos:
		s.vida -= 1
		if not s.has("leve"):
			s.v.y -= 9.0 * DT
		s.p += s.v * DT
		if s.p.y < 0.06:
			s.p.y = 0.06
			s.v = Vector3(s.v.x * 0.3, 0.0, s.v.z * 0.3)
		if s.vida > 0:
			var e: float = s.tamanho * (0.6 if s.vida == 1 else 1.0)
			_lotes.por(s.peca, Transform3D(Basis(Vector3.UP, s.giro + n * 0.7).scaled(Vector3(e, e, e)), s.p))
	_soltos = _soltos.filter(func(s: Dictionary) -> bool: return s.vida > 0)
	_lotes.terminar()
