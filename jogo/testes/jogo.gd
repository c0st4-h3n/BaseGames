extends "res://testes/jogo_base.gd"
## O jogo de verdade, tocado por um dedo de mentira.


## Quem nunca viu o jogo so segue a seta e segura o botao. Tem que colher e plantar em menos de um minuto.
func teste_primeiro_minuto() -> void:
	await _abrir()
	_igual(jogo.mundo.cultivos.canteiros.size(), 6, "canteiros do comeco")
	for q: Vector2i in jogo.mundo.cultivos.canteiros:
		_certo(jogo.mundo.grade.livre(q), "canteiro do comeco em lugar ocupado: %s" % q)
	jogo.hud.apertou.emit()
	jogo.hud.soltou.emit()
	await _quadros(3)
	_certo(jogo.hud._recado.visible, "tocar sem nada por perto tem que explicar")
	var quadros := 0
	while (jogo.guia.feitos.get(&"plantou", 0) < 1 or jogo.guia.feitos.get(&"regou", 0) < 1) and quadros < 3600:
		var a := Guia.mais_perto(jogo.mundo, jogo.guia.dizer(jogo.mundo, jogo.na_mao).alvo, jogo.heroi.lugar())
		if not a.is_empty() and jogo.heroi.lugar().distance_to(a.onde) > 1.0:
			_empurrar((a.onde - jogo.heroi.lugar()).normalized())
		else:
			_empurrar(Vector2.ZERO)
		if not jogo._segurando and jogo._mira.acao != Mira.NADA:
			jogo.hud.apertou.emit()
		await get_tree().process_frame
		quadros += 1
	print("       colheu, plantou e regou em %.1f s seguindo a seta" % (quadros / 60.0))
	_certo(quadros < 1800, "demorou %.1f s" % (quadros / 60.0))
	_certo(jogo.mundo.economia.mochila.repolho >= 1, "nao colheu")
	_fechar()


## Segurar e passear limpa a roca: colhe, planta e rega, sem nunca cavar sem querer.
func teste_segurar() -> void:
	await _abrir()
	await _ir(Vector2(1.0, 2.4))
	jogo.hud.apertou.emit()
	for p: Vector2 in [Vector2(4.2, 2.3), Vector2(4.2, 0.9), Vector2(0.8, 0.9), Vector2(2.0, 1.6), Vector2(4.0, 1.6), Vector2(1.0, 1.0)]:
		await _ir(p)
	await _quadros(240)
	jogo.hud.soltou.emit()
	var m: Mundo = jogo.mundo
	_igual(m.cultivos.canteiros.size(), 6, "cavou sem querer")
	_igual(m.economia.mochila.repolho, 6, "colheu tudo")
	for q in m.cultivos.canteiros:
		_certo(m.cultivos.canteiros[q].cultivo == "repolho" and m.cultivos.canteiros[q].molhado, "faltou plantar ou regar %s" % q)
	_fechar()


## Quanto tempo a pessoa gasta por planta, contando a caminhada. A conta da economia supoe 1,5 s por acao.
func teste_ritmo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.sementes.repolho = 50
	for x in 6:
		for y in 2:
			var q := Vector2i(17 + x, 12 + y)
			m.abrir(q)
			m.cultivos.canteiros[q] = {cultivo = "repolho", idade = 1, molhado = false}
	await _ir(Vector2(1.0, 2.2))
	jogo.hud.apertou.emit()
	var quadros := 0
	var ida := true
	while jogo.relatorio.vezes.get("regou", 0) < 12 and quadros < 6000:
		# anda de leve pela frente da roca, sem esperar terminar
		var para := Vector2(7.0 if ida else 1.0, 1.9)
		if absf(jogo.heroi.lugar().x - para.x) < 0.2:
			ida = not ida
		_empurrar((para - jogo.heroi.lugar()).normalized() * 0.6)
		await get_tree().process_frame
		quadros += 1
	print("       12 canteiros, 36 acoes em %.0f s: %.2f s por acao" % [quadros / 60.0, quadros / 60.0 / 36.0])
	_igual(m.economia.mochila.repolho, 12, "colheu os 12")
	_certo(quadros / 60.0 / 36.0 < 1.5, "mais lento do que a conta da economia supoe")
	_fechar()


