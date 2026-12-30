class_name Jogador
extends RefCounted
## Um jogador automatico que vive na fazenda so com os comandos do jogo, gastando o tempo que uma pessoa gastaria:
## planta o que rende na estacao, processa, aumenta as familias, compra, enfeita, chama o Joao e limpa o que e pequeno.
## Serve para conferir as metas da economia e do combate. Nao entra na partida de ninguem.

const ACAO := 1.0                               ## segundos por canteiro, contando a caminhada
const PARADA := 6.0                             ## segundos para ir ate uma maquina, o caixote ou o laboratorio
const LUGAR := {moinho = Vector2i(16, 9), forno = Vector2i(20, 9)}
## A volta completa na fazenda de verdade: caixote, moinho, forno e de volta. [x, y, giro]
const LINHA: Array[Array] = [[15, 8, 1], [15, 9, 0], [18, 9, 0], [19, 9, 0], [20, 11, 2], [19, 11, 2], [18, 11, 2], [17, 11, 2], [16, 11, 2], [15, 11, 2], [14, 11, 3], [14, 10, 3], [14, 9, 3]]
const CHEIA := 5.0                              ## segundos por dia: com menos que isto, a maquina nao aguenta mais nada
const OBRA := 12.0                              ## segundos de tela para cada construcao
const GOLPE := 0.8                              ## segundos por golpe, contando a caminhada
const PATIO := Rect2i(23, 9, 8, 9)              ## onde ficam as outras maquinas
const CEDO: Array[String] = ["moinho", "forno", "esteira", "irrigador", "virote"] ## os dez primeiros dias
const DEPOIS: Array[String] = ["tacho", "queijeira", "tear"]

var m: Mundo
var foco := 0.45                                ## parte do dia que vira trabalho
var dias: Dictionary[String, int] = {}          ## em que dia conseguiu cada coisa pela primeira vez
var livre: Array[float] = []                    ## segundos que sobraram em cada dia
var reage := true                               ## reforca a defesa depois de cada ataque
var vira := true                                ## leva as bestas para o lado de onde eles vem
var defende := true                             ## poe a besta que ja vem
var enfeita := true                             ## gasta com enfeite, movel e pintura o que sobra
var cru := false                                ## para comparar: nunca usa maquina, vende tudo como colheu
var vendas: Dictionary[String, int] = {}        ## quanto cada item ja rendeu
var repetidos: Dictionary[String, int] = {}     ## enfeites que comprou de novo
var viz: Vizinhanca                             ## quem cuida dos vizinhos por ele. Sem ela, a casa fica no portao
var _tempo := 0.0
var _centro := Vector2i(18, 13)
var noites: Array[Dictionary] = []              ## o estrago de cada ataque
var reforcou: Array[int] = []                   ## dias seguintes a um ataque em que deu para comprar defesa
var _apanhou := false
var _enfeitou := 0
var _destinos := {}                             ## o que ja se calculou em _destino, enquanto nenhuma maquina enche
var _juntando := false                          ## guardando dinheiro para uma maquina


func _init(mundo: Mundo, quanto_foca: float) -> void:
	m = mundo
	foco = quanto_foca
	m.fato.connect(_ouvir)


func _ouvir(nome: StringName, d: Dictionary) -> void:
	var o := ""
	match nome:
		&"construiu", &"comprou_peca": o = d.peca
		&"pesquisou": o = "sabe_" + d.pesquisa
		&"comprou_terra": o = "terra_%d" % d.total
		&"reviveu": o = "viva_" + d.terra
		&"chamou": o = "chamou_" + d.terra
		&"cresceu": o = "familia_%s_%d" % [d.morador, d.quantos]
		&"produziu": o = "fez_" + d.item
		&"colheu": o = "colheu_" + d.cultivo
		&"vendeu": vendas[d.cultivo] = vendas.get(d.cultivo, 0) + d.ganho
		&"defendeu":
			noites.append(d.duplicate())
			_apanhou = true
	if o != "" and not dias.has(o) and not (nome == &"comprou_peca" and LUGAR.has(o)):
		dias[o] = m.relogio.dia


