class_name TerrenoCacos
extends RefCounted
## A forma das coisas que se tira do chao: onde a ferramenta encosta, de que cor e a lasca, ate que angulo a arvore tomba,
## e em que pedacos a pedra e o tronco se partem. Os pedacos saem da propria malha, com miolo de outra cor por dentro.
## Ler uma malha da placa de video custa: `preparar` faz isso ao abrir o jogo, e o resto so consulta.
##
## preparar(peca, malha)             le e parte esta peca, uma vez so
## contato(peca, malha, lugar, de, alto)   de onde a pessoa esta, o ponto da superficie nesta altura: {onde, normal, cor}
## deitar(peca, malha, lugar, eixo, pe)    quanto girar em volta de `pe` ate a copa encostar no chao, em radianos
## cacos(peca, malha)                [{malha, centro}] em que ela se parte
## talho(), racha()                  a marca que cada golpe deixa e que cresce no seguinte

const PARTES := {Pedra = 3, Seco_pedra_0 = 3, Seco_pedra_1 = 3, Seco_pedra_2 = 3, Rochedo = 5, Seco_tronco_2 = 3, Seco_tronco_3 = 3, Tronco_caido = 3}
const TORAS := ["Seco_tronco_3", "Tronco_caido"]  ## compridos: partem em toras, e o resto em gomos em volta do meio
const MIOLO := {Seco_tronco_2 = "dcb98c", Seco_tronco_3 = "dcb98c", Tronco_caido = "e8bd80"} ## a cor de dentro. O que falta aqui e pedra: a cor dela, mais clara
const MIOLO_DA_ARVORE := Color("eec48a")
const MIOLO_SECO := Color("dcb98c")

static var _lidas: Dictionary[Mesh, Dictionary] = {}
static var _cacos: Dictionary[Mesh, Array] = {}
static var _marcas: Dictionary[String, Mesh] = {}


static func preparar(peca: String, malha: Mesh) -> void:
	if malha == null:
		return
	_ler(malha)
	if PARTES.has(peca):
		cacos(peca, malha)


static func pronta(malha: Mesh) -> bool:
	return _lidas.has(malha)


## {partes, corpo: TriangleMesh, cor (a que mais aparece, em luz linear), pontos: a silhueta, so os pontos de cima}
static func _ler(malha: Mesh) -> Dictionary:
	if _lidas.has(malha):
		return _lidas[malha]
	var partes := malha.surface_get_arrays(0)
	var lugar: PackedVector3Array = partes[Mesh.ARRAY_VERTEX]
	var ordem: PackedInt32Array = partes[Mesh.ARRAY_INDEX]
	var cor: PackedColorArray = partes[Mesh.ARRAY_COLOR]
	var faces := PackedVector3Array()
	faces.resize(ordem.size())
	for k in ordem.size():
		faces[k] = lugar[ordem[k]]
	var corpo := TriangleMesh.new()
	corpo.create_from_faces(faces)
	var alto := malha.get_aabb().end.y
	var pontos := PackedVector3Array()
	var visto := {}
	for v in lugar:                             # um ponto por cubinho de 12 cm chega para saber onde a copa encosta
		var c := Vector3i((v / 0.12).round())
		if v.y > alto * 0.35 and not visto.has(c):
			visto[c] = true
			pontos.append(v)
	_lidas[malha] = {partes = partes, corpo = corpo, pontos = pontos, cor = cor}
	return _lidas[malha]


static func contato(peca: String, malha: Mesh, lugar: Transform3D, de: Vector2, alto: float) -> Dictionary:
	var x := _ler(malha)
	var volta := lugar.affine_inverse()
	var ate := _meio(peca, lugar, de)
	for h: float in [alto, alto * 0.6, alto * 0.3, 0.05]:
		var a := volta * Vector3(de.x, h, de.y)
		var b := volta * (Vector3(ate.x, h, ate.y) + (Vector3(ate.x, h, ate.y) - Vector3(de.x, h, de.y)) * 0.6)
		var r := (x.corpo as TriangleMesh).intersect_segment(a, b)
		if r.is_empty():
			continue
		var normal := (lugar.basis * (r.normal as Vector3)).normalized()
		if normal.dot(Vector3(de.x - ate.x, 0.3, de.y - ate.y)) < 0.0:
			normal = -normal
		return {onde = lugar * (r.position as Vector3), normal = normal, cor = _cor_em(x, r.position), achou = true}
	return {onde = Vector3(ate.x, alto * 0.5, ate.y), normal = Vector3(de.x - ate.x, 0.0, de.y - ate.y).normalized(), cor = _cor_em(x, Vector3(0, 0.2, 0)), achou = false}


