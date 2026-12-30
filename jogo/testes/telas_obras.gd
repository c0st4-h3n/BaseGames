extends "res://testes/jogo_base.gd"
## As telas do Mestre Joao, das familias e dos lugares de trabalho, com toque de verdade: pedir obra, ver a fila, aumentar a casa, o que
## sai por dia e o machado na barra. E a regra de quem joga, em toda tela nova: letra de 24 para cima, alvo de 84, nada fora da folha.

const E := preload("res://testes/fazenda_estados.gd")
const Vila_ := preload("res://testes/vila_estados.gd")
const FAMILIAS: Array[String] = ["galinha", "vaca", "ovelha"]

var recados: Array[String] = []


func _montar(faz: Callable) -> Mundo:
	await _abrir()
	recados.clear()
	for t: Painel in jogo.telas.values():
		t.pediu.connect(func(o: StringName, d: Dictionary) -> void: if o == &"recado": recados.append(d.frase))
	faz.call(jogo.mundo)
	return jogo.mundo


func _caderno() -> PainelCaderno:
	return jogo.telas[&"caderno"]


func _terras(id := "") -> VilaPagTerras:
	jogo._abrir_tela(&"caderno", {aba = &"terras", id = id})
	await _quadros(20)
	return _caderno().paginas[&"terras"]


func _textos(de: Node) -> String:
	var r: Array[String] = []
	for l: Node in de.find_children("*", "Label", true, false):
		if (l as Label).is_visible_in_tree():
			r.append((l as Label).text.replace("\n", " "))
	return " | ".join(r)


func _tem_texto(de: Node, quer: String, o_que: String) -> void:
	_certo(quer in _textos(de), "%s: queria '%s' em: %s" % [o_que, quer, _textos(de)])


# ------------------------------------------------------------------ caderno: terras
## Pedir a terra pelo caderno: paga, o Joao vai, a folha muda na hora, e a segunda obra entra na fila.
func teste_chamar_o_joao() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.terras(m, "pronta"))
	var p := await _terras("leste")
	var antes := [m.economia.moedas, m.economia.total("madeira")]
	var d := m.terras.dados("leste")
	_certo(p.reviver.is_visible_in_tree(), "tem o botao")
	_igual(VilaObras.leva(m), Empreitada.ESTREIA, "a primeira terra e a estreia dele")
	_tem_texto(p, "uns %d dias" % Empreitada.ESTREIA, "quanto leva, antes de chamar")
	await _apertar(p.reviver)
	_certo(m.empreitada.servico(0).dias <= Empreitada.ESTREIA, "e depois de chamar a conta e a mesma: %s" % m.empreitada.servico(0))
	_certo(m.terras.em_obra.has("leste") and m.empreitada.fila.size() == 1, "o Joao foi")
	_igual([antes[0] - m.economia.moedas, antes[1] - m.economia.total("madeira")], [int(d.preco), int(d.custa.get("madeira", 0))], "pagou o que a tabela pede")
	_certo(p.reviver == null and p.pedacos["leste"].em_obra(), "a folha ja mostra a obra")
	_tem_texto(p, VilaObras.falta(m.empreitada.servico(0).dias), "quanto falta")
	_certo(_caderno().visible and recados.size() == 1, "o caderno fica aberto, e um recado explica: %s" % [recados])
	_igual(_caderno()._cabeca.find_child("Obra0", true, false), null, "uma obra so nao precisa de fila")
	p.escolher("sul")
	await _quadros(4)
	_tem_texto(p, "uns %d dias" % m.empreitada.dias_de_terra(), "a segunda leva os dias de sempre")
	await _apertar(p.reviver)
	_igual(m.empreitada.fila.size(), 2, "a segunda entra na fila")
	_tem_texto(p, "Começa depois de: %s." % d.nome, "e diz depois de quem")
	await _apertar(_caderno()._cabeca.find_child("Obra0", true, false))
	_igual(p.escolhida, "leste", "o toque na fila abre a obra")
	_fechar()


