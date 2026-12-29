extends "res://testes/jogo_base.gd"
## As telas em que se vive com os vizinhos: conversa, presente, mesa, banca e caderno. Com toque de verdade, onde o dedo tocaria.

const E := preload("res://testes/vila_estados.gd")

var recados: Array[String] = []


func _vila(quem: Array, nivel := 1, dia := 20) -> Mundo:
	await _abrir()
	E.morar(jogo.mundo, quem, nivel, dia)
	_ouvir_recados()
	return jogo.mundo


func _ouvir_recados() -> void:
	recados.clear()
	for t: Painel in jogo.telas.values():
		t.pediu.connect(func(o: StringName, d: Dictionary) -> void: if o == &"recado": recados.append(d.frase))


func _conversa() -> PainelConversa:
	return jogo.telas[&"conversa"]


func _mesa() -> PainelMesa:
	return jogo.telas[&"mesa"]


func _caderno() -> PainelCaderno:
	return jogo.telas[&"caderno"]


func _esperar(segundos: float) -> void:
	await _quadros(ceili(segundos * 60.0))


## Le com o dedo: um toque termina a frase, outro passa, ate aparecerem as escolhas. Devolve os baloes lidos.
func _ler() -> Array[String]:
	var c := _conversa()
	var lidos: Array[String] = []
	for i in 40:
		if c._festejando != null:
			await _esperar(0.8)
			await _apertar(c._festejando.botao_pronto())
		elif c.escrevendo():
			await _dedo([Vector2(500, 600)])
		elif c._mais.visible:
			lidos.append(c._texto.text)
			await _dedo([Vector2(500, 600)])
		else:
			lidos.append(c._texto.text)
			break
	await _esperar(0.7)
	return lidos


func _conversar(id: String) -> void:
	jogo._abrir_tela(&"conversa", {id = id})
	await _ler()


# ------------------------------------------------------------------ conversa
func teste_o_balao() -> void:
	var m := await _vila(["capivara"])
	var c := _conversa()
	c._fila.clear()
	jogo._abrir_tela(&"conversa", {id = "capivara"})
	await _quadros(4)
	_certo(c.escrevendo() and c.botoes.is_empty(), "comeca escrevendo, sem escolha na tela")
	var antes := c._texto.visible_characters
	await _quadros(20)
	_certo(c._texto.visible_characters > antes, "letra a letra")
	var frase := c._texto.text
	await _dedo([Vector2(500, 600)])
	_certo(not c.escrevendo() and c._texto.visible_characters == -1, "um toque mostra a frase inteira")
	_igual(c._texto.text, frase, "e nao passa para a outra")
	await _ler()
	_certo(c.botoes.has(&"presentear") and c.botoes.has(&"tchau") and c.botoes.has(&"mesa"), "no fim, as escolhas: %s" % [c.botoes.keys()])
	_igual(m.vila.estado["capivara"].pontos, Vila.PONTOS[1] + 1, "a primeira conversa do dia vale 1")
	await _apertar(c.botoes[&"tchau"])
	await _esperar(0.4)
	_certo(not c.visible and jogo.hud._area.visible, "tchau volta para o jogo")
	_igual(jogo._camera_da_tela, false, "e devolve a camera")
	_fechar()


## Quem le e toca sem parar nao escolhe nada sem querer: a escolha recem-nascida espera um instante.
func teste_toque_apressado() -> void:
	await _vila(["capivara"])
	jogo._abrir_tela(&"conversa", {id = "capivara"})
	var c := _conversa()
	c._fila.clear()
	c._dizer("Oi.")
	c._terminar()
	await _quadros(1)
	var b: Button = c.botoes[&"tchau"]
	b.pressed.emit()
	_certo(c.visible and not c._saindo, "o toque colado nao vale")
	await _esperar(PainelConversa.CALMA + 0.1)
	b.pressed.emit()
	b.pressed.emit()                            # dois toques no tchau: fecha uma vez so
	await _esperar(0.4)
	_certo(not c.visible, "depois vale")
	_fechar()


func teste_portao() -> void:
	await _abrir()
	_ouvir_recados()
	var m: Mundo = jogo.mundo
	m.vila.esperando = "capivara"
	await _conversar("capivara")
	var c := _conversa()
	_igual(c.botoes.keys(), [&"lugar", &"tchau"], "no portao so da para escolher o lugar da casa")
	_certo(not c._amizade.visible, "sem coracoes antes de morar")
	await _apertar(c.botoes[&"lugar"])
	await _esperar(0.3)
	_certo(jogo.construir.aberto and not c.visible, "abriu a construcao")
	jogo._fechar_paineis()
	_fechar()


func teste_presente() -> void:
	var m := await _vila(["capivara"])
	var g := m.ajustes.morador("capivara")
	E.dar(m, {g.ama[0]: 2, "girassol": 1})
	await _conversar("capivara")
	var c := _conversa()
	var b: VilaPresente = c.bandejas[&"presente"]
	await _apertar(c.botoes[&"presentear"])
	await _esperar(0.3)
	_certo(b.visible and b.casas.size() == 2, "a bandeja mostra o que se tem")
	await _apertar(b.dar)
	_certo(m.economia.total(g.ama[0]) == 2 and recados.size() == 1, "sem escolher nao da nada, e avisa")
	await _apertar(b.casas[g.ama[0]])
	_igual(b._diz.text, VilaPresente.DIZ[&""], "ainda nao se sabe se gosta")
	await _apertar(b.dar)
	await _esperar(0.3)
	_igual([m.economia.total(g.ama[0]), m.vila.estado["capivara"].deu], [1, true], "deu um")
	_certo(not b.visible, "a bandeja saiu da frente")
	await _ler()
	_certo(m.vila.sabe_o_gosto("capivara", g.ama[0]), "agora se sabe o gosto")
	# de novo no mesmo dia: ele conta que ja ganhou, sem gastar nada
	await _apertar(c.botoes[&"presentear"])
	await _quadros(4)
	_certo(not b.visible and (c.escrevendo() or c._texto.text != ""), "fala em vez de abrir a bandeja")
	await _ler()
	_igual([m.economia.total(g.ama[0]), m.economia.total("girassol")], [1, 1], "nada gasto")
	await _apertar(c.botoes[&"tchau"])
	await _esperar(0.4)
	# o atalho do jogo abre direto na bandeja; no dia seguinte
	m.vila.estado["capivara"].deu = false
	jogo._abrir_tela(&"conversa", {id = "capivara", presente = true})
	await _esperar(0.3)
	_certo(b.visible, "presentear direto")
	await _apertar(b.casas[g.ama[0]])
	_igual(b._diz.text, VilaPresente.DIZ[&"ama"], "o gosto descoberto aparece")
	m.economia.mochila[g.ama[0]] = 0            # sumiu com a tela aberta
	await _apertar(b.dar)
	_certo(not m.vila.estado["capivara"].deu and b.visible, "nao da o que nao tem mais")
	jogo._fechar_paineis()
	E.dar(m, {"girassol": 0})
	jogo._abrir_tela(&"conversa", {id = "capivara", presente = true})
	await _quadros(4)
	_certo(b.casas.is_empty() and b.visible, "mochila vazia: diz isso")
	_fechar()