## Para onde mirar: o meio da peca, ou o ponto mais perto do eixo dela, se for tronco deitado.
static func _meio(peca: String, lugar: Transform3D, de: Vector2) -> Vector2:
	var o := Vector2(lugar.origin.x, lugar.origin.z)
	if peca not in TORAS:
		return o
	var rumo := Vector2(lugar.basis.x.x, lugar.basis.x.z)
	var e := rumo.length()
	rumo /= e
	return o + rumo * clampf((de - o).dot(rumo), -0.7 * e, 0.7 * e)


static func _cor_em(x: Dictionary, p: Vector3) -> Color:
	var lugar: PackedVector3Array = x.partes[Mesh.ARRAY_VERTEX]
	var melhor := 0
	var menor := INF
	for k in lugar.size():
		var d := lugar[k].distance_squared_to(p)
		if d < menor:
			menor = d
			melhor = k
	var c: Color = x.cor[melhor]
	return Color(c, 1.0).linear_to_srgb()


static func miolo(peca: String, cor: Color, seco: bool) -> Color:
	if MIOLO.has(peca):
		return Color(MIOLO[peca])
	if "edra" in peca or peca == "Rochedo":
		return cor.lightened(0.28)
	return MIOLO_SECO if seco else MIOLO_DA_ARVORE


static func deitar(malha: Mesh, lugar: Transform3D, eixo: Vector3, pe: Vector3) -> float:
	var pontos: PackedVector3Array = lugar * (_ler(malha).pontos as PackedVector3Array)
	var rumo := eixo.cross(Vector3.UP)
	var de := 0.9
	var ate := 1.9
	for vez in 8:
		var m := (de + ate) * 0.5
		var c := cos(m)
		var s := sin(m)
		var baixo := INF
		for v in pontos:
			baixo = minf(baixo, pe.y + (v.y - pe.y) * c - (v - pe).dot(rumo) * s)
		if baixo > -0.1:                        # massa assenta: a copa afunda um dedo
			de = m
		else:
			ate = m
	return de


# ---------------------------------------------------------------- partir em pedacos

static func cacos(peca: String, malha: Mesh) -> Array:
	if _cacos.has(malha):
		return _cacos[malha]
	var x := _ler(malha)
	var partes: Array = x.partes
	var lugar: PackedVector3Array = partes[Mesh.ARRAY_VERTEX]
	var ordem: PackedInt32Array = partes[Mesh.ARRAY_INDEX]
	var caixa := malha.get_aabb()
	var n: int = PARTES.get(peca, 3)
	var tora := peca in TORAS
	var de_quem := PackedInt32Array()           # cada triangulo e de um caco
	for k in range(0, ordem.size(), 3):
		var m := (lugar[ordem[k]] + lugar[ordem[k + 1]] + lugar[ordem[k + 2]]) / 3.0 - caixa.get_center()
		var f := (m.x + 0.12 * sin(m.z * 9.0 + m.y * 7.0)) / caixa.size.x + 0.5 if tora else fposmod(atan2(m.z / caixa.size.z, m.x / caixa.size.x) / TAU + 0.13, 1.0)
		de_quem.append(clampi(int(f * n), 0, n - 1))
	# beira de cada caco: o lado de um triangulo cujo vizinho e de outro
	var donos := {}
	var chave := func(a: Vector3, b: Vector3) -> Array: return [Vector3i((a * 400.0).round()), Vector3i((b * 400.0).round())]
	for t in de_quem.size():
		for j in 3:
			donos[chave.call(lugar[ordem[t * 3 + j]], lugar[ordem[t * 3 + (j + 1) % 3]])] = de_quem[t]
	var saida := []
	for q in n:
		var novo := {}
		var p := [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedVector2Array(), PackedInt32Array()]
		var beiras := {}                        # caco vizinho -> lados
		for t in de_quem.size():
			if de_quem[t] != q:
				continue
			for j in 3:
				var v := ordem[t * 3 + j]
				if not novo.has(v):
					novo[v] = p[0].size()
					p[0].append(lugar[v])
					p[1].append(partes[Mesh.ARRAY_NORMAL][v])
					p[2].append(partes[Mesh.ARRAY_COLOR][v])
					p[3].append(partes[Mesh.ARRAY_TEX_UV][v])
				p[4].append(novo[v])
				var w := ordem[t * 3 + (j + 1) % 3]
				var outro: int = donos.get(chave.call(lugar[w], lugar[v]), q)
				if outro != q:
					beiras.get_or_add(outro if tora else 0, []).append([lugar[v], lugar[w], partes[Mesh.ARRAY_COLOR][v]])
		if p[4].is_empty():
			continue
		for outro: int in beiras:
			_tampar(p, beiras[outro], peca, caixa, tora)
		var centro := Vector3.ZERO
		for v: Vector3 in p[0]:
			centro += v
		centro /= p[0].size()
		var tangente := PackedFloat32Array()
		tangente.resize(p[0].size() * 4)
		for k in p[0].size():
			tangente[k * 4] = 1.0
			tangente[k * 4 + 3] = 1.0
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = p[0]
		a[Mesh.ARRAY_NORMAL] = p[1]
		a[Mesh.ARRAY_TANGENT] = tangente
		a[Mesh.ARRAY_COLOR] = p[2]
		a[Mesh.ARRAY_TEX_UV] = p[3]
		a[Mesh.ARRAY_INDEX] = p[4]
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		saida.append({malha = m, centro = centro})
	_cacos[malha] = saida
	return saida