## Dia inteiro com tudo: vender, comprar, abrir, tapar, dormir com e sem sede, e abrir o jogo de novo igualzinho.
func teste_dia_inteiro() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	await _ir(Vector2(2.5, 2.4))
	for i in 3:
		await _tocar()
	_certo(m.economia.mochila.repolho >= 1, "colheu alguma coisa")
	# caixote
	_certo(await _ir(jogo._lugar_caixote + Vector2(0, 0.2)), "nao chegou no caixote")
	_empurrar(Vector2.UP * 0.4)
	await _quadros(12)
	_empurrar(Vector2.ZERO)
	await _quadros(2)
	_igual(jogo._mira.acao, &"caixote", "o botao tem que virar Caixote")
	jogo.hud.apertou.emit()
	jogo.hud.soltou.emit()
	await _quadros(2)
	_certo(jogo.caixote.visible, "abriu o caixote")
	var passos := m.relogio.passos
	await _quadros(90)
	_igual(m.relogio.passos, passos, "o tempo para com painel aberto")
	(jogo.caixote._tudo as Button).pressed.emit()
	_certo(m.economia.na_mochila() == 0 and m.economia.moedas > 90, "vendeu tudo")
	jogo.caixote.trocar(&"sementes")
	for i in 5:
		(jogo.caixote._comprar["milho"].botao as Button).pressed.emit()
	_igual(m.economia.sementes.milho, 5, "comprou 5 de milho")
	(jogo.caixote._terra as Button).pressed.emit()
	_igual(m.economia.terra, 18, "comprou terra")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_certo(not jogo.caixote.visible, "voltar fecha o painel")
	# enxada: abre um, e tapa em cima dele
	jogo.hud.escolheu.emit(Mira.ENXADA)
	_certo(await _ir(Vector2(6.5, 3.5)), "andar no campo")
	await _quadros(4)
	var antes := m.cultivos.canteiros.size()
	_igual(jogo._mira.acao, Mira.ABRIR, "com a enxada o botao abre")
	var alvo: Vector2i = jogo._mira.q
	await _tocar()
	_certo(m.cultivos.canteiros.size() == antes + 1 and m.cultivos.vazio(alvo), "abriu um canteiro")
	jogo.hud.escolheu.emit("milho")
	await _quadros(3)
	await _tocar()
	_igual(m.cultivos.canteiros[alvo].cultivo, "milho", "plantou milho no novo")
	# dormir com planta seca pergunta antes
	_certo(await _ir(jogo._lugar_porta + Vector2(3.0, 1.6)) and await _ir(jogo._lugar_porta), "nao chegou na porta")
	_empurrar(Vector2.UP * 0.4)
	await _quadros(12)
	_empurrar(Vector2.ZERO)
	await _quadros(2)
	_igual(jogo._mira.acao, &"dormir", "o botao tem que virar Dormir")
	jogo.hud.apertou.emit()
	jogo.hud.soltou.emit()
	await _quadros(2)
	_certo(jogo.pergunta.visible, "pergunta antes de dormir com sede")
	jogo.pergunta.responder(false)
	_certo(jogo.pergunta.visible, "toque colado no anterior nao responde")
	_calma()
	jogo.pergunta.responder(false)
	_certo(m.relogio.dia == 1 and not jogo.pergunta.visible, "nao dormiu")
	for q in m.cultivos.canteiros:
		m.regar(q)
	jogo.hud.apertou.emit()
	jogo.hud.soltou.emit()
	await _quadros(130)
	_igual(m.relogio.dia, 2, "dormiu")
	_certo(not jogo._dormindo and not jogo.hud._cortina.visible, "acordou")
	_igual(m.cultivos.canteiros[alvo].idade, 1, "o milho cresceu")
	# fecha sem avisar e abre de novo
	var dados := m.para_dados()
	_fechar()
	await _abrir(false)
	var d2: Dictionary = jogo.mundo.para_dados()
	d2.passos = dados.passos
	_igual(d2, dados, "abriu diferente de como fechou")
	_igual(jogo.na_mao, "milho", "a semente escolhida")
	_igual(jogo.relatorio.aberturas, 2, "contou as aberturas")
	_fechar()


