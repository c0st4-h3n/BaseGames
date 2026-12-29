extends "res://testes/jogo_base.gd"
## A casa por dentro, com toque de verdade: a porta, cada movel, arrumar e desfazer, dormir, a noite de ataque e o peso.

const C := preload("res://testes/casa_estados.gd")


func _dentro() -> PorDentro:
	return jogo.por_dentro


## Vai ate a porta de fora e entra pelo botao pequeno, com o dedo.
func _entrar() -> void:
	jogo.heroi.levar(jogo._lugar_porta + Vector2(0, 0.5))
	await _ir(jogo._lugar_porta + Vector2(0, 0.1))
	await _quadros(4)
	_igual(jogo._segunda, &"entrar", "na porta, o botao pequeno entra")
	await _apertar(jogo.hud._segunda)
	await _esperar_porta(true)


func _esperar_porta(aberto: bool) -> void:
	for i in 300:
		await get_tree().process_frame
		if _dentro().aberto == aberto and not _dentro().passando() and not jogo.heroi.ocupado():
			return
	_certo(false, "a porta nao terminou de %s" % ("abrir" if aberto else "fechar"))


func _parado() -> void:
	for i in 400:
		await get_tree().process_frame
		if not jogo.heroi.ocupado():
			break
	await _quadros(3)


func teste_a_porta() -> void:
	await _abrir()
	await _entrar()
	var d := _dentro()
	_certo(d.visible and d.quarto.camera.current, "a camera e a do quarto")
	for no in jogo.get_children():
		if no is Node3D and no not in [d, jogo.heroi, jogo.efeitos]:
			_certo(not no.visible, "%s e de fora e continua aparecendo" % no.name)
	var h: Vector2 = jogo.heroi.lugar()
	_certo(not d.chao.dentro(h, 0.1), "parou num lugar livre do quarto: %s" % (h - d.chao.origem))
	# anda, e a parede segura
	for lado: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		_empurrar(lado)
		await _quadros(150)
		var l: Vector2 = jogo.heroi.lugar() - d.chao.origem
		_certo(absf(l.x) < 4.0 and absf(l.y) < 3.0, "a parede segura quem anda para %s: %s" % [lado, l])
	_empurrar(Vector2.ZERO)
	_certo(not jogo.hud._rola.visible, "dentro de casa nao se planta: a barra some")
	# volta pela porta, com o botao grande
	await _ir(d.chao.origem + MovelQuarto.PORTA + Vector2(0, 0.55))
	await _quadros(3)
	_igual(jogo._mira.acao, &"sair", "na porta, o botao grande sai")
	await _apertar(jogo.hud._acao)
	await _esperar_porta(false)
	_certo(jogo.ambiente.camera.current and jogo.hud._rola.visible, "voltou a camera e a barra de fora")
	_certo(jogo.heroi.lugar().distance_to(jogo._lugar_porta) < 0.6, "saiu na porta")
	_certo(jogo.roca.visible and jogo.roca.process_mode != Node.PROCESS_MODE_DISABLED, "a roca voltou")
	_fechar()


## Entrar e sair muitas vezes nao deixa no, ligacao nem gente surda para tras.
func teste_trinta_vezes() -> void:
	await _abrir()
	C.mobiliar(jogo.mundo)
	await _entrar()
	_dentro().sair()
	await _esperar_porta(false)
	await _quadros(30)
	var nos := get_tree().get_node_count()
	var orfaos: float = Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	var ouvintes := Compasso.bateu.get_connections().size()
	var de_construir: int = jogo.hud.quis_construir.get_connections().size()
	for i in 30:
		_dentro().entrar(jogo.heroi)
		await _esperar_porta(true)
		_dentro().sair()
		await _esperar_porta(false)
	await _quadros(30)
	_certo(get_tree().get_node_count() <= nos, "nos depois de 30 vezes: eram %d, sao %d" % [nos, get_tree().get_node_count()])
	_igual(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT), orfaos, "orfaos depois de 30 vezes")
	_igual(Compasso.bateu.get_connections().size(), ouvintes, "ouvintes do Compasso")
	_igual(jogo.hud.quis_construir.get_connections().size(), de_construir, "o botao de construir")
	_certo(jogo.hud.quis_construir.is_connected(jogo._abrir_construir), "o botao de construir voltou a construir")
	_certo(_dentro()._fora.is_empty() and _dentro()._surdos.is_empty() and _dentro()._parados.is_empty(), "nada ficou escondido")
	_fechar()


