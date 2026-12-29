class_name Invasao
extends Node3D
## Desenha o ataque: os bichos, flechas, pegadas, raspas, gelo, agua e o clarao da lanterna. So le o ataque; o que ele conta vira
## pedacinho voando e som.

signal tremeu(quanto: float, onde: Vector2)     ## passo do Grandao, maquina rachando: de 0 a 1

const PEGADA: Array[float] = [0.75, 1.35, 0.9, 0.5, 2.2] ## por Ataque.Tipo
const LEVE := [Ataque.Tipo.FARELO, Ataque.Tipo.CASCA, Ataque.Tipo.POEIRA]
const CLARAO := [0.35, 0.75, 1.0, 1.04, 1.0]    ## tamanho do anel de luz em cada pose
const GOTAS := 6                                ## em cada fio de agua do esguicho
const GELO := Color("bfe6f5")
const LUZ := Color(0.36, 0.33, 0.16)
const OURO := Color(0.42, 0.44, 0.18)         ## brilha: a luz da massa acesa ja puxa para o amarelo

var mundo: Mundo
var ressecados := Ressecados.new()
var gente := Vector2.INF                        ## onde esta quem ajuda: os bichos passam em volta
var _oficina: Oficina
var _efeitos: Efeitos
var _coisas := Lotes.new()                      ## flecha, raspa, o que a Poeira leva, estrelinhas
var _brilho := Lotes.new()                      ## gelo, agua e luz: sem sombra
var _chao := Lotes.new()
var _defesa := {}                               ## arte/defesas.json: de onde sai a agua
var _agua := false                              ## a arte nova do esguicho, em duas partes, esta no jogo
var _pegadas := 0
var _n := 0
var _clarao := -100                             ## pose em que a lanterna acendeu
var _onde_clarao := Vector2.ZERO
var _apito := -100
var _molhou := -1                               ## a ultima pose em que a agua pingou


func montar(oficina: Oficina, efeitos: Efeitos) -> void:
	_oficina = oficina
	_efeitos = efeitos
	ressecados.pisou.connect(_pisou)
	add_child(ressecados)
	ressecados.montar(0, [Ataque.Tipo.FARELO, Ataque.Tipo.TORRAO, Ataque.Tipo.CASCA, Ataque.Tipo.POEIRA, Ataque.Tipo.GRANDAO])
	var m := Acervo.malhas()
	for l: Lotes in [_coisas, _brilho, _chao]:
		l.malhas = m
		l.sombra = false
		add_child(l)
	_brilho.malhas = m.duplicate()
	_brilho.malhas["Gelo"] = _gelo()
	_brilho.malhas["Estrela_tonta"] = _estrela()
	_brilho.malhas["Clarao"] = _anel(0.045, LUZ, 0.0)
	_brilho.malhas["Som_do_apito"] = _anel(0.009, Color(0.3, 0.42, 0.5), 0.0)
	_agua = m.has("Esguicho_topo") and m.has("Jato") and m.has("Esguicho_base")
	_defesa = Ressecados._ler("defesas")
	Compasso.bateu.connect(func(n: int) -> void: _n = n)


func ligar(de: Mundo) -> void:
	if mundo != null and mundo.na_noite.is_connected(_fato):
		mundo.na_noite.disconnect(_fato)
	mundo = de
	_pegadas = -1
	_clarao = -100
	_apito = -100
	ressecados.esquecer()
	if mundo != null:
		mundo.na_noite.connect(_fato)
		desenhar(0.0, 0.0)
	else:
		_oficina._paradas.trocar("Esguicho", "Esguicho") # de dia ele fica inteiro e quieto
		gente = Vector2.INF
		for l: Lotes in [_coisas, _brilho, _chao]:
			l.comecar()
			l.terminar()


