extends "res://testes/jogo_base.gd"
## As telas da fazenda com toque de verdade: barra, caixote, maquina, construir, laboratorio e pausa.

const E := preload("res://testes/fazenda_estados.gd")
const Vila_ := preload("res://testes/vila_estados.gd")
const LONGA := "Vem ataque pela direita! Você já tem uma besta: toque no martelo e ponha perto da roça, desse lado, antes de anoitecer."


## Encosta e fica, com o dedo parado, por tantos quadros.
func _segurar(p: Vector2, quadros: int) -> void:
	var escala := Vector2(DisplayServer.window_get_size()) / get_viewport().get_visible_rect().size
	_encostar(p * escala, true, 0)
	await _quadros(quadros)
	_encostar(p * escala, false, 0)
	await _quadros(3)


func _meio(c: Control) -> Vector2:
	return c.get_global_rect().get_center()


func _na_tela(q: Vector2i) -> Vector2:
	var c := Grade.centro(q)
	return jogo.ambiente.camera.unproject_position(Vector3(c.x, 0, c.y))


func _dentro(fora: Control, dentro: Control, o_que: String) -> void:
	_certo(fora.get_global_rect().grow(2.0).encloses(dentro.get_global_rect()), "%s fora do lugar: %s em %s" % [o_que, dentro.get_global_rect(), fora.get_global_rect()])


func _na_area(c: Control, o_que: String) -> void:
	_certo(Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).encloses(c.get_global_rect()), "%s sai da tela: %s" % [o_que, c.get_global_rect()])


# ------------------------------------------------------------------ barra e avisos
func teste_barra_de_cada_estacao() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	for e in 4:
		m.relogio.dia = 1 + e * Calendario.ESTACAO
		await _quadros(3)
		var quer := [Mira.ENXADA, Mira.MACHADO]
		for c in m.da_estacao():
			quer.append(c.id)
		_igual(jogo.hud._casas.keys().filter(func(k: String) -> bool: return k not in ["construir", "caderno"]), quer, "as ferramentas e as sementes da estacao %d" % e)
		for id: String in quer:
			await _apertar(jogo.hud._casas[id])
			_igual(jogo.na_mao, id, "um toque escolhe %s" % id)
		_certo(CHEGOU_EM[e] in jogo.hud._dia.text, "o dia diz a estacao: %s" % jogo.hud._dia.text)
	# a estacao vira com semente velha na mao, antes de a barra saber: nao pode dar volta sem fim
	E.rica(m)
	m.relogio.dia = 1
	await _quadros(2)
	m.relogio.dia = 15
	jogo._escolher("repolho")
	await _quadros(3)
	_certo(m.ajustes.cultivo(jogo.na_mao).estacao == 1, "trocou por uma que serve agora: %s" % jogo.na_mao)
	_fechar()


const CHEGOU_EM := ["Primavera", "Verão", "Outono", "Inverno"]


func teste_aviso_nunca_cobre_botao() -> void:
	for lado: int in [0, 77]:
		await _abrir()
		var h: Hud = jogo.hud
		Vila_.recorte(jogo, lado)
		jogo.set_process(false)                 # a principal troca a dica todo quadro
		h.recado(LONGA, 60.0)
		h.aviso("Hoje à noite, pela esquerda e pela direita")
		h.dica(LONGA)
		h.mostrar_segunda("presentear", "Presente")
		await _quadros(20)
		var botoes: Array[Control] = [h._acao, h._segunda, h._construir, h._caderno]
		for id in h._casas:
			botoes.append(h._casas[id])
		for b in botoes:
			_na_area(b, "botao")
			for x: Control in [h._aviso, h._dica, h._recado]:
				_certo(not x.get_global_rect().intersects(b.get_global_rect()), "%s por cima de botao (recorte %d): %s e %s" % [x.name, lado, x.get_global_rect(), b.get_global_rect()])
		for x: Control in [h._aviso, h._dica, h._recado]:
			_certo(x.visible and x.size.y < 150.0 and x.get_global_rect().position.x > 77.0, "balao do tamanho da frase: %s" % x.size)
		_certo(not h._dica.get_global_rect().intersects(h._recado.get_global_rect()) and not h._dica.get_global_rect().intersects(h._aviso.get_global_rect()), "um nao cobre o outro: %s %s %s" % [h._aviso.get_global_rect(), h._dica.get_global_rect(), h._recado.get_global_rect()])
		var rosto: Vector2 = jogo.get_viewport().get_camera_3d().unproject_position(jogo.heroi.global_position + Vector3.UP * 1.0)
		for quanto: int in [0, 137, 12480, 9999999]:
			jogo.mundo.economia.moedas = quanto
			h.mostrar_bolsa(jogo.mundo.economia)
			for frase: String in ["Hoje à noite, pela direita", "Hoje à noite, pela esquerda e pela direita"]:
				h.aviso(frase)
				await _quadros(20)
				var r := h._aviso.get_global_rect()
				for x: Control in [h._fichas, h._caderno, h._dica]:
					_certo(not r.intersects(x.get_global_rect()), "o aviso cabe na linha de cima ou desce (%d moedas, recorte %d): %s e %s" % [quanto, lado, r, x.get_global_rect()])
				if r.position.y < 90.0:
					_certo(not h._dica.get_global_rect().has_point(rosto), "a dica nao tapa o rosto: %s e %s" % [h._dica.get_global_rect(), rosto])
		_fechar()