## O dedo em cada movel: o personagem faz o gesto e a peca responde.
func teste_mexer_em_cada_movel() -> void:
	await _abrir()
	C.mobiliar(jogo.mundo)
	await _entrar()
	var d := _dentro()
	jogo.heroi.levar(d.chao.origem + Vector2(0.5, 0.9))
	await _quadros(90)
	var mexidos := {}
	for m: Dictionary in jogo.mundo.casa.todos():
		if not PorDentro.USOS.has(m.id) or m.id in ["cadeira", "sofa"] or mexidos.has(m.id):
			continue
		var x: Construcao = jogo.mundo.ajustes.construcao(m.id)
		var c := MovelPecas.meio(m.q)
		var p := d.quarto.na_tela(Vector3(c.x, 1.28 if x.parede else 0.45, c.y - (0.45 if x.parede else 0.0)))
		var em := d.movel_em(p)
		_igual(em.get("id"), m.id, "o dedo em cima de %s" % m.id)
		if not Rect2(60, 130, 1250, 560).has_point(p) or _coberto(p):
			d.usar(em)                          # atras dos controles: anda ate la quem joga
		else:
			await _dedo([p])
		_certo(jogo.heroi.ocupado(), "%s: o personagem nao se mexeu" % m.id)
		await _parado()
		mexidos[m.id] = true
	_igual(mexidos.size(), PorDentro.USOS.size() - 2, "moveis que se usam")
	_certo(d.pecas.tocando and d.musica() != "dentro", "o radio ligou")
	_certo(not d.pecas.apagadas.is_empty(), "a luminaria apagou")
	# o radio passa por todas e desliga
	var radio: Dictionary = jogo.mundo.casa.moveis[Vector2i(6, 2)]
	for i in PorDentro.ESTACOES.size() - 1:
		d.usar(radio)
		await _parado()
	_certo(not d.pecas.tocando and d.musica() == "dentro", "o radio desligou")
	_fechar()


func _coberto(p: Vector2) -> bool:
	return [jogo.hud._acao, jogo.hud._segunda, jogo.hud.direcional].any(func(c: Control) -> bool: return c.is_visible_in_tree() and c.get_global_rect().has_point(p))


func teste_sentar_e_levantar() -> void:
	await _abrir()
	C.mobiliar(jogo.mundo)
	await _entrar()
	var d := _dentro()
	var sofa: Dictionary = jogo.mundo.casa.moveis[Vector2i(5, 2)]
	await _ir(d.chao.origem + MovelPecas.meio(Vector2i(5, 3)))
	await _quadros(60)
	await _dedo([d.quarto.na_tela(Vector3(MovelPecas.meio(sofa.q).x, 0.45, MovelPecas.meio(sofa.q).y))])
	await _quadros(20)
	_certo(jogo.heroi.pousado() and jogo.heroi._corpo.tocando() == &"sentar", "sentou no sofa")
	_certo(not jogo.heroi.ocupado(), "sentado, os botoes respondem")
	_empurrar(Vector2.DOWN)
	await _quadros(30)
	_empurrar(Vector2.ZERO)
	await _quadros(4)
	_certo(not jogo.heroi.pousado() and not d.chao.dentro(jogo.heroi.lugar(), 0.1), "empurrar o direcional levanta, num lugar livre")
	_fechar()


func _abrir_arrumar() -> MovelPainel:
	await _apertar(jogo.hud._construir)
	await _quadros(20)
	var p := _dentro().painel
	_certo(p.visible and not jogo.construir.aberto, "dentro de casa, o martelo arruma os moveis")
	return p


## Espera o pulinho do botao acabar, como quem olha antes de tocar.
func _tocar_em(c: Control) -> void:
	await _quadros(24)
	for s: Node in c.get_tree().root.find_children("*", "ScrollContainer", true, false):
		if s.is_ancestor_of(c):                 # rola a lista ate ele aparecer
			(s as ScrollContainer).ensure_control_visible(c)
			await _quadros(2)
	await _apertar(c)


func _ponto(q: Vector2i, id: String) -> Vector2:
	var c := MovelPecas.meio(q)
	return _dentro().quarto.na_tela(Vector3(c.x, 1.28, -2.98) if jogo.mundo.ajustes.construcao(id).parede else Vector3(c.x, 0, c.y))


