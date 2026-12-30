class_name Vila
extends RefCounted
## Os vizinhos: quem ja chegou, a amizade, o que fazem pela vila, pedidos, loja, cartas e festas. Nada visual.
## Nao conhece o Mundo. O que ele tem que fazer na fazenda (consertar, regar) volta de virar() e de depois_do_ataque(), em `ajudas`.
## Todo sorteio sai da semente da partida com o dia, e o que foi sorteado fica guardado: sair e voltar nao muda nada.

signal mudou                                    ## bolsa, banca, mesa, amizade ou pedidos
signal fato(nome: StringName, dados: Dictionary)

const PONTOS: Array[int] = [0, 8, 24, 52, 100, 220] ## para cada nivel de amizade
const CONVERSA := 1
const PRESENTE := {&"ama": 6, &"gosta": 4, &"normal": 2, &"nao_curte": 1}
const PEDIDO := 5
const FESTA := 3                                ## para todos, quando a festa enche a mesa
const RODA := 1                                 ## para todos, numa roda de historia ou na manha depois do ataque
const PERIODOS: Array[Array] = [[&"manha", 0.25], [&"trabalho", 0.5], [&"praca", 0.7], [&"passeio", 0.88]]
const ESPERA := 2                               ## dias, no minimo, entre a chegada de um e a do outro
const PAPO := 3                                 ## falas diferentes por dia, com cada um. Depois repete a ultima
const PEDIDOS := 3                              ## abertos ao mesmo tempo, um por vizinho
const ENCOMENDAS := 3
const RECENTES := 6                             ## itens que nao se pede de novo tao cedo
const BASTANTE := 40                            ## de um produto: dai em diante quem faz deixa um por dia e vai ajudar outro. Com o dobro, so ajuda
const LOJA := 12                                ## ofertas, no maximo
const CARTAS := 24                              ## guardadas
const FEIRA := 10                               ## itens que a feira compra em cada sabado
const MAIS_FEIRA := 1.5
const DA_CIDADE := "cidade"                      ## quem assina a carta de agradecimento
const CIDADE: Array[int] = [1, 3, 6, 10]        ## em quais encomendas entregues ela vem
const HISTORIAS := 12                           ## para completar o album
const POR_SEGREDO := 3
const NOVAS := ["obra_pronta", "aumentou", "cresceu"] ## o que se conta na primeira conversa depois de acontecer
const CATA := {"pedra": [2, 24], "madeira": [4, 100]} ## o Joao sem obra cata tantos por dia do que a pessoa tem menos, ate ela ter tantos
const SOBRA := 12                               ## o Quati so vende de quem tem mais que isto na mochila
const CAMPOS := ["plantas", "receitas", "roupas", "enfeites", "vizinhos", "festas"] ## as paginas do album em que cada figurinha e um id

## id -> {chegou: dia, pontos, falou, deu, comeu, visto: [numero da fala], amou, jejum: dias sem jantar, vezes: conversas hoje,
## familia: quantos na casa, se mais de 1, nova: [evento, dia] do que ainda nao contou, conheceu, disse: ultima fala, carta: nivel da ultima carta, provou: {item: true}, pediu: dia}
var estado: Dictionary[String, Dictionary] = {}
var esperando := ""                             ## quem esta no portao querendo morar aqui
var mesa: Dictionary[String, int] = {}          ## comida na mesa
var abertas: Dictionary[String, int] = {}       ## porcoes ja comidas do prato que esta pela metade
var banca: Dictionary[String, int] = {}         ## o que fizeram e ninguem pegou
var pedidos: Array[Dictionary] = []             ## {de, item, n, ate, prazo, moedas, premio, texto, desde, dito}
var encomendas: Array[Dictionary] = []          ## {item, n, moedas, selos, ate, prazo, aceita}
var cartas: Array[Dictionary] = []              ## {de, qual: String, dia, lida, brinde}
var loja: Array[Dictionary] = []                ## {tipo, id, moedas, cupons, resta}
var festa: Dictionary = {}                      ## {id, porcoes, meta, venceu} no dia da festa
var album: Dictionary = {}                      ## {plantas, receitas, roupas, enfeites, vizinhos, festas: {id: dia ou vezes}, historias, segredos: int}
var visita: Dictionary = {}                     ## quem veio ver a pessoa hoje: {de, item, n, dada}. item "" = so veio conversar
var tarefas: Dictionary[String, Vector2i] = {}  ## na manha depois do ataque: quem esta ajudando, e em qual obra (ou Grade.NADA)
var ataque_em := -1                             ## dias ate o ataque que ja se sabe. 0 = hoje a noite, -1 = nada. Quem conta e o Mundo
var quati_vende := true                         ## a pessoa deixa o Quati vender o que sobra
var ultima_fala: Dictionary = {}                ## o que disseram no ultimo comando que so devolve sim ou nao
var niveis: Dictionary[String, int] = {}        ## amizade de quem mora aqui. A Aparencia le este mesmo dicionario
var aparencia: Aparencia:                       ## para a loja vender roupa e as falas saberem o nome da pessoa
	set(x):
		aparencia = x
		if x != null:
			x.niveis = niveis

var servico := Callable()                       ## a Empreitada diz em que quadrado o Joao trabalha agora, ou Grade.NADA

var _ajustes: Ajustes
var _enfeites: Array[Construcao] = []           ## os do album, na ordem da tabela
var _economia: Economia
var _relogio: Relogio
var _obras: Obras
var _terras: Terras
var _pedidos: Pedidos
var _semente := 0
var _ultima_chegada := -99
var _atacou := 0                                ## em que manha a vila acordou de um ataque
var _cancao := 0                                ## ate que dia vale a cancao
var _roda := 0                                  ## dia da ultima historia contada
var _mapa := 0                                  ## dia da ultima busca com mapinha
var primeiro: Array[String] = []                ## de uma fazenda antiga: quem passa na frente da fila, um por manha, sem pedir dia nem amizade
var _entregues := 0                             ## encomendas, desde sempre
var _vendidos := 0                              ## na feira de hoje
var _recentes: Array = []                       ## ultimos itens pedidos, para variar
var _casas: Dictionary[String, Vector2i] = {}   ## onde estava a casa da ultima vez que alguem olhou
var _rotina: Dictionary[String, Dictionary] = {}
var _hora_da_rotina := []


func _init(ajustes: Ajustes, economia: Economia, relogio: Relogio, obras: Obras, terras: Terras) -> void:
	_ajustes = ajustes
	_enfeites = ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo == "enfeite")
	_economia = economia
	_relogio = relogio
	_obras = obras
	_terras = terras
	_pedidos = Pedidos.new(ajustes, economia, obras)
	_pedidos.familias = por_dia
	_zerar()


func _zerar() -> void:
	estado.clear(); mesa.clear(); abertas.clear(); banca.clear(); niveis.clear(); tarefas.clear(); _casas.clear() # niveis e o mesmo da Aparencia: nunca trocar por outro
	pedidos.clear(); encomendas.clear(); cartas.clear(); loja.clear()
	esperando = ""
	festa = {}
	visita = {}
	album = {plantas = {}, receitas = {}, roupas = {}, enfeites = {}, vizinhos = {}, festas = {}, historias = 0, segredos = 0}
	ataque_em = -1
	quati_vende = true
	ultima_fala = {}
	_ultima_chegada = -99
	_atacou = 0; _cancao = 0; _roda = 0; _mapa = 0; _vendidos = 0; _entregues = 0; _semente = 0
	_recentes = []
	primeiro = []
	_hora_da_rotina = []
	_escrever(_ajustes.moradores[0].id, "chegando") # no primeiro dia ja tem alguem querendo vir


# ------------------------------------------------------------------ perguntas
func dia() -> int:
	return _relogio.dia


func semente() -> int:
	return _semente


## Quanta amizade com este vizinho, de 0 a 5. Quem ainda nao chegou: 0.
func nivel(morador: String) -> int:
	return niveis.get(morador, 0)


## A amizade da vila inteira.
func total() -> int:
	var n := 0
	for id in niveis:
		n += niveis[id]
	return n


func chegou(id: String) -> bool:
	conferir()
	return estado.has(id)


## Quem mora aqui, na ordem em que chegou.
func presentes() -> Array[String]:
	conferir()
	return estado.keys()


## O canto da casa dele, ou Grade.NADA.
func casa_de(id: String) -> Vector2i:
	var casa := "casa_" + id
	var q: Vector2i = _casas.get(id, Grade.NADA)
	if _obras.feitas.has(q) and _obras.feitas[q].id == casa:
		return q
	for x in _obras.feitas:
		if _obras.feitas[x].id == casa:
			_casas[id] = x
			return x
	return Grade.NADA


