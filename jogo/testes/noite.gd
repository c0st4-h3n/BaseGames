extends "res://testes/jogo_base.gd"
## A noite dos Ressecados pela tela, com toques de verdade: ajudar na rua, olhar da janela, dormir, ver de novo.

const Botao := PainelAssistir.Modo


## Com uma defesa pequena, a uns passos de anoitecer.
func _preparar(qual: int, defesa := true) -> Mundo:
	await _abrir()
	var m: Mundo = jogo.mundo
	for q: Vector2i in m.cultivos.canteiros.keys():
		m.cultivos.canteiros[q].molhado = true
	if defesa:
		for id: String in ["besta", "cerca", "moinho", "isca", "esguicho", "vaso"]:
			m.economia.pecas[id] = 20
		m.construir("moinho", Vector2i(16, 9))
		for q: Vector2i in [Vector2i(22, 12), Vector2i(14, 12)]:
			_certo(m.construir("besta", q), "besta em %s" % q)
		for y in 6:
			m.construir("cerca", Vector2i(24, 10 + y))
			m.construir("cerca", Vector2i(12, 10 + y))
	m.semente = 7
	m.relogio.dia = Ataque.dia_do(7, qual)
	m.relogio.passos = m.relogio.duracao_dia - 3
	return m


func _anoitecer() -> void:
	for i in 80:
		if jogo.assistir.aberto:
			break
		await _quadros(1)
	_certo(jogo.assistir.aberto and not jogo.assistir.replay, "anoiteceu")


## Uma noite escolhida, no jogo aberto.
func _noite(quem: Dictionary, passos := 0) -> Mundo:
	var m: Mundo = jogo.mundo
	var onda := {dia = m.relogio.dia, semente = 11, qual = 3, lados = [1], farelos = 0, torroes = 0, cascas = 0, poeiras = 0, grandao = "", vida_grandao = 0}
	onda.merge(quem, true)
	m.relogio.passos = m.relogio.duracao_dia
	m._vir(onda)
	for i in passos:
		m.passo()
	return m


## A pessoa: anda com o direcional ate onde vale a pena e aperta o botao grande com o dedo. Para quando `ate` disser.
func _jogar(ate: Callable, limite := 9000) -> int:
	var a: Assistir = jogo.assistir
	var j := Ajudante.new(a.mundo)
	var toques := 0
	for i in limite:
		if not a.aberto or ate.call():
			break
		if a.mundo.em_ataque() and i % 6 == 0:
			var aqui: Vector2 = jogo.heroi.lugar()
			j.pensar(aqui)
			var perto: bool = j.quer != &"" and aqui.distance_to(j.alvo) < Ajudante.CHEGA.get(j.quer, 1.3)
			_empurrar((j.alvo - aqui).normalized() if j.quer != &"" and not perto else Vector2.ZERO)
			if perto and not jogo.heroi.ocupado() and a.mundo.ajuda_possivel(aqui).get("tipo", &"") == j.quer:
				_empurrar(Vector2.ZERO)
				await _dedo([a.painel._acao.get_global_rect().get_center()])
				toques += 1
				continue
		await _quadros(1)
	_empurrar(Vector2.ZERO)
	return toques


## A noite como esta guardada, refeita passo a passo: {passo: impressao}.
func _refeita(m: Mundo) -> Dictionary:
	var f := m.foto.duplicate(true)
	f.ate = m.relogio.duracao_dia
	var r: Mundo = jogo.mapa.mundo(m.ajustes)
	_certo(r.de_dados(JSON.parse_string(JSON.stringify(f))), "a foto abre")
	var saida := {fim = r}
	while r.em_ataque():
		r.passo()
		saida[r.ataque.passos] = r.ataque.impressao()
	return saida


func _lembrar(m: Mundo, visto: Dictionary) -> void:
	jogo.assistir.quadro.connect(func(_d: float) -> void:
		if m.ataque != null and not visto.has(m.ataque.passos):
			visto[m.ataque.passos] = m.ataque.impressao())


