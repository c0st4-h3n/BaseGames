class_name VizinhoCaminhos
extends RefCounted
## Por onde os vizinhos andam: A* na grade de 1 m do mapa, a mesma em que se constroi.
## Prefere o caminho que a pessoa fez, depois a estrada de terra; evita canteiro e esteira; cerca, so pulando, e se nao der a volta.
##
## rota(de, para)     as acoes para o `Vizinho.mandar`: ir, e pular quando ha cerca. Vazio se nao tem como
## livre(p, raio)     cabe alguem aqui?
## perto_de(p, raio)  o lugar livre mais perto

const CALCADA := 0.5                            ## quanto custa cada metro, em relacao a grama
const ESTRADA := 0.7
const BEIRADA := 1.375                          ## encostado em parede, arvore ou agua
const APERTO := 4.5                             ## ha um poste ou tronco bem na passagem para o vizinho: so se nao houver outro jeito
const CANTEIRO := 5.0
const ESTEIRA := 4.0
const CERCA := 16.0
const BAIXA := 22.0
const DE_TERRA := [Vector2(-6.75, -3.92), Vector2(-5.45, -3.92), Vector2(-4.95, -3.22), Vector2(-3.95, -2.8), Vector2(-2.7, -2.86), Vector2(-1.3, -2.88), Vector2(-0.55, -2.5),
	Vector2(-0.22, -1.7), Vector2(-0.2, -0.75), Vector2(-0.55, 0.35), Vector2(-0.72, 1.8), Vector2(-0.5, 3.5), Vector2(-0.12, 5.3), Vector2(0.22, 7.3), Vector2(0.48, 9.6), Vector2(0.68, 12.2),
	Vector2(0.75, 19), Vector2(-0.75, 19), Vector2(-0.85, 15.2), Vector2(-1.0, 12.2), Vector2(-1.2, 9.6), Vector2(-1.48, 7.3), Vector2(-1.85, 5.3), Vector2(-2.22, 3.5), Vector2(-2.36, 1.8),
	Vector2(-2.32, 0.45), Vector2(-2.75, -0.62), Vector2(-3.85, -1.18), Vector2(-5.15, -1.72), Vector2(-6.15, -2.5), Vector2(-6.8, -3.25)] ## o desenho da peca Caminho_fazenda (arte/exportar/mapa.py)
const FOLGA := 0.24
const CERCAS := ["cerca", "cerquinha_branca", "cerca_viva"] ## as que se pulam
const BAIXAS := ["canteiro_rosa", "canteiro_margarida", "canteiro_lavanda", "banco_tronco", "sapo_pedra"] ## tambem se pulam, se a volta for longa ou nem existir: enfeite nao pode prender ninguem em casa

var mundo: Mundo
var _cenario: Cenario
var _a := AStarGrid2D.new()
var _custo := PackedFloat32Array()              ## 0 = nao passa
var _estrada := PackedByteArray()
var _sujos: Dictionary[Vector2i, bool] = {}
var _tudo := true


func montar(de: Mundo, cenario: Cenario) -> void:
	mundo = de
	_cenario = cenario
	_a.region = Rect2i(Grade.ORIGEM, Grade.TAMANHO)
	_a.cell_size = Vector2.ONE
	_a.offset = Grade.centro(Vector2i.ZERO)
	_a.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_a.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	_a.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	_a.update()
	_custo.resize(Grade.TAMANHO.x * Grade.TAMANHO.y)
	_estrada.resize(_custo.size())
	var poligono := PackedVector2Array(DE_TERRA)
	for i in _custo.size():
		var c := Grade.centro(Grade.do_indice(i))
		if absf(c.x) < 8.0 and (Geometry2D.is_point_in_polygon(c, poligono) or c.distance_to(Vector2(0, 18)) < 3.2):
			_estrada[i] = 1


## Alguma coisa mudou neste quadrado (ou em tudo): refaz a conta na proxima vez que alguem perguntar.
func sujar(q := Grade.NADA) -> void:
	if q == Grade.NADA:
		_tudo = true
	else:
		_sujos[q] = true


func atualizar() -> void:
	if _tudo:
		_tudo = false
		_sujos.clear()
		for y in range(Grade.ORIGEM.y, Grade.FIM.y):
			for x in range(Grade.ORIGEM.x, Grade.FIM.x):
				_conferir(Vector2i(x, y))
	elif not _sujos.is_empty():
		var feitos := {}
		for q: Vector2i in _sujos:
			for y in range(-1, 4):
				for x in range(-1, 4):
					var p := q + Vector2i(x, y)
					if not feitos.has(p) and Grade.dentro(p):
						feitos[p] = true
						_conferir(p)
		_sujos.clear()


