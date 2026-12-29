class_name Efeitos
extends Node3D
## Pedacinhos de massa que voam: terra, agua, moeda, coracao. Andam em poses, como tudo que e vivo.
## Tambem cuida da marca no chao, da seta da dica e do que foi colhido, acima da cabeca.
##
## soltar(peca, onde, quantos, forca)   um punhado que pula e cai: terra, folha, moeda, "Coracao"
## subir(peca, onde, quantos)           sobe devagar, balancando: coracao de bicho feliz
## voar(peca, de, para, quantos)        em arco rapido, de um lugar para outro
## levar(peca, de, para, ao_chegar)     um item so, grande e bem visto: sai esticado, faz o arco e chega amassado. Sem limite de distancia
## confete(onde, quantos)               bolinhas de massa de todas as cores
## brilhar(onde, quantos)               estrelinha que abre e fecha: colheita, item pronto
## fumegar, jorrar, marcar, apontar, erguer, seguir   como sempre

const CONFETE := ["f0694f", "4a8cc9", "5baa62", "f2b632", "9b6bc2", "f08fb0"]
const BRILHO := [0.35, 0.9, 1.0, 0.75, 0.3]     ## a estrelinha abre e fecha

var _lotes := Lotes.new()
var _soltos: Array[Dictionary] = []             ## {peca, p, v, giro, vida, tamanho}
var _malhas: Dictionary[String, Mesh]
var _marca := MeshInstance3D.new()
var _seta := MeshInstance3D.new()
var _erguido := MeshInstance3D.new()
var _tempo_erguido := 0
var _n := 0


func montar() -> void:
	_malhas = com_pedacinhos(Acervo.malhas())
	_lotes.malhas = _malhas
	_lotes.sombra = false
	_lotes.material = Materiais.marcada()       # o que voa, a mira e a seta passam na frente da silhueta
	add_child(_lotes)
	_lotes.preparar(["Fumaca", "Gota", "Lasca", "Bolinha", "Coracao", "Confete", "Brilho", "Petala", "Folha_cai"])
	add_child(Esquenta.new(_malhas, Materiais.marcada()))
	for x: Array in [[_marca, "Mira"], [_seta, "Seta"], [_erguido, ""]]:
		var no: MeshInstance3D = x[0]
		no.material_override = Materiais.marcada()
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


## Um item indo de um lugar a outro, para ser visto: colheita que vai para a mochila, presente, prato que vai para a mesa.
func levar(peca: String, de: Vector3, para: Vector3, ao_chegar := Callable(), tamanho := 1.0) -> void:
	var vida := clampi(ceili(de.distance_to(para) * 1.1), 6, 14)
	_soltos.append({peca = peca, p = de, de = de, para = para, giro = randf() * TAU, vida = vida, inteira = vida, tamanho = tamanho, chega = ao_chegar})


## Sobe devagar de um lado para o outro.
func subir(peca: String, onde: Vector3, quantos: int) -> void:
	for i in quantos:
		_soltos.append({peca = peca, p = onde + Vector3((i - (quantos - 1) * 0.5) * 0.3, 0.1 * (i % 2), 0), v = Vector3(0, 0.85, 0), giro = i * 2.0, vida = 14 + 2 * (i % 2), tamanho = 0.9, leve = true, danca = i * 2})


func confete(onde: Vector3, quantos := 24) -> void:
	for i in quantos:
		var a := TAU * (i + randf()) / quantos
		var f := randf_range(0.4, 1.5)
		_soltos.append({peca = "Confete", p = onde, v = Vector3(cos(a) * f, randf_range(2.4, 4.2), sin(a) * f), giro = randf() * TAU, vida = randi_range(12, 18), tamanho = randf_range(0.7, 1.3),
			cor = Color(CONFETE[i % CONFETE.size()]), plana = true})