## Sair no meio de qualquer coisa: o que ja apareceu na tela tem que estar guardado.
func teste_sair_no_meio() -> void:
	await _abrir()
	await _ir(Vector2(2.5, 2.4))
	jogo.hud.apertou.emit()
	for corte in 40:
		await _quadros(5)
		jogo.notification(NOTIFICATION_APPLICATION_PAUSED)
		var g := Salvamento.new().ler()
		var outro := Mundo.new(jogo.ajustes, Grade.new())
		_certo(outro.de_dados(g.mundo), "guardou uma partida valida")
		if outro.para_dados() != jogo.mundo.para_dados():
			_certo(false, "corte %d perdeu alguma coisa" % corte)
			break
		jogo.hud.apertou.emit()
	_fechar()


## Sem dormir, o dia vira sozinho, uma vez so.
func teste_madrugada() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.relogio.passos = m.relogio.duracao_dia + m.relogio.duracao_noite - 15
	await _quadros(240)
	_igual(m.relogio.dia, 2, "virou o dia")
	_certo(not jogo._dormindo and jogo.ambiente.noite < 0.05, "amanheceu")
	_fechar()


func teste_pausa_e_recomeco() -> void:
	await _abrir()
	await _ir(Vector2(2.5, 2.4))
	await _tocar()
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_certo(jogo.pausa.visible, "voltar abre a pausa")
	jogo.pausa.mudou.emit(&"poses", 8.0)
	_igual(Compasso.por_segundo, 8.0, "mudou as poses")
	_igual(Opcoes.new().valores[&"poses"], 8.0, "guardou a escolha")
	jogo.pausa.mudou.emit(&"poses", 12.0)
	var t: String = jogo.relatorio.texto(jogo.mundo)
	_certo("colheu" in t and "Dia 1" in t, "relatorio: " + t)
	# recomecar pergunta antes, e um toque duplo nao responde sozinho
	jogo.pausa._apagar.pressed.emit()
	_certo(jogo.pergunta.visible and not jogo.pausa.visible, "pede certeza")
	jogo.pergunta._sim.pressed.emit()
	_certo(jogo.pergunta.visible and not jogo._apagou, "toque duplo nao apaga")
	_calma()
	jogo.pergunta._nao.pressed.emit()
	_certo(jogo.pausa.visible and not jogo.pergunta.visible and not jogo._apagou, "desistiu e voltou para a pausa")
	_fechar()


func _calma() -> void:
	jogo.pergunta._abriu -= 1000


## Acordou na porta e tocou de novo: pergunta, nao pula o dia.
func teste_acordar_na_porta() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	jogo.heroi.levar(jogo._lugar_porta)
	await _quadros(3)
	_igual(jogo._mira.acao, &"dormir", "na porta")
	jogo.hud.apertou.emit()
	jogo.hud.soltou.emit()
	await _quadros(120)
	_certo(m.relogio.dia == 1 and jogo.pergunta.visible, "sem ter feito nada, pergunta")
	_calma()
	jogo.pergunta.responder(true)
	await _quadros(130)
	_igual(m.relogio.dia, 2, "disse que sim, dormiu")
	_fechar()


## O celular encheu: avisa por cima do painel, tenta de novo sozinho e nao sai para o teste sem gravar.
func teste_sem_espaco() -> void:
	await _abrir()
	var s: Salvamento = jogo.salvamento
	DirAccess.make_dir_absolute(s.novo())
	jogo._lugar_caixote = jogo.heroi.lugar()
	jogo.caixote.abrir()
	jogo._abriu_painel()
	jogo.mundo.comprar_sementes("milho", 2)
	await _quadros(45)
	_certo(jogo.hud._recado.is_visible_in_tree(), "o aviso aparece com painel aberto")
	jogo._ir_para_teste()
	_certo(jogo.is_inside_tree(), "nao sai sem gravar")
	DirAccess.remove_absolute(s.novo())
	await _quadros(330)
	_igual(int(Salvamento.new().ler().mundo.sementes.milho), 2, "gravou sozinho quando deu")
	_fechar()


## Sair do app com os dedos na tela: na volta ninguem anda sozinho e os botoes respondem.
func teste_dedo_grudado() -> void:
	await _abrir()
	var tela := get_viewport().get_visible_rect().size
	var joy := Vector2(tela.x * 0.12, tela.y * 0.75)
	var no_botao: Vector2 = jogo.hud._acao.get_global_rect().get_center()
	_toque(0, joy, true)
	await _quadros(2)
	_arrastar(0, joy, joy + Vector2(90, 0))
	_toque(1, no_botao, true)
	await _quadros(6)
	_certo(jogo._segurando and jogo.heroi.direcao.x > 0.3, "os dois dedos valem")
	jogo.notification(NOTIFICATION_APPLICATION_PAUSED)
	jogo.notification(NOTIFICATION_APPLICATION_RESUMED)
	await _quadros(4)
	_certo(not jogo._segurando and jogo.heroi.direcao == Vector2.ZERO, "na volta, nada ficou apertado: %s %s" % [jogo._segurando, jogo.heroi.direcao])
	_toque(2, no_botao, true)
	await _quadros(2)
	_certo(jogo._segurando, "e o botao responde a um dedo novo")
	_toque(2, no_botao, false)
	await _quadros(2)
	_fechar()