func _conferir(q: Vector2i) -> void:
	var c := _quanto_custa(q)
	_custo[Grade.indice(q)] = c
	_a.set_point_solid(q, c <= 0.0)
	if c > 0.0:
		_a.set_point_weight_scale(q, c)


func _quanto_custa(q: Vector2i) -> float:
	if not mundo.pisa(q):
		return BAIXA if mundo.terras.viva(q) and not mundo.obras.tem(q) and _so_mato(Grade.centro(q)) else 0.0
	var o := mundo.obras.em(q)
	if not o.is_empty():
		if o.id in CERCAS:
			return CERCA
		if o.id in BAIXAS:
			return BAIXA
		if o.id == "amarelinha":
			return CALCADA                      # ninguem resiste
		if o.id == "esteira":
			return ESTEIRA
		if mundo.pisavel(o):
			return CALCADA
		return 0.0
	var c := Grade.centro(q)
	if _cenario.dentro(c, FOLGA):
		return BAIXA if _so_mato(c) else 0.0
	if mundo.cultivos.tem(q):
		return CANTEIRO
	if _cenario.dentro(c, 0.5):
		for x: Vector2 in [Vector2(0.5, 0), Vector2(-0.5, 0), Vector2(0, 0.5), Vector2(0, -0.5)]:
			if _cenario.dentro(c + x, 0.05):
				return APERTO
		return BEIRADA
	return ESTRADA if _estrada[Grade.indice(q)] == 1 else 1.0


## O que ha aqui e so arbusto ou pedra: da para pular.
func _so_mato(p: Vector2) -> bool:
	var tem := false
	for b: Dictionary in _cenario._perto(p):
		var l: Vector2 = (p - b.centro).rotated(b.giro)
		if absf(l.x) < b.meia.x + FOLGA and absf(l.y) < b.meia.y + FOLGA:
			if b.peca not in ["Arbusto", "Pedra"] or maxf(b.meia.x, b.meia.y) > 0.6:
				return false
			tem = true
	return tem


func custo(p: Vector2) -> float:
	var q := Grade.quadrado(p)
	return _custo[Grade.indice(q)] if Grade.dentro(q) else 0.0


## Da para ficar em pe aqui: fora de obra, agua, arvore, canteiro e cerca.
func livre(p: Vector2, raio := 0.3) -> bool:
	atualizar()
	var c := custo(p)
	return c > 0.0 and (c < ESTEIRA or c == APERTO) and not _cenario.dentro(p, raio)


func perto_de(p: Vector2, raio := 0.3, ate := 5) -> Vector2:
	if livre(p, raio):
		return p
	var melhor := Vector2.INF
	var perto := INF
	var q := Grade.quadrado(p)
	for y in range(-ate, ate + 1):
		for x in range(-ate, ate + 1):
			var c := Grade.centro(q + Vector2i(x, y))
			var d := c.distance_squared_to(p)
			if d < perto and livre(c, raio):
				perto = d
				melhor = c
	return melhor


func _passa(q: Vector2i) -> bool:
	return Grade.dentro(q) and _custo[Grade.indice(q)] > 0.0


func _entrada(p: Vector2) -> Vector2i:
	var q := Grade.quadrado(p)
	if _passa(q) and _custo[Grade.indice(q)] != BAIXA:
		return q
	var melhor := Grade.NADA
	var perto := INF
	for y in range(-4, 5):
		for x in range(-4, 5):
			var v := q + Vector2i(x, y)
			if _passa(v) and _custo[Grade.indice(v)] != BAIXA:
				var d := Grade.centro(v).distance_squared_to(p)
				if d < perto:
					perto = d
					melhor = v
	return melhor


func rota(de: Vector2, para: Vector2) -> Array[Dictionary]:
	atualizar()
	var r: Array[Dictionary] = []
	if de.distance_to(para) < 1.6 and _reto(de, para, INF) and _bate(de, para).is_empty():
		r.append({faz = &"ir", pontos = PackedVector2Array([para])})
		return r
	var a := _entrada(de)
	var b := _entrada(para)
	if a == Grade.NADA or b == Grade.NADA:
		return r
	var ids := _a.get_id_path(a, b)
	if ids.is_empty():
		return r
	var trecho := PackedVector2Array([de])
	var saltando := false
	for i in ids.size():
		var q := ids[i]
		var cerca := _custo[Grade.indice(q)] >= CERCA
		var c := Grade.centro(q)
		if cerca:
			if not saltando and trecho.size() > 0:
				_fechar(r, trecho)
			saltando = true
		elif saltando:
			var antes := Grade.centro(ids[i - 1])
			r.append({faz = &"pular", p = c, giro = atan2(c.x - antes.x, c.y - antes.y), alto = 0.0, por_cima = 0.6})
			trecho = PackedVector2Array([c])
			saltando = false
		elif i > 0 or q != Grade.quadrado(de):      # parou na quina de um quadrado ocupado: primeiro sai dele
			trecho.append(c)
	trecho.append(para)
	_fechar(r, trecho)
	return r