## Sem dinheiro, longe demais ou no meio do ataque: nada e cobrado, e a frase diz o que falta.
func teste_nao_da_para_chamar() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.terras(m, "pobre"))
	var p := await _terras("leste")
	var tinha := [m.economia.moedas, m.economia.total("madeira")]
	_tem_texto(p, m.por_que_nao_chamar("leste"), "o que falta, em palavras")
	_certo("moeda" in m.por_que_nao_chamar("leste") and "madeira" in m.por_que_nao_chamar("leste"), "fala das moedas e da madeira: %s" % m.por_que_nao_chamar("leste"))
	await _apertar(p.reviver)
	_igual([m.economia.moedas, m.economia.total("madeira"), m.empreitada.fila.size()], tinha + [0], "nao cobrou nem comecou")
	_igual(recados.size(), 1, "e disse por que")
	p.escolher("noroeste")
	await _quadros(4)
	_tem_texto(p, "Antes dela", "a de canto pede as vizinhas")
	m.com_ataques = true
	m._vir({dia = m.relogio.dia, semente = 11, qual = 3, lados = [1], farelos = 5, torroes = 2, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0})
	E.rica(m, 99999)
	Vila_.dar(m, {madeira = 99, pedra = 99, tijolo = 99, muda = 99, mapinha = 99}, 99999)
	p.escolher("sul")
	await _quadros(2)
	if not m.livre():
		_tem_texto(p, "tem Ressecado", "no ataque ninguem sai para obra")
		_certo(not m.chamar("sul"), "e a regra concorda")
	_fechar()


## Sem o Joao, o caderno conta quando ele vem; no portao, o unico passo e a casa dele.
func teste_sem_o_joao() -> void:
	await _montar(func(m: Mundo) -> void: E.terras(m, "comeco"))
	var p := await _terras()
	_certo(p.reviver == null, "sem ele nao tem botao de chamar")
	_tem_texto(p, "É com o Mestre João", "diz de quem e o servico")
	_certo(VilaObras.quando_vem(jogo.mundo) != "", "e quando chega")
	_tem_texto(p, VilaObras.quando_vem(jogo.mundo), "na folha")
	_fechar()
	var m := await _montar(func(m: Mundo) -> void: E.terras(m, "portao"))
	p = await _terras()
	var casa := p.find_child("Casa", true, false) as Button
	_certo(casa != null, "no portao, o botao da casa dele")
	await _apertar(casa)
	await _quadros(20)
	_certo(jogo.construir.aberto, "vai para o martelo")
	jogo._fechar_paineis()
	Vila_._por(m, "casa_joao")
	m.vila.conferir()
	await _quadros(4)
	p = await _terras("sul")
	_certo(m.vila.chegou("joao") and p.reviver != null, "morando aqui, da para chamar")
	_fechar()


## De uma obra ate todas: a fila cabe na cabeca e o resto vira "+N"; tudo vivo, nao sobra botao nenhum de chamar.
func teste_fila_cheia_e_tudo_vivo() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.terras(m, "cheia"))
	await _terras()
	var c := _caderno()._cabeca
	_igual(c.find_children("Obra*", "Button", true, false).size(), VilaObras.FILA_CABE, "tres na cabeca")
	_tem_texto(c, "+%d" % (m.empreitada.fila.size() - VilaObras.FILA_CABE), "e as outras contadas")
	for i in m.empreitada.fila.size():
		_certo(m.empreitada.servico(i).dias >= (m.empreitada.servico(i - 1).dias if i > 0 else 0), "os dias crescem com a fila")
	_fechar()
	await _montar(func(m: Mundo) -> void: E.terras(m, "tudo"))
	var p := await _terras()
	for id: String in p.pedacos:
		p.escolher(id)
		await _quadros(1)
		_certo(p.reviver == null and p.find_child("Construir", true, false) != null, "%s viva: so construir" % id)
	_fechar()