## Arquivo com pedaco trocado: abre a partida e a tela inteira do mesmo jeito.
func teste_arquivo_estranho() -> void:
	for troca: Dictionary in [{lugar = [null, null]}, {lugar = "oi"}, {relatorio = null}, {relatorio = {primeira = 3, ritmo = "x"}}, {guia = []}, {na_mao = 7}, {mundo = [1, 2]}]:
		await _abrir()
		jogo.gravar()
		var d := Salvamento.new().ler()
		d.merge(troca, true)
		Salvamento.new().gravar(d)
		_fechar()
		await _abrir(false)
		_certo(jogo.hud.is_inside_tree() and jogo.mundo.cultivos.canteiros.size() == 6 and jogo.hud._acao.is_visible_in_tree(), "nao abriu com %s" % troca)
		_fechar()


## Dois dedos de verdade: um no direcional e outro no botao, ao mesmo tempo.
func teste_dois_dedos() -> void:
	await _abrir()
	await _ir(Vector2(-0.4, 1.6))
	var tela := get_viewport().get_visible_rect().size
	var joy := Vector2(tela.x * 0.12, tela.y * 0.75)
	var botao: Button = jogo.hud._acao
	var no_botao := botao.get_global_rect().get_center()
	_toque(0, joy, true)
	await _quadros(2)
	_arrastar(0, joy, joy + Vector2(90, 0))
	await _quadros(6)
	var x: float = jogo.heroi.lugar().x
	await _quadros(6)
	_certo(jogo.heroi.lugar().x > x + 0.1, "o direcional nao andou")
	_toque(1, no_botao, true)
	await _quadros(2)
	_certo(jogo._segurando, "o segundo dedo nao apertou o botao")
	await _quadros(90)
	_certo(jogo.mundo.economia.mochila.repolho > 0, "andar segurando os dois tem que colher")
	_toque(1, no_botao, false)
	await _quadros(2)
	_certo(not jogo._segurando, "soltar o segundo dedo solta o botao")
	x = jogo.heroi.lugar().x
	await _quadros(20)
	_certo(jogo.heroi.lugar().x > x + 0.1, "o primeiro dedo continua andando")
	_toque(0, joy + Vector2(90, 0), false)
	await _quadros(4)
	x = jogo.heroi.lugar().x
	await _quadros(10)
	_certo(absf(jogo.heroi.lugar().x - x) < 0.01, "soltou e continuou andando")
	_fechar()


