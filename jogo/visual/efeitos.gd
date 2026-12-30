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
## lascar(onde, rumo, cores, quantos)   lascas da cor da coisa que apanhou, espirrando para este lado
## poeira(onde, quantos)                po que se espalha rente ao chao: arvore caindo
## trazer(peca, de, espera, ao_chegar)  pula, quica, espera e voa para quem joga, esteja onde estiver
## contar(texto, figura)                "+4" com a figura, em cima da cabeca
## fumegar, jorrar, marcar, apontar, erguer, seguir   como sempre

const CONFETE := ["f0694f", "4a8cc9", "5baa62", "f2b632", "9b6bc2", "f08fb0"]
const BRILHO := [0.35, 0.9, 1.0, 0.75, 0.3]     ## a estrelinha abre e fecha
const VOO := 7                                  ## poses que um pedaco leva do chao ate a mao
const CONTA: Array[float] = [0.5, 1.25, 0.92, 1.05, 1.0] ## o numero estufa e assenta
const PREPARA: Array[String] = ["Fumaca", "Gota", "Lasca", "Bolinha", "Coracao", "Confete", "Brilho", "Petala", "Folha_cai", "Lasca_tinta", "Item_madeira", "Item_pedra"]
const ESQUENTA := 24                            ## poses, logo ao abrir, com um grao de cada um dentro da pessoa: o que e novo na placa de video sai escuro
const CONTA_FICA := 17                          ## poses que ele fica

var _lotes := Lotes.new()
var _soltos: Array[Dictionary] = []             ## {peca, p, v, giro, vida, tamanho}
var _malhas: Dictionary[String, Mesh]
var _marca := MeshInstance3D.new()
var _marca_meia := Vector2.ONE
var _seta := MeshInstance3D.new()
var _erguido := MeshInstance3D.new()
var _tempo_erguido := 0
var _graos: Lotes                               ## so enquanto esquenta
var _esquenta := 0
var _n := 0
var _pessoa := Vector3.ZERO                     ## onde ela esta: o que caiu voa atras dela
var _numero := Label3D.new()
var _numero_figura := Sprite3D.new()
var _numero_pose := 99
var _numero_soma := {}                          ## figura -> quanto ja esta escrito, se cair outra coisa antes de o numero sumir


func montar() -> void:
	_malhas = com_pedacinhos(Acervo.malhas())
	_lotes.malhas = _malhas
	_lotes.sombra = false
	_lotes.material = Materiais.marcada()       # o que voa, a mira e a seta passam na frente da silhueta
	add_child(_lotes)
	_lotes.preparar(PREPARA)
	for x: Array in [[_marca, "Mira"], [_seta, "Seta"], [_erguido, ""]]:
		var no: MeshInstance3D = x[0]
		no.material_override = Materiais.marcada()
		no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		no.mesh = _malhas.get(x[1])
		no.visible = false
		add_child(no)
	_numero.font = Estilo.tema().default_font
	_numero.font_size = 96
	_numero.outline_size = 30
	_numero.modulate = Color("fff4e2")
	_numero.outline_modulate = Color("4a3327")
	for no: SpriteBase3D in [_numero_figura]:
		no.pixel_size = 0.004
	for no: GeometryInstance3D in [_numero, _numero_figura]:
		no.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		no.no_depth_test = true
		no.hide()
		add_child(no)
	_numero.pixel_size = 0.0052
	_numero.render_priority = 2
	_numero.outline_render_priority = 1
	_numero.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	Compasso.bateu.connect(_bateu)
	aquecer()


## Desenha um grao de cada pedacinho, escondido dentro da pessoa, por algumas poses.
func aquecer(poses := ESQUENTA) -> void:
	_esquenta = poses
	if _graos == null:
		_graos = Lotes.new()
		_graos.malhas = _malhas
		_graos.sombra = false
		_graos.material = Materiais.marcada()
		add_child(_graos)


func _esquentar() -> void:
	if _graos == null:
		return
	_esquenta -= 1
	if _esquenta < 0:
		_graos.queue_free()
		_graos = null
		return
	_graos.comecar()
	for peca in PREPARA:
		_graos.por(peca, Transform3D(Basis.from_scale(Vector3.ONE * 0.004), _pessoa + Vector3(0, 0.6, 0)))
	_graos.terminar()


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