## Gasta tempo e deixa o mundo correr junto. Falso quando o dia de trabalho acabou.
func _gastar(segundos: float) -> bool:
	if _tempo < segundos:
		return false
	_tempo -= segundos
	var passos := mini(roundi(segundos / foco * Relogio.PASSOS_POR_SEGUNDO), m.relogio.duracao_dia - 1 - m.relogio.passos)
	if passos > 0:
		m.adiantar(passos)
	return true


func viver_o_dia() -> void:
	_tempo = m.ajustes.dia * foco
	_colher()
	_pesquisar()                                # antes de as maquinas levarem o que a pesquisa pede
	_cuidar_das_maquinas()
	_gastar(PARADA)
	m.arrumar()
	_conviver()
	_vender()
	_consertar()
	_progredir()
	_plantar()
	_regar()
	_limpar()
	while _tempo > 40.0 and _cuidar_das_maquinas():
		_progredir()
	livre.append(_tempo)


## O dia com os vizinhos, sem gastar o que a fazenda ainda vai usar nem o dinheiro da proxima maquina.
func _conviver() -> void:
	if viz == null:
		return
	viz.gasta = not _juntando
	viz.cofre = _para_semear() + 100 + 6 * m.economia.terra
	viz.guardar.clear()
	for p in m.ajustes.pesquisas:
		if not m.economia.sabe.get(p.id, false) and (p.antes == "" or m.economia.sabe.get(p.antes, false)):
			_guardar_para(m.custo(p.id))
	for id in DEPOIS:
		if m.obras.todas(id).is_empty():
			_guardar_para(m.ajustes.construcao(id).custa)
	for id in m.terras.todas():                 # so a proxima terra, que e a mais barata
		if not m.terras.vivas.has(id) and m.terras.alcanca(id):
			_guardar_para(m.terras.dados(id).get("custa", {}))
			break
	for id in m.vila.presentes():
		_guardar_para(m.vila.proxima_obra(id).get("custa", {}))
	viz.limite = m.ajustes.dia * foco * 0.4     # quem tem pouco tempo tambem planta
	viz.dia()
	_gastar(minf(viz.segundos, _tempo))


func _guardar_para(custa: Dictionary) -> void:
	for id: String in custa:
		viz.guardar[id] = viz.guardar.get(id, 0) + int(custa[id])


## Tudo que as maquinas nao usam. Antes do primeiro doce, guarda uma abobora para o forno que vem ai.
func _vender() -> void:
	if not m.economia.sabe.get("irrigador", false) and m.obras.todas("forno").is_empty() and m.economia.total("abobora") > 1:
		m.vender("abobora", m.economia.total("abobora") - 1)
		for id in m.economia.mochila:
			if id != "abobora":
				m.vender(id, m.economia.total(id) - m.reserva(id))
	else:
		var veste := _para_vestir()
		if veste.is_empty():
			m.vender_tudo()
		for id in m.economia.mochila:
			if not veste.is_empty() and m.economia.total(id) > m.reserva(id) + veste.get(id, 0):
				m.vender(id, m.economia.total(id) - m.reserva(id) - veste.get(id, 0))
	var quero := _para_semear() + _falta_cedo() # sem dinheiro para isso, vende ate o que guardava
	for id in m.economia.mochila:
		if id != "doce" and not m.ajustes.itens()[id].grupo in ["vila", "obra"] and m.economia.moedas < quero:
			m.vender(id, m.economia.total(id))


## O que a proxima roupa pede: pano, la e oleo nao vao para a venda enquanto faltarem.
func _para_vestir() -> Dictionary:
	if viz != null and not m.obras.todas("tear").is_empty():
		for r in m.ajustes.roupas:
			if not m.aparencia.armario.has(r.id) and m.vila.nivel(r.morador) >= r.nivel:
				return r.custa
	return {}


## O preco da primeira maquina do comeco que ja sabe fazer e ainda nao tem.
func _falta_cedo() -> int:
	for id in CEDO:
		var c := m.ajustes.construcao(id)
		if c.pesquisa != "" and m.economia.falta_saber(c) == "" and m.obras.todas(id).is_empty() and m.economia.pecas[id] == 0:
			return c.preco
	return 0