## {tenho, falta, de}: quantos pontos ja tem neste nivel, quantos faltam e quantos sao. falta = 0 no ultimo.
func para_subir(id: String) -> Dictionary:
	var n := nivel(id)
	if not estado.has(id) or n >= PONTOS.size() - 1:
		return {tenho = 0, falta = 0, de = 0}
	return {tenho = estado[id].pontos - PONTOS[n], falta = PONTOS[n + 1] - estado[id].pontos, de = PONTOS[n + 1] - PONTOS[n]}


func gosto(id: String, item: String) -> StringName:
	return Pedidos.gosto(_ajustes.morador(id), item)


## A pessoa ja viu ele provar isto? Antes, a tela mostra um "?".
func sabe_o_gosto(id: String, item: String) -> bool:
	return estado.has(id) and estado[id].provou.has(item)


## O que este vizinho libera ao chegar neste nivel: [{tipo: "construcao" | "roupa" | "receita", id, nome}]
func libera(id: String, n: int) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for x in _ajustes.receitas:
		if x.morador == id and x.nivel == n:
			r.append({tipo = "receita", id = x.sai, nome = _ajustes.itens()[x.sai].nome})
	for x in _ajustes.construcoes:
		if x.morador == id and x.nivel == n:
			r.append({tipo = "construcao", id = x.id, nome = x.nome})
	for x in _ajustes.roupas:
		if x.morador == id and x.nivel == n:
			r.append({tipo = "roupa", id = x.id, nome = x.nome})
	return r


func periodo() -> StringName:
	var p := float(_relogio.passos) / _relogio.duracao_dia
	for x in PERIODOS:
		if p < x[1]:
			return x[0]
	return &"casa"


func de_noite() -> bool:
	return _relogio.e_noite()


## O Joao com servico passa o dia nele: nao vem visitar nem consertar.
func _em_obra(id: String) -> bool:
	return id == Empreitada.QUEM and obra_do_joao() != Grade.NADA


## O quadrado em que o Joao trabalha agora, ou Grade.NADA.
func obra_do_joao() -> Vector2i:
	return servico.call() if servico.is_valid() else Grade.NADA


func parte_da_noite() -> float:
	return clampf(float(_relogio.passos - _relogio.duracao_dia) / _relogio.duracao_noite, 0.0, 1.0)


## {lugar, fazendo, com, alvo}: simbolico, igual para o mesmo dia e a mesma hora. Vazio para quem nao esta aqui. Ver Rotina.
func onde(id: String) -> Dictionary:
	conferir()
	var hora := [_semente, dia(), periodo(), de_noite(), de_noite() and parte_da_noite() > 0.7, ataque_em, esperando, estado.size(), festa.is_empty(),
		visita.get("dada", true), tarefas.size(), _obras.feitas.size(), obra_do_joao()]
	if hora != _hora_da_rotina:                 # a tela pergunta de todo mundo, todo quadro
		_hora_da_rotina = hora
		_rotina = Rotina.do_momento(self)
	return _rotina.get(id, {})


func tem_mesa() -> bool:
	return not _obras.todas("mesa").is_empty()


func tem_banca() -> bool:
	return not _obras.todas("banca").is_empty()


## Quantos jantam com o que esta na mesa.
func porcoes_na_mesa() -> int:
	var n := 0
	for id in mesa:
		n += _porcoes(id)
	return n


func _porcoes(id: String) -> int:
	return mesa.get(id, 0) * _ajustes.itens()[id].porcoes - abertas.get(id, 0)


## Hoje as familias rendem em dobro.
func dia_de_cancao() -> bool:
	return _cancao >= dia()


## Com quantos dias a vila fica sabendo do ataque. O Mundo usa em sinal().
func antecedencia() -> int:
	return 2 if estado.has("onca") else 1


## O Mundo conta o que sinal() diz. Vazio = noite tranquila.
func saber_do_ataque(sinal: Dictionary) -> void:
	ataque_em = -1 if sinal.is_empty() else {"hoje": 0, "amanha": 1}.get(str(sinal.get("quando")), 2)


## A frase do narrador para hoje. Ver Falas.narrar.
func narrar(chave: String, id := "") -> String:
	return Falas.narrar(chave, id, _semente, dia())


## A proxima festa: {id, nome, faltam: dias, ...} da tabela.
func proxima_festa() -> Dictionary:
	for i in Calendario.ANO:
		var f := Calendario.festa(dia() + i)
		if not f.is_empty():
			var r := f.duplicate()
			r.faltam = i
			return r
	return {}


## Cada pagina do album: {plantas: [feitas, total], ...}
func progresso() -> Dictionary:
	var receitas := _ajustes.derivados.filter(func(i: Item) -> bool: return i.grupo in ["criacao", "feito"]).size()
	return {plantas = [album.plantas.size(), _ajustes.cultivos.size()], receitas = [album.receitas.size(), receitas],
		roupas = [album.roupas.size(), _ajustes.roupas.size()], enfeites = [album.enfeites.size(), _enfeites.size()],
		vizinhos = [album.vizinhos.size(), _ajustes.moradores.size()], festas = [album.festas.size(), Ajustes.calendario().festas.size()],
		historias = [mini(album.historias, HISTORIAS), HISTORIAS], segredos = [album.segredos, HISTORIAS / POR_SEGREDO]}


## O que tem de novo hoje, do mais importante para o menos: [{tipo: portao | festa | carta | pedido | visita | feira, de, ...}]
func novidades() -> Array[Dictionary]:
	conferir()
	var r: Array[Dictionary] = []
	if esperando != "":
		r.append({tipo = &"portao", de = esperando})
	if not festa.is_empty():
		r.append({tipo = &"festa", de = "", id = festa.id})
	for i in cartas.size():
		if cartas[i].dia == dia() and not cartas[i].lida:
			r.append({tipo = &"carta", de = cartas[i].de, i = i})
	for i in pedidos.size():
		if pedidos[i].desde == dia():
			r.append({tipo = &"pedido", de = pedidos[i].de, i = i})
	if not visita.is_empty() and not visita.dada:
		r.append({tipo = &"visita", de = visita.de, item = visita.item})
	if Calendario.feira(dia()) and estado.has("quati"):
		r.append({tipo = &"feira", de = "quati"})
	return r


func novidade_do_dia() -> Dictionary:
	var r := novidades()
	return r[0] if not r.is_empty() else {}


# ------------------------------------------------------------------ chegar
## Quem espera no portao esta la agora, para a pessoa ir conversar? De noite, e na tarde do ataque, nao.
func a_vista() -> bool:
	return not de_noite() and not (ataque_em == 0 and periodo() == &"casa")


## Puseram a casa de quem esperava no portao? Entao ele mora aqui. Barato: pode chamar sempre que uma obra mudar.
func conferir() -> void:
	if esperando == "" or casa_de(esperando) == Grade.NADA:
		return
	var id := esperando
	esperando = ""
	primeiro.erase(id)
	estado[id] = _novo(dia())
	_por_em_ordem()
	niveis[id] = 0
	_ultima_chegada = dia()
	album.vizinhos[id] = dia()
	_pagina("vizinhos")
	fato.emit(&"chegou", {morador = id})
	mudou.emit()


## Sempre na ordem da tabela, que e como volta do arquivo. Quem fura a fila (fazenda antiga) mudaria os sorteios e o jantar ao fechar e abrir o jogo.
func _por_em_ordem() -> void:
	for m in _ajustes.moradores:
		if estado.has(m.id):
			var e := estado[m.id]
			estado.erase(m.id)
			estado[m.id] = e


static func _novo(quando: int) -> Dictionary:
	return {chegou = quando, pontos = 0, falou = false, deu = false, comeu = false, visto = [], amou = false, jejum = 0, vezes = 0, conheceu = false,
		disse = -1, carta = 0, provou = {}, pediu = 0}


## O que o Mundo conta: planta colhida, coisa feita, obra posta. Ligar com `fato.connect(vila.ouvir)`.
func ouvir(nome: StringName, d: Dictionary) -> void:
	match nome:
		&"colheu":
			_colecionar(str(d.get("cultivo", "")))
		&"produziu":
			_colecionar(str(d.get("item", "")))
		&"construiu", &"moveu":
			conferir()
		&"reviveu":
			_contar_depois("joao", "obra_pronta")
		&"cresceu":
			_contar_depois("joao", "aumentou")
			_contar_depois(str(d.get("morador", "")), "cresceu")


## Hoje ou amanha, na primeira conversa do dia, ele fala nisso.
func _contar_depois(id: String, evento: String) -> void:
	if estado.has(id):
		estado[id].nova = [evento, dia()]


func _abrindo_terra() -> bool:
	return _terras.em_obra.has(_terras.de(obra_do_joao()))