func _comparar(visto: Dictionary, refeita: Dictionary) -> void:
	var diferentes := []
	for p: int in visto:
		if p > 0 and refeita.has(p) and refeita[p] != visto[p]:
			diferentes.append(p)
	diferentes.sort()
	_certo(diferentes.is_empty(), "o replay conta outra noite a partir do passo %s" % [diferentes.slice(0, 1)])


# ------------------------------------------------------------------ na rua
func teste_noite_inteira_ajudando() -> void:
	var m: Mundo = await _preparar(3)
	m.economia.mochila.apito = 0
	await _anoitecer()
	var a: Assistir = jogo.assistir
	_certo(a.na_rua and jogo.heroi.visible and a.ajudando.luz.visible, "a pessoa fica na rua, com a lanterna")
	_certo(not jogo.hud._area.visible, "os controles do dia somem")
	_certo(not a.painel._apito.visible, "sem apito nao tem botao")
	var visto := {}
	_lembrar(m, visto)
	var toques := await _jogar(func() -> bool: return m.ataque == null or m.ataque.acabou)
	_certo(m.ajudas.size() >= 5, "ajudou de verdade: %d ajudas em %d toques" % [m.ajudas.size(), toques])
	_certo(m.estrago.espantou > 0, "espantou alguem")
	var tipos := {}
	for x: Array in m.ajudas:
		tipos[x[1]] = tipos.get(x[1], 0) + 1
	var feitas := m.ajudas.size()
	var e := m.estrago.duplicate()
	_certo(await _esperar(func() -> bool: return jogo.manha.visible), "depois vem o resumo da manha")
	_certo(visto.size() > 300, "viu a noite inteira: %d passos" % visto.size())
	var refeita := _refeita(m)
	_comparar(visto, refeita)
	var r: Mundo = refeita.fim
	_igual([r.estrago.plantas, r.estrago.maquinas, r.estrago.itens, r.estrago.cairam, r.estrago.levantou], [e.plantas, e.maquinas, e.itens, e.cairam, e.levantou], "e termina igual")
	print("       ajudas %s em %d passos, %d de %d cairam" % [tipos, visto.size(), e.cairam, e.vieram])
	# a manha conta o que a pessoa fez
	_certo(jogo.manha._gente.get_child_count() >= 1, "voce ajudou")
	# e o replay mostra cada ajuda
	var partida := JSON.stringify(m.para_dados())
	var onde: Vector2 = jogo.heroi.lugar()
	await _quadros(60)
	await _apertar(jogo.manha._ver)
	_certo(a.aberto and a.replay and a.mundo != m, "abriu o replay")
	_igual(a.painel.linha.ajudas.size(), feitas, "uma marca por ajuda na linha do tempo")
	_certo(jogo.heroi.visible, "a pessoa aparece no replay")
	var primeira: Array = m.foto.ajudas[0]
	var fez := [false, INF]
	for i in 6000:
		if a.mundo.ataque.passos > primeira[0] + 3:
			break
		await _quadros(1)
		if jogo.heroi.ocupado():
			fez[0] = true
		if absi(a.mundo.ataque.passos - int(primeira[0])) <= 1:
			fez[1] = minf(fez[1], jogo.heroi.lugar().distance_to(Vector2(primeira[2], primeira[3]) / 1000.0))
	_certo(fez[0] and fez[1] < 0.8, "a pessoa do replay faz o gesto no lugar e na hora: %s" % [fez])
	_igual(a.mundo.ataque.roteiro.size(), feitas - 1, "e a ajuda vale no passo certo")
	var l: Rect2 = a.painel.linha.get_global_rect()
	await _dedo([Vector2(l.end.x - 14, l.get_center().y)])
	await _quadros(10)
	_igual([a.mundo.estrago.plantas, a.mundo.estrago.maquinas, a.mundo.estrago.cairam, a.mundo.ajudas.size()], [e.plantas, e.maquinas, e.cairam, feitas], "o replay termina igual")
	await _apertar(a.painel._sair)
	_certo(not a.aberto and jogo.heroi.lugar().distance_to(onde) < 0.3, "fechou, e a pessoa esta onde estava")
	_igual(JSON.stringify(m.para_dados()), partida, "ver o replay nao muda a partida")
	var antes: Vector2 = jogo.heroi.lugar()
	_empurrar(Vector2(0, 1))
	await _quadros(20)
	_empurrar(Vector2.ZERO)
	_certo(jogo.heroi.lugar().distance_to(antes) > 0.3, "e volta a andar de dia")
	_fechar()


