class_name Jogador
extends RefCounted
## Um jogador automatico que vive os dez dias so com os comandos do jogo, gastando o tempo que uma pessoa gastaria.
## Serve para conferir as metas da economia e do combate. Nao entra na partida de ninguem.

const ACAO := 1.0                               ## segundos por canteiro, contando a caminhada
const PARADA := 6.0                             ## segundos para ir ate uma maquina, o caixote ou o laboratorio
const LUGAR := {moinho = Vector2i(16, 9), forno = Vector2i(20, 9)}
## A volta completa na fazenda de verdade: caixote, moinho, forno e de volta. [x, y, giro]
const LINHA: Array[Array] = [[15, 8, 1], [15, 9, 0], [18, 9, 0], [19, 9, 0], [20, 11, 2], [19, 11, 2], [18, 11, 2], [17, 11, 2], [16, 11, 2], [15, 11, 2], [14, 11, 3], [14, 10, 3], [14, 9, 3]]
const OBRA := 12.0                              ## segundos de tela para cada construcao

var m: Mundo
var foco := 0.45                                ## parte do dia que vira trabalho
var dias: Dictionary[String, int] = {}          ## em que dia conseguiu cada coisa
var livre: Array[float] = []                    ## segundos que sobraram em cada dia
var reage := true                               ## reforca a defesa depois de cada ataque
var vira := true                                ## leva as bestas para o lado de onde eles vem
var defende := true                             ## poe a besta que ja vem
var _tempo := 0.0
var _centro := Vector2i(18, 13)
var noites: Array[Dictionary] = []              ## o estrago de cada ataque
var reforcou: Array[int] = []                   ## dias seguintes a um ataque em que deu para comprar defesa
var _apanhou := false


func _init(mundo: Mundo, quanto_foca: float) -> void:
	m = mundo
	foco = quanto_foca
	m.fato.connect(_ouvir)


func _ouvir(nome: StringName, d: Dictionary) -> void:
	if nome == &"construiu" and not dias.has(d.peca):
		dias[d.peca] = m.relogio.dia
	elif nome == &"pesquisou":
		dias["sabe_" + d.pesquisa] = m.relogio.dia
	elif nome == &"defendeu":
		noites.append(d.duplicate())
		_apanhou = true


## Gasta tempo e deixa o mundo correr junto. Falso quando o dia de trabalho acabou.
func _gastar(segundos: float) -> bool:
	if _tempo < segundos:
		return false
	_tempo -= segundos
	for i in roundi(segundos / foco * Relogio.PASSOS_POR_SEGUNDO):
		if m.relogio.passos < m.relogio.duracao_dia - 1:
			m.relogio.passos += 1
			m.producao.passo()
	return true


func viver_o_dia() -> void:
	_tempo = m.ajustes.dia * foco
	_colher()
	_cuidar_das_maquinas()
	_gastar(PARADA)
	m.arrumar()
	m.vender_tudo()
	_consertar()
	_progredir()
	_plantar()
	_regar()
	while _tempo > 40.0 and _cuidar_das_maquinas():
		_progredir()
	livre.append(_tempo)


func _colher() -> void:
	for q in m.cultivos.canteiros.keys():
		if m.cultivos.pronto(q) and _gastar(ACAO):
			m.colher(q)


func _regar() -> void:
	for q in m.cultivos.canteiros:
		if m.cultivos.com_sede(q) and _gastar(ACAO):
			m.regar(q)


func _plantar() -> void:
	while m.cultivos.canteiros.size() < m.economia.terra and _gastar(ACAO):
		if not m.abrir(_livre_perto(_centro, 1, 9)):
			break
	var mistura := ["milho", "abobora", "milho", "repolho"] if m.relogio.dia > 1 else ["repolho", "milho"]
	var i := 0
	for q in m.cultivos.canteiros:
		if not m.cultivos.vazio(q):
			continue
		var id: String = mistura[i % mistura.size()]
		i += 1
		for x: String in [id, "repolho"]:
			if m.economia.sementes[x] > 0 or m.comprar_sementes(x, 1):
				id = x
				break
		if m.economia.sementes[id] > 0 and _gastar(ACAO * (1.0 if m.cobertos.has(q) else 2.0)):
			m.plantar(q, id)
			m.regar(q)


## Falso quando nao havia nada para levar nem buscar: espera um pouco.
func _cuidar_das_maquinas() -> bool:
	var fez := false
	for id: String in ["moinho", "forno"]:
		for o in m.obras.todas(id):
			if m.acao_na_obra(o) in [&"pegar", &"abastecer"] and _gastar(PARADA):
				m.pegar(o.q)
				m.abastecer(o.q)
				fez = true
	if not fez and not m.producao.parada():
		return _gastar(15.0)
	return fez


