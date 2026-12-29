extends "res://testes/jogo_base.gd"
## O personagem: a primeira vez, o guarda-roupa, a costura, o nome e a roda, com toque de verdade.

const E := preload("res://testes/criar_estados.gd")


func _tela() -> PainelCriar:
	return jogo.telas[&"criar"]


## Um jogo novo de verdade, sem ninguem ter feito o personagem antes.
func _abrir_novo() -> void:
	Salvamento.new().apagar()
	Compasso.por_segundo = 12.0
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(30)


func _guarda_roupa(da_aurora := false, quem := 2) -> PainelCriar:
	await _abrir()
	(load("res://testes/vila_estados.gd") as GDScript).cheia(jogo.mundo, 3)
	E.virar(jogo.mundo.aparencia, quem)
	jogo.mundo.economia.moedas = 1000
	jogo.mundo.economia.mochila["tinta"] = 2
	jogo._pediu(&"tela", {qual = &"criar", primeira = false}) if da_aurora else jogo._abrir_tela(&"criar", {primeira = false})
	await _quadros(30)
	return _tela()


func _escrever(t: String) -> void:
	for c in t:
		var e := InputEventKey.new()
		e.unicode = c.unicode_at(0)
		e.pressed = true
		Input.parse_input_event(e)
		await _quadros(1)
	await _quadros(2)


func teste_primeira_vez() -> void:
	await _abrir_novo()
	var t := _tela()
	var a: Aparencia = jogo.mundo.aparencia
	_certo(t.visible and t.primeira, "jogo novo abre na roda do personagem")
	_certo(get_viewport().disable_3d and t.palco.ligado(), "so a mesa desenha")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(4)
	_certo(t.visible, "voltar nao pula a primeira vez")
	await _apertar(t._celas[3])
	_igual(a.corpo, 3, "corpo fofo")
	await _apertar(t._bolotas[6])
	_igual(a.pele, 6, "tom de pele")
	_igual(t.palco.boneco.aparencia.pele, 6, "o boneco mudou junto")
	await _apertar(t._pronto)
	_igual(t.aba, &"rosto", "o botao verde leva para o rosto")
	await _apertar(t._celas[3])
	await _apertar(t._celas[5])
	_igual([a.olhos, a.marca], [3, 1], "olhos e marquinha")
	await _apertar(t._pronto)
	await _apertar(t._celas[4])
	await _apertar(t._bolotas[5])
	_igual([a.cabelo, a.cor_cabelo], [4, 5], "cabelo e cor")
	await _apertar(t._pronto)
	_igual(t.aba, &"roupa", "roupa")
	_certo(t.roupas().all(func(r: Roupa) -> bool: return r.comeca), "na primeira vez so aparece o que ja e da pessoa")
	await _apertar(t._celas[0])
	_igual(a.veste.cabeca, "chapeu_palha", "chapeu")
	await _apertar(_vaga(t, "tronco"))
	await _apertar(t._celas[1])
	await _apertar(t._bolotas[2])
	_igual([a.veste.tronco, a.cores.get("camisa_xadrez")], ["camisa_xadrez", 1], "camisa pintada, de graca")
	_igual(jogo.mundo.economia.total("tinta"), 0, "sem gastar tinta")
	await _apertar(t._pronto)
	_igual(t.aba, &"nome", "nome")
	await _apertar(t._campos.nome)
	_certo(t._campo == t._campos.nome, "o campo pegou o dedo")
	await _escrever("Zé  da {Broa} de Milho")
	_igual(a.nome, "Zé da Broa", "o nome, limpo e curto")
	_igual(t._placa_nome.text, a.nome, "a placa acompanha")
	t._largar_campo()
	await _apertar((t._campos.nome.get_parent().find_child("Ideias", true, false) as Control).get_child(1))
	_certo(a.nome in CriarNomes.GENTE and t._campos.nome.text == a.nome, "tocar numa ideia escreve: %s" % a.nome)
	var nome := a.nome
	await _apertar(t._pronto)
	_certo(a.feito, "feito")
	for i in 240:
		await get_tree().process_frame
		if not t.visible:
			break
	await _quadros(4)
	_certo(not t.visible and not get_viewport().disable_3d and not t.palco.ligado(), "fechou, e o mundo voltou a desenhar")
	_igual([jogo.heroi._corpo.aparencia.cabelo, jogo.heroi._corpo.aparencia.pele, jogo.heroi._corpo.aparencia.veste.tronco], [4, 6, "camisa_xadrez"], "o personagem do jogo e o que a pessoa fez")
	await _quadros(60)
	_fechar()
	# abre de novo: nao pergunta outra vez, e e a mesma pessoa
	Compasso.por_segundo = 12.0
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(30)
	_certo(not _tela().visible, "so uma vez")
	_igual([jogo.mundo.aparencia.nome, jogo.mundo.aparencia.cabelo, jogo.heroi._corpo.aparencia.cabelo], [nome, 4, 4], "a mesma pessoa")
	_fechar()


