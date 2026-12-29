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
static var VIRADO := {Rochedo = 0.8}          ## onde comeca o primeiro corte, em gomos: longe de tirar uma fatia fina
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


## O ponto da peca que a camera ve em cima deste lugar do chao: onde a marca do golpe aparece em pedra e em tronco deitado.
static func a_mostra(malha: Mesh, lugar: Transform3D, onde: Vector2) -> Dictionary:
	var volta := lugar.affine_inverse()
	var r := (_ler(malha).corpo as TriangleMesh).intersect_segment(volta * Vector3(onde.x, 3.0, onde.y + 2.0), volta * Vector3(onde.x, 0.0, onde.y))
	if r.is_empty():
		return {}
	var normal := (lugar.basis * (r.normal as Vector3)).normalized()
	return {onde = lugar * (r.position as Vector3), normal = normal if normal.dot(Vector3(0, 0.8, 0.6)) > 0.0 else -normal}


## Este ponto esta debaixo ou em cima da peca? `p` ja no espaco dela.
static func embaixo(malha: Mesh, p: Vector3) -> bool:
	return not (_ler(malha).corpo as TriangleMesh).intersect_segment(Vector3(p.x, 2.0, p.z), Vector3(p.x, -2.0, p.z)).is_empty()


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
	var partes: Array = _ler(malha).partes
	var caixa := malha.get_aabb()
	var n: int = PARTES.get(peca, 3)
	var tora := peca in TORAS
	var eixo := caixa.get_center()
	if not tora and peca != "Rochedo":          # o meio do que e alto: as pedrinhas em volta nao puxam o corte
		var soma := Vector3.ZERO
		var quantos := 0
		for v: Vector3 in partes[Mesh.ARRAY_VERTEX]:
			if v.y > caixa.end.y * 0.5:
				soma += v
				quantos += 1
		eixo = Vector3(soma.x / quantos, eixo.y, soma.z / quantos)
	var formato: int = malha.surface_get_format(0) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
	var saida := []
	for q in n:
		var planos: Array[Plane] = []           # o caco fica atras destes planos
		var meio := eixo
		if tora:
			for lado: int in [-1, 1]:
				var k := q + (1 if lado > 0 else 0)
				if k > 0 and k < n:
					var normal := Vector3(lado, 0.10 * lado * (1 if k % 2 == 0 else -1), 0.16 * lado * (1 if k % 2 == 1 else -1)).normalized()
					planos.append(Plane(normal, Vector3(caixa.position.x + caixa.size.x * k / n, meio.y, meio.z)))
		else:                                   # gomos em volta de um eixo meio torto
			meio += Vector3(0.05, 0.0, 0.04) * caixa.size
			var a: float = TAU * (q + VIRADO.get(peca, 0.13) + 0.06 * sin(q * 2.4)) / n
			var b: float = TAU * (q + 1.0 + VIRADO.get(peca, 0.13) + 0.06 * sin((q + 1) % n * 2.4)) / n
			planos.append(Plane(Vector3(sin(a), 0.0, -cos(a)), meio))
			planos.append(Plane(Vector3(-sin(b), 0.0, cos(b)), meio))
		var caco := _cortar(partes, planos, peca, meio, tora)
		if caco.is_empty():
			continue
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, caco.partes, [], {}, formato)      # o mesmo formato da peca inteira: nada compila na hora
		saida.append({malha = m, centro = caco.centro})
	_cacos[malha] = saida
	return saida