func teste_pedido() -> void:
	var m := await _vila(["tatu"])
	E.dar(m, {"milho": 2})
	var p := E.pedido(m, "tatu", "milho", 3, 0, 60, {"pao": 1})
	await _conversar("tatu")
	var c := _conversa()
	await _apertar(c.botoes[&"entregar"])
	_igual([m.vila.pedidos.size(), m.economia.total("milho")], [1, 2], "falta um: nao entrega")
	_certo(recados.size() == 1 and "Falta 1" in recados[0], "e diz quanto falta: %s" % [recados])
	E.dar(m, {"milho": 5})
	c._mostrar_escolhas()
	await _esperar(0.7)
	var tinha := m.economia.moedas
	await _apertar(c.botoes[&"entregar"])
	_igual([m.vila.pedidos.size(), m.economia.total("milho"), m.economia.moedas - tinha, m.economia.total("pao")], [0, 2, 60, 1], "entregou, recebeu")
	await _ler()
	_certo(not c.botoes.has(&"entregar"), "o bilhete saiu")
	# venceu com a tela aberta
	p = E.pedido(m, "tatu", "milho", 1, 0)
	c._mostrar_escolhas()
	await _esperar(0.7)
	recados.clear()
	m.relogio.dia += 1
	await _apertar(c.botoes[&"entregar"])
	_igual([m.economia.total("milho"), recados.size()], [2, 1], "vencido nao leva nada, e avisa")
	_fechar()


## Sobe de nivel entregando o presente certo: a festa aparece, espera o toque, e a fala de quem subiu vem depois.
func teste_subir_de_nivel() -> void:
	var m := await _vila(["tamandua"])
	var g := m.ajustes.morador("tamandua")
	m.vila.estado["tamandua"].pontos = Vila.PONTOS[2] - 2
	m.vila.estado["tamandua"].falou = true
	E.dar(m, {g.ama[0]: 1})
	jogo._abrir_tela(&"conversa", {id = "tamandua", presente = true})
	await _esperar(0.3)
	var c := _conversa()
	var b: VilaPresente = c.bandejas[&"presente"]
	await _apertar(b.casas[g.ama[0]])
	await _apertar(b.dar)
	var viu := false
	for i in 30:
		if c._festejando != null:
			viu = true
			await _dedo([Vector2(60, 60)])
			_certo(c._festejando != null, "o toque de quem lia nao pula a festa")
			break
		await _dedo([Vector2(500, 600)])
	_certo(viu and m.vila.nivel("tamandua") == 2, "a festa de nivel apareceu")
	await _ler()
	_certo(c._festejando == null and c.botoes.has(&"tchau"), "e depois as escolhas voltam")
	_fechar()


func teste_o_que_cada_um_oferece() -> void:
	var m := await _vila(E.TODOS)
	var leva := {"capivara": &"mesa", "tatu": &"obra", "angola": &"encomendas", "tamandua": &"obra", "quati": &"loja", "arara": &"roupas", "sapo": &"cancao",
		"preguica": &"obra", "onca": &"obra", "jabuti": &"historia", "lobo": &"mapinha"}
	var c := _conversa()
	for id: String in leva:
		await _conversar(id)
		_certo(c.botoes.has(leva[id]), "%s oferece %s: %s" % [id, leva[id], c.botoes.keys()])
		for b: Button in c.botoes.values():
			_certo(b.size.x >= 96 and b.size.y >= 96, "%s: alvo do dedo pequeno %s" % [id, b.size])
		jogo._fechar_paineis()
	# a obra leva para a construcao, na aba do oficio
	await _conversar("onca")
	await _apertar(c.botoes[&"obra"])
	await _esperar(0.3)
	_certo(jogo.construir.aberto, "Iara abre as defesas")
	jogo._fechar_paineis()
	await _conversar("capivara")
	await _apertar(c.botoes[&"mesa"])
	await _quadros(4)
	_certo(_mesa().visible and not c.visible, "Capitu leva a mesa")
	jogo._fechar_paineis()
	_certo(m.vila.presentes().size() == 12, "ninguem foi embora")
	_fechar()


func teste_cancao_historia_e_mapinha() -> void:
	var m := await _vila(["sapo", "jabuti", "lobo"])
	var c := _conversa()
	for x: Array in [["sapo", "cancao"], ["jabuti", "historia"], ["lobo", "mapinha"]]:
		E.dar(m, {x[1]: 0})
		recados.clear()
		await _conversar(x[0])
		await _apertar(c.botoes[StringName(x[1])])
		_certo(recados.size() == 1 and c.botoes.has(&"tchau"), "sem %s: avisa e fica" % x[1])
		E.dar(m, {x[1]: 2})
		await _apertar(c.botoes[StringName(x[1])])
		_igual(m.economia.total(x[1]), 1, "usou %s" % x[1])
		if x[1] == "historia":
			await _esperar(0.4)
			var livro := c.voo.find_children("*", "VilaLeitura", true, false)
			_certo(c.voo.get_child_count() > 0, "abriu o livro %s" % [livro])
			for f in 3:
				var passa := c.find_children("Passa", "Button", true, false)
				if passa.is_empty():
					break
				await _apertar(passa[0])
				await _esperar(0.3)
			_igual(m.vila.album.historias, 1, "foi para o album")
		await _ler()
		recados.clear()
		await _apertar(c.botoes[StringName(x[1])])
		_igual([m.economia.total(x[1]), recados.size()], [1, 1], "%s: uma por dia, e avisa" % x[1])
		jogo._fechar_paineis()
	_fechar()