func _esperar(pronto: Callable, limite := 1500) -> bool:
	for i in limite:
		if pronto.call():
			return true
		await _quadros(1)
	return false


## O direcional da noite anda com o dedo, e o toque adiantado espera a lanterna.
func teste_dedo_anda_e_toque_espera() -> void:
	await _abrir()
	await _quadros(5)
	var m := _noite({farelos = 6}, 150)
	var a: Assistir = jogo.assistir
	jogo.heroi.levar(Vector2(2, 3))
	var de: Vector2 = jogo.heroi.lugar()
	var d: Direcional = a.painel._rua.get_children().filter(func(c: Node) -> bool: return c is Direcional)[0]
	await _quadros(2)                          # a tela da noite acabou de abrir: os lugares ainda nao valem
	var joy := d.meio_na_tela()
	_certo(d.is_visible_in_tree() and d.get_global_rect().has_point(joy), "a noite tem o joystick na tela")
	await _dedo([joy, joy - Vector2(100, 0), joy - Vector2(100, 0)], 20)
	_certo(jogo.heroi.lugar().x < de.x - 0.5, "o direcional anda: %s para %s" % [de, jogo.heroi.lugar()])
	# perto de um Farelo
	for i in m.ataque.pos.size():
		if m.ataque.assustavel(i):
			jogo.heroi.levar(m.ataque.pos[i] + Vector2(-0.8, 0.0))
			break
	await _quadros(2)
	_igual(a.painel._acao_nome.text, "Espantar", "o botao diz o que faz")
	await _apertar(a.painel._acao)
	_igual(jogo.heroi.acao() != &"", true, "o gesto comeca na hora")
	await _quadros(20)
	_igual(m.ajudas.size(), 1, "e vale quando a mao encosta")
	_certo(m.ataque.espera(&"lanterna") > 0.5 and a.painel._anel._falta > 0.5, "o anel mostra a recarga")
	_certo(m.estrago.espantou > 0, "assustou")
	# de novo antes da hora: nao vale, e diz por que
	await _esperar(func() -> bool: return not jogo.heroi.ocupado())
	jogo.heroi.levar(Vector2(-6, 6))
	await _quadros(2)
	await _apertar(a.painel._acao)
	_igual([m.ajudas.size(), a.painel._frase.text], [1, m.por_que_nao_ajudar(&"lanterna", jogo.heroi.lugar())], "explica")
	_fechar()


## Os bichos passam em volta: nenhum e desenhado em cima da pessoa.
func teste_ninguem_encosta_na_pessoa() -> void:
	await _abrir()
	var m := _noite({farelos = 8, cascas = 3, torroes = 2, grandao = "verao", vida_grandao = 40}, 120)
	var a: Assistir = jogo.assistir
	var menor := {}
	for volta in 5:
		for i in m.ataque.pos.size():
			if m.ataque.estado[i] == Ataque.Estado.ANDANDO:
				var rumo := Vector2(sin(m.ataque.giro[i]), cos(m.ataque.giro[i]))
				jogo.heroi.levar(m.ataque.pos[i] + rumo * 2.6)  # bem no caminho
				break
		await _quadros(20)
		for q in 90:
			await _quadros(1)
			for i in a.invasao.ressecados.vivos.size():
				var v: Ressecados.Vivo = a.invasao.ressecados.vivos[i]
				if m.ataque.estado[i] == Ataque.Estado.ANDANDO and v.pose != "" and v.preso == Vector2.INF:
					var d := Vector2(v.lugar.origin.x, v.lugar.origin.z).distance_to(jogo.heroi.lugar())
					menor[m.ataque.tipo[i]] = minf(menor.get(m.ataque.tipo[i], INF), d)
	for t: int in menor:
		_certo(menor[t] > Ressecados.FOLGA[t] * 0.6, "%s chegou a %.2f m" % [Assistir.ROSTO[t], menor[t]])
	_certo(jogo.heroi.visible, "e a pessoa segue em pe")
	_fechar()