func _colecionar(item: String) -> void:
	var i: Item = _ajustes.itens().get(item)
	if i == null:
		return
	var pagina := "plantas" if i.grupo == "roca" else ("receitas" if i.grupo in ["criacao", "feito"] else "")
	if pagina != "" and not album[pagina].has(item):
		album[pagina][item] = dia()
		_pagina(pagina)


## Cola no album a roupa do armario e o enfeite que esta na mao. Quem ja teve uma vez nao perde a figurinha.
## O Mundo chama sempre que a bolsa ou o armario muda: tudo que se ganha passa por um dos dois. `no_chao` olha tambem o que
## esta posto na fazenda: so precisa ao abrir uma partida.
func reparar(no_chao := false) -> void:
	var postas := {}
	if no_chao:
		for q in _obras.feitas:
			postas[_obras.feitas[q].id] = true
	if aparencia != null and album.roupas.size() < _ajustes.roupas.size():
		_colar("roupas", _ajustes.roupas.filter(func(r: Roupa) -> bool: return aparencia.tem(r.id)))
	if album.enfeites.size() < _enfeites.size():
		_colar("enfeites", _enfeites.filter(func(c: Construcao) -> bool: return _economia.pecas.get(c.id, 0) > 0 or postas.has(c.id)))


func _colar(pagina: String, quais: Array) -> void:
	var antes: int = album[pagina].size()
	for x: Resource in quais:
		if not album[pagina].has(x.id):
			album[pagina][x.id] = dia()
	if album[pagina].size() > antes:
		_pagina(pagina)


## Pagina completa: chega uma lembranca.
func _pagina(qual: String) -> void:
	var p: Array = progresso()[qual]
	if p[0] == p[1]:
		_escrever("jabuti" if estado.has("jabuti") else _ajustes.moradores[0].id, "album_" + qual, {"cupom": 5})


# ------------------------------------------------------------------ conversar
## Uma fala: {de, evento, texto: [baloes], gesto, i, pontos, subiu: nivel novo ou 0, depois: a fala de quem subiu, trouxe: {item: n}}.
## Vazio se ele nao esta aqui. A primeira do dia vale 1 de amizade.
func conversar(id: String) -> Dictionary:
	conferir()
	if id == esperando and id != "":
		return _dizer(id, "chegou")
	if not estado.has(id):
		return {}
	var e := estado[id]
	var r: Dictionary
	var pedido := _pedido_de(id)
	if e.vezes >= PAPO and (pedido.is_empty() or pedido.dito):
		r = _embrulhar(id, "", Falas.linha(id, e.disse), {})
	elif not e.conheceu:
		e.conheceu = true
		r = _dizer(id, "primeira")
	else:
		var evento := _assunto(id, e, pedido)
		if evento == "pede":
			pedido.dito = true
			r = _embrulhar(id, evento, Falas.linha(id, pedido.texto, evento), _trocas_do_pedido(pedido))
		else:
			r = _dizer(id, evento, {parente = parentes(id)[-1].nome} if evento == "cresceu" else {})
			if evento in NOVAS:                 # uma vez so
				e.erase("nova")
	e.vezes += 1
	if not e.falou:
		e.falou = true
		_ganhar(id, CONVERSA, r)
	if visita.get("de", "") == id and not visita.dada:
		visita.dada = true
		if visita.item != "":
			_economia.mochila[visita.item] += visita.n
			r.trouxe = {visita.item: visita.n}
	fato.emit(&"conversou", {morador = id, evento = r.evento})
	mudou.emit()
	return r


## Do que ele fala agora. O que aconteceu vem antes; sem nada de mais, conversa solta.
func _assunto(id: String, e: Dictionary, pedido: Dictionary) -> String:
	if e.vezes == 0:
		if _atacou == dia():
			return "depois_do_ataque"
		if not festa.is_empty():
			return "festa"
		if e.has("nova"):
			return e.nova[0]
	if not pedido.is_empty() and not pedido.dito:
		return "pede"
	if e.vezes > 0:
		return ""
	var sorte := _sorte(["assunto", id])
	if ataque_em in [0, 1] and (id == "onca" or sorte.randf() < 0.6):
		return "vespera"
	if Calendario.feira(dia()) and (id == "quati" or sorte.randf() < 0.4):
		return "feira"
	if id == "joao" and _abrindo_terra() and sorte.randf() < 0.6:
		return "obra"
	var x := sorte.randf()
	if e.comeu and x < 0.2:
		return "comeu"
	if e.comeu and x < 0.35 and banca.has(_ajustes.morador(id).produz):
		return "banca"
	if e.jejum > 0 and tem_mesa() and x < 0.35:
		return "sem_comida"
	return ""


func _dizer(id: String, evento: String, trocas := {}) -> Dictionary:
	var visto: Array = estado[id].visto if estado.has(id) else []
	var vez: int = estado[id].vezes if estado.has(id) else 0
	var l := Falas.escolher(id, {evento = evento, nivel = nivel(id), estacao = Calendario.estacao(dia()), periodo = periodo(), festa = festa.get("id", ""),
		terras = _terras.vivas.keys(), vizinhos = estado.keys(), nome = _nome()}, visto, _sorte(["fala", id, evento, vez]))
	_ouviu(id, l.i)
	if evento == "" and estado.has(id):
		estado[id].disse = l.i
	return _embrulhar(id, evento, l, trocas)


## Anota a fala que a pessoa ouviu. So aqui se mexe em `visto`: a memoria tem o mesmo tamanho andando e guardada.
func _ouviu(id: String, i: int) -> void:
	if i < 0 or not estado.has(id):
		return
	var visto: Array = estado[id].visto
	visto.append(i)
	while visto.size() > Falas.MEMORIA:
		visto.pop_front()


func _embrulhar(id: String, evento: String, l: Dictionary, trocas: Dictionary) -> Dictionary:
	var t := {nome = _nome()}
	t.merge(trocas)
	return {de = id, evento = evento, texto = Falas.trocar(l.texto, t), gesto = l.gesto, i = l.i, pontos = 0, subiu = 0, depois = {}, trouxe = {}}


func _nome() -> String:
	return aparencia.nome if aparencia != null else ""


## Soma na amizade, que nunca desce, e poe na fala o que mudou.
func _ganhar(id: String, pontos: int, r := {}) -> void:
	var antes := nivel(id)
	estado[id].pontos += pontos
	niveis[id] = _nivel_de(estado[id].pontos)
	r.pontos = r.get("pontos", 0) + pontos
	if niveis[id] > antes:
		r.subiu = niveis[id]
		r.depois = _dizer(id, "subiu")
		fato.emit(&"subiu", {morador = id, nivel = niveis[id]})


static func _nivel_de(pontos: int) -> int:
	var n := 0
	while n + 1 < PONTOS.size() and pontos >= PONTOS[n + 1]:
		n += 1
	return n


## Um presente por dia para cada um. A fala, com {reacao: ama | gosta | normal | nao_curte, pontos}. No segundo do dia, reacao vem vazia e nada e gasto.
func presentear(id: String, item: String) -> Dictionary:
	conferir()
	if not estado.has(id) or _economia.total(item) <= 0:
		return {}
	var trocas := {item = Falas.do_item(_ajustes.itens()[item])}
	if estado[id].deu:
		var x := _dizer(id, "presente_repetido", trocas)
		x.reacao = &""
		return x
	_economia.gastar(item, 1)
	estado[id].deu = true
	estado[id].provou[item] = true
	var reacao := gosto(id, item)
	var r := _dizer(id, "presente_" + reacao, trocas)
	r.reacao = reacao
	_ganhar(id, PRESENTE[reacao], r)
	fato.emit(&"presenteou", {morador = id, item = item, reacao = reacao})
	mudou.emit()
	return r


# ------------------------------------------------------------------ pedidos
func _pedido_de(id: String) -> Dictionary:
	for p in pedidos:
		if p.de == id:
			return p
	return {}


func _trocas_do_pedido(p: Dictionary) -> Dictionary:
	var i := _ajustes.itens()[p.item]
	var nome := Falas.do_item(i, p.n)
	var quem := _ajustes.morador(i.de)
	if quem != null and not quem.nome in nome:  # "palhas trançadas da Mel": um precisa do outro, e a fala conta
		nome += " %s %s" % [quem.de, quem.chama]
	return {item = nome, n = p.n, moedas = p.moedas}


func pode_entregar(i: int) -> bool:
	return i >= 0 and i < pedidos.size() and estado.has(pedidos[i].de) and _economia.total(pedidos[i].item) >= pedidos[i].n