## Lascas da cor da coisa, abrindo em leque para os dois lados do golpe e um pouco para a camera: para tras a cabeca de quem bate taparia.
func lascar(onde: Vector3, rumo: Vector3, cores: Array, quantos: int, forca := 1.0) -> void:
	for i in quantos:
		var vira := -1.0 if (i % 3 == 0 if absf(rumo.x) > 0.6 else i % 2 == 0) else 1.0
		var lado := Vector3(-rumo.z, 0.0, rumo.x) * vira * (signf(rumo.x) if absf(rumo.x) > 0.6 else 1.0) if rumo != Vector3.ZERO else Vector3.RIGHT.rotated(Vector3.UP, TAU * i / quantos)
		var v := (rumo * randf_range(-0.2, 0.7) + lado * randf_range(0.8, 2.0) + Vector3(0.0, randf_range(1.9, 3.3), 0.35)) * forca
		_soltos.append({peca = "Lasca_tinta", p = onde + lado * 0.12 + v * 0.06, v = v, giro = randf() * TAU, vida = randi_range(7, 10), tamanho = randf_range(1.3, 2.4) * sqrt(forca),
			cor = cores[i % cores.size()], rola = randf_range(0.7, 1.5)})


## Po que abre para os lados e some, rente ao chao.
func poeira(onde: Vector3, quantos: int, forca := 1.0) -> void:
	for i in quantos:
		var a := TAU * (i + randf() * 0.6) / quantos
		_soltos.append({peca = "Fumaca", p = onde + Vector3(cos(a), 0.0, sin(a)) * 0.15, v = Vector3(cos(a) * 1.5, randf_range(0.25, 0.6), sin(a) * 1.1) * forca, giro = randf() * TAU,
			vida = randi_range(6, 9), tamanho = randf_range(1.0, 1.6), leve = true, freia = 0.78})


## Um pedaco do que caiu: salta, quica no chao, da um tempo e voa para a pessoa. `para` devolve outro destino (a pilha, o Joao).
func trazer(peca: String, de: Vector3, espera: int, ao_chegar := Callable(), para := Callable(), tamanho := 1.0) -> void:
	var a := randf() * TAU
	_soltos.append({peca = peca, p = de, v = Vector3(cos(a) * randf_range(0.4, 0.9), randf_range(2.6, 3.4), sin(a) * randf_range(0.4, 0.9)), giro = randf() * TAU,
		vida = espera + VOO, espera = espera, tamanho = tamanho, chega = ao_chegar, para = para})


## O que ela ganhou, em cima da cabeca. Se vier mais do mesmo antes de sumir, soma.
func contar(quanto: int, figura: String) -> void:
	if _numero_pose >= CONTA_FICA:
		_numero_soma.clear()
	_numero_soma[figura] = _numero_soma.get(figura, 0) + quanto
	_numero.text = "+%d" % _numero_soma[figura]
	_numero_figura.texture = Acervo.figura(figura)
	_numero_figura.pixel_size = 0.5 / maxf(_numero_figura.texture.get_height(), 1.0)
	_numero_pose = 0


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


## A marca do quadrado, ou em volta de uma coisa do chao: `meia` e a metade do tamanho dela.
func marcar(onde: Vector2, ligada: bool, meia := Vector2(0.5, 0.5), giro := 0.0) -> void:
	_marca.visible = ligada
	_marca.position = Vector3(onde.x, 0.05, onde.y)
	_marca.rotation.y = giro
	_marca_meia = meia * 2.0


func apontar(onde: Vector2, altura: float, ligada: bool) -> void:
	_seta.visible = ligada
	_seta.position = Vector3(onde.x, altura + (0.12 if _n / 4 % 2 == 0 else 0.0), onde.y)


func erguer(peca: String) -> void:
	_erguido.mesh = _malhas[peca]
	_tempo_erguido = 7


## Chamado todo quadro, para o que foi colhido acompanhar as maos. Some se elas forem fazer outra coisa.
func seguir(onde: Vector3, frente: Vector2, maos_livres: bool) -> void:
	_pessoa = onde
	if not maos_livres and _tempo_erguido <= 5:
		_tempo_erguido = 0
	_erguido.visible = _tempo_erguido > 0 and _tempo_erguido <= 5
	# na mao do personagem: um pouco a frente, senao entra na aba do chapeu; na pose seguinte as maos descem
	_erguido.position = onde + Vector3(frente.x * 0.27, 2.12 if _tempo_erguido == 5 else 1.95, frente.y * 0.27)