# ------------------------------------------------------------------ fechar no meio
func teste_fechar_o_jogo_no_meio_da_noite() -> void:
	var m: Mundo = await _preparar(2)
	await _anoitecer()
	await _jogar(func() -> bool: return m.ajudas.size() >= 2)
	await _quadros(45)                          # a ajuda se guarda sozinha meio segundo depois
	var guardou: Dictionary = Salvamento.new().ler()
	_certo(guardou.mundo.get("ajudas", guardou.mundo.get("foto", {}).get("ajudas", [])).size() >= 2 or JSON.stringify(guardou.mundo).count("lanterna") >= 1, "guardou sem precisar pedir")
	jogo.gravar()
	var antes := [m.ataque.passos, m.ataque.impressao(), m.ajudas.duplicate(true), m.estrago.duplicate()]
	var onde: Vector2 = jogo.heroi.lugar()
	_fechar()
	await _abrir(false)
	m = jogo.mundo
	var a: Assistir = jogo.assistir
	_certo(a.aberto and not a.replay and a.na_rua and jogo.heroi.visible, "volta no meio da noite, na rua")
	_certo(m.ataque.passos - antes[0] < 6, "no mesmo instante: %d, era %d" % [m.ataque.passos, antes[0]])
	_igual([m.ajudas, m.estrago.espantou], [antes[2], antes[3].espantou], "com as mesmas ajudas")
	_certo(jogo.heroi.lugar().distance_to(onde) < 0.4, "no mesmo lugar")
	var visto := {}
	_lembrar(m, visto)
	await _jogar(func() -> bool: return m.ataque == null or m.ataque.acabou or m.ajudas.size() >= antes[2].size() + 2)
	await _quadros(30)
	_comparar(visto, _refeita(m))
	_fechar()


# ------------------------------------------------------------------ de casa
func teste_entrar_sair_e_dormir() -> void:
	var m: Mundo = await _preparar(2)
	await _anoitecer()
	var a: Assistir = jogo.assistir
	await _apertar(a.painel._janela)
	_certo(not a.na_rua and not jogo.heroi.visible and not a.ajudando.luz.visible, "entrou em casa")
	_igual(a.painel.modo, Botao.JANELA, "olhando da janela")
	_certo(not a.painel._rua.visible, "sem direcional nem botao grande")
	await _apertar(a.painel._velocidade[0])
	await _apertar(a.painel._velocidade[0])
	_igual(a._velocidade, 4, "4x")
	await _dedo([Vector2(800, 400), Vector2(600, 400)])
	_certo(a.painel._seguir.visible, "arrastou, a camera e da pessoa")
	await _apertar(a.painel._seguir)
	_certo(a._segue, "e volta a seguir")
	_igual(m.ajudas.size(), 0, "de casa nao se ajuda")
	await _apertar(a.painel._sair_para_a_rua)
	_certo(a.na_rua and jogo.heroi.visible and a._velocidade == 1, "saiu de novo, na velocidade normal")
	_certo(jogo.heroi.lugar().distance_to(jogo._lugar_porta) < 1.0, "pela porta")
	await _apertar(a.painel._janela)
	await _apertar(a.painel._sair)
	_certo(await _esperar(func() -> bool: return jogo.manha.visible), "Dormir pula para o resumo")
	_igual([m.relogio.dia, m.ataque, jogo.heroi.visible], [Ataque.dia_do(7, 2) + 1, null, true], "o dia seguinte")
	jogo.manha.fechou.emit()
	_igual(jogo.heroi._segurando, "", "e guardou a lanterna")
	_fechar()


## Anoiteceu com a pessoa dentro de casa: comeca olhando pela janela.
func teste_anoitecer_dentro_de_casa() -> void:
	await _abrir()
	jogo.por_dentro.aberto = true
	_noite({farelos = 3})
	_certo(jogo.assistir.aberto and not jogo.assistir.na_rua and not jogo.heroi.visible, "olha da janela")
	await _quadros(20)
	await _apertar(jogo.assistir.painel._sair_para_a_rua)
	_certo(jogo.assistir.na_rua, "e da para sair")
	_fechar()