func entregar(i: int) -> bool:
	if not pode_entregar(i):
		return false
	var p := pedidos[i]
	pedidos.remove_at(i)
	_economia.gastar(p.item, p.n)
	_economia.moedas += p.moedas
	_receber(p.premio)
	ultima_fala = _dizer(p.de, "pedido_feito", _trocas_do_pedido(p))
	_ganhar(p.de, PEDIDO, ultima_fala)
	fato.emit(&"pedido_feito", {morador = p.de, item = p.item, n = p.n, moedas = p.moedas})
	mudou.emit()
	return true


func _receber(itens: Dictionary) -> void:
	for id: String in itens:
		_economia.mochila[id] += itens[id]


## Encomenda grande da cidade: gasta os `selos` dela (um a cada dez itens) e o prazo comeca a contar.
func aceitar(i: int) -> bool:
	if i < 0 or i >= encomendas.size() or encomendas[i].aceita or not _economia.gastar("selo", encomendas[i].selos):
		return false
	encomendas[i].aceita = true
	encomendas[i].ate = dia() + encomendas[i].prazo
	fato.emit(&"aceitou_encomenda", {item = encomendas[i].item, n = encomendas[i].n})
	mudou.emit()
	return true


func entregar_encomenda(i: int) -> bool:
	if i < 0 or i >= encomendas.size() or not encomendas[i].aceita or not _economia.gastar(encomendas[i].item, encomendas[i].n):
		return false
	var e: Dictionary = encomendas.pop_at(i)
	_economia.moedas += e.moedas
	_entregues += 1
	if CIDADE.has(_entregues):
		_escrever(DA_CIDADE, "%s_%d" % [DA_CIDADE, CIDADE.find(_entregues) + 1], {"cupom": 2})
	fato.emit(&"encomenda_feita", {item = e.item, n = e.n, moedas = e.moedas})
	mudou.emit()
	return true


# ------------------------------------------------------------------ mesa e banca
func por_na_mesa(item: String, n: int) -> bool:
	var i: Item = _ajustes.itens().get(item)
	n = mini(n, _economia.total(item))
	if i == null or i.porcoes <= 0 or n <= 0 or not tem_mesa() or not _economia.gastar(item, n):
		return false
	mesa[item] = mesa.get(item, 0) + n
	fato.emit(&"pos_na_mesa", {item = item, n = n})
	mudou.emit()
	return true


## Pega de volta o que ninguem comecou a comer.
func tirar_da_mesa(item: String, n: int) -> bool:
	n = mini(n, mesa.get(item, 0) - (1 if abertas.has(item) else 0))
	if n <= 0:
		return false
	mesa[item] -= n
	if mesa[item] <= 0:
		mesa.erase(item)
	_economia.mochila[item] += n
	mudou.emit()
	return true


## O Joao deixa aqui o que tirou do chao.
func deixar_na_banca(itens: Dictionary) -> void:
	for id: String in itens:
		banca[id] = banca.get(id, 0) + int(itens[id])
	mudou.emit()


# ------------------------------------------------------------------ as familias
## Quantos moram na casa deste vizinho. 0 se ele nao mora aqui, 1 para quem nao tem familia.
func familia(id: String) -> int:
	return int(estado[id].get("familia", 1)) if estado.has(id) else 0


## Os parentes que ja chegaram: [{nome, altura, cor}]
func parentes(id: String) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	var e := _ajustes.morador(id).especie
	if e != "":
		r.assign(Ajustes.familias()[e].parentes.slice(0, maxi(0, familia(id) - 1)))
	return r


## Esta casa ainda pode crescer?
func pode_crescer(id: String) -> bool:
	var e := _ajustes.morador(id).especie if _ajustes.morador(id) != null else ""
	return e != "" and estado.has(id) and familia(id) <= Ajustes.familias()[e].casa.size()


## {moedas, custa, nivel} da proxima obra nesta casa, ou vazio se a familia esta completa.
func proxima_obra(id: String) -> Dictionary:
	return Ajustes.familias()[_ajustes.morador(id).especie].casa[familia(id) - 1] if pode_crescer(id) else {}


## A casa ficou pronta: chega mais um da familia.
func crescer(id: String) -> void:
	if not pode_crescer(id):
		return
	estado[id].familia = familia(id) + 1
	mudou.emit()
	fato.emit(&"cresceu", {morador = id, parente = parentes(id)[-1].nome, quantos = familia(id)})
	if not pode_crescer(id):                    # a casa cheia rende uma carta
		_escrever(id, "familia_" + id)


## Quanto esta especie faz hoje, com quem jantou e com a cancao. Soma por especie: um dia pode haver duas vacas, em casas diferentes.
func por_dia(especie: String) -> int:
	var n := 0
	for id in estado:
		if especie != "" and _ajustes.morador(id).especie == especie:
			n += familia(id) * int(Ajustes.familias()[especie].cada[1 if estado[id].comeu else 0])
	return n * (2 if dia_de_cancao() else 1)


## O vizinho desta especie: quem mora aqui, ou o primeiro que vira.
func da_especie(especie: String) -> String:
	var r := ""
	for m in _ajustes.moradores:
		if m.especie == especie and (r == "" or (not estado.has(r) and estado.has(m.id))):
			r = m.id
	return r


## Alguem desta especie mora aqui ou esta no portao?
func tem_da_especie(especie: String) -> bool:
	var id := da_especie(especie)
	return id != "" and (estado.has(id) or esperando == id)


## Tudo da banca vai para a mochila. Devolve o que pegou.
func pegar_da_banca() -> Dictionary:
	if banca.is_empty() or not tem_banca():
		return {}
	var r := banca.duplicate()
	_receber(banca)
	banca.clear()
	fato.emit(&"pegou_da_banca", {itens = r})
	mudou.emit()
	return r


# ------------------------------------------------------------------ loja, feira, festa, cartas e o que se usa
func _oferta(i: int) -> Dictionary:
	return loja[i] if i >= 0 and i < loja.size() else {}


func pode_comprar(i: int) -> bool:
	var o := _oferta(i)
	return not o.is_empty() and o.resta > 0 and _economia.moedas >= o.moedas and _economia.total("cupom") >= o.cupons and (o.tipo != "roupa" or aparencia != null)


func comprar(i: int) -> bool:
	if not pode_comprar(i):
		return false
	var o := _oferta(i)
	_economia.pagar(o.moedas)
	if o.cupons > 0:
		_economia.gastar("cupom", o.cupons)
	o.resta -= 1
	match o.tipo:
		"construcao": _economia.pecas[o.id] += _ajustes.construcao(o.id).lote
		"semente": _economia.sementes[o.id] += Loja.SEMENTES
		"roupa": aparencia.ganhar(o.id)
	fato.emit(&"comprou_na_loja", {tipo = o.tipo, id = o.id})
	mudou.emit()
	return true


## Quantos a feira ainda compra hoje. 0 fora de sabado, e antes de o Quati morar aqui.
func cabe_na_feira() -> int:
	return FEIRA - _vendidos if Calendario.feira(dia()) and estado.has("quati") else 0


func vender_na_feira(item: String, n: int) -> bool:
	var i: Item = _ajustes.itens().get(item)
	n = mini(mini(n, cabe_na_feira()), _economia.total(item))
	if i == null or i.venda <= 0 or n <= 0:
		return false
	_economia.gastar(item, n)
	var ganho := roundi(n * i.venda * MAIS_FEIRA)
	_economia.moedas += ganho
	_vendidos += n
	fato.emit(&"vendeu", {cultivo = item, quantos = n, ganho = ganho, feira = true})
	mudou.emit()
	return true


## Quantas porcoes de festa vale um destes. 0 = nao e o que esta festa pede. Sem dizer qual, e a de hoje.
func serve_na_festa(item: String, qual := "") -> int:
	var i: Item = _ajustes.itens().get(item)
	var f := _da_tabela(qual if qual != "" else str(festa.get("id", "")))
	if f.is_empty() or i == null:
		return 0
	var come := i.porcoes > 0 or i.grupo != "feito" # tecido, oleo e farinha nao sao prato; so valem quando a festa chama pelo nome
	return maxi(1, i.porcoes) if (come and i.grupo == f.pede.get("grupo", "-")) or (f.pede.get("itens", []) as Array).has(item) else 0


## Leva so o que falta para a meta.
func entregar_na_festa(item: String, n: int) -> bool:
	var vale := serve_na_festa(item)
	if vale == 0 or festa.venceu or not tem_mesa():
		return false
	n = mini(mini(n, _economia.total(item)), ceili(float(festa.meta - festa.porcoes) / vale))
	if n <= 0 or not _economia.gastar(item, n):
		return false
	festa.porcoes += n * vale
	fato.emit(&"levou_na_festa", {item = item, n = n})
	if festa.porcoes >= festa.meta:
		festa.venceu = true
		var p: Dictionary = _da_tabela(festa.id).premio
		_economia.pecas[p.construcao] += 1
		_receber(_inteiros(p.item))
		album.festas[festa.id] = album.festas.get(festa.id, 0) + 1
		if album.festas[festa.id] == 1:
			_pagina("festas")
		for id in estado:
			_ganhar(id, FESTA)
		fato.emit(&"festa_ganha", {festa = festa.id})
	mudou.emit()
	return true