func _vaga(t: PainelCriar, qual: String) -> Button:
	return t._corpo.find_child(qual, true, false) as Button


## Sem escrever nome nenhum, ninguem fica preso: ganha um.
func teste_sem_nome() -> void:
	await _abrir_novo()
	var t := _tela()
	await _apertar(t._abas[&"nome"])
	await _apertar(t._pronto)
	_certo(jogo.mundo.aparencia.nome in CriarNomes.GENTE and jogo.mundo.aparencia.feito, "ganhou um nome: %s" % jogo.mundo.aparencia.nome)
	_fechar()


## A roda para em lugares certos, so troca de lugar na batida, e volta para a frente ao trocar de aba.
func teste_roda() -> void:
	await _abrir_novo()
	var t := _tela()
	var antes := t.palco.angulo()
	var vistos := {}
	_encostar(Vector2(400, 300), true, 0)
	await _quadros(2)
	for i in 40:
		var e := InputEventScreenDrag.new()
		e.index = 0
		e.position = Vector2(400 + i * 8, 300)
		e.relative = Vector2(8, 0)
		Input.parse_input_event(e)
		await _quadros(1)
		vistos[snappedf(t.palco.angulo(), 0.0001)] = true
	_encostar(Vector2(720, 300), false, 0)
	var virou := t.palco.angulo() - antes
	_certo(virou > 1.5, "girou com o dedo: %.2f" % virou)
	_certo(vistos.size() <= 11, "em poses, e nao liso: %d lugares em 40 quadros" % vistos.size())
	_certo(vistos.keys().all(func(x: float) -> bool: return absf(x / CriarPalco.PASSO - roundf(x / CriarPalco.PASSO)) < 0.01), "sempre num dos lugares da roda")
	await _quadros(60)
	_certo(t.palco.angulo() >= antes + virou, "continua um pouquinho no embalo")
	await _apertar(t._abas[&"cabelo"])
	await _quadros(120)
	_certo(absf(wrapf(t.palco.angulo(), -PI, PI)) <= CriarPalco.PASSO * CriarPalco.BASE + 0.01, "de frente para escolher o cabelo")
	_fechar()


func teste_sortear() -> void:
	await _abrir_novo()
	var t := _tela()
	var a: Aparencia = jogo.mundo.aparencia
	var antes := t._como_esta()
	var trocas: Array[int] = [0]
	a.mudou.connect(func() -> void: trocas[0] += 1)
	await _apertar(t._sorteia)
	await _quadros(20)
	var no_meio := trocas[0]
	_certo(no_meio >= 1 and no_meio < 8, "uma peca de cada vez: %d em um terco de segundo" % no_meio)
	await _quadros(260)
	_certo(t._sorteio.is_empty() and trocas[0] > 8, "trocou tudo: %d" % trocas[0])
	_certo(t._como_esta() != antes, "ficou diferente")
	for p in Aparencia.PARTES:
		_certo(a.veste[p] == "" or a.tem(a.veste[p]), "so roupa que a pessoa tem")
	_certo(a.veste.tronco != "" and a.veste.pernas != "", "ninguem fica sem roupa")
	# mexer no meio para o sorteio: vale o que a pessoa escolheu
	await _apertar(t._sorteia)
	await _quadros(12)
	await _apertar(t._celas[2])
	await _quadros(120)
	_igual(a.corpo, 2, "o dedo ganha do sorteio")
	_fechar()