# ------------------------------------------------------------------ as ajudas que faltam
func teste_apito() -> void:
	await _abrir()
	var m := _noite({farelos = 5, grandao = "outono", vida_grandao = 40}, 200)
	var a: Assistir = jogo.assistir
	await _quadros(3)
	_certo(not a.painel._apito.visible, "sem apito, sem botao")
	a.painel.apitou.emit()
	await _quadros(20)
	_igual(m.ajudas.size(), 0, "e nada acontece")
	_igual(m.ajudar(&"apito", jogo.heroi.lugar()), false, "nem pela regra")
	m.ataque._apitos = 2
	m.economia.mochila.apito = 2
	await _quadros(3)
	await _apertar(a.painel._apito)
	await _quadros(20)
	_igual([m.ajudas.size(), m.economia.total("apito")], [1, 1], "apitou, e gastou um")
	var g := m.ataque.tipo.find(Ataque.Tipo.GRANDAO)
	_certo(m.ataque.susto[g] > m.ataque.passos, "o Grandao ficou tonto")
	_certo(a.invasao.ressecados.vivos[g].pose.begins_with("cair_"), "e balanca: %s" % a.invasao.ressecados.vivos[g].pose)
	_fechar()


func teste_levantar_e_recarregar() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas.cerca = 9
	m.economia.pecas.besta = 2
	m.construir("besta", Vector2i(14, 12))
	for y in 5:
		m.construir("cerca", Vector2i(24, 11 + y))
	_noite({torroes = 3}, 0)
	while m.em_ataque() and m.ataque.caidas.is_empty():
		m.passo()
	var q: Vector2i = m.ataque.caidas.keys()[0]
	for i in 60:                                # espera quem derrubou passar
		m.passo()
	var a: Assistir = jogo.assistir
	jogo.heroi.levar(Grade.centro(q) + Vector2(-1.0, 0.4))
	await _quadros(3)
	_igual(a.painel._acao_nome.text, "Levantar", "a cerca caida")
	await _apertar(a.painel._acao)
	await _quadros(30)
	_igual([m.estrago.levantou, m.obras.em(q).has("caida")], [1, false], "ficou de pe")
	jogo.heroi.levar(Obras.meio(m.obras.em(Vector2i(14, 12))) + Vector2(0, 1.2))
	await _quadros(3)
	_igual(a.painel._acao_nome.text, "Recarregar", "a besta")
	await _apertar(a.painel._acao)
	await _quadros(30)
	_igual(m.ajudas.map(func(x: Array) -> String: return x[1]), ["levantar", "recarregar"], "as duas valeram")
	await _quadros(30)
	_certo(a.painel._anel._falta > 0.5, "o anel mostra a besta esperando")
	_fechar()


# ------------------------------------------------------------------ a primeira noite
## Duas frases, um alvo por vez, sem defesa nenhuma na fazenda.
func teste_primeira_noite_sem_defesa() -> void:
	var m: Mundo = await _preparar(1, false)
	await _anoitecer()
	var a: Assistir = jogo.assistir
	await _quadros(260)
	_certo("lanterna" in a.painel._fixa[1], "ensina a lanterna: %s" % a.painel._fixa[1])
	_certo(await _esperar(func() -> bool: return jogo.efeitos._seta.visible, 1200), "aponta um Farelo")
	await _jogar(func() -> bool: return m.ajudas.size() >= 1)
	await _quadros(5)
	_certo(a.painel._fixa[1] != "" and not "Chegue perto de um Farelo" in a.painel._fixa[1], "passa para a segunda: %s" % a.painel._fixa[1])
	await _jogar(func() -> bool: return m.ataque == null or m.ataque.acabou)
	_certo(await _esperar(func() -> bool: return jogo.manha.visible), "a noite termina")
	_igual(m.estrago.cairam, 0, "sem besta ninguem cai")
	_fechar()