static func _da_tabela(id: String) -> Dictionary:
	for f: Dictionary in Ajustes.calendario().festas:
		if f.id == id:
			return f
	return {}


## Le a carta e pega o que veio dentro, uma vez so: {de, qual, texto: [baloes], brinde: o que entrou na mochila agora}.
func abrir_carta(i: int) -> Dictionary:
	if i < 0 or i >= cartas.size():
		return {}
	var c := cartas[i]
	var r := {de = c.de, qual = c.qual, texto = texto_da_carta(c), brinde = {}}
	if not c.lida:
		c.lida = true
		_receber(c.brinde)
		r.brinde = c.brinde.duplicate()
		fato.emit(&"leu_carta", {de = c.de, qual = c.qual})
		mudou.emit()
	return r


## Os paragrafos, para quem quer reler. As cartas so usam o nome abrindo a frase: "Oi, eu contei para as flores..." serve no lugar.
func texto_da_carta(c: Dictionary) -> Array:
	return Falas.trocar(Falas.carta(c.de, c.qual).texto, {nome = _nome() if _nome() != "" else "Oi"})


## O brinde e o que a carta diz que vai junto. `brinde` so vale se ela nao disser.
func _escrever(de: String, qual: String, brinde := {}) -> void:
	var dito := _itens(Falas.carta(de, qual).brinde)
	cartas.append({de = de, qual = qual, dia = dia(), lida = false, brinde = dito if not dito.is_empty() else brinde})
	var i := 0
	while cartas.size() > CARTAS and i < cartas.size(): # primeiro somem as que ja foram lidas
		if cartas[i].lida:
			cartas.remove_at(i)
		else:
			i += 1
	while cartas.size() > CARTAS:               # ninguem leu nenhuma: a mais velha entrega o brinde e vai embora
		_receber(cartas[0].brinde)
		cartas.remove_at(0)


## cancao: hoje as familias rendem em dobro. historia: roda de casos, um de amizade para todos, uma por dia, e vai para o album:
## {historia: qual, titulo, texto, segredo: 0 ou qual, segredo_titulo, segredo_texto, premio}.
## mapinha: uma busca por dia na terra seca. Vazio quando nao da, e ai nao gasta. Senao, o que aconteceu.
func usar(item: String) -> Dictionary:
	conferir()
	var r := {}
	if _economia.total(item) <= 0:
		return r
	match item:
		"cancao":
			if not dia_de_cancao():
				_cancao = dia()
				r = {cancao = true}
		"historia":
			if _roda != dia() and not estado.is_empty():
				_roda = dia()
				album.historias += 1
				var caso := Falas.caso("historias", album.historias - 1)
				r = {historia = album.historias, titulo = caso.titulo, texto = caso.texto, segredo = 0}
				if album.historias <= HISTORIAS and album.historias % POR_SEGREDO == 0:
					album.segredos = album.historias / POR_SEGREDO
					r.segredo = album.segredos
					var s := Falas.caso("segredos", album.segredos - 1)
					var premio := _itens(s.premio)
					r.merge({segredo_titulo = s.titulo, segredo_texto = s.texto, premio = premio if not premio.is_empty() else {"cupom": 5}})
					_receber(r.premio)
					fato.emit(&"segredo", {qual = album.segredos})
				if album.historias == HISTORIAS:
					_pagina("historias")
					_pagina("segredos")
				for id in estado:
					_ganhar(id, RODA)
		"mapinha":
			if _mapa != dia() and estado.has("lobo"):
				_mapa = dia()
				r = _procurar()
	if not r.is_empty():
		_economia.gastar(item, 1)
		fato.emit(&"usou", {item = item})
		mudou.emit()
	return r


## O que o Ruda acha com um mapinha.
func _procurar() -> Dictionary:
	var sorte := _sorte(["mapinha"])
	match sorte.randi() % 4:
		0:
			var m := sorte.randi_range(6, 14) * 5
			_economia.moedas += m
			return {moedas = m, itens = {}, sementes = {}}
		1:
			var c := _semente_boa(sorte)
			_economia.sementes[c] += 6
			return {moedas = 0, itens = {}, sementes = {c: 6}}
	var achado: Dictionary = [{"ferragem": 2}, {"muda": 3}, {"tinta": 2}, {"cupom": 2}, {"raspa": 4}, {"linha": 2}, {"palha": 2}][sorte.randi() % 7]
	_receber(achado)
	return {moedas = 0, itens = achado, sementes = {}}


## A mais cara desta estacao que ainda da tempo de colher, ou a da proxima.
func _semente_boa(sorte: RandomNumberGenerator) -> String:
	var resta := Calendario.ESTACAO - Calendario.dia_da_estacao(dia())
	var e := Calendario.estacao(dia() if resta >= 4 else dia() + 4)
	var lista := _ajustes.cultivos.filter(func(c: Cultivo) -> bool: return c.estacao == e)
	return lista[sorte.randi() % lista.size()].id


# ------------------------------------------------------------------ a virada
## Chamado uma vez por dia, com o relogio ja no dia novo. O que contar de manha:
## {comeram: [{de, item, amou}], fizeram: [{de, item, n, ajudou: a quem, ou ""}], ajudas: [{de, tipo, ...}], chegou: quem esta no portao desde hoje, pediram: [ids],
## cartas: quantas novas, festa: id da festa de hoje, novidade}
func virar(semente_da_partida: int) -> Dictionary:
	conferir()
	_semente = semente_da_partida
	tarefas.clear()
	ataque_em = -1
	_vendidos = 0
	var r := {comeram = _jantar(), fizeram = _trabalhar(), ajudas = _oficios()}
	for id in estado:
		estado[id].falou = false
		estado[id].deu = false
		estado[id].vezes = 0
		if dia() - int(estado[id].get("nova", ["", dia()])[1]) > 1:
			estado[id].erase("nova")
	for id in _economia.mochila:                # quem nao ligou o fato: vale o que esta guardado
		if _economia.total(id) > 0:
			_colecionar(id)
	pedidos = pedidos.filter(func(p: Dictionary) -> bool: return p.ate >= dia())
	encomendas = encomendas.filter(func(e: Dictionary) -> bool: return e.ate >= dia())
	r.chegou = _alguem_no_portao()
	_correio()
	_abrir_festa()
	r.pediram = _novos_pedidos()
	_nova_loja()
	_nova_visita()
	r.cartas = cartas.filter(func(c: Dictionary) -> bool: return c.dia == dia()).size()
	r.festa = festa.get("id", "")
	r.novidade = novidade_do_dia()
	mudou.emit()
	return r


## Cada um come uma porcao do que mais ama entre o que ha. Se nao der para todos, vai primeiro quem esta ha mais tempo sem jantar.
func _jantar() -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	var banquete: bool = festa.get("venceu", false) # ontem teve festa: todo mundo ja foi dormir de barriga cheia
	var fila: Array[String] = estado.keys()
	for id in fila:
		estado[id].comeu = banquete
		estado[id].amou = banquete
		estado[id].jejum = 0 if banquete else estado[id].jejum + 1
	if banquete:
		return r
	var ordem := {}
	for i in fila.size():
		ordem[fila[i]] = i
	fila.sort_custom(func(a: String, b: String) -> bool:
		return estado[a].jejum > estado[b].jejum if estado[a].jejum != estado[b].jejum else ordem[a] < ordem[b])
	fila = fila.slice(0, porcoes_na_mesa())
	for quer: StringName in [&"ama", &"gosta", &"normal", &"nao_curte"]:
		while true:
			# quem tem menos escolha vai na frente, e pega o que menos gente disputa
			var quem := ""
			var prato := ""
			var melhor := INF
			for id in fila:
				var opcoes := mesa.keys().filter(func(x: String) -> bool: return gosto(id, x) == quer)
				opcoes.sort()                   # no empate, a ordem em que a pessoa pos na mesa nao decide: ela se perde no arquivo
				for x: String in opcoes:
					var briga := fila.filter(func(o: String) -> bool: return gosto(o, x) == quer).size()
					var custo := opcoes.size() * 1000.0 + briga * 100.0 + float(_ajustes.itens()[x].venda) / _ajustes.itens()[x].porcoes
					if custo < melhor:
						melhor = custo
						quem = id
						prato = x
			if quem == "":
				break
			fila.erase(quem)
			_comer(prato)
			var e := estado[quem]
			e.comeu = true
			e.amou = quer == &"ama"
			e.jejum = 0
			e.provou[prato] = true
			r.append({de = quem, item = prato, amou = e.amou})
	return r