func teste_guarda_roupa() -> void:
	var t: PainelCriar = await _guarda_roupa()
	var a: Aparencia = jogo.mundo.aparencia
	_certo(not t.loja and t.aba == &"roupa", "abre na roupa")
	await _apertar(_vaga(t, "tronco"))
	# a que falta: veste so no boneco daqui, diz quem costura, e tira
	await _apertar(_cela(t, "capa_chuva"))
	_igual([a.veste.tronco, t.palco.boneco.aparencia.veste.tronco], ["camiseta", "capa_chuva"], "experimentar nao veste a pessoa")
	_certo(t._cartao.visible and "Aurora" in _texto(t._cartao), "diz quem costura: %s" % _texto(t._cartao))
	_igual(jogo.heroi._corpo.aparencia.veste.tronco, "camiseta", "o do jogo nem ficou sabendo")
	await _apertar(t._cartao.find_child("Sim", true, false))
	_certo(not t._cartao.visible and t.palco.boneco.aparencia.veste.tronco == "camiseta", "tirou")
	# pintar: mostra antes, gasta so quando confirma
	await _apertar(t._bolotas[3])
	_igual([jogo.mundo.economia.total("tinta"), t.palco.boneco.aparencia.cores.get("camiseta")], [2, 2], "ve a cor antes de gastar")
	await _apertar(t._cartao.find_child("Sim", true, false))
	_igual([jogo.mundo.economia.total("tinta"), a.cores.get("camiseta")], [1, 2], "pintou")
	await _apertar(t._bolotas[0])
	_certo(not a.cores.has("camiseta") and jogo.mundo.economia.total("tinta") == 1, "a cor de fabrica volta de graca")
	# toda cor vale, ate a que a regra acha que a roupa ja tem
	var da_regra := a.cor_de("camiseta")
	_certo(t.tingir("camiseta", da_regra) and a.cores.get("camiseta") == da_regra, "pinta de qualquer cor")
	_certo(not t.tingir("camiseta", (da_regra + 1) % 10) and a.cores.get("camiseta") == da_regra, "sem tinta, nao pinta nem estraga")
	# vestir vale na hora, e da para voltar atras
	await _apertar(_cela(t, "camisa_xadrez"))
	_igual(jogo.heroi._corpo.aparencia.veste.tronco, "camisa_xadrez", "o personagem do jogo se trocou")
	await _apertar(t._volta)
	_igual(a.veste.tronco, "camiseta", "voltou como estava")
	_certo(not t._volta.visible, "nada mais para desfazer")
	await _apertar(_vaga(t, "cabeca"))
	await _apertar(t._celas[-1])
	_igual(a.veste.cabeca, "", "sem chapeu")
	await _apertar(t._pronto)
	await _quadros(30)
	_certo(not t.visible, "fechou")
	_fechar()


## Toda roupa tem o seu lugar na tela, no guarda-roupa e na costura, e da para chegar nele: a do nivel 5 tambem.
func teste_toda_roupa_na_tela() -> void:
	for loja: bool in [false, true]:
		var t: PainelCriar = await _guarda_roupa(loja)
		var vistas := 0
		for v: Array in PainelCriar.VAGAS:
			await _apertar(_vaga(t, v[0]))
			var lista: ScrollContainer = t._corpo.find_child("Lista", true, false)
			for r: Roupa in jogo.mundo.ajustes.roupas:
				if r.parte != v[0]:
					continue
				vistas += 1
				var b := _cela(t, r.id)
				_certo(b != null, "%s nao aparece" % r.id)
				if b == null:
					continue
				lista.ensure_control_visible(b)
				await _quadros(2)
				_certo(lista.get_global_rect().grow(1.0).encloses(b.get_global_rect()), "%s nao cabe na lista: %s em %s" % [r.id, b.get_global_rect(), lista.get_global_rect()])
				_certo((b.get_node(^"F") as TextureRect).texture != null, "%s sem miniatura" % r.id)
		_igual(vistas, jogo.mundo.ajustes.roupas.size(), "todas")
		# a escolhida esta no fim da lista: a aba ja abre mostrando ela
		jogo.mundo.aparencia.ganhar("boina")
		jogo.mundo.aparencia.vestir("boina")
		await _apertar(_vaga(t, "tronco"))
		await _apertar(_vaga(t, "cabeca"))
		await _quadros(4)
		var rol: ScrollContainer = t._corpo.find_child("Lista", true, false)
		_certo(rol.get_global_rect().grow(1.0).encloses(_cela(t, "boina").get_global_rect()), "a escolhida ficou escondida: %s em %s" % [_cela(t, "boina").get_global_rect(), rol.get_global_rect()])
		# a de tras mostra as costas, e a seguinte volta para a frente
		await _apertar(_vaga(t, "extra"))
		await _apertar(_cela(t, "casco_jabuti"))
		_certo(t.palco.de_costas(), "a mochila se ve por tras")
		await _apertar(_cela(t, "colar_semente"))
		_certo(not t.palco.de_costas(), "o colar se ve pela frente")
		_fechar()


func _cela(t: PainelCriar, id: String) -> Button:
	return t._corpo.find_child(id, true, false) as Button


func _texto(c: Control) -> String:
	return " ".join(c.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text))