func teste_loja_e_feira() -> void:
	var m := await _vila(["quati"], 1, 19)
	m.vila._nova_loja()
	E.dar(m, {"milho": 4, "cupom": 9}, 3)
	await _conversar("quati")
	var c := _conversa()
	_certo(not c.botoes.has(&"feira"), "feira so no sabado")
	await _apertar(c.botoes[&"loja"])
	await _esperar(0.3)
	var l: VilaLoja = c.bandejas[&"loja"]
	_certo(l.botoes.size() == m.vila.loja.size() and l.botoes.size() > 0, "uma etiqueta por oferta")
	await _apertar(l.botoes[0])
	_certo(m.economia.moedas == 3 and "Falta" in recados[-1], "sem moeda nao compra, e diz quanto falta: %s" % [recados])
	E.dar(m, {}, 5000)
	l.encher()
	await _quadros(3)
	var resta: int = m.vila.loja[0].resta
	await _apertar(l.botoes[0])
	_certo(m.economia.moedas < 5000 and m.vila.loja[0].resta == resta - 1, "comprou")
	var vende := m.vila.quati_vende
	await _esperar(0.3)
	await _apertar(l.vende)
	_igual(m.vila.quati_vende, not vende, "liga e desliga a venda da sobra")
	await _apertar(l.painel.find_child("Voltar", true, false))
	await _esperar(0.3)
	_certo(not l.visible and c.botoes.has(&"tchau"), "volta para as escolhas")
	jogo._fechar_paineis()
	# sabado
	m.relogio.dia = 27
	m.vila._vendidos = 0
	await _conversar("quati")
	await _apertar(c.botoes[&"feira"])
	await _esperar(0.3)
	var f: VilaFeira = c.bandejas[&"feira"]
	var tinha := m.economia.moedas
	await _apertar(f.casas["milho"].botao)
	_igual(m.economia.total("milho"), 3, "um toque vende um")
	_certo(m.economia.moedas > tinha, "e paga")
	var onde: Vector2 = f.casas["milho"].botao.get_global_rect().get_center()
	_encostar(onde, true, 0)
	await _esperar(1.5)
	_encostar(onde, false, 0)
	await _quadros(3)
	_igual(m.economia.total("milho"), 0, "segurar vende o resto")
	recados.clear()
	await _apertar(f.casas["milho"].botao)
	_igual(recados.size(), 1, "acabou: avisa")
	_fechar()


func teste_encomendas() -> void:
	var m := await _vila(["angola"])
	E.dar(m, {"trigo": 3, "selo": 0})
	m.vila.encomendas.append({item = "trigo", n = 5, moedas = 90, ate = m.relogio.dia + 3, prazo = 4, selos = 2, aceita = false})
	await _conversar("angola")
	var c := _conversa()
	await _apertar(c.botoes[&"encomendas"])
	await _esperar(0.3)
	var b: VilaEncomendas = c.bandejas[&"encomendas"]
	await _apertar(b.botoes[0])
	_certo(not m.vila.encomendas[0].aceita and "Faltam 2 selos" in recados[-1], "sem selo nao aceita")
	E.dar(m, {"selo": 2})
	b.encher()
	await _quadros(3)
	await _apertar(b.botoes[0])
	_igual([m.vila.encomendas[0].aceita, m.economia.total("selo")], [true, 0], "gastou os selos")
	await _quadros(3)
	await _apertar(b.botoes[0])
	_certo(m.vila.encomendas.size() == 1 and "Faltam 2" in recados[-1], "falta trigo: %s" % [recados])
	E.dar(m, {"trigo": 6})
	b.encher()
	await _quadros(3)
	var tinha := m.economia.moedas
	await _apertar(b.botoes[0])
	_igual([m.vila.encomendas.size(), m.economia.total("trigo"), m.economia.moedas - tinha], [0, 1, 90], "entregou")
	_fechar()


# ------------------------------------------------------------------ mesa e banca
func teste_mesa() -> void:
	var m := await _vila(["capivara", "tatu", "angola"], 1, 6)
	E.dar(m, {"milho": 4, "repolho": 1})
	jogo._abrir_tela(&"mesa", {aba = &"mesa"})
	await _esperar(0.3)
	var t := _mesa()
	_igual(t.lugares.size(), 3, "um lugar para cada vizinho")
	_igual(t._conta.text, "Jantam hoje: 0 de 3", "ninguem janta ainda")
	await _apertar(t.prateleira.casas["milho"])
	await _apertar(t.prateleira.botoes[&"um"])
	_igual([m.vila.mesa.get("milho", 0), t._conta.text], [1, "Jantam hoje: 1 de 3"], "pos um")
	await _apertar(t.prateleira.botoes[&"tirar"])
	_igual([m.vila.mesa.get("milho", 0), m.economia.total("milho")], [0, 4], "tirou")
	await _apertar(t.prateleira.botoes[&"tirar"])
	_igual([recados.size(), m.economia.total("milho")], [1, 4], "tirar do que nao ha: avisa")
	await _apertar(t.prateleira.botoes[&"cinco"])
	_igual([m.vila.mesa.milho, m.economia.total("milho"), t._conta.text], [4, 0, "Hoje todo mundo janta!"], "cinco poe os quatro que tem")
	recados.clear()
	await _apertar(t.prateleira.botoes[&"um"])
	_igual(recados.size(), 1, "acabou o milho: avisa")
	# a previsao e a propria regra: vira o dia e confere
	var vai := PainelMesa.previsao(m)
	await _apertar(t.lugares["tatu"].retrato)
	_certo("Seu Zeca" in recados[-1], "o rosto conta o que ele vai comer: %s" % recados[-1])
	await _apertar(t.lugares["tatu"].produto)
	await _esperar(0.3)
	_certo(t.voo.get_child_count() > 0, "o produto diz para que serve")
	_certo(t.voltar() and t.voo.get_child_count() == 0 and t.visible, "voltar fecha so o de cima")
	m.relogio.virar()
	m.vila.virar(m.semente)
	for id in vai:
		_igual([m.vila.estado[id].comeu, m.vila.banca.get(m.ajustes.morador(id).produz, 0)], [vai[id].comeu, vai[id].rende], "a tela prometeu e aconteceu: %s" % id)
	# de manha, a banca
	await _apertar(t.abas[&"banca"])
	_igual(t.produtos.size(), 3, "a banca mostra o que cada um fez")
	var total := Economia.soma(m.vila.banca)
	await _apertar(t.pegar)
	_certo(total > 0 and m.vila.banca.is_empty() and m.economia.total("ferragem") > 0, "um toque pega tudo")
	await _esperar(1.2)
	_igual(t.voo.get_child_count(), 0, "nada fica voando")
	_igual(t._conta.text, "Nada na banca hoje", "vazia, diz o que fazer")
	await _apertar(t.pegar)
	_igual(t.aba, &"mesa", "e leva de volta para a mesa")
	_fechar()