# ------------------------------------------------------------------ os inimigos
func teste_arte_dos_inimigos() -> void:
	var tem := {}
	for nome in Ressecados.NOMES:
		tem[nome] = Materiais.malhas("res://arte/%s.glb" % nome)
	var pede := {farelo = {andar = 6, comer = 2, cheio = 6, cair = 4}, torrao = {andar = 6, bater = 3, cair = 4},
		casca = {andar = 8, bater = 3, quebra = 4, nua = 6, bater_nua = 3, cair = 5}, poeira = {voar = 6, levar = 6, cair = 5}, grandao = {andar = 8, bater = 6, cair = 8}}
	for nome: String in pede:
		for pose: String in pede[nome]:
			for k: int in pede[nome][pose]:
				_certo(tem[nome].has("%s_%d" % [pose, k]), "%s sem %s_%d" % [nome, pose, k])
	for e: String in Ataque.GRANDOES:
		_certo(tem.grandao.has("Grandao_chapeu_" + e), "chapeu de %s" % e)


func teste_grandao_das_quatro_estacoes() -> void:
	for e: String in Ataque.GRANDOES:
		await _abrir()
		var m := _noite({farelos = 3, cascas = 1, poeiras = 1, grandao = e, vida_grandao = 30}, 60)
		var a: Assistir = jogo.assistir
		var r := a.invasao.ressecados
		var g := m.ataque.tipo.find(Ataque.Tipo.GRANDAO)
		var poses := {}
		for i in 900:
			await _quadros(1)
			poses[r.vivos[g].pose if g < r.vivos.size() else ""] = true
			if i == 500:
				a._velocidade = 4
		_certo(range(8).all(func(k: int) -> bool: return poses.has("andar_%d" % k)), "%s anda em todas as poses: %s" % [e, poses.keys()])
		_igual(r._chapeus.quantas("Grandao_chapeu_" + e), 1, "com o chapeu de %s" % e)
		m.ataque.vida[g] = 1
		m.ataque.casca[g] = 0
		m.ataque.flechas.append({de = m.ataque.pos[g], q = Grade.NADA, quem = g, sai = m.ataque.passos, chega = m.ataque.passos + 1})
		m.ataque._jurado[g] += 5
		await _quadros(12)
		_igual(m.ataque.estado[g] == Ataque.Estado.CAINDO and m.estrago.venceu, true, "%s caiu" % e)
		await _quadros(120)
		_igual(r.vivos[g].pose, "cair_7", "virou um monte")
		_igual(r._chapeus.quantas("Grandao_chapeu_" + e), 1, "com o chapeu em cima")
		if e == "primavera":
			_igual(m.ataque.tipo.count(Ataque.Tipo.FARELO), 6, "e soltou tres filhotes")
		_fechar()


# ------------------------------------------------------------------ peso e limpeza
func teste_vinte_inimigos_nao_pesam() -> void:
	await _abrir()
	jogo.mundo.economia.terra = 36
	jogo.mundo.economia.caixote.milho = 9
	for id: String in ["moinho", "forno"]:
		jogo.mundo.economia.pecas[id] = 2
	for q: Vector2i in [Vector2i(16, 9), Vector2i(20, 9)]:
		jogo.mundo.construir("moinho", q)
	for k in 30:
		jogo.mundo.abrir(Vector2i(16 + k % 6, 12 + k / 6))
		jogo.mundo.cultivos.plantar(Vector2i(16 + k % 6, 12 + k / 6), "milho")
	var m := _noite({farelos = 10, torroes = 3, cascas = 4, poeiras = 3, lados = [1, 3], grandao = "verao", vida_grandao = 60}, 120)
	var a: Assistir = jogo.assistir
	await _quadros(30)
	var na_tela: int = range(m.ataque.pos.size()).filter(func(i: int) -> bool: return m.ataque.na_fazenda(i)).size()
	_certo(na_tela >= 18, "todos na fazenda: %d" % na_tela)
	var pior := 0.0
	var soma := 0.0
	for i in 240:
		await _quadros(1)
		var hora := Time.get_ticks_usec()
		a.invasao.desenhar(0.5, 0.016)
		a._confusao()
		var ms := (Time.get_ticks_usec() - hora) / 1000.0
		soma += ms
		pior = maxf(pior, ms)
	print("       desenhar 21 inimigos: %.2f ms em media, %.2f no pior" % [soma / 240.0, pior])
	_certo(soma / 240.0 < 3.0, "media de %.2f ms" % (soma / 240.0))
	var lotes := 0
	for l: Lotes in [a.invasao._coisas, a.invasao._brilho, a.invasao._chao, a.invasao.ressecados._chapeus] + a.invasao.ressecados._lotes.values():
		lotes += l.acesos()
	_certo(lotes < 45, "chamadas de desenho da noite: %d" % lotes)
	_fechar()