func teste_arrumar() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.economia.pecas["cadeira"] = 1
	m.economia.moedas = 200
	m.economia.mochila["tinta"] = 2
	await _entrar()
	var p := await _abrir_arrumar()
	await _quadros(40)
	_certo(not jogo.heroi.visible, "quem arruma sai da frente")
	# a que ja e da pessoa: toca no cartao, escolhe o lugar no quarto, poe
	await _tocar_em(p._cartoes["cadeira"])
	_igual(p.na_mao.get("id"), "cadeira", "a cadeira veio para a mao")
	_certo(m.casa.todos().is_empty(), "ainda nao pos nada")
	await _quadros(8)
	await _dedo([_ponto(Vector2i(2, 4), "cadeira")])
	_igual(p.na_mao.q, Vector2i(2, 4), "a cadeira foi para onde o dedo tocou")
	await _tocar_em(p._acoes[&"girar"])
	await _tocar_em(p._acoes[&"por"])
	_igual([m.casa.moveis[Vector2i(2, 4)].id, m.casa.moveis[Vector2i(2, 4)].giro], ["cadeira", 1], "pos girada")
	_igual(m.economia.pecas["cadeira"], 0, "saiu da mao")
	# compra na hora
	await _tocar_em(p._cartoes["luminaria"])
	await _tocar_em(p._acoes[&"por"])
	_igual(m.casa.moveis.size(), 2, "comprou e pos a luminaria")
	_igual(m.economia.moedas, 200 - m.ajustes.construcao("luminaria").preco, "pagou")
	# o que nao da para pagar explica e nao entra
	await _tocar_em(p._cartoes["cama"])
	await _tocar_em(p._acoes[&"por"])
	_certo(m.casa.moveis.size() == 2 and "moeda" in p._frase.text, "sem moeda, explica: %s" % p._frase.text)
	await _tocar_em(p._acoes[&"deixar"])
	_certo(p.na_mao.is_empty(), "deixou para la")
	# escolhe no quarto e pinta
	await _quadros(8)
	await _dedo([_ponto(Vector2i(2, 4), "cadeira") - Vector2(0, 30)])
	_igual(p.escolhido.get("id"), "cadeira", "tocar no movel escolhe")
	await _tocar_em(p._acoes[&"cor"])
	await _quadros(20)
	await _tocar_em(p._bolotas[4])
	_igual([m.casa.moveis[Vector2i(2, 4)].cor, m.economia.total("tinta")], [3, 1], "pintou com uma tinta")
	await _tocar_em(p._bolotas[0])
	_igual([m.casa.moveis[Vector2i(2, 4)].cor, m.economia.total("tinta")], [-1, 1], "a cor de fabrica volta de graca")
	await _tocar_em(p._acoes[&"cor"])
	# guarda
	await _tocar_em(p._acoes[&"guardar"])
	_certo(not m.casa.moveis.has(Vector2i(2, 4)) and m.economia.pecas["cadeira"] == 1, "guardou, e voltou para a mao")
	# porta e janela
	_certo(p.arrumar_casa.impede("cama", Vector2i(6, 0)) != "", "nada tapa a porta")
	_certo(p.arrumar_casa.impede("quadro_vaca", Vector2i(6, 0)) != "" and p.arrumar_casa.impede("quadro_vaca", Vector2i(1, 0)) != "", "quadro nao vai na porta nem na janela")
	await _tocar_em(p._pronto)
	await _quadros(30)
	_certo(not p.visible and jogo.heroi.visible and not _dentro().previa.visible, "fechou e voltou a brincar")
	_fechar()


func teste_arrastar() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	C.mobiliar(m)
	await _entrar()
	var p := await _abrir_arrumar()
	await _quadros(60)
	var de := Vector2i(5, 2)
	await _quadros(8)
	await _dedo([_ponto(de, "sofa") - Vector2(0, 20), _ponto(Vector2i(3, 2), "sofa") - Vector2(0, 20)], 14)
	_certo(m.casa.moveis.has(Vector2i(3, 2)) and m.casa.moveis[Vector2i(3, 2)].id == "sofa" and not m.casa.moveis.has(de), "o sofa foi junto com o dedo")
	# solta em cima de outro: volta
	await _quadros(8)
	await _dedo([_ponto(Vector2i(3, 2), "sofa") - Vector2(0, 20), _ponto(Vector2i(2, 4), "sofa") - Vector2(0, 20)], 14)
	_certo(m.casa.moveis.has(Vector2i(3, 2)) and m.casa.moveis[Vector2i(2, 4)].id == "mesa_jantar", "em cima da mesa nao cabe: voltou")
	_certo(_dentro().pecas.no_de(m.casa.moveis[Vector2i(3, 2)]).visible, "e continua aparecendo")
	# quadro na parede
	await _quadros(8)
	await _dedo([_ponto(Vector2i(3, 0), "quadro_fazenda"), _ponto(Vector2i(4, 0), "quadro_fazenda")], 14)
	_certo(m.casa.paredes.has(Vector2i(4, 0)) and m.casa.paredes[Vector2i(4, 0)].id == "quadro_fazenda", "o quadro andou na parede: %s" % p._frase.text)
	_certo(m.casa.moveis[Vector2i(3, 0)].id == "guarda_roupa", "e o guarda-roupa na frente dele ficou")
	# guardar o quadro atras da estante guarda o quadro, e nao a estante
	p._escolher(p.arrumar_casa.em("quadro_fazenda", Vector2i(4, 0)))
	await _tocar_em(p._acoes[&"guardar"])
	_certo(not m.casa.paredes.has(Vector2i(4, 0)) and m.casa.moveis[Vector2i(4, 0)].id == "estante", "guardou o quadro, e nao a estante")
	# o voltar do celular larga o que esta na mao antes de fechar
	p._pegar("cadeira")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(3)
	_certo(p.visible and p.na_mao.is_empty(), "voltar larga a peca")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(30)
	_certo(not p.visible and _dentro().aberto, "voltar de novo fecha a tela e continua em casa")
	_fechar()