func teste_costura() -> void:
	var t: PainelCriar = await _guarda_roupa(true)
	var a: Aparencia = jogo.mundo.aparencia
	var e: Economia = jogo.mundo.economia
	_certo(t.loja and not t._tira.is_visible_in_tree() and not t._sorteia.visible, "com a Aurora, so roupa")
	await _apertar(_vaga(t, "tronco"))
	await _apertar(_cela(t, "sueter"))
	var r: Roupa = jogo.mundo.ajustes.roupa("sueter")
	for i: String in r.custa:
		e.mochila[i] = 0
		e.caixote[i] = 0
	await _apertar(t._cartao.find_child("Sim", true, false))
	_certo(not a.tem("sueter") and "Falta" in t._frase.text, "sem os itens, diz o que falta: %s" % t._frase.text)
	for i: String in r.custa:
		e.mochila[i] = r.custa[i]
	var moedas := e.moedas
	await _apertar(t._cartao.find_child("Sim", true, false))
	_certo(a.tem("sueter") and a.veste.tronco == "sueter", "costurou e vestiu")
	_igual([e.moedas, r.custa.keys().all(func(i: String) -> bool: return e.total(i) == 0)], [moedas - r.preco, true], "pagou o preco e os itens")
	_igual(jogo.heroi._corpo.aparencia.veste.tronco, "sueter", "o personagem do jogo saiu de sueter")
	# amizade que falta
	a.niveis["arara"] = 0
	t.ver(&"roupa")
	await _quadros(2)
	await _apertar(_cela(t, "vestido"))
	_certo("amizade" in _texto(t._cartao), "diz a amizade que falta: %s" % _texto(t._cartao))
	await _apertar(t._cartao.find_child("Sim", true, false))
	_certo(not a.tem("vestido"), "e nao costura")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(4)
	_certo(t.visible and t.prova.is_empty(), "voltar tira o que experimentava")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(30)
	_certo(not t.visible, "voltar de novo fecha")
	_fechar()


## O teclado do celular nao cobre o campo, em nenhuma altura de teclado que caiba.
func teste_teclado() -> void:
	await _abrir_novo()
	var t := _tela()
	await _apertar(t._abas[&"nome"])
	var alto: Array[int] = [0]
	t.teclado = func() -> int: return alto[0]
	for campo: String in t._campos:
		var c: LineEdit = t._campos[campo]
		c.grab_focus()
		for h: int in [0, 180, 330, 430]:
			alto[0] = h
			await _quadros(50)
			_certo(c.get_global_rect().end.y <= get_viewport().get_visible_rect().size.y - h - 10.0 and c.get_global_rect().position.y >= -4.0, "%s com teclado de %d: %s" % [campo, h, c.get_global_rect()])
	alto[0] = 0
	t._largar_campo()
	await _quadros(50)
	_igual(t.area.position.y, float(VilaTela.FOLGA), "a tela desceu de volta")
	_fechar()


## Em toda aba, o que se toca tem tamanho de dedo e cabe na tela, tambem com o furo da camera.
func teste_tamanho_do_dedo() -> void:
	for modo: String in ["primeira", "guarda", "loja"]:
		if modo == "primeira":
			await _abrir_novo()
		else:
			await _guarda_roupa(modo == "loja")
		E.recorte(jogo, 100)
		await _quadros(30)
		var t := _tela()
		for aba: StringName in ([&"corpo", &"rosto", &"cabelo", &"roupa", &"nome"] if modo != "loja" else [&"roupa"]):
			for vaga: Array in (PainelCriar.VAGAS if aba == &"roupa" else [["cabeca"]]):
				t.vaga = vaga[0]
				t.ver(aba)
				await _quadros(20)
				for b: Control in t.find_children("*", "BaseButton", true, false) + t.find_children("*", "LineEdit", true, false):
					if not b.is_visible_in_tree():
						continue
					var r := b.get_global_rect()
					var onde := "%s, %s, %s: %s %s" % [modo, aba, vaga[0], b.name, r]
					_certo(r.size.x >= 95.0 and r.size.y >= 95.0, "pequeno para o dedo em " + onde)
					if not b.get_parent().get_parent() is ScrollContainer:
						_certo(r.position.x >= 100.0 and r.end.x <= 1500.0 and r.position.y >= 0.0 and r.end.y <= get_viewport().get_visible_rect().size.y, "fora da tela em " + onde)
		_fechar()