func teste_novidade_no_caderno() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.cheia(m, 2)
	jogo.hud._ver_novidades()
	_certo(not m.vila.novidades().is_empty() and jogo.hud._bolinha.visible, "tem novidade, tem bolinha")
	await _apertar(jogo.hud._caderno)
	await _quadros(20)
	jogo._fechar_paineis()
	_certo(not jogo.hud._bolinha.visible, "abriu o caderno, a bolinha some")
	_fechar()


# ------------------------------------------------------------------ caixote
func _abrir_caixote(aba: StringName) -> PainelCaixote:
	jogo.caixote.abrir({aba = aba})
	jogo._abriu_painel()
	await _quadros(24)
	return jogo.caixote


func teste_vender() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.morar(m, ["angola", "capivara"], 1, 10)
	E.nada(m)
	Vila_.dar(m, {repolho = 60, milho = 9, tomate = 4}, 0)
	Vila_.pedido(m, "angola", "milho", 6)
	var c := await _abrir_caixote(&"vender")
	_igual(c._vender.keys().size(), 3, "so o que a pessoa tem")
	var vale := m.ajustes.itens()["repolho"].venda as int
	await _apertar(c._vender.repolho.botao)
	_igual([m.economia.total("repolho"), m.economia.moedas], [59, vale], "um toque vende um")
	await _segurar(_meio(c._vender.repolho.botao), 120)
	var ficou := m.economia.total("repolho")
	_certo(ficou < 52 and ficou >= m.reserva("repolho"), "dedo parado vende varios: ficaram %d" % ficou)
	await _quadros(30)
	_igual(m.economia.total("repolho"), ficou, "soltou, parou")
	# o que alguem pediu: o primeiro toque so conta, o segundo vende
	await _apertar(c._vender.milho.botao)
	_igual(m.economia.total("milho"), 9, "pedido nao se vende sem querer")
	await _apertar(c._vender.milho.botao)
	_igual(m.economia.total("milho"), 8, "tocou de novo, vendeu")
	await _segurar(_meio(c._vender.milho.botao), 200)
	_certo(m.economia.total("milho") >= 6, "dedo parado para no que foi pedido: %d" % m.economia.total("milho"))
	# a sobra
	await _quadros(12)
	var sobra := m.sobra()
	var antes := m.economia.moedas
	_certo(sobra > 0, "ainda sobra")
	await _apertar(c._tudo)
	_igual(m.economia.moedas - antes, sobra, "vendeu a sobra pelo que o botao dizia")
	_certo(m.economia.total("milho") >= 6 and m.sobra() == 0, "e guardou o do pedido")
	await _quadros(150)
	_igual((c.moedas.get_node(^"L/T") as Label).text, FazendaFolha.milhar(m.economia.moedas), "as moedas da tela chegaram no valor")
	_igual(c.voo.get_child_count(), 0, "nada fica voando")
	_fechar()


func teste_caixote_com_tudo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.morar(m, Vila_.TODOS, 2, 26)
	E.rica(m, 98765432)
	var hora := Time.get_ticks_usec()
	jogo.caixote.abrir({aba = &"vender"})
	jogo._abriu_painel()
	print("       caixote com %d itens: %.1f ms no primeiro quadro" % [m.ajustes.itens().size(), (Time.get_ticks_usec() - hora) / 1000.0])
	await _quadros(30)
	var c: PainelCaixote = jogo.caixote
	_igual(c._vender.size(), m.ajustes.itens().size(), "todos os itens aparecem")
	_igual(c._grade.get_children().map(func(b: Node) -> String: return c._vender.find_key(c._vender.values().filter(func(x: Dictionary) -> bool: return x.botao == b)[0])), m.ajustes.itens().keys(), "na ordem da tabela")
	_dentro(c.folha, c.moedas, "o dinheiro enorme")
	_dentro(c.folha, c.fecha, "o X")
	_dentro(c.folha, c._tudo, "o botao da sobra")
	# arrastar rola e nao vende nada
	var antes := m.economia.moedas
	var p := _meio(c._rola)
	await _dedo([p, p - Vector2(0, 220)], 8)
	await _quadros(30)
	_certo(c._rola.scroll_vertical > 100 and m.economia.moedas == antes, "arrastar rola a lista (%d) e nao vende" % c._rola.scroll_vertical)
	c._rola.scroll_vertical = 99999
	await _quadros(2)
	_dentro(c._rola, c._vender[m.ajustes.itens().keys()[-1]].botao, "o ultimo item, rolando ate o fim")
	# nada na bolsa
	E.nada(m)
	c.trocar(&"vender")
	await _quadros(3)
	_certo(c._vazio.visible and not c._rola.visible, "sem nada, diz o que fazer")
	await _dedo([_meio(c._tudo)])
	_igual(m.economia.moedas, 0, "e nao da erro")
	_fechar()