## Quanto custa encher a roca de alguma coisa barata, mais o que nao se gasta.
func _para_semear() -> int:
	var vazios := m.economia.terra - m.cultivos.canteiros.size()
	for q in m.cultivos.canteiros:
		vazios += int(m.cultivos.vazio(q))
	return _guardado() + mini(vazios * 4, 60)


## O que nao se gasta com planta: depois do primeiro ataque, o preco de um lote de cercas fica sempre no bolso.
func _guardado() -> int:
	return m.ajustes.construcao("cerca").preco if reage and m.com_ataques and not (noites.is_empty() and m.sinal().is_empty()) else 0


# ------------------------------------------------------------------ a roca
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
		if not m.abrir(_livre_perto(_centro, "vaso", 16)):
			break
	_destinos.clear()
	var tempo := _tempo_das_maquinas()
	var tem := {}                               # quantos pes de cada um
	var vazios := 0
	for q in m.cultivos.canteiros:
		if m.cultivos.vazio(q):
			vazios += 1
		else:
			var c := m.ajustes.cultivo(m.cultivos.canteiros[q].cultivo)
			tem[c.id] = tem.get(c.id, 0) + 1
			_ocupar(c, tempo)
	var falta := _para_pesquisar(tem)
	for q in m.cultivos.canteiros:
		if not m.cultivos.vazio(q):
			continue
		var c: Cultivo = null
		for id: String in falta:
			if falta[id] > 0 and (m.economia.sementes[id] > 0 or m.economia.moedas - _guardado() >= m.ajustes.cultivo(id).semente):
				c = m.ajustes.cultivo(id)
				falta[id] -= 1
				break
		if c == null:
			c = _melhor_cultivo(tempo, tem, float(m.economia.moedas - _guardado()) / vazios)
		vazios -= 1
		if c == null or not _gastar(ACAO * (1.0 if m.cobertos.has(q) else 2.0)):
			return
		if m.economia.sementes[c.id] > 0 or m.comprar_sementes(c.id, 1):
			_ocupar(c, tempo)
			tem[c.id] = tem.get(c.id, 0) + 1
			m.plantar(q, c.id)
			m.regar(q)


## O que plantar para as proximas pesquisas: {cultivo: quantos pes ainda faltam}.
func _para_pesquisar(tem: Dictionary) -> Dictionary:
	var r := {}
	for p in m.ajustes.pesquisas:
		if m.economia.sabe.get(p.id, false) or (p.antes != "" and not m.economia.sabe.get(p.antes, false)) or not _quer_pesquisar(p):
			continue
		var custo := m.custo(p.id)
		for id: String in custo:
			_raiz(id, int(custo[id]) - m.economia.total(id), r)
	for id: String in r:
		r[id] = maxi(0, r[id] - tem.get(id, 0) - m.economia.total(id))
	return r


## De qual planta da estacao sai este item, com as maquinas que ja existem.
func _raiz(id: String, n: int, soma: Dictionary) -> void:
	if n <= 0:
		return
	if m.ajustes.cultivo(id) != null:
		if m.na_estacao(id):
			soma[id] = soma.get(id, 0) + n
		return
	for x in m.ajustes.receitas:
		if x.sai == id and m.producao.sabe(x) and not m.obras.todas(x.maquina).is_empty():
			for y in x.entra:
				_raiz(y, ceili(float(n) / x.quantos_sai) * x.entra[y] - m.economia.total(y), soma)
			return


## Segundos por dia que cada maquina ainda tem para oferecer a roca.
func _tempo_das_maquinas() -> Dictionary:
	var r := {}
	for q in m.obras.feitas:
		var o := m.obras.feitas[q]
		if not m.producao.receitas_de(o.id).is_empty():
			r[o.id] = r.get(o.id, 0.0) + m.ajustes.dia + m.ajustes.noite
	return r