func _comer(item: String) -> void:
	abertas[item] = abertas.get(item, 0) + 1
	if abertas[item] >= _ajustes.itens()[item].porcoes:
		abertas.erase(item)
		mesa[item] -= 1
		if mesa[item] <= 0:
			mesa.erase(item)


## Quantos ele deixa na banca com esta amizade.
static func rende(n: int, amou: bool) -> int:
	return 0 if n < 1 else [1, 1, 2, 2, 3][n - 1] + (1 if amou else 0)


## Quem jantou trabalha. Quem ve que a pessoa ja tem bastante do que ele faz deixa so um (ou nada, se for demais), e passa o resto do dia ajudando
## quem precisa do oficio dele e faz uma coisa que esta em falta: usar o que eles fazem e o que faz eles fazerem mais.
func _trabalhar() -> Array[Dictionary]:
	var r: Dictionary[String, Dictionary] = {}
	var folga: Array[String] = []
	for id in estado:
		if _ajustes.morador(id).especie != "":  # a familia trabalha no lugar dela, e nao na banca
			continue
		var n := rende(nivel(id), estado[id].amou) if estado[id].comeu else 0
		if n > 0:
			if _guardado(id) >= BASTANTE:
				n = 1 if _guardado(id) < BASTANTE * 2 else 0
				folga.append(id)
			r[id] = {de = id, item = _ajustes.morador(id).produz, n = n, ajudou = ""}
	for id in folga:
		var quem := ""
		for x in r:
			if x not in folga and not r.values().any(func(y: Dictionary) -> bool: return y.ajudou == x) \
					and (Pedidos.PRECISA[x].has(r[id].item) or Pedidos.PRECISA[id].has(r[x].item)) \
					and (quem == "" or _guardado(x) < _guardado(quem)):
				quem = x
		if quem != "":
			r[id].ajudou = quem
			r[quem].n += 1
	for x: Dictionary in r.values():
		if x.n == 0:
			continue
		banca[x.item] = banca.get(x.item, 0) + x.n
	var lista: Array[Dictionary] = []
	lista.assign(r.values())
	return lista


## Quanto a pessoa ja tem do que ele faz, contando o que ainda esta na banca.
func _guardado(id: String) -> int:
	var item := _ajustes.morador(id).produz
	return _economia.total(item) + banca.get(item, 0)


## O que cada um faz alem do produto. `feito` = a Vila ja aplicou, e so contar; sem ele, quem aplica e o Mundo:
## consertar {q} · regar {n} (o Mundo troca pelo que regou mesmo) · avisar {dias, cercas} · cancao · vendeu {item, n, moedas} · trouxe {sementes, terra} · catou {item, n}
func _oficios() -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	var sorte := _sorte(["oficio"])
	if nivel("tatu") >= 1:
		var rachadas := _rachadas()
		if not rachadas.is_empty():
			r.append({de = "tatu", tipo = &"consertar", q = rachadas[0]})
			tarefas["tatu"] = rachadas[0]
	if nivel("tamandua") >= 1:
		r.append({de = "tamandua", tipo = &"regar", n = 3})
	if estado.has(Empreitada.QUEM) and estado[Empreitada.QUEM].comeu and obra_do_joao() == Grade.NADA:
		var item := _o_que_falta_de_obra()
		if item != "":                          # o que sai do chao acaba, e quem vendeu ou gastou tudo nao pode ficar sem saida
			banca[item] = banca.get(item, 0) + int(CATA[item][0])
			r.append({de = Empreitada.QUEM, tipo = &"catou", item = item, n = int(CATA[item][0]), feito = true})
	if estado.has("onca"):
		r.append({de = "onca", tipo = &"avisar", dias = antecedencia(), cercas = _ajustes.construcao("cerca").lote * ceili(nivel("onca") / 2.0)}) # as cercas so vem no dia em que ela ve a poeira
	if estado.has("sapo") and not Calendario.festa(dia()).is_empty():
		_cancao = dia()                         # em dia de festa ele toca de graca
		r.append({de = "sapo", tipo = &"cancao", feito = true})
	if nivel("quati") >= 1 and quati_vende and estado.quati.comeu:
		var v := _vender_sobra()
		if not v.is_empty():
			r.append(v)
	if nivel("lobo") >= 1 and Calendario.dia_da_semana(dia()) == 0: # toda segunda ele volta de uma volta longa
		var c := _semente_boa(sorte)
		var n := 2 + nivel("lobo")
		_economia.sementes[c] += n
		var terra := 1 if _economia.terra < _maximo_de_terra() else 0
		_economia.terra += terra
		r.append({de = "lobo", tipo = &"trouxe", sementes = {c: n}, terra = terra, feito = true})
	return r


## Madeira ou pedra, a que a pessoa tem menos, se for pouco. Vazio se tem bastante das duas.
func _o_que_falta_de_obra() -> String:
	var r := ""
	var menor := 1.0
	for id: String in CATA:
		var n := float(_economia.total(id) + banca.get(id, 0)) / float(CATA[id][1])
		if n < menor:
			menor = n
			r = id
	return r


## Os canteiros que cabem na fazenda e nas terras ja vivas.
func _maximo_de_terra() -> int:
	var n := _ajustes.maximo
	for id in _terras.vivas:
		n += int(_terras.dados(id).get("canteiros", 0))
	return n


func _rachadas() -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	for q in _obras.feitas:
		if _obras.feitas[q].rachada:
			r.append(q)
	return r


## O Quati vende um pouco do que a pessoa mais tem na mochila, a preco de feira. Nunca o que um vizinho ou a cidade pediu.
func _vender_sobra() -> Dictionary:
	var item := ""
	for id in _economia.mochila:
		var i := _ajustes.itens()[id]
		if i.venda > 0 and not i.grupo in ["vila", "obra"] and _economia.mochila[id] > maxi(SOBRA, _economia.mochila.get(item, 0)) \
				and not (pedidos + encomendas).any(func(p: Dictionary) -> bool: return p.item == id):
			item = id
	if item == "":
		return {}
	var n := mini(2 + nivel("quati"), _economia.mochila[item] - SOBRA)
	var ganho := roundi(n * _ajustes.itens()[item].venda * MAIS_FEIRA)
	_economia.mochila[item] -= n
	_economia.moedas += ganho
	return {de = "quati", tipo = &"vendeu", item = item, n = n, moedas = ganho, feito = true}


## No primeiro dia ninguem espera a manha: vendeu a primeira colheita, o primeiro vizinho aparece na estrada. Assim o dia nao acaba cedo.
func vendeu() -> void:
	if dia() == 1 and esperando == "" and estado.is_empty() and not de_noite():
		_vem_ao_portao(_ajustes.moradores[0].id)
		_trazer_pecas()
		mudou.emit()


func _vem_ao_portao(id: String) -> void:
	esperando = id
	_ultima_chegada = dia()
	fato.emit(&"no_portao", {morador = id})


## Chega de manha, espera no portao, e so mora aqui depois que a pessoa poe a casa. O primeiro traz a mesa e a banca.
func _alguem_no_portao() -> String:
	var novo := _quem_chega(dia())
	if novo != "":
		_vem_ao_portao(novo)
	_trazer_pecas()
	return novo


func _trazer_pecas() -> void:
	# as pecas de graca: se alguma sumiu, volta
	var quer: Array[String] = []
	quer.assign(estado.keys().filter(func(id: String) -> bool: return casa_de(id) == Grade.NADA).map(func(id: String) -> String: return "casa_" + id))
	if esperando != "":
		quer.append("casa_" + esperando)
	for e: String in Ajustes.familias():
		if tem_da_especie(e) and _obras.todas(Ajustes.familias()[e].trabalho).is_empty():
			quer.append(Ajustes.familias()[e].trabalho)
	if not tem_mesa():
		quer.append("mesa")
	if not tem_banca():
		quer.append("banca")
	if esperando != "" or not estado.is_empty():
		for id in quer:
			_economia.pecas[id] = maxi(1, _economia.pecas.get(id, 0))


## Quem chegaria neste dia, com a amizade de agora. Um de cada vez, na ordem da tabela.
func _quem_chega(quando: int) -> String:
	if esperando != "":
		return ""
	for id in primeiro:
		if not estado.has(id):
			return id if quando > _ultima_chegada else ""
	if quando - _ultima_chegada < ESPERA:
		return ""
	for m in _ajustes.moradores:
		if not estado.has(m.id):
			return m.id if quando >= m.chega.get("dia", 0) and total() >= m.chega.get("amizade", 0) else ""
	return ""