## Previsao com a vila cheia, mesa pela metade e gostos diferentes: tem que bater com a noite de verdade.
func teste_previsao_igual_a_noite() -> void:
	var m := await _vila(E.TODOS, 2, 20)
	var antes := JSON.stringify(m.vila.para_dados())
	for id in m.ajustes.itens():
		if m.ajustes.itens()[id].porcoes > 0 and m.vila.mesa.size() < 5:
			m.vila.mesa[id] = 1
	antes = JSON.stringify(m.vila.para_dados())
	E.dar(m, {"ferragem": 45, "selo": 90})      # tem de sobra: quem faz deixa menos e ajuda outro
	var vai := PainelMesa.previsao(m)
	_igual(JSON.stringify(m.vila.para_dados()), antes, "prever nao mexe na vila")
	m.vila.banca.clear()
	m.relogio.virar()
	m.vila.virar(m.semente)
	var jantaram := 0
	var ajudou := 0
	for id in vai:
		_igual([m.vila.estado[id].comeu, m.vila.estado[id].amou], [vai[id].comeu, vai[id].amou], id)
		_igual(m.vila.banca.get(m.ajustes.morador(id).produz, 0), vai[id].rende, "o que %s deixa" % id)
		jantaram += 1 if vai[id].comeu else 0
		ajudou += 1 if vai[id].ajudou != "" else 0
	_certo(jantaram > 0 and jantaram < 12, "uns jantam, outros nao: %d" % jantaram)
	_certo(ajudou > 0, "quem tem de sobra ajuda outro")
	_fechar()


func teste_festa() -> void:
	var m := await _vila(["capivara", "tatu"], 1, 28)
	var f := Calendario.festa(28)
	m.vila.festa = {id = f.id, porcoes = 0, meta = int(f.pede.porcoes), venceu = false}
	jogo._abrir_tela(&"mesa", {aba = &"mesa"})
	await _esperar(0.3)
	var t := _mesa()
	_igual(t.aba, &"festa", "no dia da festa, a mesa ja abre na festa")
	await _apertar(t.na_festa.botoes[&"um"])
	_igual([m.vila.festa.porcoes, recados.size()], [0, 1], "nada que sirva: avisa")
	E.dar(m, {"melancia": 30})
	t._mostrar_festa()
	await _quadros(3)
	await _apertar(t.na_festa.botoes[&"um"])
	_certo(m.vila.festa.porcoes > 0 and not m.vila.festa.venceu, "levou uma")
	await _apertar(t.na_festa.botoes[&"tudo"])
	_certo(m.vila.festa.venceu and t._momento != null, "encheu: festa")
	_certo(m.economia.total("melancia") > 0, "so gasta o que cabe")
	await _esperar(1.0)
	await _apertar(t._momento.botao_pronto())
	_certo(t._momento == null and t.voo.get_child_count() == 0, "e fecha")
	_fechar()


# ------------------------------------------------------------------ caderno
func teste_caderno_abas() -> void:
	await _abrir()
	_ouvir_recados()
	E.cheia(jogo.mundo, 2)
	await _apertar(jogo.hud._caderno) if jogo.hud.get("_caderno") is Control else jogo._abrir_tela(&"caderno")
	await _esperar(0.3)
	var c := _caderno()
	_igual([c.visible, c.aba], [true, &"hoje"], "abre em hoje")
	for k: StringName in c.abas:
		await _apertar(c.abas[k])
		_certo(c.paginas[k].visible and c.paginas[k].get_child_count() > 0, "%s tem o que mostrar" % k)
		_igual(c.paginas.values().filter(func(p: Control) -> bool: return p.visible).size(), 1, "uma folha por vez")
		var fora := _saiu_da_folha(c)
		_certo(fora == "", "%s: fora da folha: %s" % [k, fora])
	await _apertar(c.fecha)
	await _esperar(0.4)
	_certo(not c.visible and jogo.hud._area.visible, "fechou")
	_fechar()


## O primeiro botao ou texto que passa da folha e nao esta numa lista que rola.
func _saiu_da_folha(c: PainelCaderno) -> String:
	return _saiu(c.paginas[c.aba], c._folha.get_global_rect().grow(4))


func _saiu(de: Control, folha: Rect2) -> String:
	for x: Control in de.find_children("*", "Control", true, false):
		var p: Node = x.get_parent()
		while p != de and not p is ScrollContainer:
			p = p.get_parent()
		if p == de and (x is Button or x is Label or x is PanelContainer) and x.is_visible_in_tree() and not folha.encloses(x.get_global_rect()) and x.size.y < 190:
			return "%s %s" % [x.get("text") if x is Label else x, x.get_global_rect()]
	return ""