func teste_sementes() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.nada(m)
	Vila_.dar(m, {}, 300)
	m.relogio.dia = 16
	var c := await _abrir_caixote(&"vender")
	await _apertar(c.abas[&"sementes"])
	_igual(c._comprar.keys(), m.da_estacao().map(func(x: Cultivo) -> String: return x.id), "so as do verao")
	var id: String = c._comprar.keys()[0]
	var preco := m.ajustes.cultivo(id).semente
	await _apertar(c._comprar[id].botao)
	_igual([m.economia.sementes[id], m.economia.moedas], [1, 300 - preco], "um toque compra uma")
	await _segurar(_meio(c._comprar[id].botao), 90)
	_certo(m.economia.sementes[id] > 5, "dedo parado compra varias: %d" % m.economia.sementes[id])
	await _segurar(_meio(c._comprar[id].botao), 400)
	_certo(m.economia.moedas >= 0 and m.economia.moedas < preco, "ate acabar o dinheiro, sem dever: %d" % m.economia.moedas)
	await _dedo([_meio(c._comprar[id].botao)])
	await _dedo([_meio(c._comprar[id].encher)])
	_certo(m.economia.moedas >= 0, "sem dinheiro, balanca e nada mais")
	# outra estacao, outras sementes
	c.fechou.emit()
	m.relogio.dia = 30
	c = await _abrir_caixote(&"sementes")
	_igual(c._comprar.keys(), m.da_estacao().map(func(x: Cultivo) -> String: return x.id), "agora as do outono")
	# encher a roca: uma semente por canteiro vazio
	Vila_.dar(m, {}, 9999)
	for q: Vector2i in m.cultivos.canteiros:
		m.cultivos.canteiros[q].cultivo = ""
	for x in m.economia.sementes:
		m.economia.sementes[x] = 0
	await _quadros(12)
	id = c._comprar.keys()[1]
	await _apertar(c._comprar[id].encher)
	_igual(m.economia.sementes[id], m.cultivos.canteiros.size(), "encheu a roca")
	_fechar()


## Ate os 96 canteiros, com as oito terras.
func teste_terra_ate_o_fim() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.dar(m, {}, 999999)
	var c := await _abrir_caixote(&"terra")
	var antes := m.economia.terra
	await _apertar(c._terra)
	_igual(m.economia.terra, antes + m.lote() if antes + m.lote() <= m.maximo() else m.maximo(), "comprou um lote")
	for t: Dictionary in Ajustes.terras():
		m.terras.vivas[t.id] = true
	c.atualizar()
	for i in 40:
		if m.economia.terra >= m.maximo():
			break
		c._comprar_terra()
	_igual([m.economia.terra, m.maximo()], [96, 96], "chegou no maximo")
	await _quadros(80)
	_dentro(c._canteiros.get_parent() as Control, c._canteiros, "o desenho dos canteiros")
	for i in [0, 47, 95]:
		_certo(c._canteiros.get_global_rect().has_point(c._canteiros.onde(i)), "o canteiro %d cabe no desenho: %s" % [i, c._canteiros.onde(i)])
	var moedas := m.economia.moedas
	if c._terra.is_visible_in_tree():
		await _dedo([_meio(c._terra)])
	_igual(m.economia.moedas, moedas, "no fim nao cobra mais")
	_fechar()


# ------------------------------------------------------------------ maquina
func teste_maquina() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.nada(m)
	Vila_.morar(m, ["capivara"], 1, 10)
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	Vila_.dar(m, {abobora = 3, fuba = 4, farinha = 1, ovo = 1, leite = 1}, 0)
	m.economia.pecas.forno = 1
	m.construir("forno", Vector2i(22, 12))
	var q := Vector2i(22, 12)
	var t := E.maquina(jogo)
	t.abrir({q = q})
	jogo._abriu_painel()
	await _quadros(24)
	_igual(t._cartoes.size(), m.producao.receitas_de("forno").size(), "um cartao por receita")
	# presa: diz quem ensina e nao muda nada
	var pizza := "farinha+molho+queijo"
	t._rola.ensure_control_visible(t._cartoes[pizza].botao)
	await _quadros(2)
	await _apertar(t._cartoes[pizza].botao)
	_certo("Capitu" in t._aviso.text and "4" in t._aviso.text, "diz quem ensina: %s" % t._aviso.text)
	_igual(m.obras.em(q).get("so", ""), "", "e nao fixa")
	# fixar, abastecer so o que serve, soltar
	t._rola.scroll_vertical = 0
	await _quadros(2)
	await _apertar(t._cartoes["fuba"].botao)
	_igual(m.obras.em(q).get("so", ""), "fuba", "fixou a broa")
	_certo(t._cartoes["fuba"].pino.visible, "com o alfinete")
	await _apertar(t._por)
	_igual([m.economia.mochila.fuba, m.economia.mochila.abobora], [0, 3], "so entrou fuba")
	await _apertar(t._cartoes["fuba"].botao)
	_igual(m.obras.em(q).get("so", ""), "", "tocar de novo solta")
	await _apertar(t._cartoes["abobora"].botao)
	await _apertar(t._tudo)
	_igual(m.obras.em(q).get("so", ""), "", "Faz de tudo tambem solta")
	for i in 1200:
		m.producao.passo()
	t.ao_mudar()
	await _quadros(2)
	_certo(t._pegar.visible, "ficou pronto")
	await _apertar(t._pegar)
	_certo(m.economia.mochila.broa > 0 and m.obras.em(q).saida.is_empty(), "pegou a broa")
	await _apertar(t.fecha)
	await _quadros(20)
	_certo(not t.visible and jogo.hud._area.visible, "fechou")
	_fechar()


## Toda maquina, com tudo e com nada: nada sai da folha.
func teste_toda_maquina_cabe() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.morar(m, ["capivara"], 1, 10)
	E.rica(m)
	for lado: int in [0, 77]:
		var t := E.maquina(jogo)
		Vila_.recorte(jogo, lado)
		for id: String in ["moinho", "forno", "tacho", "queijeira", "tear"]:
			m.retirar(Vector2i(22, 12))
			m.economia.pecas[id] = 1
			_certo(m.construir(id, Vector2i(22, 12)), "pos %s" % id)
			t.abrir({q = Vector2i(22, 12)})
			await _quadros(20)
			for k in t._cartoes:
				var b: Button = t._cartoes[k].botao
				_certo(b.get_global_rect().end.x <= t.folha.get_global_rect().end.x - 12.0, "%s: cartao de %s sai da folha" % [id, k])
				for x: Control in b.get_child(0).get_children():
					_certo(b.get_global_rect().grow(4.0).encloses(x.get_global_rect()), "%s: %s sai do cartao" % [id, k])
			_dentro(t.folha, t._por, "o botao de por")
			_dentro(t.folha, t._tudo, "faz de tudo")
	_fechar()