## `f` diz quanto do passo de regra ja passou, para o movimento sair liso.
func desenhar(f: float, delta: float) -> void:
	var a := mundo.ataque
	if a == null:
		return
	ressecados.mostrar(a, f, delta, gente)
	_coisas.comecar()
	_brilho.comecar()
	for i in a.pos.size():
		if a.estado[i] == Ataque.Estado.ESPERANDO:
			continue
		if a.vida[i] <= 0 and (a.estado[i] == Ataque.Estado.FORA or a.tempo[i] > 1.0):
			_coisas.por("Item_raspa", Transform3D(Basis(Vector3.UP, i * 1.7).scaled(Vector3.ONE * 1.3), Vector3(a.pos[i].x, 0.12, a.pos[i].y + (1.0 if a.tipo[i] == Ataque.Tipo.GRANDAO else 0.0))))
		if a.estado[i] == Ataque.Estado.FORA:
			continue
		if a.carga[i]:
			_levar(i)
		if a.tipo[i] == Ataque.Tipo.GRANDAO and a.susto[i] > a.passos:
			_tontear(i)
	_voar(a, f)
	_molhar(a)
	for b in a.bestas:
		if b.gelo > a.passos:
			var some := 1.0 if b.gelo - a.passos > 8 or _n % 2 == 0 else 0.9 # derretendo, encolhe e volta
			_brilho.por("Gelo", Transform3D(Basis.from_scale(Vector3(some, some, some)), Vector3(b.p.x, 0.0, b.p.y)))
		if b.rapida > a.passos:                 # de tao rapida, treme
			_oficina.mirar(b.q, b.p + _rumo_da_besta(a, b) + Vector2.from_angle(_n * 2.4) * 0.22)
	for x: Array in [[_n - _clarao, "Clarao", _onde_clarao, Ataque.LUZ], [(_n - _apito) / 2, "Som_do_apito", _onde_clarao, 7.0]]:
		if x[0] >= 0 and x[0] < CLARAO.size():
			var r: float = CLARAO[x[0]] * x[3]
			_brilho.por(x[1], Transform3D(Basis.from_scale(Vector3(r, 1.0, r)), Vector3(x[2].x, 0.12, x[2].y)))
	_coisas.terminar()
	_brilho.terminar()
	if a.rastros.size() != _pegadas:
		_pisar(a)


## O item que ela roubou, em cima da trouxa: da para ver o que esta indo embora.
func _levar(i: int) -> void:
	var item := mundo.ajustes.itens().get(mundo.carga_de(i)) as Object
	if item == null:
		return
	var peca: String = item.peca
	if not Acervo.tem(peca):
		return
	_coisas.por(peca, Transform3D(Basis(Vector3.UP, _n * 0.1).scaled(Vector3.ONE * 1.5), ressecados.carga_em(i) + Vector3(0, 0.12, 0)))


## Estrelinhas girando em volta da cabeca: o Grandao ouviu o apito.
func _tontear(i: int) -> void:
	var v := ressecados.vivos[i]
	var cabeca := v.lugar * ressecados._encaixe(v.pose).origin
	for k in 5:
		var g := _n * 0.42 + TAU * k / 5.0
		_brilho.por("Estrela_tonta", Transform3D(Basis(Vector3.RIGHT, -0.8) * Basis(Vector3.BACK, _n * 0.5 + k), cabeca + Vector3(cos(g) * 0.95, 0.75 + 0.1 * sin(g * 2.0), sin(g) * 0.7)))


func _voar(a: Ataque, f: float) -> void:
	var peca := "Virote_pedra" if mundo.economia.pecas.get("virote", 0) > 0 else "Virote"
	var alto := _oficina.ponto("Besta", "topo").y + 0.12
	for x in a.flechas:
		var t := clampf((a.passos + f - x.sai) / maxf(x.chega - x.sai, 0.5), 0.0, 1.0)
		var onde := ressecados.vivos[x.quem].lugar.origin if x.quem < ressecados.vivos.size() else Vector3(a.pos[x.quem].x, 0, a.pos[x.quem].y)
		var ate := Vector3(onde.x, 1.6 if a.tipo[x.quem] == Ataque.Tipo.GRANDAO else (1.0 if a.tipo[x.quem] == Ataque.Tipo.POEIRA else 0.4), onde.z)
		var de := Vector3(x.de.x, alto, x.de.y)
		if de.distance_to(ate) > 0.1:
			_coisas.por(peca, Transform3D(Basis.looking_at(de - ate), de.lerp(ate, t)))