## Dos que da para pagar, o que mais rende por canteiro e por dia, enquanto houver maquina para fazer dele outra coisa.
func _melhor_cultivo(tempo: Dictionary, tem: Dictionary, cada: float) -> Cultivo:
	var melhor: Cultivo = null
	var nota := -INF
	var corrido := livre.slice(-4).any(func(x: float) -> bool: return x < 8.0)
	for c in m.da_estacao():
		if m.economia.sementes[c.id] == 0 and (m.economia.moedas - _guardado() < c.semente or (c.semente > cada * 1.5 and c.semente > 4)):
			continue                            # melhor a roca cheia do barato do que meia roca do caro
		var r := _destino(c.id, tempo)
		var n: float = ((r[0] if r[1] != null else float(c.venda)) - c.semente) / c.dias
		n -= (8.0 if corrido else 2.0) / c.dias # planta rapida da mais trabalho, e falta tempo para tudo
		n *= 1.0 - (0.7 if m.relogio.dia > 10 else 0.3) * tem.get(c.id, 0) / m.cultivos.canteiros.size() # e ninguem gosta de uma roca de uma coisa so
		if n > nota:
			nota = n
			melhor = c
	return melhor


## Desconta das maquinas o que este pe vai dar de servico por dia.
func _ocupar(c: Cultivo, tempo: Dictionary) -> void:
	var r: Receita = _destino(c.id, tempo)[1]
	if r != null:
		tempo[r.maquina] -= r.segundos / r.entra[c.id] / c.dias
		if tempo[r.maquina] < CHEIA:
			_destinos.clear()


## A melhor coisa a fazer com um item: [quanto rende, Receita ou null].
func _destino(id: String, tempo: Dictionary, fundo := 0) -> Array:
	if fundo == 0 and _destinos.has(id):
		return _destinos[id]
	var melhor := [float(m.ajustes.itens()[id].venda), null]
	if fundo > 3:
		return melhor
	for maquina: String in tempo:
		if tempo[maquina] < CHEIA:
			continue
		for r: Receita in m.producao.receitas_de(maquina):
			if not r.entra.has(id) or not m.producao.sabe(r) or not _alcanca(r, tempo):
				continue
			var soma := 0.0
			for x in r.entra:
				soma += m.ajustes.itens()[x].venda * r.entra[x]
			var v: float = m.ajustes.itens()[id].venda * _destino(r.sai, tempo, fundo + 1)[0] * r.quantos_sai / soma
			if v > melhor[0]:
				melhor = [v, r]
	if fundo == 0:
		_destinos[id] = melhor
	return melhor


## Os outros ingredientes sao da estacao, ja estao guardados ou sai um deles das maquinas de casa?
func _alcanca(r: Receita, tempo: Dictionary, fundo := 0) -> bool:
	return r.entra.keys().all(func(id: String) -> bool:
		return m.economia.total(id) >= r.entra[id] or m.na_estacao(id) or (fundo < 4 and tempo.keys().any(func(maquina: String) -> bool:
			return m.producao.receitas_de(maquina).any(func(x: Receita) -> bool: return x.sai == id and m.producao.sabe(x) and _alcanca(x, tempo, fundo + 1)))))


# ------------------------------------------------------------------ as maquinas
## Falso quando nao havia nada para levar nem buscar: espera um pouco.
func _cuidar_das_maquinas() -> bool:
	var fez := false
	for id: String in ["granja", "leiteria", "fiacao", "moinho", "tacho", "queijeira", "tear", "forno"]:
		for o in m.obras.todas(id):
			if m.acao_na_obra(o) in [&"pegar", &"abastecer"] and _vale_a_ida(o) and _gastar(PARADA):
				m.pegar(o.q)
				_pesquisar()                    # antes de a proxima maquina comer o queijo que a pesquisa pede
				m.abastecer(o.q)
				fez = true
	if not fez and not m.producao.parada():
		return _gastar(15.0)
	return fez


## Maquina que ja tem servico e pouca coisa pronta pode esperar.
func _vale_a_ida(o: Dictionary) -> bool:
	if m.producao.trabalho(o) != "":
		return Economia.soma(o.saida) >= 4 or o.cota == 0
	return m.relogio.dia <= 10 or o.receita < 0 or Economia.soma(o.saida) >= 4


func _consertar() -> void:
	for q in m.obras.feitas:
		if m.obras.feitas[q].rachada and _gastar(PARADA):
			m.consertar(q)