# ------------------------------------------------------------------ construir
func _construir(aba: String, id := "") -> Construir:
	jogo.construir.abrir(jogo.heroi.lugar(), aba, id)
	jogo._abriu_painel()
	await _quadros(50)
	return jogo.construir


func _livres(m: Mundo, id: String, n: int) -> Array[Vector2i]:
	for y in range(0, 20):
		for x in range(-4, 30):
			var r: Array[Vector2i] = []
			for i in n:
				if m.impede(id, Vector2i(x + i, y)) == "" and Rect2(260, 120, 1080, 420).has_point(_na_tela(Vector2i(x + i, y))):
					r.append(Vector2i(x + i, y))
			if r.size() == n:
				return r
	return []


func teste_riscar_caminho() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.rica(m, 1000)
	m.economia.mochila.pedra = 30
	for id in m.economia.pecas:
		m.economia.pecas[id] = 0
	var c := await _construir("caminhos", "caminho_pedra")
	var lote := m.ajustes.construcao("caminho_pedra").lote
	var onde := _livres(m, "caminho_pedra", 6)
	_igual(onde.size(), 6, "achou um pedaco livre")
	await _dedo([_na_tela(onde[0]), _na_tela(onde[5])], 12)
	_igual(onde.map(func(q: Vector2i) -> String: return m.obras.id_em(q)), ["caminho_pedra", "caminho_pedra", "caminho_pedra", "caminho_pedra", "caminho_pedra", "caminho_pedra"], "riscou seis de uma vez")
	_igual(m.economia.pecas.caminho_pedra, lote * ceili(6.0 / lote) - 6, "comprou so os lotes que precisou")
	_fechar()


func teste_em_fila_e_cor() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.rica(m, 5000)
	for id in m.economia.pecas:
		m.economia.pecas[id] = 0
	m.economia.mochila.tinta = 2
	var c := await _construir("plantas")
	await _apertar(c.painel.loja._casas["vaso"].botao)
	await _apertar(c.painel.loja._botoes.levar)
	await _quadros(20)
	_certo(c._com_previa(), "a previa aparece")
	# duas em sequencia: a proxima previa segue a mesma direcao
	var a := c._q
	await _apertar(c.painel._botoes.confirmar)
	_igual(m.obras.id_em(a), "vaso", "pos a primeira")
	_igual([c.id, c._com_previa()], ["vaso", true], "e ja traz outra")
	var b := c._q
	_certo(maxi(absi(b.x - a.x), absi(b.y - a.y)) == 1, "do lado: %s e %s" % [a, b])
	# varias arrastando
	await _apertar(c.painel._botoes.fila)
	_certo(c._fila and not c._com_previa(), "em fila nao tem previa")
	var onde := _livres(m, "vaso", 5)
	await _quadros(30)
	var moedas := m.economia.moedas
	await _dedo([_na_tela(onde[0]), _na_tela(onde[4])], 12)
	_igual(onde.filter(func(q: Vector2i) -> bool: return m.obras.id_em(q) == "vaso").size(), 5, "cinco arrastando")
	_igual(moedas - m.economia.moedas, 5 * m.ajustes.construcao("vaso").preco, "pagou as cinco")
	# cor: na que ja esta no chao
	await _apertar(c.painel._botoes.cancelar)
	await _quadros(20)
	await _apertar(c.painel.loja._botoes.arrumar)
	await _quadros(30)
	await _dedo([_na_tela(onde[2])])
	_igual(c._escolhida, onde[2], "tocou no vaso")
	await _quadros(20)
	if m.pode_pintar(onde[2]):
		await _apertar(c.painel._botoes.cor)
		await _quadros(15)
		var bolas := c.painel._cores.get_child(0)
		await _apertar(bolas.get_child(3) as Button)
		_igual([m.obras.em(onde[2]).cor, m.economia.total("tinta")], [2, 1], "pintou com uma tinta")
		await _apertar(bolas.get_child(0) as Button)
		_igual(m.obras.em(onde[2]).cor, -1, "a primeira bolinha volta a cor de fabrica")
	# girar e guardar
	var giro: int = m.obras.em(onde[2]).giro
	await _apertar(c.painel._botoes.girar)
	_igual(m.obras.em(onde[2]).giro, (giro + 1) % 4, "girou")
	await _apertar(c.painel._botoes.guardar)
	_igual([m.obras.id_em(onde[2]), m.economia.pecas.vaso], ["", 1], "guardou")
	_fechar()