## Tudo que se fez volta, e nenhuma peca nem tinta se perde nem aparece.
func teste_desfazer_tudo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	C.mobiliar(m)
	m.economia.moedas = 5000
	m.economia.mochila["tinta"] = 6
	await _entrar()
	var p := await _abrir_arrumar()
	var a := p.arrumar_casa
	var era: String = JSON.stringify(m.casa.para_dados().moveis.duplicate())
	var total := func(id: String) -> int: return m.economia.pecas.get(id, 0) + m.casa.todos().filter(func(x: Dictionary) -> bool: return x.id == id).size()
	var antes := {}
	for c: Construcao in m.ajustes.construcoes:
		if c.tipo == "movel":
			antes[c.id] = total.call(c.id)
	var s := RandomNumberGenerator.new()
	s.seed = 7
	var comprou := 0
	for i in 34:
		var lista := m.casa.todos()
		var x: Dictionary = lista[s.randi() % lista.size()]
		match s.randi() % 5:
			0: a.guardar(x)
			1: a.mover(x, a.perto(x.id, Vector2i(s.randi() % 8, s.randi() % 6)))
			2: a.mover(x, x.q, s.randi() % 4)
			3: a.pintar(x, s.randi() % 10)
			4:
				if m.comprar_peca("cadeira"):
					comprou += 1
					var q := a.perto("cadeira", Vector2i(4, 4))
					if q != Casa.NADA:
						a.por("cadeira", q, 0)
	_certo(comprou > 0, "comprou no meio")
	while a.pode_voltar():
		a.voltar()
	var agora: Array = m.casa.para_dados().moveis
	_igual(agora.size(), (JSON.parse_string(era) as Array).size(), "moveis de antes")
	for x: Dictionary in JSON.parse_string(era):
		_certo(agora.any(func(y: Dictionary) -> bool: return y.id == x.id and y.q[0] == int(x.q[0]) and y.q[1] == int(x.q[1]) and y.giro == int(x.giro) and y.cor == int(x.cor)), "%s voltou para o lugar" % x.id)
	_igual(m.economia.total("tinta"), 6, "a tinta voltou")
	for id: String in antes:
		_igual(total.call(id), antes[id] + (comprou if id == "cadeira" else 0), "quantos %s" % id)
	await _apertar(p._desfazer)
	_certo("desfazer" in p._frase.text, "sem mais nada, diz que acabou")
	_fechar()


func teste_dormir_dentro() -> void:
	await _abrir()
	C.mobiliar(jogo.mundo)
	jogo._fez_hoje = 1
	await _entrar()
	var d := _dentro()
	var dia: int = jogo.mundo.relogio.dia
	await _ir(d.chao.origem + MovelPecas.meio(Vector2i(0, 1)) + Vector2(0.1, 0.1))
	_empurrar(Vector2(-0.1, -0.5))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"dormir", "do lado da cama, dorme")
	await _apertar(jogo.hud._acao)
	await _quadros(12)
	if jogo.pergunta.visible:                   # ha planta com sede: dorme assim mesmo
		jogo.pergunta.hide()
		jogo._fechar_paineis()
		jogo._dormir(true)
	await _quadros(8)
	_certo(jogo.heroi.pousado() and is_equal_approx(jogo.heroi._corpo.rotation.x, -Personagem.DEITADO), "deitou na cama")
	for i in 900:
		await get_tree().process_frame
		if not jogo._dormindo:
			break
	await _quadros(5)
	_igual(jogo.mundo.relogio.dia, dia + 1, "amanheceu")
	_certo(d.aberto and not jogo.heroi.pousado(), "acordou em casa, de pe")
	_certo(jogo.heroi.lugar().distance_to(d.chao.origem + MovelPecas.meio(Vector2i(0, 0))) < 1.8, "do lado da cama: %s" % (jogo.heroi.lugar() - d.chao.origem))
	_certo(not jogo.roca.visible, "a roca continua la fora")
	_fechar()