## O que sobra da malha atras dos planos, com o corte fechado.
static func _cortar(partes: Array, planos: Array[Plane], peca: String, meio: Vector3, tora: bool) -> Dictionary:
	var lugar: PackedVector3Array = partes[Mesh.ARRAY_VERTEX]
	var normais: PackedVector3Array = partes[Mesh.ARRAY_NORMAL]
	var cores: PackedColorArray = partes[Mesh.ARRAY_COLOR]
	var uvs: PackedVector2Array = partes[Mesh.ARRAY_TEX_UV]
	var ordem: PackedInt32Array = partes[Mesh.ARRAY_INDEX]
	var p := [PackedVector3Array(), PackedVector3Array(), PackedColorArray(), PackedVector2Array(), PackedInt32Array()]
	var lados: Array[Array] = []                # de cada plano, os riscos do corte: [ponto, ponto, cor]
	lados.resize(planos.size())
	var novo := {}                              # ponto da malha -> ponto do caco
	for t in range(0, ordem.size(), 3):
		var dentro := true
		var fora := false
		for plano in planos:
			var acima := 0
			for j in 3:
				acima += 1 if plano.is_point_over(lugar[ordem[t + j]]) else 0
			dentro = dentro and acima == 0
			fora = fora or acima == 3
		if fora:
			continue
		if dentro:
			for j in 3:
				var v := ordem[t + j]
				if not novo.has(v):
					novo[v] = p[0].size()
					_ponto(p, lugar[v], normais[v], cores[v], uvs[v])
				p[4].append(novo[v])
			continue
		var roda := []                          # o triangulo cortado, ponto a ponto
		for j in 3:
			var v := ordem[t + j]
			roda.append([lugar[v], normais[v], cores[v], uvs[v]])
		for k in planos.size():
			var antes := roda
			roda = []
			var risco := []
			for j in antes.size():
				var a: Array = antes[j]
				var b: Array = antes[(j + 1) % antes.size()]
				var da := planos[k].distance_to(a[0])
				var db := planos[k].distance_to(b[0])
				if da <= 0.0:
					roda.append(a)
				if (da <= 0.0) != (db <= 0.0):
					var f := da / (da - db)
					var x := [a[0].lerp(b[0], f), a[1].lerp(b[1], f).normalized(), a[2].lerp(b[2], f), a[3].lerp(b[3], f)]
					roda.append(x)
					risco.append(x)
			if risco.size() == 2:
				lados[k].append([risco[0], risco[1]])
		if roda.size() < 3:
			continue
		var c: int = p[0].size()
		for x: Array in roda:
			_ponto(p, x[0], x[1], x[2], x[3])
		for j in roda.size() - 2:
			p[4].append_array([c, c + j + 1, c + j + 2])
	if p[4].is_empty():
		return {}
	for k in planos.size():
		_tampar(p, lados[k], planos, k, peca, meio, tora)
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
	return {partes = a, centro = centro}


static func _ponto(p: Array, onde: Vector3, normal: Vector3, cor: Color, uv: Vector2) -> void:
	p[0].append(onde)
	p[1].append(normal)
	p[2].append(cor)
	p[3].append(uv)


## Fecha o corte com um leque ate o meio, da cor de dentro: a casca fina na beirada e o miolo claro, um pouco estufado, como massa partida com a mao.
static func _tampar(p: Array, lados: Array, planos: Array[Plane], qual: int, peca: String, meio: Vector3, tora: bool) -> void:
	if lados.is_empty():
		return
	var plano := planos[qual]
	var centro := Vector3.ZERO
	var tom := Color.BLACK
	for l: Array in lados:
		centro += l[0][0] + l[1][0]
		tom += l[0][2]
	centro /= lados.size() * 2
	tom /= lados.size()
	if not tora:                                # o leque sai do eixo em que os gomos se encontram
		centro = Vector3(meio.x, centro.y, meio.z)
	var dentro := miolo(peca, Color(tom, 1.0).linear_to_srgb(), true).srgb_to_linear()
	for l: Array in lados:
		var a: Vector3 = l[0][0]
		var b: Vector3 = l[1][0]
		if not tora and planos.size() > 1:      # so a metade do corte que e deste gomo
			var outro := planos[1 - qual]
			if outro.distance_to(a) > 0.001 or outro.distance_to(b) > 0.001:
				continue
		if (a - centro).cross(b - centro).dot(plano.normal) > 0.0:
			var x := a
			a = b
			b = x
		var c: int = p[0].size()
		for v: Vector3 in [a, b]:
			var beira := (v - centro).normalized()
			_ponto(p, v, (plano.normal + beira * 0.8).normalized(), tom.lerp(dentro, 0.25), Vector2(v.x + v.z, v.y) * 0.6)
			var w := v.lerp(centro, 0.16) + plano.normal * 0.012
			_ponto(p, w, (plano.normal + beira * 0.35).normalized(), dentro, Vector2(w.x + w.z, w.y) * 0.6)
		_ponto(p, centro + plano.normal * (0.02 if tora else 0.0), plano.normal, dentro.lerp(tom, 0.15), Vector2(centro.x + centro.z, centro.y) * 0.6)
		p[4].append_array([c, c + 2, c + 1, c + 1, c + 2, c + 3, c + 1, c + 3, c + 4])