## O esguicho: gira devagar, e cada fio de agua e uma fila de gotas compridas que anda um pouco a cada pose.
func _molhar(a: Ataque) -> void:
	if not _agua or a.esguichos.is_empty() or Oficina.partes({id = "esguicho", giro = 0})[0][0] != "Esguicho":
		return
	var topo := _em(_defesa.get("Esguicho", {}).get("topo"), Vector3(0, 0.5, 0))
	var bico := _em(_defesa.get("Esguicho_topo", {}).get("bico"), Vector3(0, 0.4, 0.56))
	_oficina._paradas.trocar("Esguicho", "Esguicho_base")
	var pingou := _n != _molhou
	_molhou = _n
	for k in a.esguichos.size():
		var e := a.esguichos[k]
		var giro := _n * 0.21 + k
		_coisas.por("Esguicho_topo", Transform3D(Basis(Vector3.UP, giro), Vector3(e.x, topo.y, e.y)))
		if a.acabou:
			continue
		for fio in 3:
			var t := Transform3D(Basis(Vector3.UP, giro + (fio - 1) * 0.2), Vector3(e.x, topo.y, e.y))
			var ate := Ataque.RAIO_ESGUICHO - bico.z - 0.3 * absf(fio - 1)
			for g in GOTAS:
				var x := (g + (_n % 3) / 3.0) / GOTAS
				# sai para cima e cai no chao na beirada do alcance
				var p := Vector3(bico.x, bico.y + 1.5 * x - (1.5 + bico.y + topo.y) * x * x, bico.z + ate * x)
				var cai := atan2(-(1.5 - 2.0 * (1.5 + bico.y + topo.y) * x), ate)
				_brilho.por("Jato", t * Transform3D(Basis(Vector3.RIGHT, cai) * Basis.from_scale(Vector3.ONE * (0.75 + 0.5 * x)), p))
			if pingou and (_n + fio) % 3 == 0:
				var c := t * Vector3(0, 0, Ataque.RAIO_ESGUICHO - 0.1)
				_efeitos.soltar("Gota", Vector3(c.x, 0.1, c.z), 2, 0.5)
		if pingou:
			Som.tocar("esguicho", -14.0)


static func _em(x: Variant, senao: Vector3) -> Vector3:
	return Vector3(x[0], x[1], x[2]) if x is Array and x.size() == 3 else senao


## Para onde a besta esta virada: para o alvo da ultima flecha, ou para o bicho mais perto.
func _rumo_da_besta(a: Ataque, b: Dictionary) -> Vector2:
	var melhor := Vector2(0, 1)
	var perto := INF
	for i in a.pos.size():
		if a.na_fazenda(i) and a.pos[i].distance_squared_to(b.p) < perto:
			perto = a.pos[i].distance_squared_to(b.p)
			melhor = (a.pos[i] - b.p).normalized()
	return melhor


func _pisar(a: Ataque) -> void:
	_pegadas = a.rastros.size()
	_chao.comecar()
	for k in _pegadas:
		var r := a.rastros[k]
		var lado := Vector2(cos(r[1]), -sin(r[1])) * (0.1 if k % 2 == 0 else -0.1) * (4.0 if r[2] == Ataque.Tipo.GRANDAO else 1.0)
		var e: float = PEGADA[r[2]]
		_chao.por("Pegada", Transform3D(Basis(Vector3.UP, r[1]).scaled(Vector3(e, 1, e)), Vector3(r[0].x + lado.x, 0.03, r[0].y + lado.y)))
	_chao.terminar()


func _pisou(onde: Vector2) -> void:
	tremeu.emit(0.42, onde)
	Som.tocar("grandao_passo", -5.0)
	for k in 3:
		_efeitos.fumegar(Vector3(onde.x + (k - 1) * 0.5, 0.1, onde.y + 0.2))