# ------------------------------------------------------------------ o que sai do chao
## Na terra em obra, tudo que ja da para tirar. Fora dela, so quando falta madeira ou pedra para o proximo passo.
func _limpar() -> void:
	for terra: String in m.terras.em_obra.keys():
		if not _bater_em(m.objetos.em(terra)):
			return
	var pede := {}
	for id in m.vila.presentes():
		_maior(pede, m.vila.proxima_obra(id).get("custa", {}))
	for id in m.terras.todas():
		if not m.terras.vivas.has(id) and not m.terras.em_obra.has(id) and m.terras.alcanca(id):
			_maior(pede, m.terras.dados(id).get("custa", {}))
			break
	for c in _sonhos():                         # o enfeite que o dinheiro ja paga e so falta material
		if enfeita and m.economia.moedas >= c.preco + 60 + 4 * m.economia.terra and m.falta_para(c.id).begins_with("Falta"):
			_maior(pede, c.custa)
	for item: String in ["pedra", "madeira"]:
		if m.vila.estado.has(Empreitada.QUEM) and m.economia.total(item) < pede.get(item, 0):
			for terra: String in m.terras.vivas.keys():
				var servem := m.objetos.em(terra).filter(func(k: Vector2i) -> bool: return m.objetos.lista[k].da.has(item))
				_bater_em(servem, int(pede[item]), item)
				for k: Vector2i in servem:      # o que e grande, com o Joao: tres por dia, e sem gastar o dia da pessoa
					if m.economia.total(item) < pede[item] and m.objetos.marcados.size() < Empreitada.FITAS and m.pode_marcar(k) and not m.objetos.marcados.has(k):
						m.marcar(k)


static func _maior(soma: Dictionary, custa: Dictionary) -> void:
	for id: String in custa:
		soma[id] = maxi(soma.get(id, 0), int(custa[id]))


## Falso quando o dia de trabalho acabou. Com `ate`, para quando tiver tantos deste item.
func _bater_em(chaves: Array, ate := 0, item := "") -> bool:
	for k: Vector2i in chaves:
		if item != "" and m.economia.total(item) >= ate:
			break
		while m.pode_golpear(k):
			if not _gastar(GOLPE):
				return false
			m.golpear(k)
	return true


# ------------------------------------------------------------------ o que comprar
func _pesquisar() -> void:
	for p in m.ajustes.pesquisas:
		if m.pode_pesquisar(p.id) and _quer_pesquisar(p) and _gastar(PARADA):
			m.pesquisar(p.id)


func _progredir() -> void:
	_pesquisar()
	_defender()
	# a roca do comeco e a melhor compra que existe: 20 moedas por seis canteiros, com troco para semear
	while m.economia.terra < m.ajustes.maximo and not m.obras.todas("forno").is_empty() and m.economia.moedas >= m.preco_da_terra() + _para_semear() + _falta_cedo() + 90 and m.comprar_terra():
		pass
	_juntando = _comprar_maquinas()
	if _juntando:
		return
	while (cru or m.obras.todas("forno").size() > 0) and m.pode_comprar_terra() and m.economia.moedas > m.preco_da_terra() + 60 + 4 * m.economia.terra:
		m.comprar_terra()
	var primeira := m.lote() == 0 and m.terras.vivas.size() + m.terras.em_obra.size() == 1 and m.vila.chegou(Empreitada.QUEM)
	if m.lote() == 0:
		for id in m.terras.todas():
			var sobra := 60 if primeira else 100 + 6 * m.economia.terra
			if m.por_que_nao_chamar(id) == "" and m.economia.moedas > int(m.terras.dados(id).preco) + sobra:
				m.chamar(id)
				break
	for id in m.vila.presentes():               # a primeira terra vem antes: dela sai a madeira
		if m.terras.vivas.size() + m.terras.em_obra.size() > 1 and m.por_que_nao_aumentar(id) == "" and m.economia.moedas > int(m.vila.proxima_obra(id).moedas) + 60 + 4 * m.economia.terra:
			m.aumentar(id)
	if enfeita and not primeira:                # a dica manda juntar para a primeira terra
		_enfeitar()


## Primeiro o que faz a fazenda andar; as ideias de guerra esperam as maquinas do comeco.
func _quer_pesquisar(p: Pesquisa) -> bool:
	return p.id in ["forno", "esteira", "irrigador", "virote"] or m.economia.sabe.get("irrigador", false)