## Com o recorte da camera dos dois lados, nada passa da beirada: as abas, a folha de cada um dos doze, a mesa e as bandejas.
func teste_cabe_com_recorte() -> void:
	await _abrir()
	E.cheia(jogo.mundo, 2)
	var c := _caderno()
	for lado: int in [30, 77]:
		jogo._abrir_tela(&"caderno")
		E.recorte(jogo, lado)
		await _esperar(0.3)
		for k: StringName in c.abas:
			c.trocar(k)
			await _quadros(2)
			_igual(_saiu_da_folha(c), "", "%s com recorte %d" % [k, lado])
			if k == &"hoje":
				for b: Button in (c.paginas[k] as VilaPagHoje).bilhetes.values():
					_certo(b.get_child(0).get_combined_minimum_size().x <= b.size.x - 26.0, "bilhete apertado com recorte %d: %s em %s" % [lado, b.get_child(0).get_combined_minimum_size().x, b.size.x])
			_igual(_saiu(c._cabeca, c._cabeca.get_global_rect().grow(4)), "", "a faixa de cima de %s com recorte %d" % [k, lado])
			_certo(c.fecha.get_global_rect().end.x <= 1600.0 - lado - VilaTela.FOLGA - PainelCaderno.LARGURA + 8.0, "%s empurrou o fechar: %s" % [k, c.fecha.get_global_rect()])
		for id: String in E.TODOS:
			c.trocar(&"vizinhos", id)
			await _quadros(2)
			_igual(_saiu_da_folha(c), "", "a folha de %s com recorte %d" % [id, lado])
		jogo._fechar_paineis()
		for aba: StringName in [&"mesa", &"banca"]:
			jogo._abrir_tela(&"mesa", {aba = aba})
			await _esperar(0.3)
			var t := _mesa()
			_igual(_saiu(t.area, t.area.get_global_rect().grow(4)), "", "%s com recorte %d" % [aba, lado])
			jogo._fechar_paineis()
		for x: Array in [["capivara", &"presente"], ["quati", &"loja"], ["quati", &"feira"], ["angola", &"encomendas"], ["tucano", &"pintar"]]:
			jogo._abrir_tela(&"conversa", {id = x[0]})
			await _ler()
			var v := _conversa()
			_igual(_saiu(v.area, v.area.get_global_rect().grow(4)), "", "conversa com %s, recorte %d" % [x[0], lado])
			v._abrir_bandeja(x[1])
			await _esperar(0.3)
			_igual(_saiu(v.bandejas[x[1]], v.area.get_global_rect().grow(4)), "", "%s com recorte %d" % [x[1], lado])
			jogo._fechar_paineis()
	_fechar()


func teste_caderno_vizinhos() -> void:
	await _abrir()
	_ouvir_recados()
	E.morar(jogo.mundo, ["capivara", "tatu"], 1, 8)
	jogo._abrir_tela(&"caderno", {aba = &"vizinhos"})
	await _esperar(0.3)
	var c := _caderno()
	var p: VilaPagVizinhos = c.paginas[&"vizinhos"]
	_igual(p.casas.size(), 12, "os doze lugares")
	await _apertar(p.casas["angola"])
	_certo(p.aberto == "" and recados.size() == 1, "quem nao chegou so diz quando vem: %s" % [recados])
	await _apertar(p.casas["tatu"])
	_igual(p.aberto, "tatu", "abre a folha dele")
	await _apertar(c._cabeca.get_node(^"Volta"))
	_igual([p.aberto, p.casas.size()], ["", 12], "volta para todos")
	await _apertar(p.casas["capivara"])
	_certo(c.voltar() and c.visible and p.aberto == "", "o voltar do celular volta um passo")
	c.voltar()
	await _esperar(0.4)
	_certo(not c.visible, "e depois fecha")
	_fechar()


func teste_caderno_cartas() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.morar(m, ["capivara"], 1, 8)
	m.vila._escrever("capivara", "nivel_1", {"cupom": 2})
	var brinde: Dictionary = m.vila.cartas[0].brinde.duplicate()
	jogo._abrir_tela(&"caderno", {aba = &"cartas"})
	await _esperar(0.3)
	var c := _caderno()
	var p: VilaPagCartas = c.paginas[&"cartas"]
	_certo(c._novas.visible and p.envelopes.size() == 1, "uma nova")
	await _apertar(p.envelopes[0])
	await _esperar(0.4)
	_certo(m.vila.cartas[0].lida and c.voo.get_child_count() > 0, "abriu")
	for i: String in brinde:
		_igual(m.economia.total(i), int(brinde[i]), "o brinde entrou: %s" % i)
	await _apertar(c.voo.find_child("Passa", true, false))
	await _esperar(1.0)
	_certo(not c._novas.visible and c.voo.get_child_count() == 0, "guardou")
	await _apertar(p.envelopes[0])
	await _esperar(0.4)
	for i: String in brinde:
		_igual(m.economia.total(i), int(brinde[i]), "reler nao da de novo: %s" % i)
	_certo(c.voltar() and c.visible and c.voo.get_child_count() == 0, "voltar fecha a carta")
	_fechar()


func teste_caderno_terras() -> void:
	await _abrir()
	_ouvir_recados()
	var m: Mundo = jogo.mundo
	m.economia.moedas = 1
	jogo._abrir_tela(&"caderno", {aba = &"terras"})
	await _esperar(0.3)
	var c := _caderno()
	var p: VilaPagTerras = c.paginas[&"terras"]
	_igual(p.pedacos.size(), 9, "as nove terras")
	for x: VilaPagTerras.Pedaco in p.pedacos.values():
		_certo(x.size.x >= 96 and x.size.y >= 96, "%s: grande para o dedo: %s" % [x.id, x.size])
	await _apertar(p.pedacos["sul"])
	_igual(p.escolhida, "sul", "escolheu")
	await _apertar(p.reviver)
	_certo(not m.terras.vivas.has("sul") and recados.size() == 1, "cara demais: diz por que nao: %s" % [recados])
	await _apertar(p.pedacos["fazenda"])
	await _apertar(p._lado.get_node(^"Construir"))
	await _esperar(0.3)
	_certo(jogo.construir.aberto and not c.visible, "construir numa terra viva")
	jogo._fechar_paineis()
	jogo._abrir_tela(&"caderno", {aba = &"terras", id = "sul"})
	await _esperar(0.3)
	m.economia.moedas = 99999
	p.escolher("sudeste")
	await _quadros(3)
	await _apertar(p.reviver)
	_certo(not m.terras.vivas.has("sudeste"), "a de canto pede as vizinhas antes")
	p.escolher("sul")
	await _quadros(3)
	await _apertar(p.reviver)
	_certo(m.terras.vivas.has("sul"), "reviveu")
	await _esperar(2.4)
	_certo(p._momento != null, "e a tela comemora")
	await _apertar(p._momento.botao_pronto())
	_certo(p._momento == null, "a comemoracao fecha")
	_certo(not c.visible, "o caderno fecha")
	await _quadros(3)
	_certo(jogo.cenario.festejando(), "a camera vai ver a terra reviver")
	var passos: int = m.relogio.passos
	for i in 900:
		await get_tree().process_frame
		if not jogo.cenario.festejando():
			break
	_certo(jogo.cenario.vivas.has("sul") and m.relogio.passos - passos < 5, "a festa acaba, e o dia nao andou enquanto isso")
	await _quadros(3)
	_certo(jogo.hud._area.visible, "e os controles voltam")
	# com pressa de construir, nao tem festa: a terra ja esta la
	jogo._abrir_tela(&"caderno", {aba = &"terras", id = "norte"})
	await _esperar(0.3)
	for i in m.terras.dados("norte").get("custa", {}):
		if i != "moedas":
			E.dar(m, {i: 99})
	_certo(m.reviver("norte"), "norte: " + m.por_que_nao_reviver("norte"))
	jogo._pediu(&"construir", {})
	_certo(jogo.construir.aberto and jogo.cenario.vivas.has("norte") and jogo._por_festejar.is_empty(), "construir na terra nova, sem esperar")
	_fechar()