## Quem chega amanha avisa hoje; uma carta para cada nivel novo, com brinde; o convite da festa, dois dias antes.
func _correio() -> void:
	var vem := _quem_chega(dia() + 1)
	if vem != "":
		_escrever(vem, "chegando")
	for id in estado:
		var e := estado[id]
		if e.carta < nivel(id):                 # uma por dia
			e.carta += 1
			var brinde := {_ajustes.morador(id).produz: 1 + e.carta}
			if e.carta >= 3:
				brinde["cupom"] = brinde.get("cupom", 0) + e.carta - 1
			_escrever(id, "nivel_%d" % e.carta, brinde)
	var f := Calendario.festa(dia() + 2)
	if not f.is_empty() and not estado.is_empty():
		_escrever("sapo" if estado.has("sapo") else str(estado.keys()[0]), "festa_" + f.id)


## A mesa da festa ja comeca com um prato de cada amigo de verdade (nivel 3), ate a metade: o resto e com a pessoa. Cresce um pouco a cada ano.
func _abrir_festa() -> void:
	festa = {}
	var f := Calendario.festa(dia())
	if f.is_empty() or estado.is_empty():
		return
	var meta := roundi(int(f.pede.porcoes) * (1.0 + 0.2 * mini(Calendario.ano(dia()) - 1, 4)))
	var trazem := estado.keys().filter(func(id: String) -> bool: return nivel(id) >= 3).size()
	festa = {id = f.id, porcoes = mini(trazem, meta / 2), meta = meta, venceu = false}


func _novos_pedidos() -> Array[String]:
	var r: Array[String] = []
	if not festa.is_empty():
		return r                                # dia de festa ninguem trabalha
	var sorte := _sorte(["pedido"])
	var chance := 0.75 if pedidos.is_empty() else 0.45
	var livres := estado.keys().filter(func(id: String) -> bool: return _pedido_de(id).is_empty() and estado[id].chegou < dia())
	livres.sort_custom(func(a: String, b: String) -> bool:
		return estado[a].pediu < estado[b].pediu if estado[a].pediu != estado[b].pediu else a < b)
	while not livres.is_empty() and pedidos.size() < PEDIDOS and sorte.randf() < chance:
		var id: String = livres.pop_at(sorte.randi() % mini(3, livres.size())) # um dos tres que estao ha mais tempo sem pedir
		var p := _pedidos.de_vizinho(_ajustes.morador(id), dia(), niveis, _recentes, sorte)
		chance = 0.3
		if p.is_empty():
			continue
		p.desde = dia()
		p.dito = false
		p.texto = Falas.escolher(id, {evento = "pede", nivel = nivel(id), estacao = Calendario.estacao(dia()), periodo = "manha", nome = _nome()}, estado[id].visto, sorte).i
		_ouviu(id, p.texto)
		estado[id].pediu = dia()
		pedidos.append(p)
		r.append(id)
		_lembrar(p.item)
	if estado.has("angola") and encomendas.size() < ENCOMENDAS and sorte.randf() < (0.8 if encomendas.is_empty() else 0.4):
		var e := _pedidos.da_cidade(dia(), niveis, _recentes, sorte)
		if not e.is_empty():
			encomendas.append(e)
			_lembrar(e.item)
	return r


func _lembrar(item: String) -> void:
	_recentes.append(item)
	if _recentes.size() > RECENTES:
		_recentes.pop_front()


func _nova_loja() -> void:
	loja.clear()
	if estado.has("quati"):
		loja.assign(Loja.sortear(_ajustes, aparencia.armario if aparencia != null else {}, aparencia != null, niveis, dia(), _sorte(["loja"])))


## Todo dia tem alguem esperando a pessoa. Se nada mais aconteceu, um vizinho vem no portao, as vezes com um presente.
func _nova_visita() -> void:
	visita = {}
	if estado.is_empty():
		return
	var sorte := _sorte(["visita"])
	if not novidades().is_empty() and sorte.randf() > 0.12:
		return
	var quem: Array = estado.keys().filter(func(id: String) -> bool: return not _em_obra(id))
	if quem.is_empty():
		return
	var pesos := PackedFloat32Array(quem.map(func(id: String) -> float: return 1.0 + nivel(id)))
	var id: String = quem[sorte.rand_weighted(pesos)]
	visita = {de = id, item = _ajustes.morador(id).produz if sorte.randf() < 0.6 else "", n = 1, dada = false}


# ------------------------------------------------------------------ depois do ataque
## Chamado pelo Mundo de manha, depois de virar(), com o que o ataque estragou. Cada vizinho faz uma coisa: a noite dificil deixa a vila mais unida.
## {ajudas: [{de, tipo, ...}], agradece: quem vem na porta, pontos: quanto cada um gostou}
## consertar {q}: o Mundo aplica · trouxe {sementes}: ja aplicado · levantar {n}: as cercas que voltam sozinhas; e so para mostrar quem levantou
func depois_do_ataque(estrago: Dictionary) -> Dictionary:
	conferir()
	if estrago.is_empty() or _atacou == dia():
		return {ajudas = [], agradece = "", pontos = 0}
	_atacou = dia()
	var ajudas: Array[Dictionary] = []
	var sorte := _sorte(["ataque"])
	var livres: Array = estado.keys().filter(func(id: String) -> bool: return not tarefas.has(id) and not _em_obra(id))
	for i in range(livres.size() - 1, 0, -1):
		var j := sorte.randi_range(0, i)
		var x: String = livres[i]
		livres[i] = livres[j]
		livres[j] = x
	var agradece: String = "" if livres.is_empty() else livres[0]
	# maquina rachada: um conserto para cada dois vizinhos, alem do que o Tatu ja pegou
	var faltam := _rachadas().filter(func(q: Vector2i) -> bool: return not tarefas.values().has(q))
	for q: Vector2i in faltam.slice(0, estado.size() / 2):
		if livres.is_empty():
			break
		var id: String = livres.pop_back()
		tarefas[id] = q
		ajudas.append({de = id, tipo = &"consertar", q = q})
	# planta comida: trazem semente, ate tres cada um, e mais da metade da roca nunca se perde
	var plantas := int(estrago.get("plantas", 0))
	while plantas > 0 and not livres.is_empty():
		var id: String = livres.pop_back()
		var c := _semente_boa(sorte)
		var n := mini(3, plantas)
		plantas -= n
		_economia.sementes[c] += n
		tarefas[id] = Grade.NADA
		ajudas.append({de = id, tipo = &"trouxe", sementes = {c: n}, terra = 0, feito = true})
	var caidas := int(estrago.get("cercas", 0)) + int(estrago.get("enfeites", 0))
	if caidas > 0 and not livres.is_empty():
		var id: String = livres.pop_back()
		tarefas[id] = Grade.NADA
		ajudas.append({de = id, tipo = &"levantar", n = caidas, feito = true})
	for id in estado:
		_ganhar(id, RODA)
	if agradece != "" and (visita.is_empty() or visita.item == ""):
		visita = {de = agradece, item = _ajustes.morador(agradece).produz, n = 1 if int(estrago.get("maquinas", 0)) + int(estrago.get("plantas", 0)) > 0 else 2, dada = false}
	mudou.emit()
	return {ajudas = ajudas, agradece = agradece, pontos = RODA}


## Um sorteio so deste assunto, neste dia, nesta partida.
func _sorte(assunto: Array) -> RandomNumberGenerator:
	var s := RandomNumberGenerator.new()
	s.seed = hash([_semente, dia()] + assunto)
	return s


# ------------------------------------------------------------------ guardar e voltar
func para_dados() -> Dictionary:
	conferir()
	var t := {}
	for id in tarefas:
		t[id] = [tarefas[id].x, tarefas[id].y]
	var r := {semente = _semente, estado = estado.duplicate(true), esperando = esperando, mesa = mesa.duplicate(), abertas = abertas.duplicate(), banca = banca.duplicate(),
		pedidos = pedidos.duplicate(true), encomendas = encomendas.duplicate(true), cartas = cartas.duplicate(true), loja = loja.duplicate(true),
		festa = festa.duplicate(), album = album.duplicate(true), visita = visita.duplicate(), tarefas = t, ataque_em = ataque_em, quati_vende = quati_vende,
		ultima_chegada = _ultima_chegada, atacou = _atacou, cancao = _cancao, roda = _roda, mapa = _mapa, vendidos = _vendidos, entregues = _entregues, recentes = _recentes.duplicate()}
	if not primeiro.is_empty():
		r.primeiro = primeiro.duplicate()
	return r