# ------------------------------------------------------------------ o que acontece
func _fato(f: Dictionary) -> void:
	var p := Vector3(f.onde.x, 0.3, f.onde.y)
	var t: int = mundo.ataque.tipo[f.quem] if f.has("quem") else -1
	match f.nome:
		&"entrou":
			if t == Ataque.Tipo.CASCA:
				Som.tocar("casca_rola", -7.0)
			elif t == Ataque.Tipo.POEIRA:
				Som.tocar("poeira_voa", -8.0)
		&"atirou":
			_oficina.mirar(f.q, mundo.ataque.pos[f.quem])
			_oficina.disparar(f.q)
			Som.tocar("besta_tiro", -4.0)
		&"acertou":
			_efeitos.soltar("Lasca", p + Vector3(0, 1.4 if t == Ataque.Tipo.GRANDAO else (0.8 if t == Ataque.Tipo.POEIRA else 0.3), 0), 3)
			Som.tocar("besta_acerto", -3.0)
		&"caiu":
			if t == Ataque.Tipo.GRANDAO:
				for k in 5:
					_efeitos.soltar("Lasca", p + Vector3(cos(k * 1.26), 0.5 + 0.4 * k, sin(k * 1.26)), 6, 1.5)
					_efeitos.fumegar(p + Vector3(cos(k * 1.26) * 1.1, 0.1, sin(k * 1.26) * 1.1))
				tremeu.emit(1.0, f.onde)
				Som.tocar("grandao_cai")
			else:
				_efeitos.soltar("Lasca", p, 7)
				Som.tocar("torrao_cai" if t == Ataque.Tipo.TORRAO else "farelo_cai")
		&"comeu":
			_efeitos.soltar("Bolinha", p, 6)
			Som.tocar("farelo_come")
		&"bateu":
			_efeitos.soltar("Bolinha", p + Vector3(0, 0.3, 0), 6 if t == Ataque.Tipo.GRANDAO else 2, 1.3 if t == Ataque.Tipo.GRANDAO else 0.8)
			if t == Ataque.Tipo.GRANDAO:
				tremeu.emit(0.65, f.onde)
				Som.tocar("grandao_bate", -3.0)
			else:
				Som.tocar("cerca_bate" if t in LEVE else "torrao_bate", -5.0)
		&"rachou":
			_efeitos.soltar("Bolinha", p + Vector3(0.5, 0.8, 0.5), 10, 1.3)
			for i in 3:
				_efeitos.fumegar(p + Vector3(0.3 * i, 1.2, 0.5))
			tremeu.emit(0.5, f.onde)
			Som.tocar("racha")
		&"quebrou":
			_efeitos.soltar("Bolinha", p, 8)
			Som.tocar("cerca_quebra")
		&"descascou":
			ressecados.fazer(f.quem, &"abre")
			_efeitos.soltar("Lasca", p + Vector3(0, 0.3, 0), 9, 1.2)
			Som.tocar("casca_quebra")
		&"pegou":
			Som.tocar("pegar", -4.0)
		&"soltou":
			var item := mundo.ajustes.itens().get(f.get("item", "")) as Object
			if item != null and Acervo.tem(item.peca):
				_efeitos.soltar(item.peca, p + Vector3(0, 0.6, 0), 1, 0.7)
			_efeitos.soltar("Bolinha", p + Vector3(0, 0.6, 0), 5)
			Som.tocar("poeira_solta")
		&"assustou":
			ressecados.fazer(f.quem, &"susto")
			_efeitos.soltar("Gota", p + Vector3(0, 0.5, 0), 3, 0.8)
			Som.tocar("poeira_solta" if t == Ataque.Tipo.POEIRA else "farelo_ri", -7.0, 0.2)
		&"riu":
			ressecados.fazer(f.quem, &"riu")
			Som.tocar("farelo_ri", -3.0)
		&"filhote":
			ressecados.fazer(f.quem, &"nasce")
			_efeitos.soltar("Lasca", p, 4)
			Som.tocar("poeira_solta", -4.0, 0.2)
		&"mordeu":
			_efeitos.soltar("Bolinha", p + Vector3(0, 0.3, 0), 1, 0.6)
			Som.tocar("isca_come", -6.0)
		&"congelou":
			_efeitos.soltar("Lasca", p + Vector3(0, 0.6, 0), 8)
			for k in 4:
				_efeitos.fumegar(p + Vector3(0.3 * (k - 1.5), 0.6, 0))
			Som.tocar("casca_quebra", -5.0)
		&"recarregou":
			_oficina.disparar(f.q)
			_efeitos.soltar("Estrela" if Acervo.tem("Estrela") else "Moeda" if Acervo.tem("Moeda") else "Lasca", p + Vector3(0, 0.9, 0), 6)
			Som.tocar("recarregar")
		&"levantou":
			_efeitos.soltar("Bolinha", p, 6, 0.9)
			for k in 3:
				_efeitos.fumegar(p + Vector3(0.35 * (k - 1), 0.0, 0.1))
			Som.tocar("levantar")
		&"lanterna":
			_clarao = _n
			_onde_clarao = f.onde
			Som.tocar("lanterna")
		&"apitou":
			_apito = _n
			_onde_clarao = f.onde
			Som.tocar("apito")
		&"roubou", &"desistiu", &"levou":
			Som.tocar("farelo_ri", -4.0)