func teste_para_que_serve() -> void:
	var aj := Ajustes.new()
	for m in aj.moradores:
		var todos := VilaPecas.usos(aj, m.produz, 999)
		var alguns := VilaPecas.usos(aj, m.produz)
		_certo(not alguns.is_empty(), "%s nao serve para nada" % m.produz)
		_igual(alguns.size(), mini(5, todos.size()), "usos de %s" % m.produz)
		var so_terra := func(l: Array[Dictionary]) -> bool: return l.all(func(x: Dictionary) -> bool: return x.get("tipo", "") == "terra")
		_certo(so_terra.call(todos) or not so_terra.call(alguns), "%s so mostra terra" % m.produz)


func teste_pintar() -> void:
	var m := await _vila(["tucano", "capivara"])
	E.dar(m, {"tinta": 0})
	await _conversar("tucano")
	var c := _conversa()
	await _apertar(c.botoes[&"pintar"])
	await _esperar(0.3)
	var b: VilaPintar = c.bandejas[&"pintar"]
	var q := m.vila.casa_de("capivara")
	await _apertar(b.casas[q])
	await _apertar(b.potes[2])
	_certo(int(m.obras.em(q).get("cor", -1)) != 2 and "tinta" in recados[-1], "sem tinta nao pinta: %s" % [recados])
	E.dar(m, {"tinta": 2})
	b.encher()
	await _quadros(3)
	await _apertar(b.potes[2])
	_igual([int(m.obras.em(q).cor), m.economia.total("tinta")], [2, 1], "pintou a casa escolhida, com uma tinta")
	await _quadros(3)
	await _apertar(b.potes[2])
	_igual(m.economia.total("tinta"), 1, "da mesma cor nao gasta")
	_fechar()


func teste_caderno_ano_e_album() -> void:
	await _abrir()
	_ouvir_recados()
	E.cheia(jogo.mundo, 2)
	jogo._abrir_tela(&"caderno", {aba = &"ano"})
	await _esperar(0.3)
	var c := _caderno()
	var p: VilaPagAno = c.paginas[&"ano"]
	_igual(p.dias.size(), 14, "duas semanas")
	await _apertar(p.dias[13])
	_certo("Luau" in recados[-1], "a festa do dia 14: %s" % [recados])
	await _apertar(c._cabeca.get_node(^"Depois"))
	_igual(p.dias[0].get_meta(&"dia"), 29, "a estacao que vem")
	await _apertar(c._cabeca.get_node(^"Antes"))
	await _apertar(c._cabeca.get_node(^"Antes"))
	_igual(p.dias[0].get_meta(&"dia"), 1, "e a que passou")
	_certo((c._cabeca.get_node(^"Antes") as Button).disabled, "antes do primeiro dia nao ha nada")
	for e in 4:                                 # embaixo, o enfeite que so vende na estacao a mostra
		_igual(p.enfeites.map(func(b: Button) -> String: return b.get_meta(&"id")), jogo.mundo.enfeites_da_estacao(e).map(func(x: Construcao) -> String: return x.id), "enfeites da estacao %d" % e)
		await _apertar(p.enfeites[-1])
		_certo("só %s, por " % Calendario.quando(e) in recados[-1], "e quanto custa: %s" % recados[-1])
		_igual(_saiu_da_folha(c), "", "a folhinha da estacao %d" % e)
		if e < 3:
			await _apertar(c._cabeca.get_node(^"Depois"))
	await _apertar(c.abas[&"album"])
	var a: VilaPagAlbum = c.paginas[&"album"]
	var anda: Dictionary = jogo.mundo.vila.progresso()
	for k: StringName in a.medalhas.keys():
		await _apertar(a.medalhas[k])
		await _quadros(12)                      # a pagina grande chega aos poucos
		_igual(a.figurinhas.size(), int(anda[String(k)][1]), "%s: uma vaga para cada" % k)
	await _apertar(a.medalhas[&"historias"])
	await _apertar(a.figurinhas[0])
	await _esperar(0.3)
	_certo(c.voo.get_child_count() > 0, "reler um caso")
	await _apertar(c.voo.find_child("Passa", true, false))
	recados.clear()
	await _apertar(a.figurinhas[11])
	_igual(recados.size(), 1, "vaga em branco diz como se consegue")
	_fechar()


