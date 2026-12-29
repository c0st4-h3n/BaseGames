extends "res://testes/jogo_base.gd"
## As vilas prontas: montam inteiras nas quatro estacoes, funcionam, e visitar nunca toca na fazenda da pessoa.


func _montada(estacao: int) -> Mundo:
	var m := Mapa.new().mundo(load("res://dados/ajustes.tres"))
	Amostra.montar(m, estacao)
	return m


func teste_monta_inteira() -> void:
	for e in 4:
		var m := _montada(e)
		var nome: String = Ajustes.calendario().estacoes[e].nome
		for l in Amostra.OBRAS.strip_edges().split("\n") + (Amostra.DA_ESTACAO[e] as String).split("\n"):
			var p := l.split(" ")
			_igual(m.obras.id_em(Vector2i(int(p[1]), int(p[2]))), p[0], "%s: %s" % [nome, l])
		_igual(Calendario.estacao(m.relogio.dia), e, "%s: estacao" % nome)
		_igual([m.vila.estado.size(), m.vila.esperando], [16, ""], "%s: os dezesseis moram la" % nome)
		_igual([m.sinal().get("quando"), m.sinal().get("grandao")], ["hoje", Ajustes.calendario().estacoes[e].id], "%s: o grandao vem hoje" % nome)
		_certo(m.vila.proxima_festa().faltam in range(1, 5), "%s: e a festa vem logo (%s)" % [nome, m.vila.proxima_festa().faltam])
		_certo(Economia.soma(m.vila.banca) > 10 and Economia.soma(m.vila.mesa) > 0, "%s: banca cheia e mesa posta" % nome)
		_certo(m.cultivos.canteiros.keys().any(m.cultivos.pronto), "%s: tem o que colher" % nome)
		_igual(m.cultivos.canteiros.keys().filter(func(q: Vector2i) -> bool: return not m.na_estacao(m.cultivos.canteiros[q].cultivo)).size(), 0, "%s: so planta da estacao" % nome)


## As familias de todo tamanho, cada casa com quem trabalha, e o Joao no meio da terra que esta abrindo.
func teste_familias_e_obra() -> void:
	for e in 4:
		var m := _montada(e)
		var nome: String = Ajustes.calendario().estacoes[e].nome
		_igual(["vaca", "galinha", "ovelha"].map(m.vila.familia), [4, 3, 2], "%s: familias" % nome)
		for id: String in Amostra.FAMILIA:
			_certo(m.vila.nivel(id) >= m.vila.familia(id) - 1, "%s: %s tem amizade para a familia que tem" % [nome, id])
			_certo(m.vila.por_dia(id) >= m.vila.familia(id), "%s: %s faz hoje" % [nome, id])
			_certo(m.vila.casa_de(id) != Grade.NADA, "%s: casa de %s" % [nome, id])
		_igual(m.terras.em_obra.keys(), [Amostra.EM_OBRA], "%s: uma terra em obra" % nome)
		var agora := m.empreitada.agora()
		_certo(agora.id == Amostra.EM_OBRA and agora.feito > 0.25 and agora.feito < 0.85 and m.empreitada.alvo() != Grade.NADA, "%s: o Joao no meio do servico %s" % [nome, agora])
		var faltam := m.empreitada.faltam(Amostra.EM_OBRA)
		_certo(faltam[0] > 0 and faltam[0] < faltam[1], "%s: caiu uma parte %s" % [nome, faltam])
		var pequenos := m.objetos.em(Amostra.EM_OBRA).filter(m.pode_golpear)
		_certo(not pequenos.is_empty(), "%s: e tem o que a pessoa bater" % nome)
		for id: String in Amostra.MATERIAL:
			_certo(m.economia.total(id) > 0, "%s: %s na mochila" % [nome, id])
		_certo(m.por_que_nao_aumentar("ovelha") == "" and m.aumentar("ovelha"), "%s: da para aumentar a casa da Dalva: %s" % [nome, m.por_que_nao_aumentar("ovelha")])
		_igual(m.vila.por_dia("vaca"), 4 * int(Ajustes.familias().vaca.cada[1 if m.vila.estado.vaca.comeu else 0]) * (2 if m.dia_de_cancao() else 1), "%s: o leite do dia" % nome)
		for vizinho in m.vila.estado:           # ninguem chegou amanha
			_certo(m.vila.estado[vizinho].chegou <= m.relogio.dia, "%s: %s chegou no dia %d" % [nome, vizinho, m.vila.estado[vizinho].chegou])
		for dia in 3:
			m.dormir()
		_certo(m.terras.vivas.has(Amostra.EM_OBRA) and m.vila.familia("ovelha") == 3, "%s: em tres dias a terra abre e a familia cresce" % nome)