## Tira os pontos a mais: anda reto sempre que o reto nao custa mais que a volta.
func _fechar(r: Array[Dictionary], t: PackedVector2Array) -> void:
	if t.size() < 2:
		return
	var cantos := PackedVector2Array([t[0]])
	for i in range(1, t.size() - 1):
		if i == 1 or i == t.size() - 2 or not (t[i] - t[i - 1]).is_equal_approx(t[i + 1] - t[i]):
			cantos.append(t[i])
	cantos.append(t[-1])
	var s := PackedVector2Array()
	var i := 0
	while i < cantos.size() - 1:
		var j := mini(i + 5, cantos.size() - 1)
		var gasto := 0.0
		var ate := PackedFloat32Array([0.0])
		for k in range(i, j):
			gasto += _gasto(cantos[k], cantos[k + 1])
			ate.append(gasto)
		while j > i + 1 and not _reto(cantos[i], cantos[j], ate[j - i] * 1.03 + 0.1):
			j -= 1
		_desviar(s, cantos[i], cantos[j])
		s.append(cantos[j])
		i = j
	r.append({faz = &"ir", pontos = s})


## Um poste ou tronco pode estar bem na quina de quatro quadrados livres: quem cruza na diagonal passa por dentro dele.
## Aqui entra um ponto do lado, para dar a volta.
func _desviar(s: PackedVector2Array, a: Vector2, b: Vector2) -> void:
	var no_meio := _bate(a, b)
	if no_meio.is_empty():
		return
	var melhor := Vector2.INF
	var menor := INF
	var lado := (b - a).orthogonal().normalized()
	for longe: float in [0.2, 0.35, 0.5, 0.65, 0.8]:
		for x: float in [longe, -longe]:
			var p: Vector2 = no_meio.centro + lado * (x + signf(x) * minf((no_meio.meia as Vector2).length(), 1.0))
			var d := a.distance_to(p) + p.distance_to(b)
			if d < menor and custo(p) > 0.0 and custo(p) < CERCA and _bate(a, p).is_empty() and _bate(p, b).is_empty():
				menor = d
				melhor = p
		if melhor != Vector2.INF:
			s.append(melhor)
			return


## A primeira coisa do cenario no caminho reto daqui ate ali. Vazio se passa limpo, ou se ja parte (ou chega) encostado nela.
func _bate(a: Vector2, b: Vector2) -> Dictionary:
	var n := ceili(a.distance_to(b) / 0.12)
	for i in range(1, n):
		var p := a.lerp(b, float(i) / n)
		if custo(p) in [1.0, ESTRADA]:
			continue                            # nada encosta neste quadrado
		for x: Dictionary in _cenario._perto(p):
			if _dentro_de(x, p, 0.05) and not _dentro_de(x, a, 0.05) and not _dentro_de(x, b, 0.05):
				return x
	return {}


static func _dentro_de(b: Dictionary, p: Vector2, folga: float) -> bool:
	var l: Vector2 = (p - b.centro).rotated(b.giro)
	return absf(l.x) < b.meia.x + folga and absf(l.y) < b.meia.y + folga


func _gasto(a: Vector2, b: Vector2) -> float:
	var n := maxi(ceili(a.distance_to(b) / 0.33), 1)
	var soma := 0.0
	for i in n:
		soma += maxf(custo(a.lerp(b, (i + 0.5) / n)), 0.3)
	return soma * a.distance_to(b) / n


## Cabe andar reto daqui ate ali, com o corpo inteiro, gastando no maximo isto?
func _reto(a: Vector2, b: Vector2, teto: float) -> bool:
	var d := a.distance_to(b)
	if d < 0.01:
		return true
	var n := maxi(ceili(d / 0.33), 1)
	var lado := (b - a).orthogonal() / d * 0.27
	var soma := 0.0
	for i in n:
		var p := a.lerp(b, (i + 0.5) / n)
		var c := custo(p)
		if c <= 0.0 or c >= CERCA or custo(p + lado) <= 0.0 or custo(p - lado) <= 0.0:
			return false
		if c in [BEIRADA, APERTO] and _cenario.dentro(p, 0.14):
			return false                        # a parede ou o tronco pega so um canto deste quadrado
		soma += c
		if soma * d / n > teto:
			return false
	return true
