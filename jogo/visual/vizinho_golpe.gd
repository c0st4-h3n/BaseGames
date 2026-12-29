class_name VizinhoGolpe
extends RefCounted
## O golpe de machado e de picareta do Joao, montado aqui osso por osso: sobe, PARA la em cima, bate seco, a lamina fica presa, ele puxa e volta.
## E um clipe como os do Blender (ver `Vizinho.clipe`), mais `item`: onde a ferramenta esta em cada pose, no espaco do osso `corpo`.
##
## As contas partem da pose de parado do proprio bicho: o ombro acompanha o tronco e cada braco se dobra (ou estica, que e massinha) ate a mao.

const BATE := 5                                 ## a pose do contato
const TAMANHO := 0.80                           ## a ferramenta e a mesma da pessoa, que e bem maior que ele
const MAOS := [0.14, 0.37]                      ## onde a direita e a esquerda seguram, em metros de cabo
## O pe do cabo, para onde ele vai e para onde corta, medidos nas malhas de personagem.glb.
const CABO := {
	&"machado": {pe = Vector3(0.6534, 0.2153, 0.1484), eixo = Vector3(-0.2351, 0.9639, -0.1250), fio = Vector3(0.8511, 0.2663, 0.4525), alcance = [0.75, 0.30]},
	&"picareta": {pe = Vector3(0.6519, 0.2155, 0.1513), eixo = Vector3(-0.2471, 0.9592, -0.1375), fio = Vector3(0.8502, 0.2827, 0.4442), alcance = [0.66, 0.39]},
}
## Cada pose: sz corpo achatado ou esticado · desce o quadril · incl e giro do tronco · cab a cabeca, em graus · mao: a direita ·
## cabo e fio: para onde o cabo aponta e para onde o corte olha · solta: a esquerda, quando larga o cabo · olho 1 = fechado · boca 1 = aberta
const MACHADO := [
	{sz = 1.0, desce = 0.0, incl = 5.0, giro = -6.0, cab = Vector2(-4, 6), mao = Vector3(-0.10, 0.36, 0.30), cabo = Vector3(0.25, 0.80, 0.55), fio = Vector3(0.2, -0.6, 0.8)},
	{sz = 0.91, desce = -0.035, incl = 13.0, giro = -18.0, cab = Vector2(-10, 16), mao = Vector3(-0.26, 0.31, 0.27), cabo = Vector3(-0.15, 0.62, 0.77), fio = Vector3(0.1, -0.8, 0.6)},
	{sz = 1.08, desce = 0.02, incl = -7.0, giro = -26.0, cab = Vector2(0, 22), mao = Vector3(-0.42, 0.56, 0.12), cabo = Vector3(-0.40, 0.88, 0.25), fio = Vector3(0.1, -0.2, 1.0), solta = Vector3(0.16, 0.42, 0.32)},
	{sz = 1.14, desce = 0.03, incl = -14.0, giro = -32.0, cab = Vector2(5, 28), mao = Vector3(-0.42, 0.72, -0.02), cabo = Vector3(-0.30, 0.80, -0.52), fio = Vector3(0.1, 0.5, 0.85), solta = Vector3(0.17, 0.47, 0.37), boca = 1},
	{sz = 1.12, desce = 0.03, incl = -16.0, giro = -34.0, cab = Vector2(6, 30), mao = Vector3(-0.42, 0.71, -0.05), cabo = Vector3(-0.30, 0.76, -0.58), fio = Vector3(0.1, 0.55, 0.8), solta = Vector3(0.18, 0.46, 0.38), boca = 1},
	{sz = 0.82, desce = -0.055, incl = 27.0, giro = 16.0, cab = Vector2(-14, -12), mao = Vector3(-0.04, 0.45, 0.29), cabo = Vector3(0.10, 0.0, 1.0), fio = Vector3(0.45, -0.9, 0.0), olho = 1},
	{sz = 0.95, desce = -0.03, incl = 20.0, giro = 12.0, cab = Vector2(-4, -8), mao = Vector3(-0.04, 0.41, 0.29), cabo = Vector3(0.10, 0.02, 1.0), fio = Vector3(0.45, -0.9, 0.0), olho = 1},
	{sz = 0.89, desce = -0.05, incl = 7.0, giro = 5.0, cab = Vector2(2, -2), mao = Vector3(-0.04, 0.44, 0.29), cabo = Vector3(0.10, 0.03, 1.0), fio = Vector3(0.45, -0.9, 0.0)},
	{sz = 1.06, desce = 0.01, incl = -3.0, giro = -4.0, cab = Vector2(2, 4), mao = Vector3(-0.08, 0.40, 0.30), cabo = Vector3(0.15, 0.55, 0.80), fio = Vector3(0.3, -0.8, 0.5)},
]
const PICARETA := [
	{sz = 1.0, desce = 0.0, incl = 5.0, giro = -4.0, cab = Vector2(-2, 4), mao = Vector3(-0.09, 0.36, 0.30), cabo = Vector3(0.15, 0.78, 0.60), fio = Vector3(0.0, -0.6, 0.8)},
	{sz = 0.90, desce = -0.04, incl = 15.0, giro = -12.0, cab = Vector2(-10, 10), mao = Vector3(-0.22, 0.31, 0.29), cabo = Vector3(-0.10, 0.55, 0.83), fio = Vector3(0.0, -0.8, 0.6)},
	{sz = 1.10, desce = 0.02, incl = -8.0, giro = -18.0, cab = Vector2(2, 15), mao = Vector3(-0.40, 0.60, 0.14), cabo = Vector3(-0.28, 0.94, 0.20), fio = Vector3(0.0, -0.2, 1.0), solta = Vector3(0.18, 0.42, 0.30)},
	{sz = 1.17, desce = 0.04, incl = -17.0, giro = -22.0, cab = Vector2(8, 18), mao = Vector3(-0.40, 0.77, 0.0), cabo = Vector3(-0.22, 0.88, -0.42), fio = Vector3(0.0, 0.4, 0.9), solta = Vector3(0.20, 0.48, 0.36), boca = 1},
	{sz = 1.15, desce = 0.04, incl = -19.0, giro = -22.0, cab = Vector2(9, 18), mao = Vector3(-0.40, 0.76, -0.03), cabo = Vector3(-0.22, 0.84, -0.50), fio = Vector3(0.0, 0.5, 0.86), solta = Vector3(0.20, 0.47, 0.37), boca = 1},
	{sz = 0.80, desce = -0.06, incl = 32.0, giro = 6.0, cab = Vector2(-20, -5), mao = Vector3(-0.03, 0.46, 0.30), cabo = Vector3(0.04, 0.02, 1.0), fio = Vector3(0.0, -1.0, 0.0), olho = 1},
	{sz = 0.96, desce = -0.03, incl = 24.0, giro = 4.0, cab = Vector2(-8, -4), mao = Vector3(-0.03, 0.42, 0.30), cabo = Vector3(0.04, 0.08, 1.0), fio = Vector3(0.0, -1.0, 0.1), olho = 1},
	{sz = 0.88, desce = -0.05, incl = 11.0, giro = 2.0, cab = Vector2(0, -2), mao = Vector3(-0.03, 0.44, 0.30), cabo = Vector3(0.04, 0.05, 1.0), fio = Vector3(0.0, -1.0, 0.0)},
	{sz = 1.06, desce = 0.01, incl = -3.0, giro = -2.0, cab = Vector2(2, 2), mao = Vector3(-0.07, 0.40, 0.31), cabo = Vector3(0.08, 0.55, 0.83), fio = Vector3(0.0, -0.8, 0.5)},
]