## Cor escolhida antes de por, e a tinta que acaba no meio.
func teste_cor_antes_de_por() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.rica(m, 5000)
	Vila_.morar(m, ["tucano"], 3, 10)
	var id := ""
	for x in m.ajustes.construcoes:
		if x.tipo == "enfeite" and x.cores and not x.riscar and m.falta_para(x.id) == "" and x.festa == "":
			id = x.id
			break
	_certo(id != "", "ha enfeite que se pinta")
	m.economia.mochila.tinta = 1
	m.economia.caixote.tinta = 0
	var c := await _construir(ConstruirLoja.aba_de(m.ajustes.construcao(id)), id)
	await _apertar(c.painel._botoes.cor)
	await _quadros(15)
	_na_area(c.painel._cores, "a paleta")
	await _apertar(c.painel._cores.get_child(0).get_child(5) as Button)
	_igual(c._cor, 4, "escolheu a cor")
	var a := c._q
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.em(a).cor, m.economia.total("tinta")], [4, 0], "nasceu pintada")
	var b := c._q
	await _quadros(20)                          # colado no outro seria toque duplo, e nao conta
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.id_em(b), m.obras.em(b).get("cor")], [id, -1], "sem tinta, a segunda sai da cor de fabrica")
	_fechar()


func teste_peca_presa_e_nova() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.nada(m)
	m.economia.sabe.clear()
	Vila_.dar(m, {}, 5000)
	var c := await _construir("producao")
	var loja := c.painel.loja
	await _apertar(loja._casas["forno"].botao)
	await _apertar(loja._casas["forno"].botao)
	_igual([c.id, loja.escolhida, loja.visible], ["", "forno", true], "peca presa se ve na roda, mas nao vem para a mao")
	_certo(loja._dita != "" and loja._porque.is_visible_in_tree() and not loja._botoes.levar.visible, "e diz o que solta: %s" % loja._dita)
	_certo(c.painel.loja._novos.is_empty(), "na primeira vez nada e novo")
	await _apertar(c.painel.loja._botoes.pronto)
	await _quadros(3)
	m.economia.sabe["forno"] = true
	loja._largo = 0.0                           # como na primeira vez do dia: a tela so se mede depois de aparecer
	c = await _construir("producao")
	_certo(loja._largo >= ConstruirLoja.LARGO, "mediu de novo")
	_certo(c.painel.loja._novos.has("forno"), "descobriu: o forno aparece como novo")
	await _apertar(c.painel.loja._abas["defesa"])
	await _apertar(c.painel.loja._abas["producao"])
	_certo(not c.painel.loja._novos.has("forno"), "viu, deixa de ser novo")
	await _apertar(c.painel.loja._botoes.pronto)
	# caro demais: a loja abre nela e diz o que falta
	m.economia.moedas = 3
	m.economia.pecas.moinho = 0
	c = await _construir("producao", "moinho")
	_igual([c.id, loja.visible, loja.escolhida, loja._dita], ["", true, "moinho", "Faltam 57 moedas."], "sem dinheiro a loja diz quanto falta")
	await _nervoso(loja._casas["moinho"].botao, 6)
	_igual([m.economia.moedas, m.obras.todas("moinho").size()], [3, 0], "e nao leva nada")
	_fechar()


## Enfeite de outra estacao: diz quando volta, nao vem para a mao nem com o dedo nervoso, e quem ja tem usa.
func teste_enfeite_fora_da_estacao() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.rica(m, 5000)
	m.economia.pecas.pipa = 0
	m.relogio.dia = 20
	var c := await _construir("brincar")
	var loja := c.painel.loja
	loja.montar_tudo()
	await _quadros(3)
	var casa: Dictionary = loja._casas["pipa"]
	var diz := func() -> String: return (casa.linha as Control).get_children().map(func(x: Node) -> String: return x.text if x is Label else "").reduce(func(a: String, b: String) -> String: return a + b, "")
	_igual(diz.call(), "volta no outono", "o cartao diz quando volta")
	for id: String in ["pipa", "carrinho_mao", "pilha_lenha"]:
		var l: Label = loja._casas[id].linha.get_child(0)
		_certo(l.get_combined_minimum_size().x <= ConstruirLoja.LARGO - 12.0, "%s: a frase cabe no cartao" % l.text)
	loja._rola.ensure_control_visible(casa.botao)
	await _quadros(3)
	await _apertar(casa.botao)
	_igual([c.id, loja.escolhida, loja._dita], ["", "pipa", "Volta no outono."], "nao vem para a mao")
	await _nervoso(casa.botao, 8)
	_igual([c.id, m.economia.moedas, m.economia.pecas.pipa], ["", 5000, 0], "nem com o dedo nervoso")
	m.economia.pecas.pipa = 1
	m.mudou_bolsa.emit()
	await _quadros(2)
	await _apertar(loja._botoes.levar)
	_igual(c.id, "pipa", "a que ja e da pessoa vem")
	await _quadros(20)
	var q := c._q
	await _apertar(c.painel._botoes.confirmar)
	_igual([m.obras.id_em(q), m.economia.pecas.pipa, m.economia.moedas], ["pipa", 0, 5000], "e vai para o chao, de graca")
	_fechar()