## Verdadeiro se esta juntando dinheiro para alguma.
func _comprar_maquinas() -> bool:
	if cru:
		return false
	var lista := (CEDO + DEPOIS).filter(func(id: String) -> bool: return m.obras.todas(id).is_empty() or _quer_outra(id))
	for id: String in lista + _de_novo():
		var c := m.ajustes.construcao(id)
		if c.lado > 0 and id != "esteira" and m.economia.pecas[id] > 0: # comprou e nao teve tempo de por
			if _gastar(OBRA):
				m.construir(id, _lugar_de(id))
			continue
		if m.economia.falta_saber(c) != "" or not m.economia.tem_itens(c.custa) or (m.economia.pecas[id] > 0 and id != "esteira"):
			continue
		if m.economia.moedas - c.preco < maxi(24, _para_semear()):
			return true                         # guarda para esta, nao gasta em outra
		if id == "esteira":
			if not _ligar_tudo():
				return true
		elif m.comprar_peca(id) and c.lado > 0 and _gastar(OBRA):
			m.construir(id, _lugar_de(id))
	return false


## Mais um irrigador a cada 24 canteiros abertos.
func _quer_outra(id: String) -> bool:
	return id == "irrigador" and m.cultivos.canteiros.size() - m.cobertos.size() >= 12


## Mais uma das maquinas que nao dao conta do que esta plantado.
func _de_novo() -> Array[String]:
	var r: Array[String] = []
	if m.economia.terra <= 24:
		return r
	_destinos.clear()
	var tempo := _tempo_das_maquinas()
	for q in m.cultivos.canteiros:
		if not m.cultivos.vazio(q):
			_ocupar(m.ajustes.cultivo(m.cultivos.canteiros[q].cultivo), tempo)
	for id: String in tempo:
		if tempo[id] < 30.0 and m.obras.todas(id).size() < 4:
			r.append(id)
	return r


func _lugar_de(id: String) -> Vector2i:
	if LUGAR.has(id) and m.impede(id, LUGAR[id]) == "":
		return LUGAR[id]
	if id == "irrigador":
		return _livre_perto(_secos(), id, 9)
	for y in range(PATIO.position.y, PATIO.end.y):
		for x in range(PATIO.position.x, PATIO.end.x):
			if m.impede(id, Vector2i(x, y)) == "":
				return Vector2i(x, y)
	return _livre_perto(PATIO.get_center(), id, 24)


## O meio dos canteiros que nenhum irrigador alcanca.
func _secos() -> Vector2i:
	var soma := Vector2.ZERO
	var n := 0
	for q in m.cultivos.canteiros:
		if not m.cobertos.has(q):
			soma += Vector2(q)
			n += 1
	return Vector2i((soma / n).round()) if n > 0 and not m.cobertos.is_empty() else _centro


## Ate tres enfeites, moveis ou caminhos por dia, dos que ainda nao tem, quando sobra dinheiro. A casa por dentro conta como comprar.
func _enfeitar() -> void:
	if _enfeitou == m.relogio.dia:
		return
	for vez in 3:
		var melhor: Construcao = null
		for c in m.ajustes.construcoes:
			if c.tipo in ["enfeite", "movel", "chao"] and not m.tem_peca(c.id) and m.falta_para(c.id) == "" and _sobra_para(c.custa) >= 0 and (melhor == null or _antes(c, melhor)):
				melhor = c
		if melhor == null or m.economia.moedas < melhor.preco + 60 + 4 * m.economia.terra or not m.comprar_peca(melhor.id):
			break
		if melhor.tipo == "enfeite" and _gastar(OBRA):
			m.construir(melhor.id, _livre_perto(Vector2i(8, 13), melhor.id, 24))
	if viz != null:
		_repetir()
	_enfeitou = m.relogio.dia


## O que a estacao leva embora vem antes do que se compra o ano todo; depois, o mais barato.
static func _antes(a: Construcao, b: Construcao) -> bool:
	return a.preco < b.preco if (a.estacao >= 0) == (b.estacao >= 0) else a.estacao >= 0