## As paginas de roupa e de enfeite: colada, ou a sombra com o que falta.
func teste_album_de_roupa_e_enfeite() -> void:
	await _abrir()
	_ouvir_recados()
	var m: Mundo = jogo.mundo
	var c := _caderno()
	var a: VilaPagAlbum = c.paginas[&"album"]
	for como: String in ["vazia", "meio", "cheia"]:
		if como != "vazia":
			E.cheia(m, 1)
			E.ter(m, 2 if como == "meio" else 1)
		jogo._abrir_tela(&"caderno", {aba = &"album"})
		E.recorte(jogo, 100)
		await _esperar(0.3)
		var anda := m.vila.progresso()
		for k: StringName in a.medalhas.keys():
			await _apertar(a.medalhas[k])
			_igual([a.pagina, _saiu_da_folha(c), _saiu(c._cabeca, c._cabeca.get_global_rect().grow(4))], [k, "", ""], "%s, %s" % [k, como])
			for l: Label in c._cabeca.find_children("*", "Label", true, false):
				_certo(l.get_combined_minimum_size().x <= (a.medalhas[k] as Control).size.x - 4.0, "medalha apertada: %s" % l.text)
		_certo(c.fecha.get_global_rect().end.x <= 1600.0 - 100.0 - VilaTela.FOLGA - PainelCaderno.LARGURA + 8.0, "o botao de fechar no lugar")
		for k: StringName in [&"roupas", &"enfeites"]:
			await _apertar(a.medalhas[k])
			await _quadros(15)
			var linhas: Array = m.ajustes.roupas if k == &"roupas" else m.ajustes.construcoes.filter(func(x: Construcao) -> bool: return x.tipo == "enfeite")
			_igual([a.figurinhas.size(), a.figurinhas.filter(func(f: Control) -> bool: return f._tem).size()], [int(anda[String(k)][1]), int(anda[String(k)][0])], "%s, %s" % [k, como])
			_igual(a.figurinhas.size(), linhas.size(), "uma para cada linha da tabela")
			for f: Control in a.figurinhas:     # nada passa da borda da figurinha, e o nome inteiro aparece
				for l: Label in f.find_children("*", "Label", true, false):
					_certo(f.get_global_rect().grow(-6.0).encloses(l.get_global_rect()) and (l.text_overrun_behavior == 0 or l.get_theme_font(&"font").get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size(&"font_size")).x <= l.size.x + 1.0), "nao cabe: %s em %s" % [l.text, f.size])
			# rolar com o dedo por cima das figurinhas nao toca em nenhuma, e a ultima se alcanca
			recados.clear()
			var rola: ScrollContainer = a.get_child(0)
			for i in 12:
				await _dedo([Vector2(700, 600), Vector2(700, 480), Vector2(700, 360), Vector2(700, 200)])
			_igual(recados, [], "rolar nao e tocar")
			await _quadros(40)
			var ultima: Control = a.figurinhas[-1]
			_certo(rola.get_global_rect().grow(6).encloses(ultima.get_global_rect()), "a ultima aparece inteira: %s em %s" % [ultima.get_global_rect(), rola.get_global_rect()])
			await _apertar(ultima)
			_igual(recados.size(), 1, "e responde ao toque")
			var hora := Time.get_ticks_usec()
			c.reencher()
			print("       %s, %s: %.1f ms no primeiro quadro" % [k, como, (Time.get_ticks_usec() - hora) / 1000.0])
			await _quadros(3)
			await _nervoso(a.medalhas[k], 7)    # tocar sem parar na medalha nao junta figurinha
			await _quadros(15)
			_igual([a.get_child_count(), a.figurinhas.size(), a.get_child(0).get_child(0).get_child_count()], [1, linhas.size(), linhas.size()], "%s: uma folha so" % k)
		jogo._fechar_paineis()
		await _quadros(3)
	_fechar()


## O que falta diz de onde vem: quem libera e com quanta amizade, quanto custa, a festa ou a estacao.
func teste_de_onde_vem() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	var linhas: Array = m.ajustes.roupas.filter(func(r: Roupa) -> bool: return not r.comeca) + m.ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo == "enfeite")
	for x: Resource in linhas:
		var frase := VilaPecas.de_onde(m, x)
		var folhas: Array[String] = jogo.hud._em_folhas(frase)
		_certo(frase.begins_with(x.nome + ": ") and frase.ends_with(".") and folhas.size() == 1 and folhas[0].count("\n") <= 2, "nao cabe em tres linhas: %s" % frase)
		if x is Construcao and x.festa != "":
			_certo("Grandão" in frase if x.festa == "grandao" else "dia 14" in frase, frase)
			continue
		_certo(FazendaFolha.milhar(x.preco) + " moedas" in frase, "quanto custa: " + frase)
		for id: String in x.custa:
			_certo(m.quantia(id, int(x.custa[id])) in frase, "e do que: " + frase)
		_igual("amizade %d com" % x.nivel in frase, x.morador != "", "quem libera: " + frase)
		_igual("só n" in frase, x is Construcao and x.estacao >= 0, "a estacao: " + frase)
		if x.morador != "":
			m.vila.niveis[x.morador] = x.nivel
			_certo(not "amizade" in VilaPecas.de_onde(m, x), "ja e amigo: so o preco")
			m.vila.niveis.erase(x.morador)
	_igual(VilaPecas.de_onde(m, m.ajustes.construcao("guarda_sol")), "Guarda-sol: só no verão, por 200 moedas e 5 carretéis de linha.", "a frase inteira")
	# frase comprida fica o tempo de ler, e nao tampa o toque nas medalhas atras dela
	var c := _caderno()
	jogo._abrir_tela(&"caderno", {aba = &"album", id = "roupas"})
	await _quadros(20)
	jogo.hud.recado(VilaPecas.de_onde(m, m.ajustes.roupa("capa_guara")))
	await _quadros(5 * 60)
	_certo(jogo.hud._recado.visible and jogo.hud._recado.modulate.a == 1.0, "cinco segundos depois ainda se le")
	var a: VilaPagAlbum = c.paginas[&"album"]
	_certo(jogo.hud._recado.get_global_rect().intersects((a.medalhas[&"enfeites"] as Control).get_global_rect()), "esta na frente da medalha")
	await _apertar(a.medalhas[&"enfeites"])
	_igual(a.pagina, &"enfeites", "e o toque passa por ele")
	_fechar()


## Toda roupa tem a sua foto: sem ela, o album, a banca do Quati e a carta mostrariam uma mao.
func teste_foto_de_toda_roupa() -> void:
	var a: Ajustes = load("res://dados/ajustes.tres")
	for r in a.roupas:
		_certo(ResourceLoader.exists("res://interface/fotos/%s.png" % r.id), "falta a foto de %s: ferramentas/fotografar.gd com so=%s" % [r.id, r.id])


# ------------------------------------------------------------------ cabe, e nao sobra
## A fala mais comprida de cada vizinho, nas duas larguras de celular e com recorte de camera dos dois lados.
func teste_a_fala_cabe() -> void:
	await _abrir()
	E.morar(jogo.mundo, E.TODOS, 1, 20)
	var c := _conversa()
	for recorte: int in [30, 77]:
		for id: String in E.TODOS:
			jogo._abrir_tela(&"conversa", {id = id})
			E.recorte(jogo, recorte)
			c._fila.clear()
			c._calar()
			await _quadros(2)
			for t in E.baloes(id):
				c._texto.text = t.replace("{nome}", "Maximiliano").replace("{item}", "jarras de suco de melancia").replace("{n}", "12").replace("{moedas}", "1200")
				await _quadros(1) if c._texto.text.length() > 80 else null
				if c._texto.text.length() > 80:
					_certo(c._texto.get_line_count() <= 3 and c._texto.get_visible_line_count() == c._texto.get_line_count() and c._balao.size.y <= 226.0,
						"%s, recorte %d: nao cabe (%d linhas, %s): %s" % [id, recorte, c._texto.get_line_count(), c._balao.size, c._texto.text])
			_certo(c._balao.get_global_rect().end.y <= get_viewport().get_visible_rect().size.y - 40.0, "o balao fica longe da beirada")
	_fechar()