# ---------------------------------------------------------------- as marcas do golpe

## A mordida do machado: uma amendoa de massa clara com um vinco no meio. De frente para +Z, com 1 m de largura.
static func talho() -> Mesh:
	return _marca("talho", 12, func(a: float) -> Vector2: return Vector2(cos(a) * 0.5, sin(a) * 0.24 * (1.0 - 0.45 * absf(cos(a)))),
		[[1.0, 0.0, Color("7d5836")], [0.72, 0.07, Color("f0c98f")], [0.3, 0.035, Color("d9a868")], [0.0, 0.0, Color("a87643")]])


## A racha da picareta: uma estrela torta e escura, com a beirada clara de pedra lascada.
static func racha() -> Mesh:
	var raios := [0.5, 0.07, 0.035, 0.31, 0.06, 0.04, 0.46, 0.09, 0.05, 0.2, 0.04, 0.06, 0.42, 0.05]
	var vira := [0.0, 0.1, 0.0, -0.15, 0.0, 0.2, 0.22, 0.05, 0.0, -0.1, 0.0, 0.0, -0.24, -0.1]
	return _marca("racha", 14, func(a: float) -> Vector2: return Vector2.from_angle(a + float(vira[roundi(a / TAU * 14.0) % 14])) * float(raios[roundi(a / TAU * 14.0) % 14]),
		[[1.0, 0.0, Color("8d857b")], [0.62, 0.03, Color("5b534b")], [0.0, 0.03, Color("3f3833")]])


## O corte do tronco que tombou: uma rodela clara com um anel. De frente para +Z, com 1 m de largura.
static func tampa(seco: bool) -> Mesh:
	var claro := MIOLO_SECO if seco else MIOLO_DA_ARVORE
	return _marca("tampa_seca" if seco else "tampa", 11, func(a: float) -> Vector2: return Vector2.from_angle(a) * (0.5 + 0.035 * sin(a * 3.0 + 1.0)),
		[[1.0, 0.0, claro.darkened(0.45)], [0.84, 0.05, claro], [0.5, 0.07, claro.darkened(0.22)], [0.42, 0.08, claro.lightened(0.1)], [0.0, 0.1, claro.darkened(0.12)]])


## A mesma malha com a cor sumindo para a da madeira seca: o toco de uma arvore morta nao tem broto verde.
static func desbotar(malha: Mesh) -> Mesh:
	var partes := malha.surface_get_arrays(0)
	var cor: PackedColorArray = partes[Mesh.ARRAY_COLOR]
	var palha := Color("b99c75").srgb_to_linear()
	for k in cor.size():
		var l := clampf(cor[k].get_luminance() / 0.16, 0.45, 1.9)
		cor[k] = Color(cor[k].lerp(palha * l, 0.88), cor[k].a)
	partes[Mesh.ARRAY_COLOR] = cor
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, partes, [], {}, malha.surface_get_format(0) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	return m


## A grossura do tronco rente ao chao, em metros, com a peca do tamanho em que veio.
static func grossura(malha: Mesh) -> float:
	var menor := INF
	for v: Vector3 in _ler(malha).partes[Mesh.ARRAY_VERTEX]:
		if v.y < 0.3 and v.y > 0.1:
			menor = minf(menor, Vector2(v.x, v.z).length())
	return menor if menor < INF else 0.2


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