## Casa vazia: o colchonete e o cabideiro fazem as vezes da cama e do guarda-roupa.
func teste_sem_cama() -> void:
	await _abrir()
	await _entrar()
	var d := _dentro()
	_certo(d._colchonete.visible and d._cabideiro.visible, "colchonete e cabideiro")
	var q := d.chao.cama_no_chao
	await _ir(d.chao.origem + MovelPecas.meio(q) + Vector2(0.9, 0.0))
	_empurrar(Vector2(-0.5, 0))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"dormir", "da para dormir no colchonete")
	await _ir(d.chao.origem + MovelPecas.meio(Vector2i(7, 1)) + Vector2(0.1, -0.35))
	_empurrar(Vector2(0, -0.5))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"vestir", "da para se vestir no cabideiro")
	await _apertar(jogo.hud._acao)
	await _quadros(20)
	var t: PainelCriar = jogo.telas[&"criar"]
	_certo(t.visible and not t.primeira and not t.loja, "abriu o guarda-roupa")
	await _apertar(t._pronto)
	await _quadros(30)
	_certo(not t.visible and d.aberto and d.quarto.camera.current, "fechou, e continua em casa")
	C.mobiliar(jogo.mundo, [["cama", 0, 0, 0, -1], ["guarda_roupa", 3, 0, 0, -1]])
	await _quadros(2)
	_certo(not d._colchonete.visible and not d._cabideiro.visible, "com cama e guarda-roupa, eles somem")
	_fechar()


## Anoitece com ataque e a pessoa em casa: sai na hora, sem cortina, e o jogo de fora esta inteiro.
func teste_ataque_com_gente_dentro() -> void:
	for no_meio: bool in [false, true]:
		await _abrir()
		C.mobiliar(jogo.mundo)
		await _entrar()
		if no_meio:                             # bem na hora em que a porta fecha
			_dentro().sair()
			await _quadros(8)
		jogo.mundo.ataque = Ataque.new(jogo.mundo, {semente = 5, dia = 2, lados = [0], farelos = 3, torroes = 0})
		_dentro().sair()
		_certo(not _dentro().aberto and not _dentro().visible and not _dentro().passando(), "saiu na hora")
		_certo(jogo.roca.visible and jogo.ambiente.camera.current, "a roca esta de volta para o ataque")
		_certo(not jogo.heroi.pousado() and jogo.heroi.cenario == jogo.cenario, "o personagem voltou a pisar na roca")
		jogo.mundo.ataque = null
		_fechar()


func teste_salvar_por_dentro() -> void:
	await _abrir()
	C.mobiliar(jogo.mundo)
	await _entrar()
	_dentro().painel.arrumar_casa.mover(jogo.mundo.casa.moveis[Vector2i(5, 2)], Vector2i(3, 2))
	_certo(jogo._gravar_em >= 0.0, "mexer na casa marca para gravar")
	await _quadros(60)
	_certo(jogo._gravar_em < 0.0, "gravou sozinho")
	var era: Dictionary = jogo.mundo.casa.para_dados()
	_fechar()
	await _abrir(false)
	_igual(JSON.stringify(jogo.mundo.casa.para_dados()), JSON.stringify(era), "a casa voltou igual")
	_certo(not _dentro().aberto and not jogo.cenario.dentro(jogo.heroi.lugar()), "abre do lado de fora, num lugar livre")
	await _entrar()
	_certo(_dentro().pecas.no_de(jogo.mundo.casa.moveis[Vector2i(3, 2)]) != null, "o sofa esta onde ficou")
	_fechar()


func teste_visitas() -> void:
	await _abrir()
	C.mobiliar(jogo.mundo)
	_dentro().visitas(["capivara"])             # de fora: fica combinado para quando entrar
	await _entrar()
	var d := _dentro()
	var tem := ResourceLoader.exists("res://arte/moradores/capivara.glb")
	_igual(d._gente.size(), 1 if tem else 0, "a visita esta em casa")
	d.visitas(["capivara", "sapo", "onca", "tatu", "ninguem"])
	await _quadros(4)
	if tem:
		_igual(d._gente.filter(func(g: MovelVisita) -> bool: return g.sentado_em != Casa.NADA).size(), 3, "um no sofa e dois nas cadeiras")
		_dentro().painel.arrumar_casa.guardar(jogo.mundo.casa.moveis[Vector2i(5, 2)])
		await _quadros(2)
		_certo(d._gente.all(func(g: MovelVisita) -> bool: return g.sentado_em != Vector2i(5, 2)), "guardou o sofa: quem estava nele muda de lugar")
	d.visitas([])
	await _quadros(2)
	_certo(d._gente.is_empty(), "foram embora")
	_fechar()