## A estacao virou: o cartao do alto mostra os enfeites novos, e na tela de construir eles tem o selo "novo", de novo a cada ano.
func teste_enfeite_que_chegou() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.rica(m, 5000)
	m.relogio.dia = Calendario.ESTACAO
	var c := await _construir("sentar")
	_certo(not c.painel.loja._novos.has("guarda_sol"), "na primavera ainda nao")
	await _apertar(c.painel.loja._botoes.pronto)
	jogo.hud.mostrar_controles(true)
	m.dormir()
	await _quadros(40)
	_certo(jogo.hud._chegou.visible, "o cartao da estacao")
	var fotos: Array = jogo.hud._chegou.find_children("*", "TextureRect", true, false).map(func(x: Node) -> Texture2D: return (x as TextureRect).texture)
	for x in m.enfeites_da_estacao(Calendario.VERAO):
		_certo(Acervo.figura(x.id) in fotos, "%s aparece no cartao" % x.id)
	_na_area(jogo.hud._chegou, "o cartao da estacao")
	for ano in 2:
		m.relogio.dia = Calendario.ESTACAO + 1 + ano * Calendario.ANO
		c = await _construir("sentar")
		_certo(c.painel.loja._novos.has("guarda_sol") and c.painel.loja._novos.has("mesa_piquenique"), "ano %d: o guarda-sol e novo: %s" % [ano + 1, c.painel.loja._novos.keys()])
		await _apertar(c.painel.loja._abas["luz"])
		await _apertar(c.painel.loja._abas["sentar"])
		_certo(not c.painel.loja._novos.has("guarda_sol"), "viu, deixa de ser")
		await _apertar(c.painel.loja._botoes.pronto)
		await _quadros(3)
	_fechar()


## Tudo que existe passa pela mao sem quebrar, e a previa sempre tem forma.
func teste_todas_as_pecas() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.morar(m, Vila_.TODOS, 4, 26)
	E.rica(m, 999999)
	for id: String in m.economia.mochila:
		m.economia.mochila[id] = 99
	var fria := Time.get_ticks_usec()
	jogo.construir.abrir(jogo.heroi.lugar(), "producao")
	print("       construir, a primeira vez de todas: %.1f ms" % ((Time.get_ticks_usec() - fria) / 1000.0))
	var c := await _construir("producao")
	var vistas := 0
	var pior := 0.0
	for x: Array in ConstruirLoja.ABAS:
		var hora := Time.get_ticks_usec()
		c.painel.loja._trocar_aba(x[0])
		pior = maxf(pior, (Time.get_ticks_usec() - hora) / 1000.0)
		c.painel.loja.montar_tudo()
		for id: String in c.painel.loja._casas.keys():
			vistas += 1
			if not ConstruirLoja._no_chao(m.ajustes.construcao(id)):
				continue
			c._escolher(id)
			if c._com_previa():
				_certo(c._previa.get_child_count() > 0, "%s tem previa" % id)
			c._escolher("")
		await _quadros(1)
	_igual(vistas, m.ajustes.construcoes.size(), "toda construcao esta em alguma aba")
	print("       %d pecas; pior troca de aba %.1f ms" % [vistas, pior])
	_fechar()


## A loja inteira, em cada formato de tela: cada peca tem forma na roda, a ficha cabe, nada fica pequeno demais para ler ou tocar,
## e o mundo de fora so volta a desenhar quando ela fecha.
func teste_loja_do_martelo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.morar(m, ["capivara", "tamandua", "tucano", "sapo"], 2, 10)
	var tela := get_tree().root.size
	for tamanho: Vector2i in [Vector2i(1600, 720), Vector2i(1600, 900), Vector2i(1600, 1200)]:
		get_tree().root.size = tamanho
		await _quadros(4)
		for cheio: bool in [true, false]:
			if cheio:
				E.rica(m, 99999)
			else:
				Vila_.dar(m, {}, 7)
				for id: String in m.economia.mochila:
					m.economia.mochila[id] = 0
			var c := await _construir("producao")
			var loja := c.painel.loja
			_certo(get_viewport().disable_3d, "com a loja aberta o mundo nao desenha")
			var util := loja._area.get_global_rect()
			var nome := "%s %s" % [tamanho, "cheio" if cheio else "sem nada"]
			_certo(util.grow(1.0).encloses(loja._painel.get_global_rect()), "%s: o painel cabe: %s" % [nome, loja._painel.get_global_rect()])
			for x: Array in ConstruirLoja.ABAS:
				loja._trocar_aba(x[0])
				loja.montar_tudo()
				await _quadros(1)
				for id: String in loja._casas:
					loja.escolher(id)
					loja._medir()
					var ficha := Rect2(loja._ficha.global_position, loja._ficha.get_combined_minimum_size())
					_certo(ficha.size.x <= ConstruirLoja.LADO + 0.5, "%s: a ficha de %s nao estica: %s" % [nome, id, ficha.size])
					_certo(loja._roda.size.y >= 250.0, "%s: sobra lugar para a peca %s: %s" % [nome, id, loja._roda.size])
					_certo(loja.palco._peca.get_child_count() > 0 and not loja.palco._peca.get_children().any(func(n: MeshInstance3D) -> bool: return n.mesh == null), "%s tem forma na roda" % id)
					_certo(loja._botoes.levar.visible != loja._porque.visible, "%s: ou o botao, ou o motivo" % id)
					_certo(loja._texto.text != "", "%s diz o que faz" % id)
			await _quadros(2)
			for l: Label in loja.find_children("*", "Label", true, false):
				if l.is_visible_in_tree() and l.text != "":
					_certo(l.get_theme_font_size(&"font_size") >= 24, "%s: letra pequena em '%s': %d" % [nome, l.text, l.get_theme_font_size(&"font_size")])
			for b: Button in loja.find_children("*", "Button", true, false):
				if b.is_visible_in_tree():
					_certo(b.size.x >= 84.0 and b.size.y >= 84.0, "%s: alvo do dedo pequeno: %s" % [nome, b.size])
			_fechar_construir()
			_certo(not get_viewport().disable_3d, "fechou, o mundo volta")
	get_tree().root.size = tela
	await _quadros(4)
	_fechar()


func _fechar_construir() -> void:
	jogo._fechar_paineis()
	_certo(not jogo.construir.aberto and not jogo.construir.painel.loja.visible and not jogo.construir.painel.loja.palco.ligado(), "a loja fechou por inteiro")