## A fabrica da amostra anda sozinha: o milho do caixote volta como coisa feita.
func teste_a_fabrica_anda() -> void:
	var m := _montada(0)
	for q: Vector2i in [Vector2i(13, 11), Vector2i(17, 11), Vector2i(21, 11)]:
		_certo(m.producao.tem_saida(q), "%s entrega na esteira" % m.obras.id_em(q))
	for dia in 3:                               # do jeito que a vila abre, e nos dias seguintes, sem ninguem por nada
		var broa: int = m.economia.caixote.broa
		var molho: int = m.economia.caixote.molho
		for i in 1200:
			m.producao.passo()
		_certo(m.economia.caixote.broa > broa and m.economia.caixote.molho > molho, "dia %d: saiu broa e molho sem ninguem carregar" % dia)
		m.dormir()


## Da para viver nela: dois dias com ataque, e a vila segue de pe.
func teste_vive() -> void:
	for e in 4:
		var m := _montada(e)
		m.dormir()
		_certo(m.estrago.vieram > 0, "teve ataque")
		m.dormir()
		m.dormir()
		_igual(m.vila.estado.size(), 16, "todos seguem la")


func _arquivos() -> Dictionary:
	var r := {}
	for x in DirAccess.get_files_at(Salvamento.pasta):
		r[x] = FileAccess.get_file_as_bytes(Salvamento.pasta.path_join(x)).hex_encode().md5_text()
	return r


func teste_visitar_nao_mexe_na_fazenda() -> void:
	Amostra.visitando = -1
	await _abrir()
	jogo.mundo.economia.moedas = 77
	jogo.mundo.aparencia.nome = "Bia"
	jogo.mundo.aparencia.pele = 6
	jogo._abrir_pausa()
	await _quadros(20)
	_certo(jogo.pausa._apagar.visible, "em casa da para recomecar")
	jogo.pausa.amostra.pressed.emit()
	await _quadros(3)
	_certo(jogo.telas[&"amostra"].visible and not jogo.pausa.visible, "escolhe a estacao")
	(jogo.telas[&"amostra"] as PainelAmostra).folhas[2].pressed.emit()
	for i in 60:
		await get_tree().process_frame
	_igual(Amostra.visitando, 2, "vai para o outono")
	_fechar()
	var antes := _arquivos()
	_certo(not antes.is_empty(), "a fazenda foi gravada antes de sair")
	await _abrir_de_novo()
	_igual([Calendario.estacao(jogo.mundo.relogio.dia), jogo.mundo.vila.estado.size()], [2, 16], "abriu a vila pronta")
	_igual([jogo.mundo.aparencia.nome, jogo.mundo.aparencia.pele], ["Bia", 6], "com a cara da pessoa")
	_certo(not jogo.telas[&"criar"].visible, "sem pedir para criar de novo")
	_certo(not jogo.pausa._apagar.visible, "la nao se apaga a fazenda de ninguem")
	# vive, constroi, olha as pecas, dorme, manda o app para o fundo
	jogo.mundo.economia.moedas = 1
	jogo.mundo.colher(jogo.mundo.cultivos.canteiros.keys().filter(jogo.mundo.cultivos.pronto)[0])
	jogo._abrir_construir()
	await _quadros(5)
	jogo._fechar_paineis()
	_certo(jogo.gravar(), "gravar la nao reclama")
	jogo._dormir(true)
	await _quadros(150)
	jogo.notification(NOTIFICATION_APPLICATION_PAUSED)
	jogo.notification(NOTIFICATION_APPLICATION_RESUMED)
	_igual(_arquivos(), antes, "nenhum arquivo da pessoa mudou")
	_fechar()
	# fechou o app no meio da visita: o jogo novo nao sabe de amostra nenhuma
	Amostra.visitando = -1
	await _abrir_de_novo()
	_igual([jogo.mundo.economia.moedas, jogo.mundo.relogio.dia, jogo.mundo.vila.estado.size()], [77, 1, 0], "a fazenda esta como ficou")
	_fechar()


func teste_volta_para_casa() -> void:
	Amostra.visitando = -1
	await _abrir()
	jogo.mundo.economia.moedas = 55
	_certo(jogo.gravar(), "grava")
	_fechar()
	Amostra.visitando = 0
	await _abrir_de_novo()
	jogo._abrir_pausa()
	await _quadros(5)
	jogo.pausa.amostra.pressed.emit()
	jogo.pausa.amostra.pressed.emit()           # dedo nervoso
	await _quadros(60)
	_igual(Amostra.visitando, -1, "um toque volta")
	_fechar()
	await _abrir_de_novo()
	_igual(jogo.mundo.economia.moedas, 55, "em casa")
	_fechar()


func _abrir_de_novo() -> void:
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(3)