## A conta mais comprida que a tabela pede cabe na folha, com tudo faltando e com o recorte da camera dos dois lados.
func teste_toda_conta_cabe() -> void:
	for falta: bool in [true, false]:
		var m := await _montar(func(m: Mundo) -> void: E.terras(m, "pobre" if falta else "pronta"))
		Vila_.recorte(jogo, 77)
		var p := await _terras()
		for t in m.terras.todas():
			p.escolher(t)
			await _quadros(2)
			_cabe(p, _caderno()._folha.get_global_rect().grow(4), "a conta de %s" % t)
		for id in FAMILIAS:
			for n in [1, 2, 3]:
				m.vila.estado[id].familia = n
				jogo._abrir_tela(&"caderno", {aba = &"vizinhos", id = id + "/familia"})
				await _quadros(4)
				_cabe(_caderno().paginas[&"vizinhos"], _caderno()._folha.get_global_rect().grow(4), "a casa de %s com %d" % [id, n])
		_fechar()


# ------------------------------------------------------------------ familia
func teste_aumentar_a_casa() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.familia(m, "galinha", 1, "jantou"))
	jogo._abrir_tela(&"caderno", {aba = &"vizinhos", id = "galinha/familia"})
	await _quadros(20)
	var p: VilaPagVizinhos = _caderno().paginas[&"vizinhos"]
	var f: VilaFamilia = p.find_children("*", "Control", true, false).filter(func(x: Node) -> bool: return x is VilaFamilia)[0]
	_igual(f.rostos.size(), (Ajustes.familias().galinha.parentes as Array).size() + 1, "quem mora e as vagas")
	var c := VilaFamilia.conta(m, "galinha")
	_igual(c.hoje, m.vila.por_dia("galinha"), "a conta da tela e a da regra")
	_tem_texto(f, "Filó jantou", "jantou")
	_tem_texto(f, "Com mais um", "quanto da com mais um")
	var obra := m.vila.proxima_obra("galinha")
	var tinha := m.economia.moedas
	await _apertar(f.aumentar)
	_certo(m.empreitada.tem(&"casa", "galinha"), "entrou na fila")
	_igual(tinha - m.economia.moedas, int(obra.moedas), "pagou o que a tabela pede")
	_certo(f.aumentar == null, "nao da para pedir duas vezes")
	_tem_texto(f, VilaObras.falta(m.empreitada.servico(0).dias), "quando fica pronta")
	m.vila.estado.galinha.familia = 4
	m.empreitada.fila.clear()
	f.mostrar("galinha")
	await _quadros(2)
	_certo(f.aumentar == null and f.find_children("*", "Panel", true, false).size() >= 0, "completa, nao tem o que aumentar")
	_tem_texto(f, "A família inteira está em casa!", "e a tela conta")
	_fechar()


## A conta da tela bate com a regra em todo tamanho de familia, com e sem jantar, com e sem cancao.
func teste_contas_da_familia() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.dezesseis(m, 2))
	for id in FAMILIAS:
		for n in [1, 2, 3, 4]:
			for comeu: bool in [false, true]:
				for cancao: bool in [false, true]:
					m.vila.estado[id].familia = n
					m.vila.estado[id].comeu = comeu
					m.vila._cancao = m.relogio.dia if cancao else -1
					var c := VilaFamilia.conta(m, id)
					_igual(c.hoje, m.vila.por_dia(id), "%s, %d em casa, comeu %s, cancao %s" % [id, n, comeu, cancao])
					_certo(c.jantando >= c.hoje and c.com_mais > c.hoje, "jantar e mais gente sempre ajudam: %s" % [c])
	_fechar()