## Estrelinhas de massa que abrem e fecham em cinco poses.
func brilhar(onde: Vector3, quantos := 4) -> void:
	for i in quantos:
		var a := TAU * (i + randf() * 0.6) / quantos
		var longe := 0.0 if quantos == 1 else randf_range(0.25, 0.5)
		_soltos.append({peca = "Brilho", p = onde + Vector3(cos(a) * longe, randf_range(0.0, 0.35), sin(a) * longe * 0.6), v = Vector3.ZERO, giro = 0.0, vida = BRILHO.size() + i % 3, tamanho = randf_range(0.8, 1.2), leve = true, brilho = true})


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
		if s.has("inteira"):
			_andar_levado(s)
			continue
		if not s.has("leve"):
			s.v.y -= 9.0 * DT
		if s.has("plana"):                      # papelzinho: cai devagar
			s.v.y = maxf(s.v.y, -1.3)
		s.p += s.v * DT
		if s.p.y < 0.06:
			s.p.y = 0.06
			s.v = Vector3(s.v.x * 0.3, 0.0, s.v.z * 0.3)
		if s.vida <= 0:
			continue
		var e: float = s.tamanho * (0.6 if s.vida == 1 else 1.0)
		var b := Basis(Vector3.UP, s.giro + n * 0.7)
		var p: Vector3 = s.p
		if s.has("brilho"):
			if s.vida > BRILHO.size():
				continue
			e *= BRILHO[BRILHO.size() - s.vida]
			b = Basis(Vector3.RIGHT, -Ambiente.INCLINACAO) * Basis(Vector3.BACK, s.vida * 0.35)
		elif s.has("danca"):                    # sempre de frente, indo e vindo
			p.x += 0.09 * sin((n + int(s.danca)) * 0.9)
			e *= minf(1.0, 0.45 + 0.2 * (16 - int(s.vida)))
			b = Basis(Vector3.BACK, 0.25 * sin((n + int(s.danca)) * 0.9))
		elif s.has("plana"):
			b = Basis(Vector3(cos(s.giro), 0.3, sin(s.giro)).normalized(), n * 0.9 + float(s.giro))
		_lotes.por(s.peca, Transform3D(b.scaled(Vector3(e, e, e)), p), s.get("cor", Lotes.SEM_COR))
	_soltos = _soltos.filter(func(s: Dictionary) -> bool: return s.vida > 0)
	_lotes.terminar()


## O arco do que esta sendo levado. Estica na saida e no voo, amassa na chegada.
func _andar_levado(s: Dictionary) -> void:
	var t := 1.0 - float(s.vida) / float(s.inteira)
	var de: Vector3 = s.de
	var para: Vector3 = s.para
	var alto := 0.7 + de.distance_to(para) * 0.16
	s.p = de.lerp(para, t) + Vector3(0, 4.0 * alto * t * (1.0 - t), 0)
	var estica := 1.0 + 0.35 * absf(1.0 - 2.0 * t)
	if s.vida == 1:
		estica = 0.6
	if s.vida <= 0:
		if (s.chega as Callable).is_valid():
			s.chega.call()
		return
	var e: float = s.tamanho
	_lotes.por(s.peca, Transform3D(Basis.from_scale(Vector3(e / sqrt(estica), e * estica, e / sqrt(estica))) * Basis(Vector3.UP, s.giro + t * 5.0), s.p))


## Junta as pecas feitas aqui mesmo: a rodelinha do confete, a estrelinha e o pingo da garoa.
static func com_pedacinhos(malhas: Dictionary[String, Mesh]) -> Dictionary[String, Mesh]:
	if not malhas.has("Confete"):
		malhas["Confete"] = _confete()
		malhas["Brilho"] = _estrela()
		malhas["Pingo"] = _achatada(4, func(k: int) -> float: return 0.15 if k % 2 == 0 else 0.022, 0.02, Color(0.72, 0.88, 1.0, 0.5), 0.0)
	return malhas


## Uma rodelinha de massa branca, tingida em cada copia.
static func _confete() -> Mesh:
	return _achatada(6, func(_k: int) -> float: return 0.075, 0.022, Color.WHITE, 1.0)


## Uma estrela gorda de quatro pontas, que brilha.
static func _estrela() -> Mesh:
	return _achatada(8, func(k: int) -> float: return 0.19 if k % 2 == 0 else 0.065, 0.03, Color(1.0, 0.86, 0.42, 0.0), 0.0)


## Um biscoito de n pontas, de frente para +Z. `tinge` marca se pega a cor de cada copia.
static func _achatada(n: int, raio: Callable, grosso: float, cor: Color, tinge: float) -> Mesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := cor.srgb_to_linear()
	for lado: float in [1.0, -1.0]:
		for k in n:
			var a := TAU * k / n + PI / 2
			var b := TAU * (k + 1) / n + PI / 2
			var pontas := [Vector3(0, 0, grosso * lado), Vector3(cos(a), sin(a), 0) * float(raio.call(k)), Vector3(cos(b), sin(b), 0) * float(raio.call((k + 1) % n))]
			if lado > 0.0:                      # na Godot a frente e o lado em que os pontos giram como o relogio
				pontas.reverse()
			for p: Vector3 in pontas:
				st.set_color(c)
				st.set_uv(Vector2(p.x, p.y) * 0.6)
				st.set_uv2(Vector2(tinge, 0))
				st.set_normal(Vector3(p.x * 4.0, p.y * 4.0, lado).normalized())
				st.set_tangent(Plane(1, 0, 0, 1))
				st.add_vertex(p)
	return st.commit()