static func clipe(m: Dictionary, quem: String, nome: StringName) -> Dictionary:
	var solto := Vizinho.clipe(m, quem, &"parado")
	var ossos: int = m.n
	var ix: Dictionary = m.indice
	var poses: Array = PICARETA if nome == &"picareta" else MACHADO
	var de_pe := Transform3D(Basis(solto.r[int(ix.tronco)] as Quaternion), solto.p[int(ix.tronco)])
	var c := {nome = nome, n = poses.size(), p = PackedVector3Array(), r = [] as Array[Quaternion], e = PackedVector3Array(), olhos = PackedByteArray(), boca = PackedByteArray(), pes = PackedVector3Array(),
		item = [] as Array[Transform3D], bate = PackedInt32Array([BATE])}
	for k in poses.size():
		var x: Dictionary = poses[k]
		var o := k * ossos
		for i in ossos:
			c.p.append(solto.p[i])
			c.r.append(solto.r[i])
			c.e.append(solto.e[i])
		var largo := 1.0 / sqrt(float(x.sz))
		c.e[o + int(ix.corpo)] = Vector3(largo, x.sz, largo)
		var tronco := Transform3D(Basis.from_euler(Vector3(deg_to_rad(x.incl), deg_to_rad(x.giro), 0.0)), solto.p[int(ix.tronco)] + Vector3(0, x.desce, 0))
		c.p[o + int(ix.tronco)] = tronco.origin
		c.r[o + int(ix.tronco)] = tronco.basis.get_rotation_quaternion()
		c.r[o + int(ix.cabeca)] = Quaternion.from_euler(Vector3(deg_to_rad(x.cab.x), deg_to_rad(x.cab.y), 0.0))
		for pe: String in ["pe_E", "pe_D"]:         # os pes ficam onde estao, por mais que o corpo amasse
			var p: Vector3 = solto.p[int(ix[pe])] * (solto.e[int(ix.corpo)] as Vector3)
			c.p[o + int(ix[pe])] = Vector3(p.x / largo, p.y / float(x.sz), p.z / largo)
			c.pes.append(p)
		var eixo := (x.cabo as Vector3).normalized()
		var cabo := Transform3D(_base(eixo, x.fio), x.mao - eixo * MAOS[0])
		c.item.append(cabo)
		_braco(c, solto, ix, o, "D", tronco * de_pe.affine_inverse(), x.mao)
		_braco(c, solto, ix, o, "E", tronco * de_pe.affine_inverse(), x.get("solta", cabo * Vector3(0, 0, MAOS[1])))
		c.olhos.append(int(x.get("olho", 0)))
		c.boca.append(int(x.get("boca", 0)))
	return c