func _consertar() -> void:
	for q in m.obras.feitas:
		if m.obras.feitas[q].rachada and _gastar(PARADA):
			m.consertar(q)


func _progredir() -> void:
	for p in m.ajustes.pesquisas:
		if m.pode_pesquisar(p.id) and _gastar(PARADA):
			m.pesquisar(p.id)
	var ordem := ["moinho", "forno", "esteira", "irrigador", "virote"]
	if defende and m.economia.pecas.besta > 0:
		_por_besta()
	if reage and _apanhou:
		_apanhou = false
		if m.comprar_peca("besta"):
			_por_besta()
			reforcou.append(m.relogio.dia)
		elif m.comprar_peca("cerca"):
			_por_cercas()
			reforcou.append(m.relogio.dia)
	# sabendo que vem ataque hoje e com dinheiro sobrando, mais uma besta. Bestas mudam de lado de graca
	if reage and not m.sinal().is_empty():
		if vira:
			_virar_defesa()
		if m.sinal().quando == "hoje" and m.economia.moedas > 160 and m.comprar_peca("besta"):
			_por_besta()
	for id: String in ordem:
		var c := m.ajustes.construcao(id)
		if m.economia.falta_saber(c) != "" or (m.economia.pecas[id] > 0 and id != "esteira") or not m.obras.todas(id).is_empty():
			continue
		if m.economia.moedas - c.preco < 24:
			break                               # guarda para esta, nao gasta em outra
		if id == "esteira":
			if not _ligar_tudo():
				break
		elif m.comprar_peca(id) and c.lado > 0 and _gastar(OBRA):
			m.construir(id, LUGAR.get(id, _livre_perto(_centro, 1, 9)))
	while m.economia.moedas > 80 and m.pode_comprar_terra() and m.obras.todas("forno").size() > 0:
		m.comprar_terra()


func _ligar_tudo() -> bool:
	while m.economia.pecas.esteira < LINHA.size():
		if m.economia.moedas < 50 or not m.comprar_peca("esteira"):
			return false
	if _gastar(OBRA * 2.0):
		for e in LINHA:
			m.construir("esteira", Vector2i(e[0], e[1]), e[2])
	return true


func _por_besta() -> void:
	if _gastar(OBRA):
		m.construir("besta", _posto(m.obras.todas("besta").size()))


## Onde por a n-esima besta: entre a roca e o lado de onde vem o proximo ataque.
func _posto(n: int) -> Vector2i:
	var lados: Array = m.sinal().get("lados", [1])
	var rumo: Vector2 = Mapa.RUMO[lados[n % lados.size()]]
	var atras := Vector2(-rumo.y, rumo.x)
	var p: Vector2 = Vector2(_centro) + rumo * 4.5 + atras * [0.0, 2.5, -2.5, 4.0][n / lados.size() % 4]
	return _livre_perto(Vector2i(p.round()), 1, 6)


## Na vespera e no dia: leva as bestas para o lado certo. Mudar de lugar e de graca.
func _virar_defesa() -> void:
	var n := 0
	for o in m.obras.todas("besta"):
		var para := _posto(n)
		n += 1
		if para != Grade.NADA and Vector2(para - (o.q as Vector2i)).length() > 2.5 and _gastar(OBRA * 0.5):
			m.mover(o.q, para)


## Seis cercas em pe, atravessadas no caminho, um pouco a frente das bestas.
func _por_cercas() -> void:
	if not _gastar(OBRA):
		return
	var rumo: Vector2 = Mapa.RUMO[m.sinal().get("lados", [1])[0]]
	var atras := Vector2(-rumo.y, rumo.x)
	for i in 6:
		m.construir("cerca", Vector2i((Vector2(_centro) + rumo * 6.5 + atras * (i - 2.5)).round()))


func _livre_perto(de: Vector2i, lado: int, alcance: int) -> Vector2i:
	var melhor := Grade.NADA
	var menor := INF
	for y in range(-alcance, alcance + 1):
		for x in range(-alcance, alcance + 1):
			var q := de + Vector2i(x, y)
			var d := Vector2(x, y).length()
			# deixa livre a faixa das maquinas
			if d < menor and q.y >= 12 and m.impede("moinho" if lado == 2 else "vaso", q) == "":
				menor = d
				melhor = q
	return melhor
