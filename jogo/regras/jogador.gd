class_name Jogador
extends RefCounted
## Um jogador automatico que vive os dez dias so com os comandos do jogo, gastando o tempo que uma pessoa gastaria.
## Serve para conferir as metas da economia e do combate. Nao entra na partida de ninguem.

const ACAO := 1.0                               ## segundos por canteiro, contando a caminhada
const PARADA := 6.0                             ## segundos para ir ate uma maquina, o caixote ou o laboratorio
const OBRA := 12.0                              ## segundos de tela para cada construcao

var m: Mundo
var foco := 0.45                                ## parte do dia que vira trabalho
var dias: Dictionary[String, int] = {}          ## em que dia conseguiu cada coisa
var livre: Array[float] = []                    ## segundos que sobraram em cada dia
var reage := true                               ## reforca a defesa depois de cada ataque
var defende := true                             ## poe a besta que ja vem
var _tempo := 0.0
var _centro := Vector2i(18, 13)


func _init(mundo: Mundo, quanto_foca: float) -> void:
	m = mundo
	foco = quanto_foca
	m.fato.connect(_ouvir)


func _ouvir(nome: StringName, d: Dictionary) -> void:
	if nome == &"construiu" and not dias.has(d.peca):
		dias[d.peca] = m.relogio.dia
	elif nome == &"pesquisou":
		dias["sabe_" + d.pesquisa] = m.relogio.dia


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
	if reage and m.economia.has_meta(&"apanhou"):
		m.economia.remove_meta(&"apanhou")
		if m.economia.moedas >= 60 and m.comprar_peca("besta"):
			_por_besta()
		elif m.economia.moedas >= 25 and m.comprar_peca("cerca"):
			_por_cercas()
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
			m.construir(id, {"moinho": Vector2i(17, 7), "forno": Vector2i(21, 7)}.get(id, _livre_perto(_centro, 1, 9)))
	while m.economia.moedas > 80 and m.pode_comprar_terra() and m.obras.todas("forno").size() > 0:
		m.comprar_terra()


## Caixote, moinho, forno e de volta, por tras.
func _ligar_tudo() -> bool:
	var linha: Array[Vector2i] = [Vector2i(15, 8), Vector2i(16, 8), Vector2i(19, 8), Vector2i(20, 8), Vector2i(21, 6), Vector2i(20, 6), Vector2i(19, 6), Vector2i(18, 6),
		Vector2i(17, 6), Vector2i(16, 6), Vector2i(15, 6), Vector2i(14, 6), Vector2i(14, 7)]
	var giros := [0, 0, 0, 0, 2, 2, 2, 2, 2, 2, 2, 1, 1]
	while m.economia.pecas.esteira < linha.size():
		if m.economia.moedas < 50 or not m.comprar_peca("esteira"):
			return false
	if _gastar(OBRA * 2.0):
		for i in linha.size():
			m.construir("esteira", linha[i], giros[i])
	return true


func _por_besta() -> void:
	if _gastar(OBRA):
		m.construir("besta", _livre_perto(_centro + Vector2i([4, -5, 0, 5][m.obras.todas("besta").size() % 4], [0, 1, 4, 3][m.obras.todas("besta").size() % 4]), 1, 6))


func _por_cercas() -> void:
	if _gastar(OBRA):
		var x := _centro.x + 7
		for i in 6:
			m.construir("cerca", Vector2i(x, _centro.y - 3 + i))


func _livre_perto(de: Vector2i, lado: int, alcance: int) -> Vector2i:
	var melhor := Vector2i(-1, -1)
	var menor := INF
	for y in range(-alcance, alcance + 1):
		for x in range(-alcance, alcance + 1):
			var q := de + Vector2i(x, y)
			var d := Vector2(x, y).length()
			# deixa livre a faixa das maquinas
			if d < menor and q.y >= 11 and m.impede("moinho" if lado == 2 else "vaso", q) == "":
				menor = d
				melhor = q
	return melhor