## Do ombro ate a mao. Sobrou braco, o cotovelo cai para fora; faltou, a massa estica.
static func _braco(c: Dictionary, solto: Dictionary, ix: Dictionary, o: int, lado: String, leva: Transform3D, mao: Vector3) -> void:
	var b := int(ix["braco_" + lado])
	var a := int(ix["antebraco_" + lado])
	var m := int(ix["mao_" + lado])
	var ombro: Vector3 = solto.p[b]
	var cotovelo: Vector3 = solto.p[a]
	var cima := ombro.distance_to(cotovelo)
	var baixo := cotovelo.distance_to(solto.p[m])
	var de := leva * ombro
	var longe := de.distance_to(mao)
	var meio := de.lerp(mao, cima / (cima + baixo))
	if longe < cima + baixo:
		var fora := Vector3(1.0 if lado == "E" else -1.0, -0.8, 0.0)
		fora = (fora - (mao - de).normalized() * fora.dot((mao - de).normalized())).normalized()
		meio += fora * sqrt(maxf(cima * cima - pow(longe * cima / (cima + baixo), 2.0), 0.0))
	c.p[o + b] = de
	c.p[o + a] = meio
	c.p[o + m] = mao
	for x: Array in [[b, ombro, cotovelo, de, meio, cima], [a, cotovelo, solto.p[m], meio, mao, baixo]]:
		var antes: Vector3 = (x[2] - x[1]).normalized()
		var agora: Vector3 = (x[4] - x[3]).normalized()
		c.r[o + x[0]] = Quaternion(antes, agora) * (solto.r[x[0]] as Quaternion)
		var estica := (x[4] as Vector3).distance_to(x[3]) / float(x[5])
		c.e[o + x[0]] = Vector3(1.0 / sqrt(estica), estica, 1.0 / sqrt(estica))


## O cabo em +Z e o corte em -Y.
static func _base(eixo: Vector3, corta: Vector3) -> Basis:
	var fio := (corta - eixo * eixo.dot(corta)).normalized()
	return Basis(eixo.cross(fio), -fio, eixo)


## Leva a malha da ferramenta, como ela sai de personagem.glb, para o cabo deitado em +Z e o corte para baixo.
static func encaixe(qual: StringName) -> Transform3D:
	var x: Dictionary = CABO[qual]
	return (Transform3D(_base((x.eixo as Vector3).normalized(), x.fio), x.pe).affine_inverse()).scaled(Vector3.ONE * TAMANHO)


## Ate onde o golpe chega: a ponta que corta, a partir do meio do corpo.
static func alcance(qual: StringName) -> float:
	var x: Dictionary = (PICARETA if qual == &"picareta" else MACHADO)[BATE]
	return (x.mao.z - MAOS[0]) / sqrt(float(x.sz)) + float(CABO[qual].alcance[0]) * TAMANHO