## O circulo nao sai do lugar, a bolinha nao sai do circulo, e puxar longe demais nao muda o que o dedo quer dizer. Nos dois modos e tamanhos.
func teste_joystick_fica_no_lugar() -> void:
	await _abrir()
	await _ir(Vector2(-0.4, 1.6))
	var d: Direcional = jogo.hud.direcional
	for modo: Array in [[true, 1.0], [true, 1.25], [false, 1.0], [false, 1.25]]:
		jogo._aplicar(&"joystick", modo[0])
		jogo._aplicar(&"joystick_tamanho", modo[1])
		var canto := d.meio_na_tela()
		var zona := d.get_global_rect()
		_certo(zona.grow(0.5).encloses(Rect2(canto - Vector2.ONE * d.raio(), Vector2.ONE * d.raio() * 2.0)), "%s: o circulo cabe na zona" % [modo])
		for onde: Vector2 in [canto] if modo[0] else [canto, zona.position + zona.size * Vector2(0.7, 0.5)]:
			_toque(0, onde, true)
			await _quadros(2)
			_certo(d.meio_na_tela().distance_to(onde) < 0.5, "%s: o circulo esta onde o dedo encostou" % [modo])
			for longe: Vector2 in [Vector2(420, 0), Vector2(300, -500), Vector2(-150, -350), Vector2(900, 100), Vector2(0, 90)]:
				_arrastar(0, onde, onde + longe)
				await _quadros(4)
				_certo(d.meio_na_tela().distance_to(onde) < 0.5, "%s: dedo a %s, e o circulo nao saiu do lugar" % [modo, longe])
				_certo((d.rumo * (d.raio() - Direcional.BOLA * modo[1] - 9.0)).length() + Direcional.BOLA * modo[1] < d.raio() - 8.0, "%s: dedo a %s, e a bolinha esta dentro do circulo" % [modo, longe])
				if longe.length() > d.raio():
					_certo(jogo.heroi.direcao.distance_to(longe.normalized()) < 0.02, "%s: dedo a %s, anda com tudo para la: %s" % [modo, longe, jogo.heroi.direcao])
				_arrastar(0, onde + longe, onde + Vector2(50, 0))
				await _quadros(4)
				_certo(jogo.heroi.direcao.x > 0.2 and absf(jogo.heroi.direcao.y) < 0.01, "%s: de volta a 50 pontos, anda devagar para a direita: %s" % [modo, jogo.heroi.direcao])
				_arrastar(0, onde + Vector2(50, 0), onde)
				await _quadros(4)
				_certo(jogo.heroi.direcao == Vector2.ZERO, "%s: de volta onde encostou, para: %s" % [modo, jogo.heroi.direcao])
			_toque(0, onde, false)
			await _quadros(4)
	# perto da beirada o circulo nasce inteiro na tela: ha espaco para puxar para todo lado
	var quina := d.get_global_rect().position + Vector2(6, d.size.y - 6)
	_toque(0, quina, true)
	await _quadros(2)
	_certo(d.get_global_rect().grow(0.5).encloses(Rect2(d.meio_na_tela() - Vector2.ONE * d.raio(), Vector2.ONE * d.raio() * 2.0)), "na quina, o circulo nasce inteiro")
	_toque(0, quina, false)
	jogo._aplicar(&"joystick", true)
	jogo._aplicar(&"joystick_tamanho", 1.0)
	await _quadros(3)
	_certo(jogo.heroi.direcao == Vector2.ZERO, "trocar o ajuste solta")
	# parado: toque longe do circulo nao e com ele
	_toque(0, d.meio_na_tela() + Vector2(d.raio() * 2.0, -20), true)
	await _quadros(4)
	_certo(jogo.heroi.direcao == Vector2.ZERO, "longe do circulo, o toque nao anda")
	_toque(0, d.meio_na_tela() + Vector2(d.raio() * 2.0, -20), false)
	# a tela some com o dedo apertado e volta: para de andar, e quando o dedo mexe continua
	var m := d.meio_na_tela()
	_toque(0, m, true)
	_arrastar(0, m, m + Vector2(200, 0))
	await _quadros(4)
	jogo.hud.mostrar_controles(false)
	await _quadros(4)
	_certo(jogo.heroi.direcao == Vector2.ZERO, "sem o joystick na tela, ninguem anda")
	jogo.hud.mostrar_controles(true)
	await _quadros(4)
	_certo(jogo.heroi.direcao == Vector2.ZERO, "voltou: parado, ate o dedo mexer")
	_arrastar(0, m + Vector2(200, 0), m + Vector2(200, 4))
	await _quadros(4)
	_certo(jogo.heroi.direcao.x > 0.9, "o mesmo dedo mexeu: segue andando")
	_toque(0, m + Vector2(200, 4), false)
	await _quadros(4)
	_certo(jogo.heroi.direcao == Vector2.ZERO, "soltou, parou")
	_certo(Direcional.diario.passou > 0 and "passaram da borda" in jogo.relatorio.texto(jogo.mundo), "o relatorio conta")
	_fechar()