## Fecha o corte com um leque ate o meio, da cor de dentro. O corte e abaulado, como massa rasgada com a mao.
static func _tampar(p: Array, lados: Array, peca: String, caixa: AABB, tora: bool) -> void:
	var meio := Vector3.ZERO
	var tom := Color.BLACK
	for l: Array in lados:
		meio += l[0]
		tom += l[2]
	meio /= lados.size()
	tom /= lados.size()
	if not tora:
		meio = meio.lerp(Vector3(caixa.get_center().x, caixa.position.y + caixa.size.y * 0.35, caixa.get_center().z), 0.7)
	var dentro := miolo(peca, Color(tom, 1.0).linear_to_srgb(), true).srgb_to_linear()
	var normal := Vector3.ZERO
	for l: Array in lados:
		normal += ((l[0] as Vector3) - meio).cross((l[1] as Vector3) - meio)
	normal = normal.normalized()
	var c: int = p[0].size()
	p[0].append(meio + normal * (0.05 if tora else 0.02))
	p[1].append(normal)
	p[2].append(dentro)
	p[3].append(Vector2(meio.x + meio.z, meio.y) * 0.6)
	for l: Array in lados:
		for k in 2:                             # um anel perto da casca e o miolo claro dentro
			var v: Vector3 = l[k]
			p[0].append(v)
			p[1].append((normal + (v - meio).normalized() * 0.6).normalized())
			p[2].append(dentro.lerp(tom, 0.35))
			p[3].append(Vector2(v.x + v.z, v.y) * 0.6)
		var a: int = p[0].size() - 2
		p[4].append_array([a + 1, a, c])


# ---------------------------------------------------------------- as marcas do golpe

## A mordida do machado: uma amendoa de massa clara com um vinco no meio. De frente para +Z, com 1 m de largura.
static func talho() -> Mesh:
	return _marca("talho", 12, func(a: float) -> Vector2: return Vector2(cos(a) * 0.5, sin(a) * 0.24 * (1.0 - 0.45 * absf(cos(a)))),
		[[1.0, 0.0, Color("7d5836")], [0.72, 0.07, Color("f0c98f")], [0.3, 0.035, Color("d9a868")], [0.0, 0.0, Color("a87643")]])


## A racha da picareta: uma estrela torta e escura, com a beirada clara de pedra lascada.
static func racha() -> Mesh:
	var raios := [0.5, 0.1, 0.36, 0.09, 0.46, 0.1, 0.3, 0.08, 0.42, 0.1]
	return _marca("racha", 10, func(a: float) -> Vector2: return Vector2.from_angle(a) * float(raios[roundi(a / TAU * 10.0) % 10]),
		[[1.0, 0.0, Color("8d857b")], [0.62, 0.03, Color("5b534b")], [0.0, 0.03, Color("3f3833")]])


static func _marca(nome: String, n: int, borda: Callable, aneis: Array) -> Mesh:
	if _marcas.has(nome):
		return _marcas[nome]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for anel: Array in aneis:
		for k in n:
			var b: Vector2 = borda.call(TAU * k / n) * float(anel[0])
			st.set_color((anel[2] as Color).srgb_to_linear())
			st.set_uv(b * 0.6)
			st.set_normal(Vector3(b.x, b.y, 0.6).normalized())
			st.set_tangent(Plane(1, 0, 0, 1))
			st.add_vertex(Vector3(b.x, b.y, anel[1]))
	for r in aneis.size() - 1:
		for k in n:
			var a := r * n + k
			var b := r * n + (k + 1) % n
			for i: int in [a, a + n, b, b, a + n, b + n]:
				st.add_index(i)
	_marcas[nome] = st.commit()
	return _marcas[nome]