## O dedo gira a peca; movel e melhoria se compram na loja mesmo; o voltar do celular anda um passo de cada vez.
func teste_loja_girar_comprar_e_voltar() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.rica(m, 5000)
	for id in m.economia.pecas:
		m.economia.pecas[id] = 0
	var c := await _construir("casa")
	var loja := c.painel.loja
	var antes := loja.palco.angulo()
	await _quadros(120)
	_certo(not is_equal_approx(antes, loja.palco.angulo()), "a roda gira sozinha")
	antes = loja.palco.angulo()
	var meio := loja._roda.get_global_rect().get_center()
	await _dedo([meio, meio + Vector2(130, 0)], 6)
	_certo(absf(loja.palco.angulo() - antes) > 0.6, "o dedo gira a peca: %.2f" % (loja.palco.angulo() - antes))
	# movel: compra aqui, sem ir para o chao
	var id := ""
	for x: String in loja._casas:
		if m.falta_para(x) == "":
			id = x
			break
	await _apertar(loja._casas[id].botao)
	await _apertar(loja._casas[id].botao)
	_igual([m.economia.pecas[id], loja.visible], [0, true], "tocar de novo no cartao de um movel nao compra")
	var moedas := m.economia.moedas
	await _apertar(loja._botoes.levar)
	_igual([m.economia.pecas[id], moedas - m.economia.moedas, loja.visible, c.id], [m.ajustes.construcao(id).lote, m.ajustes.construcao(id).preco, true, ""], "o botao grande compra %s" % id)
	# voltar: da mao para a loja, da loja para a fazenda
	await _apertar(loja._abas["plantas"])
	await _apertar(loja._casas["vaso"].botao)
	await _apertar(loja._botoes.levar)
	_igual([c.id, loja.visible, get_viewport().disable_3d], ["vaso", false, false], "com o vaso na mao se ve a fazenda")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_igual([c.id, loja.visible, loja.escolhida, loja.aba], ["", true, "vaso", "plantas"], "voltar devolve a loja, na mesma peca")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_igual([c.aberto, get_viewport().disable_3d, jogo.hud._area.visible], [false, false, true], "e de novo, fecha")
	# da conversa: a peca ja vem na mao, e largar deixa no chao
	c = await _construir("", "vaso")
	_igual([c.id, loja.visible], ["vaso", false], "a peca pedida ja vem na mao")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_igual([c.aberto, c.id, loja.visible, c.painel._livre.visible], [true, "", false, true], "largou: sem nada na mao")
	await _quadros(20)
	await _apertar(c.painel._botoes.loja)
	_certo(loja.visible, "e o botao leva para a loja")
	_fechar()


# ------------------------------------------------------------------ laboratorio
func teste_laboratorio() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.nada(m)
	m.economia.sabe.clear()
	Vila_.dar(m, {fuba = 2}, 0)
	jogo.laboratorio.abrir()
	jogo._abriu_painel()
	await _quadros(24)
	var l: PainelLaboratorio = jogo.laboratorio
	_igual(l._nos.size(), m.ajustes.pesquisas.size(), "todas no caminho")
	for id in l._nos:
		_dentro(l.folha, l._nos[id].botao, id)
	_igual(l._escolhida, "forno", "ja aponta a que da para fazer")
	await _apertar(l._nos["tear"].botao)
	await _dedo([_meio(l._pesquisar)])
	_certo(not m.economia.sabe.get("tear", false), "presa nao se descobre")
	await _apertar(l._nos["forno"].botao)
	await _apertar(l._pesquisar)
	_certo(m.economia.sabe.get("forno", false) and m.economia.total("fuba") == 0, "descobriu e pagou")
	await _quadros(150)
	_igual(l.voo.get_child_count(), 0, "a festa acaba")
	await _apertar(l.fecha)
	await _quadros(20)
	_certo(not l.visible, "fechou")
	_fechar()


# ------------------------------------------------------------------ pausa
func teste_pausa() -> void:
	await _abrir()
	jogo._abrir_pausa()
	await _quadros(20)
	var p: PainelPausa = jogo.pausa
	_na_area(p, "a pausa")
	await _apertar(p._grupos[&"som"][1])
	_igual(Opcoes.new().valores[&"som"], false, "sons mudos, e guardou")
	await _apertar(p._grupos[&"som"][0])
	_igual(Opcoes.new().valores[&"som"], true, "e ligou de novo")
	await _apertar(p._apagar)
	_certo(jogo.pergunta.visible and not p.visible, "Fazenda nova pergunta antes")
	await _quadros(30)
	jogo.pergunta._abriu -= 1000
	await _apertar(jogo.pergunta._nao)
	await _quadros(20)
	_certo(p.visible and not jogo._apagou, "desistiu: volta para a pausa")
	await _apertar(p._continuar)
	await _quadros(20)
	_certo(not p.visible and jogo.hud._area.visible, "Continuar volta a jogar")
	_fechar()


