extends "res://testes/jogo_base.gd"
## O que a revisao independente quebrou na V0. Cada teste e um defeito que ja existiu.

var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()


## Uma fazenda ao anoitecer do ataque `qual`, com 24 plantas no ponto.
func _noite(semente: int, qual: int, plantas := 24) -> Mundo:
	var m := mapa.mundo(ajustes)
	m.semente = semente
	m.economia.terra = 36
	for d in range(1, 11):
		if Ataque.do_dia(semente, d).get("qual", 0) == qual:
			m.relogio.dia = d
	for i in plantas:
		var q := Vector2i(15 + i % 6, 13 + i / 6)
		m.cultivos.abrir(q)
		m.cultivos.plantar(q, "repolho")
	for id in m.economia.pecas:
		m.economia.pecas[id] = 99
	for p in ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	m.relogio.passos = m.relogio.duracao_dia - 1
	return m


## Uma volta fechada em torno do retangulo.
func _anel(m: Mundo, id: String, r: Rect2i) -> void:
	for y in range(r.position.y - 1, r.end.y + 1):
		for x in range(r.position.x - 1, r.end.x + 1):
			if not r.has_point(Vector2i(x, y)):
				m.construir(id, Vector2i(x, y))


func _correr_a_noite(m: Mundo) -> void:
	m.passo()
	for i in 600:
		if m.ataque.acabou:
			return
		m.passo()


func teste_a_noite_sempre_acaba() -> void:
	var presos := 0
	for semente in 24:
		for qual: int in [2, 3]:
			var m := _noite(semente, qual)
			m.construir("moinho", Vector2i(16, 9))
			_anel(m, "cerca", Rect2i(15, 13, 6, 4))
			_anel(m, "cerca", Rect2i(16, 9, 2, 2))
			_correr_a_noite(m)
			presos += int(m.ataque == null or not m.ataque.acabou)
	_igual(presos, 0, "noites que nao terminam com cerca em volta de tudo")


func teste_anel_de_vasos_nao_e_escudo() -> void:
	var ilesas := 0
	for semente in 12:
		var m := _noite(semente, 3)
		_anel(m, "vaso", Rect2i(15, 13, 6, 4))
		_correr_a_noite(m)
		ilesas += int(m.estrago.plantas == 0)
		_certo(m.estrago.cercas == 0, "vaso nao conta como cerca")
		var derrubou: int = m.estrago.enfeites
		m.dormir()
		_igual(m.obras.todas("vaso").filter(func(o: Dictionary) -> bool: return o.get("caida", false)).size(), 0, "de manha os %d vasos voltam" % derrubou)
	_igual(ilesas, 0, "noites sem estrago atras dos vasos")


func teste_uma_planta_nao_protege_o_caixote() -> void:
	var m := _noite(3, 2, 1)
	m.economia.caixote.broa = 20
	_correr_a_noite(m)
	_igual([m.estrago.plantas, m.estrago.itens, m.economia.caixote.broa], [0, 5, 15], "rouba ate 5 do caixote")


func teste_replay_do_roubo() -> void:
	var diferentes := 0
	for semente in 30:
		var m := _noite(semente, 2, 0)
		m.construir("moinho", Vector2i(16, 9))
		for x: Array in [[15, 8, 1], [15, 9, 0]]:
			m.construir("esteira", Vector2i(x[0], x[1]), x[2])
		m.economia.caixote.milho = 3 + semente % 4
		for i in semente:
			m.producao.passo()
		_correr_a_noite(m)
		var f := m.foto.duplicate(true)
		f.ate = m.relogio.duracao_dia
		var r := mapa.mundo(ajustes)
		r.de_dados(JSON.parse_string(JSON.stringify(f)))
		while not r.ataque.acabou:
			r.passo()
		diferentes += int(r.estrago != m.estrago or r.economia.caixote != m.economia.caixote or r.ataque.impressao() != m.ataque.impressao())
	_igual(diferentes, 0, "replays diferentes")


func teste_dormir_no_ultimo_instante_nao_pula_o_ataque() -> void:
	var m := _noite(5, 1)
	m.dormir()
	_igual(m.estrago.get("vieram", 0), 4, "o ataque aconteceu")


func teste_duas_linhas_trabalham() -> void:
	var m := mapa.mundo(ajustes)
	m.economia.pecas.esteira = 60
	m.economia.pecas.moinho = 2
	m.economia.sabe.esteira = true
	m.construir("moinho", Vector2i(16, 9))
	_igual(m.impede("moinho", Vector2i(16, 13)), "", "cabe o segundo moinho")
	m.construir("moinho", Vector2i(16, 13))
	for x: Array in [[15, 8, 1], [15, 9, 0], [14, 9, 1], [14, 10, 1], [14, 11, 1], [14, 12, 1], [14, 13, 0], [15, 13, 0]]:
		_igual(m.impede("esteira", Vector2i(x[0], x[1])), "", "esteira em %s" % [x])
		m.construir("esteira", Vector2i(x[0], x[1]), x[2])
	m.economia.caixote.milho = 40
	for i in 2400:
		m.producao.passo()
	var fez := [m.obras.em(Vector2i(16, 9)).saida.get("fuba", 0), m.obras.em(Vector2i(16, 13)).saida.get("fuba", 0)]
	_certo(fez.min() >= 8, "os dois moinhos trabalham: %s" % [fez])


func teste_socorro_com_maquina_rachada() -> void:
	var m := mapa.mundo(ajustes)
	m.com_ataques = false
	m.construir("moinho", Vector2i(16, 9))
	m.economia.pecas.moinho = 1
	m.construir("moinho", Vector2i(16, 9))
	var o := m.obras.em(Vector2i(16, 9))
	o.entrada["milho"] = 3
	o.rachada = true
	m.economia.moedas = 0
	for id in m.economia.sementes:
		m.economia.sementes[id] = 0
	m.dormir()
	_certo(Economia.soma(m.economia.sementes) > 0, "as sementes aparecem mesmo com milho preso na maquina rachada")