func teste_estante() -> void:
	await _abrir()
	C.com_lembranca(jogo.mundo)
	C.mobiliar(jogo.mundo)
	await _entrar()
	var l := _dentro().lembrancas()
	_certo(l.has(Acervo.peca_de("trofeu_grandao")) and l.size() >= 4, "trofeu, festas e presentes: %s" % [l])
	var no := _dentro().pecas.no_de(jogo.mundo.casa.moveis[Vector2i(4, 0)])
	_igual(no.find_children("Lembranca*", "MeshInstance3D", false, false).size(), mini(l.size(), 9), "estao na estante")
	_fechar()


## A jornada inteira, num jogo novo: faz o personagem, planta, entra em casa, arruma, veste, dorme, salva e volta.
func teste_jornada() -> void:
	Salvamento.new().apagar()
	Compasso.por_segundo = 12.0
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(30)
	var m: Mundo = jogo.mundo
	var t: PainelCriar = jogo.telas[&"criar"]
	_certo(t.visible and t.primeira, "comeca fazendo o personagem")
	for i in 4:                                 # corpo, rosto, cabelo, roupa: a terceira opcao de cada
		await _tocar_em(t._celas[mini(2, t._celas.size() - 1)])
		await _tocar_em(t._pronto)
	await _tocar_em(t._pronto)                  # nome: fica com um sugerido
	for i in 240:
		await get_tree().process_frame
		if not t.visible:
			break
	await _quadros(4)
	var cara := [m.aparencia.corpo, m.aparencia.olhos, m.aparencia.cabelo, m.aparencia.nome]
	_certo(m.aparencia.feito and not t.visible and cara[3] != "", "personagem pronto: %s" % [cara])
	# joga: segue a seta ate plantar
	for i in 3600:
		if jogo.guia.feitos.get(&"plantou", 0) > 0:
			break
		var a := Guia.mais_perto(m, jogo.guia.dizer(m, jogo.na_mao).alvo, jogo.heroi.lugar())
		_empurrar((a.onde - jogo.heroi.lugar()).normalized() if not a.is_empty() and jogo.heroi.lugar().distance_to(a.onde) > 1.0 else Vector2.ZERO)
		if not jogo._segurando and jogo._mira.acao != Mira.NADA:
			jogo.hud.apertou.emit()
		await get_tree().process_frame
	_empurrar(Vector2.ZERO)
	jogo.hud.soltou.emit()
	_certo(jogo.guia.feitos.get(&"plantou", 0) > 0 and m.economia.mochila.get("repolho", 0) > 0, "colheu e plantou")
	await _parado()
	# entra e poe o primeiro movel
	m.economia.moedas = 500
	await _entrar()
	var d := _dentro()
	_certo(d._colchonete.visible, "casa nova: dorme no colchonete")
	var p := await _abrir_arrumar()
	await _quadros(30)
	await _tocar_em(p._cartoes["cama"])
	await _quadros(20)
	await _tocar_em(p._acoes[&"por"])
	await _quadros(4)
	_certo(m.casa.todos().any(func(x: Dictionary) -> bool: return x.id == "cama") and m.economia.moedas < 500, "comprou e pos a cama: %s" % p._frase.text)
	if not p.na_mao.is_empty():
		await _tocar_em(p._acoes[&"deixar"])
	await _tocar_em(p._pronto)
	await _quadros(30)
	_certo(not p.visible and not d._colchonete.visible, "a cama tomou o lugar do colchonete")
	# veste
	await _ir(d.chao.origem + MovelPecas.meio(Vector2i(7, 1)) + Vector2(0.1, -0.35))
	_empurrar(Vector2(0, -0.5))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"vestir", "cabideiro")
	await _apertar(jogo.hud._acao)
	await _quadros(24)
	_certo(t.visible and not t.primeira, "o guarda-roupa abriu")
	var antes: Dictionary = m.aparencia.veste.duplicate()
	for c: Button in t._celas:
		await _tocar_em(c)
		if m.aparencia.veste != antes:
			break
	_certo(m.aparencia.veste != antes, "trocou de roupa")
	var veste: Dictionary = m.aparencia.veste.duplicate()
	await _tocar_em(t._pronto)
	await _quadros(30)
	_igual(jogo.heroi._corpo.aparencia.veste, veste, "e o personagem dentro de casa ja esta com ela")
	# dorme
	var cama: Dictionary = m.casa.todos().filter(func(x: Dictionary) -> bool: return x.id == "cama")[0]
	var c := d.chao.origem + MovelPecas.meio(cama.q)
	await _ir(c + Vector2(0.0, 0.85), 0.2)
	_empurrar(Vector2(0, -0.4))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"dormir", "do lado da cama nova")
	var dia: int = m.relogio.dia
	var chamou := [false]
	jogo.hud.apertou.connect(func() -> void: chamou[0] = true)
	await _apertar(jogo.hud._acao)
	if not chamou[0]:                           # o botao escondido com o dedo em cima perde o primeiro toque (hud.gd, ver relatorio)
		await _apertar(jogo.hud._acao)
	await _quadros(12)
	if jogo.pergunta.visible:
		jogo.pergunta.hide()
		jogo._fechar_paineis()
		jogo._dormir(true)
	for i in 1200:
		await get_tree().process_frame
		if not jogo._dormindo and m.relogio.dia > dia:
			break
	_igual(m.relogio.dia, dia + 1, "outro dia")
	await _quadros(90)
	var casa := JSON.stringify(m.casa.para_dados())
	_fechar()
	# volta: a mesma pessoa, a mesma casa, o mesmo dia
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(30)
	m = jogo.mundo
	_certo(not (jogo.telas[&"criar"] as PainelCriar).visible, "nao pergunta de novo")
	_igual([m.aparencia.corpo, m.aparencia.olhos, m.aparencia.cabelo, m.aparencia.nome], cara, "a mesma pessoa")
	_igual(m.aparencia.veste, veste, "a mesma roupa")
	_igual(jogo.heroi._corpo.aparencia.veste, veste, "vestida nela")
	_igual([JSON.stringify(m.casa.para_dados()), m.relogio.dia], [casa, dia + 1], "a mesma casa, no dia seguinte")
	_fechar()