## Desconfia de tudo. Partida de antes da vila: comeca do zero, e o primeiro vizinho chega na manha seguinte.
func de_dados(d: Variant) -> void:
	_zerar()
	if not d is Dictionary or d.is_empty():
		return
	_semente = Mundo.numero(d.get("semente"))
	for m in _ajustes.moradores:
		var x: Variant = d.get("estado").get(m.id) if d.get("estado") is Dictionary else null
		if x is Dictionary:
			_vizinho_de_dados(m.id, x)
	var quem := str(d.get("esperando", ""))
	if _ajustes.morador(quem) != null and not estado.has(quem):
		esperando = quem
	for id in _ajustes.itens():
		var i := _ajustes.itens()[id]
		var n := _contar(d.get("mesa"), id)
		if n > 0 and i.porcoes > 0:
			mesa[id] = n
			var a := clampi(_contar(d.get("abertas"), id), 0, i.porcoes - 1)
			if a > 0:
				abertas[id] = a
		n = _contar(d.get("banca"), id)
		if n > 0:
			banca[id] = n
	for x in _lista(d.get("pedidos"), PEDIDOS):
		if estado.has(str(x.get("de"))) and _pede_direito(x) and _pedido_de(str(x.de)).is_empty():
			pedidos.append({de = str(x.de), item = str(x.item), n = Mundo.numero(x.n), prazo = clampi(Mundo.numero(x.get("prazo")), 0, 9), moedas = maxi(0, Mundo.numero(x.get("moedas"))),
				ate = Mundo.numero(x.ate), premio = _itens(x.get("premio")), texto = Mundo.numero(x.get("texto"), -1), desde = Mundo.numero(x.get("desde")), dito = _sim(x.get("dito"))})
	for x in _lista(d.get("encomendas"), ENCOMENDAS):
		if _pede_direito(x):
			encomendas.append({item = str(x.item), n = Mundo.numero(x.n), prazo = clampi(Mundo.numero(x.get("prazo")), 1, 9), moedas = maxi(0, Mundo.numero(x.get("moedas"))), selos = clampi(Mundo.numero(x.get("selos"), 1), 1, 9), ate = Mundo.numero(x.ate), aceita = _sim(x.get("aceita"))})
	if d.get("cartas") is Array:
		cartas.clear()
	for x in _lista(d.get("cartas"), CARTAS):
		if (_ajustes.morador(str(x.get("de"))) != null or str(x.get("de")) == DA_CIDADE) and x.get("qual") is String:
			cartas.append({de = str(x.de), qual = x.qual, dia = Mundo.numero(x.get("dia"), 1), lida = _sim(x.get("lida")), brinde = _itens(x.get("brinde"))})
	for x in _lista(d.get("loja"), LOJA):
		var tipo := str(x.get("tipo"))
		var id := str(x.get("id"))
		if (tipo == "construcao" and _ajustes.construcao(id) != null) or (tipo == "roupa" and _ajustes.roupa(id) != null) or (tipo == "semente" and _ajustes.cultivo(id) != null):
			loja.append({tipo = tipo, id = id, moedas = maxi(1, Mundo.numero(x.get("moedas"))), cupons = maxi(0, Mundo.numero(x.get("cupons"))), resta = clampi(Mundo.numero(x.get("resta")), 0, 9)})
	var f: Variant = d.get("festa")
	if f is Dictionary and not _da_tabela(str(f.get("id"))).is_empty():
		festa = {id = str(f.id), porcoes = maxi(0, Mundo.numero(f.get("porcoes"))), meta = maxi(1, Mundo.numero(f.get("meta"))), venceu = _sim(f.get("venceu"))}
	_album_de_dados(d.get("album"))
	var v: Variant = d.get("visita")
	if v is Dictionary and estado.has(str(v.get("de"))) and (str(v.get("item")) == "" or _ajustes.itens().has(str(v.get("item")))):
		visita = {de = str(v.de), item = str(v.item), n = clampi(Mundo.numero(v.get("n")), 1, 9), dada = _sim(v.get("dada"))}
	if d.get("tarefas") is Dictionary:
		for id: Variant in d.tarefas:
			var q: Variant = d.tarefas[id]
			if estado.has(str(id)) and q is Array and q.size() == 2:
				tarefas[str(id)] = Vector2i(Mundo.numero(q[0], Grade.NADA.x), Mundo.numero(q[1], Grade.NADA.y))
	ataque_em = clampi(Mundo.numero(d.get("ataque_em"), -1), -1, 2)
	quati_vende = not d.get("quati_vende") is bool or d.quati_vende
	_ultima_chegada = Mundo.numero(d.get("ultima_chegada"), -99)
	_atacou = Mundo.numero(d.get("atacou"))
	_cancao = mini(Mundo.numero(d.get("cancao")), dia())
	_roda = Mundo.numero(d.get("roda"))
	_mapa = Mundo.numero(d.get("mapa"))
	_vendidos = clampi(Mundo.numero(d.get("vendidos")), 0, FEIRA)
	_entregues = maxi(0, Mundo.numero(d.get("entregues")))
	if d.get("recentes") is Array:
		_recentes = d.recentes.filter(func(x: Variant) -> bool: return x is String and _ajustes.itens().has(x)).slice(-RECENTES)
	if d.get("primeiro") is Array:
		for x: Variant in d.primeiro:
			if _ajustes.morador(str(x)) != null and not estado.has(str(x)) and str(x) not in primeiro:
				primeiro.append(str(x))


func _vizinho_de_dados(id: String, x: Dictionary) -> void:
	var e := _novo(clampi(Mundo.numero(x.get("chegou"), 1), 1, dia()))
	e.pontos = clampi(Mundo.numero(x.get("pontos")), 0, 999999)
	for k: String in ["falou", "deu", "comeu", "amou", "conheceu"]:
		e[k] = _sim(x.get(k))
	for k: String in ["jejum", "vezes", "pediu"]:
		e[k] = maxi(0, Mundo.numero(x.get(k)))
	if _ajustes.morador(id).especie != "" and Mundo.numero(x.get("familia")) > 1:
		e.familia = mini(Mundo.numero(x.familia), Ajustes.familias()[_ajustes.morador(id).especie].casa.size() + 1)
	var nova: Variant = x.get("nova")
	if nova is Array and nova.size() == 2 and nova[0] in NOVAS and (nova[0] != "cresceu" or e.has("familia")):
		e.nova = [nova[0], clampi(Mundo.numero(nova[1]), dia() - 1, dia())]
	e.disse = Mundo.numero(x.get("disse"), -1)
	niveis[id] = _nivel_de(e.pontos)
	e.carta = clampi(Mundo.numero(x.get("carta")), 0, niveis[id])
	if x.get("visto") is Array:
		for i: Variant in x.visto.slice(-Falas.MEMORIA):
			if i is float or i is int:
				e.visto.append(int(i))
	if x.get("provou") is Dictionary:
		for i: Variant in x.provou:
			if _ajustes.itens().has(str(i)):
				e.provou[str(i)] = true
	estado[id] = e


func _album_de_dados(a: Variant) -> void:
	if not a is Dictionary:
		return
	for pagina: String in CAMPOS:
		if a.get(pagina) is Dictionary:
			for id: Variant in a[pagina]:
				if _cabe_no_album(pagina, str(id)):
					album[pagina][str(id)] = maxi(1, Mundo.numero(a[pagina][id], 1))
	album.historias = maxi(0, Mundo.numero(a.get("historias")))
	album.segredos = mini(album.historias, HISTORIAS) / POR_SEGREDO


func _cabe_no_album(pagina: String, id: String) -> bool:
	match pagina:
		"plantas": return _ajustes.cultivo(id) != null
		"receitas": return _ajustes.itens().has(id) and _ajustes.itens()[id].grupo in ["criacao", "feito"]
		"roupas": return _ajustes.roupa(id) != null
		"enfeites": return _enfeites.any(func(c: Construcao) -> bool: return c.id == id)
		"vizinhos": return _ajustes.morador(id) != null
	return not _da_tabela(id).is_empty()


func _pede_direito(x: Dictionary) -> bool:
	return _ajustes.itens().has(str(x.get("item"))) and Mundo.numero(x.get("n")) in range(1, 100) and Mundo.numero(x.get("ate")) in range(dia(), dia() + 10)


func _itens(v: Variant) -> Dictionary:
	var r := {}
	if v is Dictionary:
		for id in _ajustes.itens():
			var n := _contar(v, id)
			if n > 0:
				r[id] = mini(n, 99)
	return r


static func _lista(v: Variant, maximo: int) -> Array:
	return v.filter(func(x: Variant) -> bool: return x is Dictionary).slice(0, maximo) if v is Array else []


static func _contar(lista: Variant, id: String) -> int:
	return maxi(0, Mundo.numero(lista.get(id))) if lista is Dictionary else 0


static func _sim(v: Variant) -> bool:
	return v is bool and v


## Os numeros do JSON das tabelas vem com virgula.
static func _inteiros(d: Dictionary) -> Dictionary:
	var r := {}
	for k: String in d:
		r[k] = int(d[k])
	return r