func teste_oito_noites_sem_sobra() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas.besta = 3
	m.construir("besta", Vector2i(22, 12))
	var nos := []
	var soltos := []
	var lotes := []                             ## um por pose que ja apareceu: tem fim
	for k in 8:
		m.semente = 7
		m.economia.mochila.apito = 1
		m.relogio.dia = Ataque.dia_do(7, 7 - k % 2) # a mais cheia de bichos e a do Grandao
		m.relogio.passos = m.relogio.duracao_dia - 1
		m.passo()
		jogo.assistir._velocidade = 4
		await _jogar(func() -> bool: return m.ataque == null or m.ataque.passos > 260)
		if jogo.assistir.na_rua and not m.ataque.acabou:
			await _apertar(jogo.assistir.painel._janela)
			await _quadros(15)
			await _apertar(jogo.assistir.painel._sair)
		_certo(await _esperar(func() -> bool: return jogo.manha.visible), "noite %d: amanheceu" % (k + 1))
		await _quadros(60)
		jogo.manha._ver.pressed.emit()
		await _quadros(40)
		jogo.assistir.fechar()
		await _quadros(60)
		nos.append(jogo.find_children("*", "", true, false).filter(func(n: Node) -> bool: return not n is MultiMeshInstance3D).size())
		lotes.append(jogo.find_children("*", "MultiMeshInstance3D", true, false).size())
		soltos.append(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	_igual(nos.slice(6), nos.slice(4, 6), "no sobrando: %s" % [nos]) # o resumo da manha muda com a noite, e elas se alternam
	_certo(lotes[7] - lotes[5] <= 4, "lotes sem fim: %s" % [lotes])
	_igual(soltos[7], soltos[1], "no solto: %s" % [soltos])
	print("       pecas por noite %s, lotes %s" % [nos, lotes])
	_fechar()


# ------------------------------------------------------------------ a manha
func teste_manha_cabe_e_conta() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.foto = {ajudas = [[10, "recarregar", 0, 0], [40, "recarregar", 0, 0]]}
	for id: String in ["tatu", "capivara", "angola", "tamandua"]:
		m.vila.tarefas[id] = Grade.NADA
	var tela := Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size)
	var tudo := {dia = 53, lados = [0, 1], vieram = 21, cairam = 17, plantas = 12, maquinas = 2, itens = 5, cercas = 6, enfeites = 3, iscas = 1, raspas = 22,
		grandao = "inverno", venceu = true, ajudas = 14, levantou = 3, espantou = 7, devolveu = 2}
	jogo.manha.abrir(tudo, m.ajustes, "Dia 54. 12 plantas cresceram, 12 no ponto de colher, 3 sem água não cresceram.\nApareceram pegadas secas na beirada esquerda da fazenda…", m)
	await _quadros(60)
	_certo(tela.encloses(jogo.manha.get_global_rect()), "cabe com tudo de uma vez: %s" % jogo.manha.get_global_rect())
	_igual(jogo.manha._linhas.get_child_count(), 6, "seis cartoes")
	_igual(jogo.manha._gente.get_child_count(), 2, "voce e a vila")
	# de uma partida antiga, sem os campos novos
	m.vila.tarefas.clear()
	jogo.manha.abrir({cairam = 4, vieram = 4, plantas = 0, maquinas = 0, itens = 0, cercas = 0}, m.ajustes, "", null)
	await _quadros(3)
	_igual([jogo.manha._linhas.get_child_count(), jogo.manha._gente.visible], [1, false], "so o que aconteceu")
	_fechar()