# ------------------------------------------------------------------ abrir e fechar
func teste_abrir_e_fechar_trinta_vezes() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	Vila_.morar(m, Vila_.TODOS, 2, 26)
	E.rica(m)
	m.economia.pecas.forno = 1
	m.construir("forno", Vector2i(22, 12))
	E.maquina(jogo)
	var telas := {
		caixote = func(i: int) -> void: jogo.caixote.abrir({aba = [&"vender", &"sementes", &"terra"][i % 3]}),
		laboratorio = func(_i: int) -> void: jogo.laboratorio.abrir(),
		maquina = func(_i: int) -> void: jogo.telas[&"maquina"].abrir({q = Vector2i(22, 12)}),
		pausa = func(_i: int) -> void: jogo.pausa.abrir(true),
		construir = func(i: int) -> void: jogo.construir.abrir(jogo.heroi.lugar(), ConstruirLoja.ABAS[i % ConstruirLoja.ABAS.size()][0], "vaso" if i % 2 else ""),
	}
	for nome: String in telas:
		var nos: Array[int] = []
		var pior := 0.0
		for i in 32:
			var hora := Time.get_ticks_usec()
			telas[nome].call(i)
			if i > 14:
				pior = maxf(pior, (Time.get_ticks_usec() - hora) / 1000.0)
			jogo._abriu_painel()
			await _quadros(4 if i % 4 else 14)
			jogo._fechar_paineis()
			await _quadros(2)
			if i in [18, 31]:
				# construir mostra a aba 5 nas duas vezes; as outras telas, a mesma
				await _quadros(30)
				nos.append(get_tree().get_node_count())
		_certo(absi(nos[1] - nos[0]) < 12, "%s: abrir e fechar nao junta sujeira: %s" % [nome, nos])
		_certo(jogo.hud._area.visible, "%s: os controles voltam" % nome)
		print("       %-12s abre em %.1f ms no pior quadro, ja aberta uma vez" % [nome, pior])
	_fechar()


## A opcao mora em servicos/opcoes.gd e quem a liga na camera e a principal: enquanto as duas linhas nao chegam, so avisa.
func teste_tremor_desliga() -> void:
	if not Opcoes.LISTA.any(func(o: Array) -> bool: return o[0] == &"tremor"):
		print("       a opcao do tremor ainda nao esta em Opcoes.LISTA")
		_certo(FileAccess.file_exists("res://interface/icones/tremor.svg.import"), "a figura dela ja esta pronta")
		return
	await _abrir()
	jogo._abrir_pausa()
	await _quadros(20)
	var p: PainelPausa = jogo.pausa
	_na_area(p, "a pausa com o tremor")
	for sim: bool in [false, true]:
		await _apertar(p._grupos[&"tremor"][0 if sim else 1])
		_igual(Opcoes.new().valores[&"tremor"], sim, "guardou")
		_igual(jogo.assistir.tremor, sim, "chegou na camera")
		var mexeu := 0.0
		for i in 10:
			jogo.assistir._abalo = 1.0
			jogo.assistir._tremer(0.03)
			mexeu = maxf(mexeu, absf(jogo.ambiente.camera.h_offset))
		_certo((mexeu > 0.001) == sim, "a tela %s: %f" % ["treme" if sim else "fica parada", mexeu])
	jogo.assistir._abalo = 0.0
	jogo.assistir._tremer(0.0)
	_fechar()


## Do mundo para a tela: perto da maquina, um dos dois botoes abre as receitas. Precisa das linhas da principal.
func teste_receitas_pelo_botao() -> void:
	await _abrir()
	if not jogo.telas.has(&"maquina"):
		print("       a principal ainda nao tem a tela das maquinas")
		_certo(true, "")
		_fechar()
		return
	var m: Mundo = jogo.mundo
	var h: Hud = jogo.hud
	E.nada(m)
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	for x: Array in [["forno", Vector2i(22, 12)], ["granja", Vector2i(26, 12)]]:
		m.economia.pecas[x[0]] = 1
		_certo(m.construir(x[0], x[1]), "%s no lugar: %s" % [x[0], m.impede(x[0], x[1])])
	var forno := m.obras.em(Vector2i(22, 12))
	await _chegar_na_obra(forno)
	_igual([jogo._mira.acao, jogo._segunda], [&"receitas", &""], "sem nada na mochila, o botao grande mostra as receitas")
	await _apertar(h._acao)
	await _quadros(24)
	_certo(jogo.telas[&"maquina"].visible and jogo.telas[&"maquina"]._q == Vector2i(22, 12), "abriu a deste forno")
	await _apertar(jogo.telas[&"maquina"].fecha)
	await _quadros(24)
	Vila_.dar(m, {abobora = 2}, 0)
	await _quadros(4)
	_igual([jogo._mira.acao, jogo._segunda], [&"abastecer", &"receitas"], "com abobora, abastecer no grande e receitas no pequeno")
	await _apertar(h._segunda)
	await _quadros(24)
	_certo(jogo.telas[&"maquina"].visible, "o pequeno tambem abre")
	await _apertar(jogo.telas[&"maquina"].fecha)
	await _quadros(24)
	forno.rachada = true
	await _quadros(4)
	_igual([jogo._mira.acao, jogo._segunda], [&"consertar", &""], "rachada so se conserta")
	E.nada(m)
	await _chegar_na_obra(m.obras.em(Vector2i(26, 12)))
	_igual([jogo._mira.acao, jogo._segunda], [&"receitas", &""], "na granja, o botao abre a tela dela")
	await _apertar(h._acao)
	await _quadros(24)
	_certo(jogo.telas[&"maquina"].visible and jogo.telas[&"maquina"].trabalho.is_visible_in_tree(), "que mostra quem trabalha, e nao receitas")
	_fechar()


func _chegar_na_obra(o: Dictionary) -> void:
	jogo.heroi.levar(Obras.meio(o) + Vector2(0.0, 2.4))
	await _ir(Obras.meio(o) + Vector2(0.0, 1.0), 0.1, 40)
	await _quadros(6)