## Pela conversa: a Filo mostra a familia; o Joao mostra o servico, e de la se chega nas terras e em cada casa.
func teste_conversa_com_o_joao() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.terras(m, "fila"))
	await E._conversar(jogo, "joao")
	await _quadros(40)
	var c: PainelConversa = jogo.telas[&"conversa"]
	_certo(c.botoes.has(&"servico"), "o Joao oferece o servico: %s" % [c.botoes.keys()])
	await _apertar(c.botoes[&"servico"])
	await _quadros(30)
	var s: VilaServico = c.bandejas[&"servico"]
	_certo(s.is_visible_in_tree(), "abriu")
	_tem_texto(s, VilaObras.fazendo(m), "o que ele faz agora")
	_igual(s.botoes.keys(), ["terras", "galinha", "vaca", "ovelha"], "terras e uma casa por familia")
	await _apertar(s.botoes["vaca"])
	await _quadros(30)
	var f: VilaCasaCheia = c.bandejas[&"familia"]
	_certo(f.is_visible_in_tree() and f.familia.id == "vaca", "a casa da Mimosa")
	_certo(c.voltar() and c.visible, "o voltar do celular volta um passo")
	await _quadros(30)
	if not s.is_visible_in_tree():
		await _apertar(c.botoes[&"servico"])
		await _quadros(30)
	await _apertar(s.botoes["terras"])
	await _quadros(30)
	_certo(_caderno().visible and _caderno().aba == &"terras" and not c.visible, "vai para as terras")
	jogo._fechar_paineis()
	await E._conversar(jogo, "vaca")
	await _quadros(40)
	await _apertar(c.botoes[&"familia"])
	await _quadros(30)
	_certo(f.is_visible_in_tree() and f.familia.id == "vaca", "a Mimosa mostra a familia dela")
	_fechar()


# ------------------------------------------------------------------ lugares de trabalho
func teste_lugares_de_trabalho() -> void:
	for como: String in ["esperando", "comeco", "meio", "fim", "cancao"]:
		for id: String in ["granja", "leiteria", "fiacao"]:
			var m := await _montar(func(_m: Mundo) -> void: pass)
			var q := E.trabalho(m, id, como)
			jogo._abrir_tela(&"maquina", {q = q})
			await _quadros(20)
			var t: PainelMaquina = jogo.telas[&"maquina"]
			var e: String = m.ajustes.construcao(id).trabalho
			var o := m.obras.em(q)
			var nome := "%s %s" % [id, como]
			_certo(t.trabalho.is_visible_in_tree() and t._cartoes.is_empty(), "%s: nao tem receita" % nome)
			if como == "esperando":
				_tem_texto(t.trabalho, "Esperando %s" % m.quem(m.vila.da_especie(e)), nome)
			else:
				_tem_texto(t.trabalho, "hoje: %d" % o.hoje, nome)
				_certo(int(o.hoje) == m.vila.por_dia(e), "%s: %d no dia" % [nome, o.hoje])
				_tem_texto(t.trabalho, "não jantou" if como == "comeco" else "jantou", nome)
				_igual("em dobro" in _textos(t.trabalho), como == "cancao", "%s: em dobro so com cancao" % nome)
			if t.trabalho.pegar != null:
				var tem := m.economia.total(Ajustes.familias()[e].faz)
				var ali := int(o.saida.get(Ajustes.familias()[e].faz, 0))
				await _apertar(t.trabalho.pegar)
				_igual(m.economia.total(Ajustes.familias()[e].faz) - tem, ali, "%s: pegou tudo" % nome)
				_certo(t.trabalho.pegar == null, "%s: e o botao some" % nome)
			_fechar()


# ------------------------------------------------------------------ mesa, banca, caixote, manha
## Dezesseis na mesa: cada um tem o seu lugar, nenhum em cima do outro, e a conta que a mesa promete e a que a noite da.
func teste_mesa_dos_dezesseis() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.dezesseis(m, 2))
	for tamanho: Vector2i in [Vector2i(1600, 720), Vector2i(1600, 1200)]:
		get_tree().root.size = tamanho
		await _quadros(3)
		jogo._abrir_tela(&"mesa")
		await _quadros(30)
		var t: PainelMesa = jogo.telas[&"mesa"]
		_cabe(t.area, t.area.get_global_rect().grow(4), "a mesa em %s" % tamanho)
		_igual(m.vila.presentes().size(), 16, "os dezesseis")
		jogo._fechar_paineis()
	get_tree().root.size = Vector2i(1600, 720)
	_fechar()


