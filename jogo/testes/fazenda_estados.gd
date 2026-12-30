extends RefCounted
## Monta a fazenda em cada situacao, para os testes das telas e para as fotos. `cena` tambem abre a tela e mexe nela.

const Vila_ := preload("res://testes/vila_estados.gd")


static func recorte(jogo: Node, lado: int) -> void:
	Vila_.recorte(jogo, lado)


## A vila inteira de hoje. O de vila_estados.gd e de quando eram doze.
const TODOS := ["capivara", "tatu", "joao", "galinha", "angola", "vaca", "tamandua", "quati", "ovelha", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo"]


## De tudo um pouco: todos os itens, dinheiro e todas as pesquisas.
static func rica(m: Mundo, moedas := 12480) -> void:
	var k := 0
	for id in m.ajustes.itens():
		m.economia.mochila[id] = [12, 3, 137, 1, 24][k % 5]
		k += 1
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	for c in m.ajustes.cultivos:
		m.economia.sementes[c.id] = 7
	m.economia.moedas = moedas
	m.mudou_bolsa.emit()


static func nada(m: Mundo) -> void:
	for id in m.economia.mochila:
		m.economia.mochila[id] = 0
		m.economia.caixote[id] = 0
	for id in m.economia.sementes:
		m.economia.sementes[id] = 0
	m.economia.moedas = 0
	m.mudou_bolsa.emit()


static func cena(jogo: Node, nome: String) -> void:
	var m: Mundo = jogo.mundo
	var x := nome.split("-")
	match x[0].rstrip("0123456789"):
		"virada":                                   # virada15: a manha do dia 15
			m.relogio.dia = int(x[0].trim_prefix("virada")) - 1
			Vila_.dar(m, {milho = 12}, 246)
			m.economia.sementes.milho = 7 if x.size() > 1 else 0
			m.dormir()
			jogo.hud.recado(jogo._resumo[0], 60.0)
		"hud":
			m.relogio.dia = 5
			if x.size() == 1:
				Vila_.dar(m, {milho = 12, repolho = 3}, 246)
				m.economia.sementes.milho = 7
				Vila_.pedido(m, "angola", "milho", 3)
				m.mudou_bolsa.emit()
			elif x[1] == "vazio":
				nada(m)
			elif x[1] == "cheio":
				rica(m, 12480)
				m.relogio.dia = 28
				jogo._escolher("tomate")
			elif x[1] == "aviso":
				m.semente = 7
				m.relogio.dia = Ataque.dia_do(7, 2)
				jogo._avisar_ataque()
				jogo.guia.feitos.clear()
			elif x[1] == "recado":
				jogo.hud.recado("Está anoitecendo e eles vêm aí. Última chance de reforçar!", 60.0)
				jogo.hud.mostrar_segunda("presentear", "Presente")
				m.relogio.passos = 2500
				jogo._avisou_noite = true
			elif x[1] == "estacao":
				m.relogio.dia = 15
				jogo.hud._virou = true
				jogo.hud._mostrar_estacao()
			elif x[1] == "maquina":             # abastecer no botao grande, receitas no pequeno
				rica(m)
				m.economia.pecas.forno = 1
				m.construir("forno", Vector2i(22, 12))
				jogo.heroi.levar(Obras.meio(m.obras.em(Vector2i(22, 12))) + Vector2(0.0, 1.5))
			elif x[1] == "joao":                 # o rotulo mais comprido do botao grande, com o machado na mao
				Vila_.dar(m, {madeira = 12, pedra = 3}, 246)
				jogo._escolher(Mira.MACHADO)
				jogo.set_process(false)
				jogo.hud.mostrar_acao(x[2] if x.size() > 2 else "joao", {"machado": "Cortar", "picareta": "Quebrar"}.get(x[2] if x.size() > 2 else "", "Pedir ao João"))
		"terras":                                    # terras-<como>[-<terra>]: ver `terras`
			terras(m, x[1])
			jogo._abrir_tela(&"caderno", {aba = &"terras", id = x[2] if x.size() > 2 else ""})
		"familia":                                   # familia-<quem>-<quantos>[-jantou|-obra|-fila|-pobre|-semjoao|-portao|-conversa]
			familia(m, x[1], int(x[2]), x[3] if x.size() > 3 else "")
			if x.size() > 4:
				await _conversar(jogo, x[1] if x[4] == "conversa" else "joao")
				if x[4] == "conversa":
					jogo.telas[&"conversa"]._abrir_bandeja(&"familia")
				else:
					jogo.telas[&"conversa"]._abrir_bandeja(&"servico")
					jogo.telas[&"conversa"]._ver_a_casa(x[1])
			else:
				jogo._abrir_tela(&"caderno", {aba = &"vizinhos", id = x[1] + "/familia"})
		"joao":                                      # joao-escolhas | joao-<como de terras>: a bandeja do servico
			terras(m, x[1] if x[1] != "escolhas" else "fila")
			await _conversar(jogo, "joao")
			if x[1] != "escolhas":
				jogo.telas[&"conversa"]._abrir_bandeja(&"servico")
		"ferro":                                     # a noticia do machado de ferro
			Vila_.morar(m, TODOS, 2, 26)
			await _conversar(jogo, "joao")
			jogo.telas[&"conversa"]._festejar(2)
		"trabalho":                                  # trabalho-<granja|leiteria|fiacao>-<como>: ver `trabalho`
			var q := trabalho(m, x[1], x[2])
			maquina(jogo).abrir({q = q})
			jogo._abriu_painel()
		"mesa", "banca":                             # com os dezesseis; mesa-<quantos> com menos gente
			if x.size() > 1:
				Vila_.morar(m, TODOS.slice(0, int(x[1])), 1, 20)
				Vila_.dar(m, {milho = 8, pao = 3, ovo = 2}, 90)
			else:
				dezesseis(m)
			jogo._abrir_tela(&"mesa", {aba = StringName(x[0])})
			if x[0] == "mesa":
				for id: String in ["pao_de_queijo", "pizza", "torta", "milho"]:
					jogo.telas[&"mesa"]._por(id, 2)
		"conversa":                                  # conversa-<quem>[-<nivel>: a festa da amizade | -cancao], com os dezesseis
			dezesseis(m)
			await _conversar(jogo, x[1])
			if x.size() > 2:
				if x[2] == "cancao":
					jogo.telas[&"conversa"]._usar("cancao")
				else:
					jogo.telas[&"conversa"]._festejar(int(x[2]))
		"pintar":                                    # as dezesseis casas na bandeja do Teo
			dezesseis(m)
			await _conversar(jogo, "tucano")
			jogo.telas[&"conversa"]._abrir_bandeja(&"pintar")
		"serve":                                     # serve-<item>: a ficha de para que serve
			dezesseis(m)
			jogo._abrir_tela(&"mesa", {aba = &"banca"})
			jogo.telas[&"mesa"]._para_que(x[1])
		"album":                                     # album-<pagina>
			dezesseis(m)
			Vila_.ter(m, 2)
			jogo._abrir_tela(&"caderno", {aba = &"album", id = x[1]})
			jogo.telas[&"caderno"].paginas[&"album"]._montar()
		"hoje":                                      # hoje-<como de terras> | hoje-cheio (os dezesseis, com tudo)
			if x[1] == "cheio":
				dezesseis(m)
				m.chamar("sul")
				m.aumentar("galinha")
			else:
				terras(m, x[1])
			jogo._abrir_tela(&"caderno", {aba = &"hoje"})
		"vizinhos":
			terras(m, "fila")
			jogo._abrir_tela(&"caderno", {aba = &"vizinhos", id = x[1] if x.size() > 1 else ""})
		"caixote":
			var aba := StringName(x[1]) if x.size() > 1 else &"vender"
			var como := x[2] if x.size() > 2 else "cheio"
			Vila_.morar(m, TODOS, 2, 26 if como != "comeco" else 3)
			if como == "cheio":
				rica(m)
				Vila_.pedido(m, "angola", "milho", 6)
				Vila_.pedido(m, "capivara", "chips", 2)
				for id: String in ["queijo", "milho", "pizza", "bolo", "uva", "geleia"]:
					for quem: String in TODOS:
						m.vila.estado[quem].provou[id] = 1
				var k := 0
				for y in 6:
					for z in 16:
						k += 1
						if k <= 60:
							m.cultivos.abrir(Vector2i(50 + z, 40 + y))
				m.economia.terra = 72
				for t: Dictionary in Ajustes.terras().slice(0, 5):
					m.terras.vivas[t.id] = true
			elif como == "vazio":
				nada(m)
			jogo.caixote.abrir({aba = aba})
			jogo._abriu_painel()
			if x.size() > 3:
				for i in 30:
					await jogo.get_tree().process_frame
				jogo.caixote._vender_um(1, x[3])
		"construir":                                # construir-aba-como-peca-cor; construir20-aba: no dia 20
			var como := x[2] if x.size() > 2 else "cheio"
			Vila_.morar(m, ["capivara", "tamandua", "tucano", "sapo"], 2, 10 if x[0] == "construir" else int(x[0].trim_prefix("construir")))
			if como == "cheio":
				rica(m)
			elif como == "pouco":
				Vila_.dar(m, {muda = 1, ferragem = 1}, 130)
			var peca := x[3].replace(".", "_") if x.size() > 3 else ""
			jogo.construir.abrir(jogo.heroi.lugar(), x[1], peca if x.size() < 6 else "")
			jogo._abriu_painel()
			if x.size() > 5:                     # construir-aba-como-peca-0-loja: a peca na roda, e nao na mao
				jogo.construir.painel.loja._trocar_aba(x[1], peca)
				if x[5] == "arrumar":
					jogo.construir._ao_chao()
			elif x.size() > 4:
				jogo.construir.painel._abrir_cores()
				jogo.construir._pintar(int(x[4]))
		"guardada":                                 # guardada-<aba do caderno>[-id]: a partida como veio do arquivo (partida=...), sem mexer em nada
			jogo._abrir_tela(&"caderno", {aba = StringName(x[1]), id = "-".join(x.slice(2)).replace("_", "/")})
		"loja":                                     # loja-<peca>: a loja do martelo com os dezesseis na vila
			dezesseis(m)
			jogo.construir.abrir(jogo.heroi.lugar(), "", "")
			jogo._abriu_painel()
			jogo.construir.painel.loja.abrir("", x[1])
		"maquina":                                  # maquina-forno-como[-receita fixa]
			var como := x[2] if x.size() > 2 else "cheio"
			Vila_.morar(m, ["capivara", "tamandua"] if como != "comeco" else ["tamandua"], 2 if como != "longe" else 4, 10)
			if como == "cheio":
				rica(m)
			elif como == "comeco":
				nada(m)
				Vila_.dar(m, {abobora = 1, fuba = 3}, 60)
			m.economia.pecas[x[1]] = 1
			m.construir(x[1], Vector2i(22, 12))
			var o := m.obras.em(Vector2i(22, 12))
			if como == "cheio":
				m.abastecer(o.q)
				for i in 240:
					m.producao.passo()
			if x.size() > 3:
				m.escolher(o.q, x[3])
			maquina(jogo).abrir({q = o.q})
			jogo._abriu_painel()
		"laboratorio":                              # laboratorio-como[-pesquisa][-ja]
			var como := x[1] if x.size() > 1 else "comeco"
			for p in m.ajustes.pesquisas:
				m.economia.sabe.erase(p.id)
			Vila_.morar(m, ["capivara"], 1, 5)
			match como:
				"comeco": Vila_.dar(m, {fuba = 3, milho = 4}, 60)
				"meio":
					for id: String in ["forno", "esteira", "irrigador", "virote"]:
						m.economia.sabe[id] = true
					Vila_.dar(m, {broa = 2, milho = 9, doce = 1, raspa = 5}, 400)
				"tudo": rica(m)
			m.mudou_bolsa.emit()
			if not jogo.laboratorio.pediu.is_connected(jogo._pediu):
				jogo.laboratorio.pediu.connect(jogo._pediu)
			jogo.laboratorio.abrir()
			jogo._abriu_painel()
			if x.size() > 2:
				jogo.laboratorio._escolher(x[2])
			if x.size() > 3:
				for i in 20:
					await jogo.get_tree().process_frame
				jogo.laboratorio._ao_pesquisar()
		"pausa":
			jogo.pausa.abrir(x.size() > 1)
			jogo._abriu_painel()
		"pergunta":
			jogo._abriu_painel()
			if x.size() > 1:
				jogo.pausa.abrir()
				jogo._pensar_em_recomecar()
			else:
				jogo.pergunta.abrir("Ainda tem 14 plantas com sede e um ataque hoje à noite.\nDormir assim mesmo?", "Vou regar", "Dormir")
		"manha":                                    # manha-ruim | manha-boa | manha-obra | manha-catou
			var frase := "Dia 12. 14 plantas cresceram, 6 no ponto de colher, 3 sem água não cresceram.\nApareceram pegadas secas na beirada de baixo da fazenda…"
			if x[1] == "ruim":
				m.vila.tarefas = {"tatu": Vector2i(22, 12), "capivara": Grade.NADA, "tamandua": Grade.NADA, "sapo": Grade.NADA}
				jogo.manha.abrir({plantas = 5, maquinas = 2, itens = 4, cercas = 3, enfeites = 2, cairam = 6, vieram = 14, raspas = 8, ajudas = 3, espantou = 2, levantou = 1, devolveu = 4}, m.ajustes, frase, m)
			else:
				if x[1] == "obra":
					terras(m, "obra")
				jogo.manha.abrir({plantas = 0, maquinas = 0, itens = 0, cercas = 0, cairam = 4, vieram = 4}, m.ajustes, "Dia 5. 8 plantas cresceram.", m,
					[{de = "joao", tipo = &"catou", item = "madeira", n = 4, feito = true}] if x[1] == "catou" else [])
			jogo._abriu_painel()


## O painel das maquinas, posto na principal como as outras telas (a principal ainda nao o tem).
static func maquina(jogo: Node) -> PainelMaquina:
	if not jogo.telas.has(&"maquina"):
		var p := PainelMaquina.new()
		p.montar(jogo.mundo)
		p.fechou.connect(jogo._fechar_paineis)
		p.pediu.connect(jogo._pediu)
		jogo.hud.raiz.add_child(p)
		jogo.telas[&"maquina"] = p
	return jogo.telas[&"maquina"]


## A vila cheia de vila_estados.gd, com os quatro que chegaram na 0.4: os dezesseis.
static func dezesseis(m: Mundo, nivel := 2) -> void:
	Vila_.cheia(m, nivel)
	for id: String in ["joao", "galinha", "vaca", "ovelha"]:
		if not m.vila.estado.has(id):
			Vila_._por(m, "casa_" + id)
		m.vila.estado[id] = Vila._novo(20)
		m.vila.estado[id].merge({conheceu = true, pontos = Vila.PONTOS[nivel], carta = nivel}, true)
		m.vila.niveis[id] = nivel
	m.vila.estado.galinha.familia = 3
	m.vila.banca.merge({tijolo = 3, madeira = 4, pedra = 2}, true)
	m.mudou_bolsa.emit()


static func _conversar(jogo: Node, quem: String) -> void:
	jogo._abrir_tela(&"conversa", {id = quem})
	await Vila_._ler_tudo(jogo.telas[&"conversa"])


## As terras em cada situacao: comeco (sem o Joao), portao, pobre, pronta, obra, fila (tres), cheia (tudo na fila), tudo (todas vivas), noite.
static func terras(m: Mundo, como: String) -> void:
	if como == "comeco":
		Vila_.morar(m, ["capivara"], 1, 3)
		Vila_.dar(m, {}, 90)
		return
	Vila_.morar(m, ["capivara", "tatu"] if como == "portao" else TODOS, 2, 26 if como != "portao" else 6)
	if como == "portao":
		m.vila.esperando = "joao"
		Vila_.dar(m, {madeira = 4}, 300)
		return
	m.vila.estado.vaca.familia = 2
	rica(m, 99999)
	for id: String in ["madeira", "pedra", "tijolo", "muda", "ferragem", "palha", "mapinha"]:
		m.economia.mochila[id] = 999
	match como:
		"pobre":
			nada(m)
			Vila_.dar(m, {madeira = 12, pedra = 2}, 40)
		"obra", "noite":
			m.chamar("sul")
		"fila":
			m.chamar("leste")
			m.aumentar("galinha")
			m.chamar("sul")
		"cheia":
			for id: String in ["sul", "leste", "oeste", "norte"]:
				m.chamar(id)
			for id: String in ["galinha", "vaca", "ovelha"]:
				m.aumentar(id)
		"tudo":
			for t: Dictionary in Ajustes.terras():
				m.terras.vivas[t.id] = true
	if como in ["obra", "fila", "cheia", "noite"]: # um dia e meio de servico, e uma mao da pessoa
		for i in 4000:
			m.empreitada.passo()
		var n := 0
		for k in m.objetos.em("sul" if como in ["obra", "noite"] else "leste"):
			if not m.objetos.lista[k].grande and n < 5:
				n += 1
				while m.objetos.de_pe(k) and m.pode_golpear(k):
					m.golpear(k)
	if como == "noite":
		m.com_ataques = true
		m._vir({dia = m.relogio.dia, semente = 11, qual = 3, lados = [1], farelos = 5, torroes = 2, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0})


static func familia(m: Mundo, quem: String, quantos: int, como := "") -> void:
	Vila_.morar(m, TODOS if como not in ["semjoao", "portao"] else ["capivara", "galinha", "vaca", "ovelha"], 3, 26)
	m.vila.estado[quem].familia = quantos
	m.vila.estado[quem].comeu = como in ["jantou", "obra"] or quantos == 4
	rica(m, 99999)
	for id: String in ["madeira", "pedra", "tijolo"]:
		m.economia.mochila[id] = 99
	match como:
		"pobre": Vila_.dar(m, {madeira = 7, pedra = 99, tijolo = 0}, 120)
		"portao": m.vila.esperando = "joao"
		"obra": m.aumentar(quem)
		"fila":
			m.chamar("sul")
			m.aumentar(quem)
	m.mudou_bolsa.emit()


## O lugar de trabalho: esperando (ninguem ainda), comeco, meio (jantou, com metade do dia), fim, cancao.
static func trabalho(m: Mundo, id: String, como: String) -> Vector2i:
	var e: String = m.ajustes.construcao(id).trabalho
	Vila_.morar(m, TODOS if como != "esperando" else ["capivara"], 2, 26)
	m.economia.pecas[id] = 1
	m.construir(id, Vector2i(22, 12))
	var o := m.obras.em(Vector2i(22, 12))
	if como != "esperando":
		m.vila.estado[e].familia = {"comeco": 1, "meio": 3, "fim": 2, "cancao": 4}[como]
		m.vila.estado[e].comeu = como != "comeco"
		if como == "cancao":
			m.vila._cancao = m.relogio.dia
		m.relogio.passos = 0
		m.producao.por_dia[e] = m.vila.por_dia(e)
		m.producao.repartir()
		for i in {"comeco": 0, "meio": 1500, "fim": 2990, "cancao": 1200}[como]:
			m.passo()
	return o.q