# ------------------------------------------------------------------ massa feita aqui
## Pedras de gelo em volta da besta congelada.
static func _gelo() -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 7:
		var a := TAU * k / 7.0
		var alto: float = [0.95, 0.6, 0.8, 0.5, 1.0, 0.65, 0.75][k]
		var base := Vector3(cos(a) * 0.42, -0.05, sin(a) * 0.36)
		var ponta := base + Vector3(cos(a) * 0.16, alto, sin(a) * 0.16)
		var r := 0.2 if k % 2 == 0 else 0.15
		var cor := Color(GELO.lightened(0.18 * (k % 3)), 0.5)
		for j in 5:
			var b := TAU * j / 5.0
			var c := TAU * (j + 1) / 5.0
			var x := base + Vector3(cos(b), 0, sin(b)) * r
			var y := base + Vector3(cos(c), 0, sin(c)) * r
			var x2 := x.lerp(ponta, 0.6) + Vector3(cos(b), 0, sin(b)) * r * 0.28
			var y2 := y.lerp(ponta, 0.6) + Vector3(cos(c), 0, sin(c)) * r * 0.28
			for v: Vector3 in [x, y, x2, y, y2, x2, x2, y2, ponta]:
				s.set_color(cor)
				s.set_uv(Vector2(v.x + v.z, v.y) * 2.0)
				s.add_vertex(v)
	s.generate_normals()
	s.generate_tangents()
	return s.commit()


## Estrela gordinha de cinco pontas, com 60 cm.
static func _estrela() -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var borda: Array[Vector3] = []
	for k in 10:
		var a := PI / 2 + TAU * k / 10.0
		borda.append(Vector3(cos(a), sin(a), 0) * (0.3 if k % 2 == 0 else 0.15))
	for k in 10:
		for lado: float in [1.0, -1.0]:
			var x := borda[k]
			var y := borda[(k + 1) % 10]
			for v: Vector3 in ([y, x, Vector3(0, 0, 0.12)] if lado > 0.0 else [x, y, Vector3(0, 0, -0.12)]):
				s.set_color(Color(OURO, 0.0))
				s.set_uv(Vector2(v.x, v.y) * 2.0)
				s.add_vertex(v)
	s.generate_normals()
	s.generate_tangents()
	return s.commit()


## Um anel gordinho no chao, de raio 1. `tipo` como no massa.gdshader: 0 brilha, 0.5 e so polido.
static func _anel(grosso: float, cor: Color, tipo: float) -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	const LADOS := 40
	for k in LADOS:
		var a := TAU * k / LADOS
		var b := TAU * (k + 1) / LADOS
		var da := Vector3(cos(a), 0, sin(a))
		var db := Vector3(cos(b), 0, sin(b))
		var alto := Vector3(0, minf(grosso * 1.5, 0.06), 0)
		var dentro := [da * (1.0 - grosso * 2.0), db * (1.0 - grosso * 2.0)]
		var meio := [da * (1.0 - grosso) + alto, db * (1.0 - grosso) + alto]
		var fora := [da, db]
		for v: Vector3 in [dentro[0], meio[0], dentro[1], dentro[1], meio[0], meio[1], meio[0], fora[0], meio[1], meio[1], fora[0], fora[1]]:
			s.set_color(Color(cor, tipo))
			s.set_uv(Vector2(v.x, v.z))
			s.add_vertex(v)
	s.generate_normals()
	s.generate_tangents()
	return s.commit()