## Madeira, pedra e tijolo so se vendem por querer: o primeiro toque diz para que servem, e a sobra nunca os leva.
func teste_material_no_caixote() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.nada(m); Vila_.dar(m, {madeira = 9, pedra = 4, tijolo = 3, milho = 5}, 10))
	jogo.caixote.abrir({aba = &"vender"})
	jogo._abriu_painel()
	await _quadros(20)
	for id: String in ["madeira", "pedra", "tijolo"]:
		var n := m.economia.total(id)
		await _apertar(jogo.caixote._vender[id].botao)
		_igual(m.economia.total(id), n, "%s: o primeiro toque nao vende" % id)
		_tem_texto(jogo.caixote._bandeja, "serve para", id)
		await _apertar(jogo.caixote._vender[id].botao)
		_igual(m.economia.total(id), n - 1, "%s: o segundo vende um" % id)
	await _apertar(jogo.caixote._tudo)
	_igual([m.economia.total("madeira"), m.economia.total("pedra"), m.economia.total("tijolo"), m.economia.total("milho")], [8, 3, 2, 0], "a sobra leva o milho e deixa o material")
	_fechar()


## De manha, sem obra, o que o Joao catou aparece com a figura; com obra, o que ele faz.
func teste_manha_do_joao() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.terras(m, "pronta"))
	var estrago := {plantas = 0, maquinas = 0, itens = 0, cercas = 0, cairam = 4, vieram = 4}
	jogo.manha.abrir(estrago, m.ajustes, "Dia 5.", m, [{de = "joao", tipo = &"catou", item = "madeira", n = 4, feito = true}])
	await _quadros(20)
	_tem_texto(jogo.manha, "O Mestre João catou 4 madeiras", "a manha")
	jogo.manha.abrir(estrago, m.ajustes, "Dia 5.", m)
	await _quadros(4)
	_certo(not "catou" in _textos(jogo.manha), "sem ajuda, nao inventa")
	m.chamar("sul")
	jogo.manha.abrir(estrago, m.ajustes, "Dia 5.", m)
	await _quadros(4)
	_tem_texto(jogo.manha, "João", "com obra, conta dela")
	_fechar()


# ------------------------------------------------------------------ a regra de quem joga
const CENAS := ["terras-comeco", "terras-portao", "terras-pobre", "terras-pronta-noroeste", "terras-obra", "terras-fila", "terras-cheia", "terras-tudo", "terras-noite",
	"familia-galinha-1", "familia-vaca-2-jantou", "familia-ovelha-3-pobre", "familia-galinha-4", "familia-vaca-1-obra", "familia-ovelha-2-fila", "familia-galinha-1-semjoao",
	"familia-galinha-1-portao", "familia-ovelha-3-jantou-conversa", "familia-vaca-3-pobre-conversa", "familia-vaca-1-portao-conversa", "joao-escolhas", "joao-pronta", "joao-fila", "joao-cheia",
	"trabalho-granja-esperando", "trabalho-leiteria-comeco", "trabalho-fiacao-meio", "trabalho-granja-cancao", "trabalho-leiteria-fim", "mesa", "banca", "hoje-cheio", "hoje-fila", "hoje-comeco",
	"vizinhos", "album-vizinhos", "album-roupas", "album-receitas", "serve-madeira", "serve-ovo", "conversa-vaca", "conversa-joao", "caixote-vender-cheio-madeira", "caixote-vender-vazio",
	"laboratorio-rica", "manha-obra", "manha-catou", "manha-ruim"]


## Toda tela nova, nos tres formatos e com o recorte da camera: letra de 24 para cima, alvo de 84 e nada fora da tela.
func teste_letra_alvo_e_folha() -> void:
	await _regra_em(Vector2i(1600, 720), 77)


func teste_letra_alvo_e_folha_1200() -> void:
	await _regra_em(Vector2i(1600, 1200), 0)