## Quanto do material mais apertado sobra depois disto, sem contar o que esta guardado para maquina, pesquisa e terra.
func _sobra_para(custa: Dictionary, sonha := {}) -> int:
	var n := 999
	for id: String in custa:
		n = mini(n, m.economia.total(id) - int(custa[id]) - int(sonha.get(id, 0)) - (viz.guardar.get(id, 0) if viz != null else 0))
	return n


## Os enfeites, moveis e caminhos que ele ainda nao tem nenhum.
func _sonhos() -> Array[Construcao]:
	return m.ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo in ["enfeite", "movel", "chao"] and c.festa == "" and not m.tem_peca(c.id))


## Quem ja tem um de cada continua enfeitando: por dia, ate dois a mais do que leva o material que esta sobrando, e uma mao de tinta.
func _repetir() -> void:
	var sonha := {}                             # o material do que ele ainda nao tem nenhum vem antes de repetir
	for c in _sonhos():
		_maior(sonha, c.custa)
	for vez in 2:
		var qual: Construcao = null
		var menos := 99999
		for c in m.ajustes.construcoes:
			if c.unica or not c.tipo in ["enfeite", "movel", "chao"] or c.custa.is_empty() or not m.tem_peca(c.id) or m.falta_para(c.id) != "" or c.preco > (m.economia.moedas - 60 - 4 * m.economia.terra) / 8:
				continue
			if _sobra_para(c.custa, sonha) >= 6 and repetidos.get(c.id, 0) < menos: # menos que isto nao e sobra
				menos = repetidos.get(c.id, 0)
				qual = c
		if qual == null or not m.comprar_peca(qual.id):
			break
		repetidos[qual.id] = repetidos.get(qual.id, 0) + 1
		if qual.tipo == "enfeite" and _gastar(OBRA):
			m.construir(qual.id, _livre_perto(Vector2i(8, 13), qual.id, 24))
	if m.economia.total("tinta") - viz.guardar.get("tinta", 0) > 4:
		for q in m.obras.feitas:
			if m.pode_pintar(q) and m.obras.feitas[q].cor < 0:
				m.pintar(q, m.relogio.dia % 5)
				break


func _ligar_tudo() -> bool:
	while m.economia.pecas.esteira < LINHA.size():
		if m.economia.moedas < m.ajustes.construcao("esteira").preco + maxi(24, _para_semear()) or not m.comprar_peca("esteira"):
			return false
	if _gastar(OBRA * 2.0):
		for e in LINHA:
			m.construir("esteira", Vector2i(e[0], e[1]), e[2])
	return true


# ------------------------------------------------------------------ a defesa
func _defender() -> void:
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
		if m.sinal().quando == "hoje" and m.economia.moedas > 160 and m.obras.todas("besta").size() < 8 and m.comprar_peca("besta"):
			_por_besta()


func _por_besta() -> void:
	if _gastar(OBRA):
		m.construir("besta", _posto(m.obras.todas("besta").size()))


## Onde por a n-esima besta: entre a roca e o lado de onde vem o proximo ataque.
func _posto(n: int) -> Vector2i:
	var lados: Array = m.sinal().get("lados", [1])
	var rumo: Vector2 = Mapa.RUMO[lados[n % lados.size()]]
	var atras := Vector2(-rumo.y, rumo.x)
	var p: Vector2 = Vector2(_centro) + rumo * 4.5 + atras * [0.0, 2.5, -2.5, 4.0][n / lados.size() % 4]
	return _livre_perto(Vector2i(p.round()), "vaso", 6)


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


## O quadrado mais perto em que esta peca cabe, fora da faixa das maquinas.
func _livre_perto(de: Vector2i, id: String, alcance: int) -> Vector2i:
	for raio in range(0, alcance + 1):          # em aneis, do mais perto para o mais longe
		var melhor := Grade.NADA
		var menor := INF
		for y in range(-raio, raio + 1):
			for x in range(-raio, raio + 1):
				var q := de + Vector2i(x, y)
				var d := Vector2(x, y).length()
				if d > raio or d <= raio - 1 or d >= menor or q.y < 12 or PATIO.has_point(q) or m.impede(id, q) != "":
					continue
				menor = d
				melhor = q
		if melhor != Grade.NADA:
			return melhor
	return Grade.NADA