# ------------------------------------------------------------------ o dedo nervoso
func _quantos(id: String) -> int:
	return jogo.mundo.casa.todos().filter(func(x: Dictionary) -> bool: return x.id == id).size()


## Cada botao de arrumar, seis vezes seguidas no mesmo lugar: vale uma, e o que aparece embaixo do dedo nao leva o resto.
func teste_pressa_ao_arrumar() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	var e := m.economia
	e.pecas["cadeira"] = 2
	e.moedas = 1000
	e.mochila["tinta"] = 3
	await _entrar()
	await _quadros(60)
	# o martelo e o botao grande abrem, e a tela fica
	await _nervoso(jogo.hud._construir)
	var p := _dentro().painel
	_certo(p.visible, "seis toques no martelo abrem e nao fecham")
	_igual(p.aba, &"moveis", "nem trocam de aba")
	await _nervoso(p._pronto)
	_certo(not p.visible and not jogo._com_painel() and _dentro().aberto, "seis toques em Pronto fecham, e nada abre por baixo")
	await _ir(_dentro().chao.origem + MovelPecas.meio(Vector2i(4, 4)))
	await _quadros(4)
	_igual(jogo._mira.acao, &"arrumar", "o botao grande esta em Arrumar")
	await _nervoso(jogo.hud._acao)
	_certo(p.visible, "seis toques em Arrumar abrem e nao fecham")
	# comprar
	await _tocar_em(p._cartoes["cama"])
	await _quadros(20)
	await _nervoso(p._acoes[&"por"])
	_igual([_quantos("cama"), e.pecas.get("cama", 0)], [1, 0], "comprou uma cama, e ela ficou no quarto")
	_igual(e.moedas, 1000 - m.ajustes.construcao("cama").preco, "pagou uma vez")
	# por o que ja e da pessoa
	await _tocar_em(p._cartoes["cadeira"])
	await _quadros(20)
	await _nervoso(p._acoes[&"por"], 8)
	_igual([_quantos("cadeira"), e.pecas["cadeira"]], [1, 1], "pos uma cadeira so")
	# um toque no movel escolhe; os outros nao caem no botao que apareceu
	var antes := JSON.stringify(m.casa.para_dados())
	for id: String in ["cama", "cadeira"]:
		var x: Dictionary = m.casa.todos().filter(func(y: Dictionary) -> bool: return y.id == id)[0]
		await _nervoso_em(_ponto(x.q, id) - Vector2(0, 24))
		_igual(p.escolhido.get("id"), id, "tocar com pressa escolhe")
	_igual(JSON.stringify(m.casa.para_dados()), antes, "e nao mexe em nada")
	# cor: abre e fica; a bolota gasta uma tinta
	await _nervoso(p._acoes[&"cor"])
	_igual(p.aba, &"cor", "seis toques em Cor abrem as cores")
	await _nervoso(p._bolotas[4])
	_igual(e.total("tinta"), 2, "pintar com pressa gasta uma tinta")
	await _nervoso(p._acoes[&"cor"])
	_igual(p.aba, &"moveis", "e seis em Cor voltam")
	# deixar
	await _tocar_em(p._cartoes["cadeira"])
	await _quadros(20)
	await _nervoso(p._acoes[&"deixar"])
	_certo(p.na_mao.is_empty() and p.escolhido.is_empty() and m.casa.todos().size() == 2, "deixar com pressa so deixa")
	# guardar, com a casa cheia embaixo do dedo
	for x: Dictionary in m.casa.todos():
		m.casa.tirar(x.q)
	C.mobiliar(m)
	await _quadros(4)
	for id: String in ["sofa", "mesa_jantar", "cama"]:
		var x: Dictionary = m.casa.todos().filter(func(y: Dictionary) -> bool: return y.id == id)[0]
		p._escolher(x)
		await _quadros(20)
		var n := m.casa.todos().size()
		await _nervoso(p._acoes[&"guardar"], 8)
		_igual([_quantos(id), m.casa.todos().size()], [0, n - 1], "guardou so o que estava escolhido: " + id)
	# desfazer volta um passo por toque, sem criar nem gastar
	var moedas := e.moedas
	await _nervoso(p._desfazer, 2)
	_igual([_quantos("sofa"), _quantos("mesa_jantar"), _quantos("cama")], [0, 1, 1], "dois toques em Desfazer voltam dois passos")
	_igual(e.moedas, moedas, "sem mexer nas moedas")
	await _nervoso(p._pronto, 8)
	_certo(not p.visible and not jogo._com_painel() and _dentro().aberto, "fechou, e a pessoa segue em casa")
	_fechar()