func _bateu(n: int) -> void:
	_n = n
	const DT := 1.0 / 12.0
	_marca.scale = Vector3(_marca_meia.x, 1.0, _marca_meia.y) * (1.0 if n / 5 % 2 == 0 else 0.95)
	_por_numero()
	if _tempo_erguido > 0:
		_tempo_erguido -= 1
		_erguido.rotation.y = n * 0.5
		_erguido.scale = Vector3.ONE * (0.5 if _tempo_erguido == 0 else 1.0)
	_esquentar()
	_lotes.comecar()
	for s: Dictionary in _soltos:
		s.vida -= 1
		if s.has("inteira"):
			_andar_levado(s)
			continue
		if s.has("espera"):
			_andar_trazido(s)
			continue
		if not s.has("leve"):
			s.v.y -= 9.0 * DT
		if s.has("plana"):                      # papelzinho: cai devagar
			s.v.y = maxf(s.v.y, -1.3)
		s.p += s.v * DT
		if s.has("freia"):
			s.v *= float(s.freia)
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
		elif s.has("rola"):                     # rodopia no ar e para quando cai
			b = Basis(Vector3(cos(s.giro), 0.2, sin(s.giro)).normalized(), s.giro + (n * float(s.rola) if s.p.y > 0.07 else 0.0))
		elif s.has("freia"):
			e *= minf(1.0, 0.35 + 0.16 * int(s.vida))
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


## Salta e quica enquanto espera; depois vai atras da pessoa, cada pose um pedaco maior do caminho.
func _andar_trazido(s: Dictionary) -> void:
	const DT := 1.0 / 12.0
	var e: float = s.tamanho
	var estica := 1.0
	if s.vida >= VOO:
		s.v.y -= 11.0 * DT
		s.p += s.v * DT
		if s.p.y < 0.12:
			s.p.y = 0.12
			estica = 0.7 if s.v.y < -1.5 else 1.0
			s.v = Vector3(s.v.x * 0.4, -s.v.y * 0.38 if s.v.y < -1.0 else 0.0, s.v.z * 0.4)
		if s.vida == VOO:                       # agacha para pular
			estica = 0.6
			s.de = s.p
	else:
		var alvo: Vector3 = s.para.call() if (s.para as Callable).is_valid() else _pessoa + Vector3(0, 1.0, 0)
		if s.vida <= 0:
			if (s.chega as Callable).is_valid():
				s.chega.call()
			return
		var t := 1.0 - float(s.vida) / VOO
		t = t * t * (1.6 - 0.6 * t)
		s.p = (s.de as Vector3).lerp(alvo, t) + Vector3(0, 3.0 * t * (1.0 - t), 0)
		estica = 1.25
		e *= 1.0 if s.vida > 1 else 0.7
	_lotes.por(s.peca, Transform3D(Basis.from_scale(Vector3(e / sqrt(estica), e * estica, e / sqrt(estica))) * Basis(Vector3.UP, s.giro + (0.0 if s.p.y < 0.13 else _n * 0.6)), s.p))


func _por_numero() -> void:
	_numero_pose += 1
	var fica := _numero_pose < CONTA_FICA
	_numero.visible = fica
	_numero_figura.visible = fica
	if not fica:
		return
	var e: float = CONTA[mini(_numero_pose, CONTA.size() - 1)] * (0.7 if _numero_pose == CONTA_FICA - 1 else 1.0)
	var onde := _pessoa + Vector3(0, 2.25 + 0.03 * minf(_numero_pose, 8.0), 0)
	_numero.scale = Vector3.ONE * e
	_numero_figura.scale = Vector3.ONE * e
	_numero.position = onde
	_numero_figura.position = onde
	_numero.offset = Vector2(38, 0)
	_numero_figura.offset = Vector2(-0.24 / _numero_figura.pixel_size, 0)


## Junta as pecas feitas aqui mesmo: a rodelinha do confete, a estrelinha e o pingo da garoa.
static func com_pedacinhos(malhas: Dictionary[String, Mesh]) -> Dictionary[String, Mesh]:
	if not malhas.has("Confete"):
		malhas["Confete"] = _confete()
		malhas["Brilho"] = _estrela()
		if malhas.has("Lasca"):
			malhas["Lasca_tinta"] = _tingivel(malhas["Lasca"])
		malhas["Pingo"] = _achatada(4, func(k: int) -> float: return 0.15 if k % 2 == 0 else 0.022, 0.02, Color(0.72, 0.88, 1.0, 0.5), 0.0)
	return malhas


## A mesma malha, branca, para pegar a cor de cada copia. O claro e escuro pintado nela continua.
static func _tingivel(malha: Mesh) -> Mesh:
	var partes := malha.surface_get_arrays(0)
	var cor: PackedColorArray = partes[Mesh.ARRAY_COLOR]
	var claro := 0.01
	for c in cor:
		claro = maxf(claro, c.get_luminance())
	var tinge := PackedVector2Array()
	tinge.resize(cor.size())
	tinge.fill(Vector2(1, 0))
	for k in cor.size():
		var q := lerpf(1.0, cor[k].get_luminance() / claro, 0.6)
		cor[k] = Color(q, q, q, 1.0)
	partes[Mesh.ARRAY_COLOR] = cor
	partes[Mesh.ARRAY_TEX_UV2] = tinge
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes)
	return m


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