func teste_abrir_e_fechar() -> void:
	await _abrir()
	var t := _tela()
	jogo._abrir_tela(&"criar", {primeira = false})
	await _quadros(30)
	jogo._fechar_paineis()
	await _quadros(10)
	var nos := get_tree().get_node_count()
	var ouvintes := Compasso.bateu.get_connections().size()
	for i in 10:
		jogo._abrir_tela(&"criar", {primeira = false})
		await _quadros(8)
		t.ver(&"cabelo")
		await _quadros(4)
		jogo._fechar_paineis()
		await _quadros(4)
	_certo(get_tree().get_node_count() <= nos, "nos: eram %d, sao %d" % [nos, get_tree().get_node_count()])
	_igual(Compasso.bateu.get_connections().size(), ouvintes, "ouvintes do Compasso")
	_certo(not get_viewport().disable_3d, "o mundo desenha")
	_fechar()


# ------------------------------------------------------------------ o dedo nervoso
## Seis toques em "Próximo" passam uma pagina, e o ultimo botao comeca o jogo uma vez so, com a festa inteira.
func teste_pressa_na_primeira_vez() -> void:
	await _abrir_novo()
	var t := _tela()
	for qual: StringName in [&"rosto", &"cabelo", &"roupa", &"nome"]:
		await _nervoso(t._pronto)
		_igual(t.aba, qual, "seis toques rapidos passam uma pagina so")
	var passo: int = jogo.mundo.economia.moedas
	await _nervoso(t._pronto)
	_certo(t.visible and t._so_o_boneco and jogo.mundo.aparencia.feito, "comecou, e a festa nao foi cortada")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(90)
	_certo(not t.visible and not jogo._com_painel(), "e caiu na fazenda, sem tela nenhuma aberta")
	_igual(jogo.mundo.economia.moedas, passo, "sem gastar nada")
	jogo._abrir_tela(&"criar", {primeira = false})
	await _quadros(30)
	_certo(get_viewport().get_visible_rect().encloses(t._painel.get_global_rect()), "e o painel volta para o lugar dele")
	_fechar()


func teste_pressa_no_guarda_roupa() -> void:
	var t: PainelCriar = await _guarda_roupa()
	var a: Aparencia = jogo.mundo.aparencia
	var e: Economia = jogo.mundo.economia
	await _apertar(_vaga(t, "tronco"))
	var moedas := e.moedas
	# experimentar uma que falta, seis vezes: nao compra
	await _nervoso(_cela(t, "capa_chuva"))
	_certo(t.prova.get("roupa") == "capa_chuva" and not a.tem("capa_chuva") and e.moedas == moedas, "experimentar com pressa nao compra")
	await _nervoso(t._cartao.find_child("Sim", true, false))
	_certo(t.prova.is_empty() and a.veste.tronco == "camiseta", "tirar com pressa so tira")
	# pintar
	await _nervoso(t._bolotas[3])
	_igual(e.total("tinta"), 2, "tocar na cor com pressa nao gasta")
	await _nervoso(t._cartao.find_child("Sim", true, false))
	_igual([e.total("tinta"), a.cores.get("camiseta")], [1, 2], "pintar com pressa gasta uma tinta so")
	# sortear e voltar atras
	await _nervoso(t._sorteia)
	await _quadros(150)
	_certo(t.visible and t._sorteio.is_empty() and t._volta.visible, "sortear com pressa sorteia, e da para voltar")
	await _nervoso(t._volta)
	_igual([a.veste.tronco, e.total("tinta"), a.cores.get("camiseta")], ["camiseta", 1, 2], "voltar com pressa so volta")
	_certo(t._sorteio.is_empty(), "e nao sorteia de novo")
	await _nervoso(t._pronto)
	_certo(not t.visible and not jogo._com_painel(), "seis toques em Pronto fecham, e nada abre por baixo")
	_fechar()


func teste_pressa_na_costura() -> void:
	var t: PainelCriar = await _guarda_roupa(true)
	var a: Aparencia = jogo.mundo.aparencia
	var e: Economia = jogo.mundo.economia
	await _apertar(_vaga(t, "tronco"))
	var r: Roupa = jogo.mundo.ajustes.roupa("sueter")
	for i: String in r.custa:
		e.mochila[i] = r.custa[i] * 3
		e.caixote[i] = 0
	var moedas := e.moedas
	var tinha := a.armario.size()
	await _nervoso(_cela(t, "sueter"))
	_igual([e.moedas, a.armario.size()], [moedas, tinha], "escolher com pressa nao compra")
	await _nervoso(t._cartao.find_child("Sim", true, false), 8)
	_igual([a.tem("sueter"), a.armario.size(), a.veste.tronco], [true, tinha + 1, "sueter"], "costurou uma so")
	_igual(e.moedas, moedas - r.preco, "e pagou uma vez")
	_certo(r.custa.keys().all(func(i: String) -> bool: return e.total(i) == r.custa[i] * 2), "tambem nos itens")
	_fechar()