## A porta, a cama e o guarda-roupa com pressa: um toque, uma coisa.
func teste_pressa_na_casa() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	jogo.heroi.levar(jogo._lugar_porta + Vector2(0, 0.5))
	await _ir(jogo._lugar_porta + Vector2(0, 0.1))
	await _quadros(4)
	await _nervoso(jogo.hud._segunda, 8)
	await _quadros(60)
	var d := _dentro()
	_certo(d.aberto and not d.passando() and not jogo._com_painel(), "oito toques em Entrar entram, e so")
	var dia: int = m.relogio.dia
	await _ir(d.chao.origem + MovelPecas.meio(Vector2i(7, 1)) + Vector2(0.1, -0.35))
	_empurrar(Vector2(0, -0.5))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	if jogo._mira.acao == &"vestir":
		await _nervoso(jogo.hud._acao)
		_certo(jogo.telas[&"criar"].visible, "seis toques em Vestir abrem e nao fecham")
		await _nervoso(jogo.telas[&"criar"]._pronto)
		_certo(not jogo._com_painel(), "e seis em Pronto fecham sem abrir de novo")
	else:
		_certo(false, "perto do cabideiro o botao tinha que ser Vestir: %s" % jogo._mira.acao)
	await _ir(d.chao.origem + MovelQuarto.PORTA + Vector2(0, 0.55))
	await _quadros(10)
	_igual(jogo._mira.acao, &"sair", "na porta")
	await _nervoso(jogo.hud._acao, 8)
	await _quadros(90)
	_certo(not d.aberto and not d.passando() and not jogo._com_painel(), "oito toques em Sair saem, e so")
	_igual(m.relogio.dia, dia, "sem dormir sem querer")
	# dormir com pressa e uma noite so
	await _entrar()
	await _ir(d.chao.origem + MovelPecas.meio(d.chao.cama_no_chao) + Vector2(0.9, 0.0))
	_empurrar(Vector2(-0.5, 0))
	await _quadros(3)
	_empurrar(Vector2.ZERO)
	await _quadros(3)
	_igual(jogo._mira.acao, &"dormir", "no colchonete")
	await _nervoso(jogo.hud._acao, 10)
	await _quadros(400)
	_certo(m.relogio.dia - dia <= 1, "dez toques em Dormir passam no maximo uma noite: %d" % (m.relogio.dia - dia))
	print("       dormiu %d, pergunta %s" % [m.relogio.dia - dia, jogo.pergunta.visible])
	_fechar()