## Cartas e casos: cabem na folha ou rolam, e o botao nunca sai da tela.
func teste_a_carta_cabe() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.morar(m, E.TODOS, 1, 20)
	jogo._abrir_tela(&"caderno", {aba = &"cartas"})
	var c := _caderno()
	var n := 0
	for x: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://dados/falas/cartas.json")):
		m.vila.cartas.clear()
		m.vila._escrever(x.de, x.qual, {"cupom": 5})
		c.reencher()
		(c.paginas[&"cartas"] as VilaPagCartas).abrir_carta(0)
		await _quadros(2)
		var f: VilaLeitura = c.voo.get_child(0).get_child(0)
		_certo(f.size.y <= 640.0 and f._texto.size.y <= f._rola.size.y + 1.0, "%s/%s nao cabe sem rolar: %s em %s" % [x.de, x.qual, f._texto.size.y, f._rola.size.y])
		VilaPecas.esvaziar(c.voo)
		n += 1
	_certo(n > 40, "leu as cartas: %d" % n)
	for parte: String in ["historias", "segredos"]:
		for i in Vila.HISTORIAS if parte == "historias" else 4:
			var caso := Falas.caso(parte, i)
			(c.paginas[&"album"] as VilaPagAlbum)._reler(caso)
			await _quadros(2)
			var f: VilaLeitura = c.voo.get_child(0).get_child(0)
			_certo(f.size.y <= 641.0 and f._texto.size.y <= f._rola.size.y + 1.0, "%s %d nao cabe sem rolar: %s em %s" % [parte, i, f._texto.size.y, f._rola.size.y])
			VilaPecas.esvaziar(c.voo)
	_fechar()


## Abrir e fechar trinta vezes cada tela nao junta no.
func teste_sem_vazar() -> void:
	await _abrir()
	E.cheia(jogo.mundo, 2)
	jogo.oficina.refazer()
	await _quadros(60)                          # as casas saem do andaime antes da primeira contagem
	var tudo := [[&"conversa", {id = "quati"}], [&"conversa", {id = "capivara", presente = true}], [&"mesa", {aba = &"mesa"}], [&"mesa", {aba = &"banca"}],
		[&"caderno", {aba = &"hoje"}], [&"caderno", {aba = &"vizinhos"}], [&"caderno", {aba = &"cartas"}], [&"caderno", {aba = &"terras"}], [&"caderno", {aba = &"ano"}], [&"caderno", {aba = &"album"}]]
	for x: Array in tudo:
		var antes := 0
		for i in 32:
			jogo._abrir_tela(x[0], x[1])
			await _quadros(1)
			if x[0] == &"conversa" and not x[1].has("presente"):
				_conversa()._abrir_bandeja(&"loja")
			jogo._fechar_paineis()
			await _quadros(2)
			if i == 1:
				antes = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
		await _quadros(4)
		var agora := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
		_certo(agora <= antes, "%s %s juntou %d nos" % [x[0], x[1], agora - antes])
	_fechar()


# ------------------------------------------------------------------ a jornada
## Chegou no portao -> casa -> conversa -> presente -> pedido -> mesa -> a banca do dia seguinte.
func teste_jornada() -> void:
	await _abrir()
	_ouvir_recados()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	m.vila.esperando = "capivara"
	await _conversar("capivara")
	var c := _conversa()
	await _apertar(c.botoes[&"lugar"])
	await _esperar(0.3)
	jogo._fechar_paineis()
	E._por(m, "casa_capivara")                  # a tela de construir tem os testes dela
	m.vila.conferir()
	E._por(m, "mesa")
	E._por(m, "banca")
	_certo(m.vila.chegou("capivara") and m.vila.nivel("capivara") == 0, "mora aqui")
	await _conversar("capivara")
	_certo(m.vila.estado["capivara"].conheceu, "se conheceram")
	var g := m.ajustes.morador("capivara")
	E.dar(m, {g.ama[0]: 1, "milho": 9})
	for dia in 12:                              # uns dias de convivencia, tudo pela tela
		if m.vila.nivel("capivara") >= 1:
			break
		E.dar(m, {g.ama[0]: 1})
		await _apertar(c.botoes[&"presentear"])
		await _esperar(0.3)
		var b: VilaPresente = c.bandejas[&"presente"]
		await _apertar(b.casas[g.ama[0]])
		await _apertar(b.dar)
		await _esperar(0.3)
		await _ler()
		jogo._fechar_paineis()
		m.relogio.virar()
		m.vila.virar(m.semente)
		await _conversar("capivara")
	_certo(m.vila.nivel("capivara") >= 1, "o primeiro coracao")
	m.vila.pedidos.clear()
	E.pedido(m, "capivara", "milho", 2, 2, 50)
	c._mostrar_escolhas()
	await _esperar(0.7)
	await _apertar(c.botoes[&"entregar"])
	_certo(m.vila.pedidos.is_empty(), "pedido entregue")
	await _ler()
	await _apertar(c.botoes[&"mesa"])
	await _esperar(0.3)
	var t := _mesa()
	await _apertar(t.prateleira.casas["milho"])
	await _apertar(t.prateleira.botoes[&"um"])
	_igual(t._conta.text, "Hoje todo mundo janta!", "Capitu janta")
	jogo._fechar_paineis()
	m.vila.banca.clear()
	m.relogio.virar()
	m.vila.virar(m.semente)
	jogo._abrir_tela(&"mesa", {aba = &"banca"})
	await _esperar(0.3)
	_certo(t.produtos.has("pao"), "e de manha tem pao na banca")
	await _apertar(t.pegar)
	_certo(m.economia.total("pao") > 0, "comida virou trabalho, que virou pao")
	_fechar()