# ------------------------------------------------------------------ no jogo de verdade
func _ate(pronto: Callable, limite := 1500) -> bool:
	for i in limite:
		if pronto.call():
			return true
		await get_tree().process_frame
	return false


func _noite_no_jogo(qual: int) -> void:
	var m: Mundo = jogo.mundo
	m.semente = 7
	for d in range(1, 11):
		if Ataque.do_dia(7, d).get("qual", 0) == qual:
			m.relogio.dia = d
	m.relogio.passos = m.relogio.duracao_dia - 3


func teste_fechar_depois_que_o_ultimo_caiu() -> void:
	await _abrir()
	jogo.mundo.economia.pecas.besta = 4
	for q: Vector2i in [Vector2i(22, 11), Vector2i(15, 11), Vector2i(22, 15), Vector2i(15, 15)]:
		jogo.mundo.construir("besta", q)
	_noite_no_jogo(1)
	_certo(await _ate(func() -> bool: return jogo.assistir.aberto), "anoiteceu")
	var m: Mundo = jogo.mundo
	m.rapido = true
	while not m.ataque.acabou:
		m.passo()
	m.rapido = false
	var cairam: int = m.estrago.cairam
	_certo(cairam > 0, "caiu alguem")
	jogo.gravar()
	_fechar()
	await _abrir(false)
	_certo(await _ate(func() -> bool: return jogo.manha.visible), "o resumo vem mesmo assim")
	_igual([jogo.mundo.economia.mochila.raspa, jogo.relatorio.noites.size()], [cairam, 1], "com as raspas e o registro da noite")
	# e fechando com o resumo na tela, ele volta
	jogo.gravar()
	_fechar()
	await _abrir(false)
	_certo(jogo.manha.visible and not jogo.hud._area.visible, "o resumo volta ao reabrir")
	jogo.manha.fechou.emit()
	jogo.gravar()
	_fechar()
	await _abrir(false)
	_certo(not jogo.manha.visible, "lido uma vez, nao volta mais")
	_fechar()


func teste_o_fim_espera_a_resposta() -> void:
	await _abrir()
	jogo.mundo.com_ataques = false
	jogo.mundo.relogio.dia = 10
	jogo._dormir(true)
	_certo(await _ate(func() -> bool: return jogo.fim.visible), "o fim apareceu")
	_certo(not jogo.hud._recado.visible, "sem recado por cima")
	jogo.gravar()
	_fechar()
	await _abrir(false)
	_certo(jogo.fim.visible, "fechou sem responder: a pergunta volta")
	jogo.fim.fechou.emit()
	jogo.gravar()
	_fechar()
	await _abrir(false)
	_certo(not jogo.fim.visible, "respondeu: nao volta")
	_fechar()


func teste_gesto_no_ar_quando_anoitece() -> void:
	await _abrir()
	_noite_no_jogo(1)
	var q: Vector2i = jogo.mundo.cultivos.canteiros.keys()[0]
	_certo(jogo.mundo.cultivos.pronto(q), "tem uma planta no ponto")
	_certo(await _ate(func() -> bool: return jogo.assistir.aberto), "anoiteceu")
	jogo._bater(Mira.COLHER, q, "repolho")
	_certo(jogo.mundo.cultivos.pronto(q), "a colheita que nao encostou a tempo nao vale")
	_fechar()


func teste_replay_com_cerca_em_tudo_abre_e_fecha() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas.cerca = 99
	m.economia.pecas.moinho = 1
	m.construir("moinho", Vector2i(16, 9))
	_anel(m, "cerca", Rect2i(16, 9, 2, 2))
	_anel(m, "cerca", Rect2i(17, 12, 3, 2))
	_noite_no_jogo(3)
	_certo(await _ate(func() -> bool: return jogo.assistir.aberto), "anoiteceu")
	jogo.assistir._velocidade = 4
	_certo(await _ate(func() -> bool: return jogo.manha.visible, 3000), "a noite ao vivo termina no resumo")
	jogo._ver_replay()
	_certo(jogo.assistir.replay, "o replay abre")
	jogo.assistir.fechar()
	_certo(jogo.hud._area.visible and jogo.heroi.visible, "e volta para a fazenda")
	# dois dedos: um na linha do tempo, outro em Fechar
	jogo.assistir.painel.quis_ir.emit(0.5, true)
	jogo.assistir.painel.tocou_pausa.emit()
	_fechar()


func teste_app_fora_da_frente_para_o_dia() -> void:
	await _abrir()
	await _quadros(5)
	jogo.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	var antes: int = jogo.mundo.relogio.passos
	await _quadros(60)
	_igual(jogo.mundo.relogio.passos, antes, "com a barra de avisos aberta, o dia espera")
	jogo.notification(NOTIFICATION_APPLICATION_FOCUS_IN)
	await _quadros(60)
	_certo(jogo.mundo.relogio.passos > antes, "e segue quando volta")
	_fechar()


func teste_construiu_em_cima_do_heroi_cercado() -> void:
	await _abrir()
	jogo.mundo.economia.pecas.vaso = 200
	var q := Vector2i(24, 14)
	for y in range(-2, 3):
		for x in range(-2, 3):
			jogo.mundo.construir("vaso", q + Vector2i(x, y))
	jogo.heroi.levar(Grade.centro(q))
	_certo(not jogo.cenario.dentro(jogo.heroi.lugar()), "sai para um quadrado vazio")
	_fechar()