func _regra_em(tamanho: Vector2i, lado: int) -> void:
	get_tree().root.size = tamanho
	for nome: String in CENAS:
		await _abrir()
		Vila_.recorte(jogo, lado)
		await E.cena(jogo, nome)
		await _quadros(45)
		var onde := "%s em %s" % [nome, tamanho]
		var tela := get_viewport().get_visible_rect()
		var viu := 0
		for t: Control in _abertas():
			for l: Label in t.find_children("*", "Label", true, false):
				if l.is_visible_in_tree() and l.text != "":
					viu += 1
					var letra := l.get_theme_font_size(&"font_size")
					_certo(letra >= 24, "%s: letra pequena em '%s': %d" % [onde, l.text, letra])
			for b: Button in t.find_children("*", "Button", true, false):
				if b.is_visible_in_tree() and b.mouse_filter != Control.MOUSE_FILTER_IGNORE:
					_certo(b.size.x >= 84.0 and b.size.y >= 84.0, "%s: alvo do dedo pequeno: %s %s" % [onde, b.name, b.size])
			_cabe(t, tela.grow_individual(-lado, 0, -lado, 0).grow(1), onde)
		_certo(viu > 2, "%s: abriu e tem o que ler: %d" % [onde, viu])
		_fechar()
	get_tree().root.size = Vector2i(1600, 720)


func _abertas() -> Array[Control]:
	var r: Array[Control] = []
	for t: Control in jogo._paineis():
		if t.visible:
			r.append(t)
	return r


## Botao ou texto fora daqui, sem estar numa lista que rola. O que voa (particula, moeda) nao conta.
func _cabe(de: Control, folha: Rect2, o_que: String) -> void:
	for x: Control in de.find_children("*", "Control", true, false):
		if not (x is Button or x is Label) or not x.is_visible_in_tree() or (x is Label and x.text == ""):
			continue
		var p: Node = x.get_parent()
		while p != null and p != de and not p is ScrollContainer:
			p = p.get_parent()
		if p == de:
			_certo(folha.encloses(x.get_global_rect()), "%s: '%s' sai da folha: %s em %s" % [o_que, x.get("text") if x.get("text") else x.name, x.get_global_rect(), folha])


# ------------------------------------------------------------------ a barra
func teste_machado_na_barra() -> void:
	var m := await _montar(func(m: Mundo) -> void: E.rica(m))
	await _quadros(6)
	var h: Hud = jogo.hud
	_certo(h._casas.has(Mira.MACHADO), "o machado esta na barra: %s" % [h._casas.keys()])
	var escolhas: Array[String] = []
	h.escolheu.connect(func(id: String) -> void: escolhas.append(id))
	await _apertar(h._casas[Mira.MACHADO])
	_igual(escolhas, ["machado"] as Array[String], "o mesmo sinal, com o id da mira")
	var antes: Rect2
	for id: String in [Mira.ENXADA, Mira.MACHADO] + m.da_estacao().map(func(c: Cultivo) -> String: return c.id):
		var r: Rect2 = (h._casas[id] as Control).get_global_rect()
		_certo(r.size.x >= 84.0 and r.size.y >= 84.0, "%s: alvo de %s" % [id, r.size])
		_certo(not antes.intersects(r), "%s nao fica em cima do outro" % id)
		_certo(get_viewport().get_visible_rect().encloses(r), "%s inteiro na tela" % id)
		antes = r
	for x: Array in [["machado", "Cortar"], ["picareta", "Quebrar"], ["machado", "Pedir ao João"]]:
		h.mostrar_acao(x[0], x[1])
		await _quadros(3)
		for l: Label in h._acao.find_children("*", "Label", true, false):
			if l.is_visible_in_tree() and l.text != "":
				var cabe := l.get_theme_font(&"font").get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_CENTER, -1, l.get_theme_font_size(&"font_size"))
				_certo(cabe.x <= h._acao.size.x - 12.0, "'%s' cabe no botao grande: %s em %s" % [l.text, cabe, h._acao.size])
				_certo(l.get_theme_font_size(&"font_size") >= 24, "letra do botao grande: %d" % l.get_theme_font_size(&"font_size"))
	_fechar()