func _toque(qual: int, onde: Vector2, desceu: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = qual
	e.position = get_viewport().get_screen_transform() * onde
	e.pressed = desceu
	Input.parse_input_event(e)


func _arrastar(qual: int, de: Vector2, ate: Vector2) -> void:
	for i in 5:
		var e := InputEventScreenDrag.new()
		e.index = qual
		e.position = get_viewport().get_screen_transform() * de.lerp(ate, (i + 1) / 5.0)
		e.relative = (ate - de) / 5.0
		Input.parse_input_event(e)


## O heroi passeia ao acaso pelo mapa novo: nunca entra em nada, nunca trava, e chega nos lugares que importam.
func teste_mapa() -> void:
	await _abrir()
	var c: Cenario = jogo.cenario
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 9
	var p: Vector2 = jogo.heroi.lugar()
	var rumo := 0.0
	var visto := {}
	for i in 90000:
		if i % 60 == 0:
			rumo = sorte.randf_range(-PI, PI)
		p = c.andar(p, p + Vector2.from_angle(rumo) * 0.05)
		visto[Grade.quadrado(p)] = true
		if c.dentro(p, 0.0):
			_certo(false, "entrou numa barreira em %s" % p)
			break
	_certo(visto.size() > 250, "so passeou por %d quadrados" % visto.size())
	for alvo: Vector2 in [jogo._lugar_caixote, jogo._lugar_porta]:
		_certo(not c.dentro(alvo, 0.05), "nao da para ficar em %s" % alvo)
	var livres := 0
	for y in range(10, 17):
		for x in range(16, 25):
			livres += 1 if jogo.mundo.grade.livre(Vector2i(x, y)) else 0
	_igual(livres, 63, "o campo da roca tem que estar livre")
	_fechar()


## Ao trocar de cena, a Godot tira a velha da tela num quadro e so apaga no outro. Se o compasso bater ali, ninguem pode reclamar: no motor
## final um tropeco desses fecha o jogo (era o que acontecia ao visitar a vila pronta no 0.3.0).
func teste_bater_fora_da_tela() -> void:
	for estacao in [-1, 0, 2]:                  # a fazenda e a vila cheia
		Amostra.visitando = estacao
		await _abrir()
		await _quadros(40)
		remove_child(jogo)
		for i in 60:
			Compasso.n += 1
			Compasso.bateu.emit(Compasso.n)     # se alguem tropecar, o Ouvido de rodar.gd acusa
		_certo(not jogo.is_inside_tree(), "bateu 60 vezes fora da tela")
		jogo.free()
	Amostra.visitando = -1


## Trocando de cena, o compasso fica mudo ate a nova chegar.
func teste_mudo_na_troca() -> void:
	var ouviu := [0]
	var c := func(_n: int) -> void: ouviu[0] += 1
	Compasso.bateu.connect(c)
	Compasso._calado = true
	await _quadros(30)
	_igual(ouviu[0], 0, "mudo")
	Compasso._calado = false
	await _quadros(30)
	_certo(ouviu[0] > 3, "e volta a bater")
	Compasso.bateu.disconnect(c)


## O cata-vento da casa conta o que sabe a quem encosta nele. Nada disso mexe nas regras, e em dia de ataque ele diz de que lado eles vem.
func teste_olhar_o_catavento() -> void:
	await _abrir()
	await _ir_ate_o_catavento()
	_igual(jogo._mira.acao, &"catavento", "o botao grande oferece olhar, a %.2f m" % jogo.catavento.lugar().distance_to(jogo.heroi.lugar()))
	_igual(jogo.hud._acao_nome.text, "Olhar", "e diz o nome")
	var e: Economia = jogo.mundo.economia
	var antes := [e.moedas, e.mochila.duplicate(), e.caixote.duplicate()]
	await _tocar()
	_certo("ninguém vem" in jogo.hud._recado_texto.text, "sem perigo ele diz que ninguem vem: %s" % jogo.hud._recado_texto.text)
	_igual([e.moedas, e.mochila, e.caixote], antes, "nada muda na fazenda")
	jogo.heroi.levar(jogo._lugar_porta + Vector2(3, 3))
	await _quadros(6)
	_certo(jogo._mira.acao != &"catavento", "de longe, nao")
	_fechar()
	Amostra.visitando = 0                       # aqui o ataque e hoje
	await _abrir()
	await _ir_ate_o_catavento()
	await _tocar()
	_certo("hoje" in jogo.hud._recado_texto.text and Mapa.NOMES[jogo.mundo.sinal().lados[0]] in jogo.hud._recado_texto.text, "em dia de ataque ele conta de onde vem: %s" % jogo.hud._recado_texto.text)
	Amostra.visitando = -1
	_fechar()


func _ir_ate_o_catavento() -> void:
	var l: Vector2 = jogo.catavento.lugar()
	jogo.heroi.levar(jogo.cenario.livre(l + Vector2(0, 1.5)))
	await _quadros(2)
	await _ir(l, 0.1, 40)                       # empurra ate encostar
	await _quadros(4)
