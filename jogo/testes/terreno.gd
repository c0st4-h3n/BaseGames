extends "res://testes/jogo_base.gd"
## O que sai do chao, no jogo aberto: bater com o botao grande, a queda, o toco, a terra em obra, o Joao e o cata-vento.

const E := preload("res://testes/vila_estados.gd")


func _abrir(do_zero := true) -> void:
	await super(do_zero)
	jogo.mundo.com_ataques = false
	if do_zero:
		jogo.mundo.relogio.passos = 400


## Poe a pessoa do lado de um objeto destes, virada para ele, com o machado na mao. Devolve a chave.
func _perto_de(pecas: Array, terra := "fazenda", sozinho := true) -> Vector2i:
	var m: Mundo = jogo.mundo
	for k in m.objetos.lista:
		var o := m.objetos.lista[k]
		if o.peca not in pecas or o.terra != terra or not m.objetos.de_pe(k) or (sozinho and m.objetos.perto(o.onde, 1.8).size() > 1):
			continue
		for a in 12:
			var lado := Vector2.from_angle(TAU * a / 12.0)
			for longe: float in [1.0, 1.2, 1.5, 1.8]:
				var p: Vector2 = o.onde + lado * longe
				if jogo.cenario.dentro(p) or jogo.cenario.livre(p).distance_to(p) > 0.02 or Mira._ate(o, p) > 0.8:
					continue
				jogo.heroi.levar(p)
				jogo.heroi._giro = atan2(-lado.x, -lado.y)
				jogo.heroi._corpo.rotation.y = jogo.heroi._giro
				await _quadros(2)
				if jogo._mira.get("chave", Grade.NADA) == k:
					return k
	return Grade.NADA


func _poses(n: int) -> void:
	for i in n:
		var era := Compasso.n
		while Compasso.n == era:
			await get_tree().process_frame


func _ferro() -> void:
	E.morar(jogo.mundo, ["joao"], 5)


# ---------------------------------------------------------------- bater

func teste_bater_com_o_botao() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	jogo._escolher(Mira.ENXADA)
	_igual(await _perto_de(["Arbusto"]), Grade.NADA, "com a enxada na mão ninguém corta arbusto vivo sem querer")
	jogo._escolher(Mira.MACHADO)
	_igual(jogo.na_mao, Mira.MACHADO, "o machado fica na mão")
	var k := await _perto_de(["Arbusto"])
	_certo(k != Grade.NADA, "com o machado, o arbusto entra na mira")
	_igual(jogo._mira.acao, Mira.CORTAR, "para cortar")
	_igual(jogo.hud._acao_nome.text, "Cortar", "e o botão diz o nome")
	_certo(jogo.efeitos._marca.visible, "a marca aparece no chão")
	_certo(Vector2(jogo.efeitos._marca.position.x, jogo.efeitos._marca.position.z).distance_to(m.objetos.lista[k].onde) < 0.4, "em volta dele")
	var falta := m.objetos.golpes(k)
	jogo.hud.apertou.emit()
	var poses := 0
	while m.objetos.golpes(k) == falta and m.objetos.de_pe(k) and poses < 12:
		await _poses(1)
		poses += 1
	_certo(poses >= 2 and poses <= 4, "o golpe só conta na pose do contato: %d poses" % poses)
	_certo(jogo.efeitos._soltos.any(func(s: Dictionary) -> bool: return s.peca == "Lasca_tinta"), "e solta lasca nessa hora")
	_igual(jogo.heroi.acao(), &"cortar", "a pessoa faz o gesto")
	for i in 90:
		if not m.objetos.de_pe(k):
			break
		await _poses(1)
	_certo(not m.objetos.de_pe(k), "segurar repete até cair")
	jogo.hud.soltou.emit()
	_certo(jogo.golpe.caindo(), "ele cai em poses")
	_certo(not jogo.cenario.dentro(m.objetos.lista[k].onde), "e no mesmo instante já dá para passar")
	var deu: Dictionary = m.objetos.lista[k].da
	for i in 60:
		await _poses(1)
		if jogo.efeitos._numero.visible:
			break
	for id: String in deu:
		_certo(m.economia.total(id) >= deu[id], "o que ele dá está na mochila")
	_certo(jogo.efeitos._numero.visible and jogo.efeitos._numero.text == "+1", "e o número sobe em cima da cabeça: %s" % jogo.efeitos._numero.text)
	await _poses(30)
	_certo(not jogo.golpe.caindo() and not jogo.efeitos._numero.visible, "e tudo assenta")
	jogo.heroi.levar(jogo._lugar_porta + Vector2(0, 0.5))
	jogo.heroi._giro = PI
	await _quadros(4)
	_igual(jogo._mira.acao, &"dormir", "depois de bater, a porta de casa volta a chamar")
	_fechar()


## A dica da primeira moita: a seta das outras dicas fica em cima da mais perto, e quem vai ate la tem o que bater.
func teste_seta_da_moita() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	for p: Array in Guia.PASSOS:
		jogo.guia.feitos[p[0]] = p[1]
	await _chamar_o_sul()
	jogo.guia.feitos[&"chamou"] = 1
	m.vila.pedidos.clear()
	for q in m.cultivos.canteiros:              # a roca vem primeiro: aqui ela esta toda cuidada
		m.cultivos.canteiros[q] = {cultivo = "repolho", idade = 0, molhado = true}
	for x: Array in Guia.IDEIAS:
		m.economia.sabe[x[0]] = false
	jogo.heroi.levar(m.terras.entrada("sul") + Vector2(0, -3))
	await _quadros(5)
	var fala: Dictionary = jogo.guia.dizer(m, jogo.na_mao)
	_igual(fala.alvo, &"moita", "a dica manda bater numa moita: %s" % fala.frase)
	var a := Guia.mais_perto(m, &"moita", jogo.heroi.lugar())
	var seta: Node3D = jogo.efeitos._seta
	_certo(seta.visible and Vector2(seta.position.x, seta.position.z).distance_to(a.onde) < 0.1, "e a seta está em cima dela: %s em %s" % [seta.position, a.onde])
	jogo.heroi.levar(jogo.cenario.livre(a.onde + Vector2(0, -0.9)))
	var para: Vector2 = a.onde - jogo.heroi.lugar()
	jogo.heroi._giro = atan2(para.x, para.y)
	await _quadros(4)
	_igual(jogo._mira.get("chave", Grade.NADA), m.objetos.perto(a.onde, 0.2)[0], "chegando lá, é ela que está na mira")
	_certo(not seta.visible, "e a seta sai da frente")
	jogo._golpear(jogo._mira.chave)
	await _quadros(5)
	_certo(jogo.guia.feitos.has(&"cortou") and jogo.guia.dizer(m, jogo.na_mao).alvo != &"moita", "bateu: a dica está cumprida")
	_fechar()


func teste_segurar_passa_para_o_proximo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.terras.em_obra["sul"] = true
	jogo.obra.abrir("sul")
	# duas moitas secas perto uma da outra
	var achou := false
	for k in m.objetos.em("sul"):
		if achou or m.objetos.lista[k].peca != "Seco_moita":
			continue
		for j in m.objetos.perto(m.objetos.lista[k].onde, 1.9):
			if j == k or m.objetos.lista[j].peca != "Seco_moita" or achou:
				continue
			var meio: Vector2 = (m.objetos.lista[k].onde + m.objetos.lista[j].onde) * 0.5
			if jogo.cenario.dentro(meio):
				continue
			jogo.heroi.levar(meio)
			var d: Vector2 = m.objetos.lista[k].onde - meio
			jogo.heroi._giro = atan2(d.x, d.y)
			jogo.heroi._corpo.rotation.y = jogo.heroi._giro
			await _quadros(3)
			achou = jogo._mira.acao == Mira.CORTAR
			if achou:
				var antes := m.objetos.tirados.size()
				jogo.hud.apertou.emit()
				await _poses(40)
				jogo.hud.soltou.emit()
				_certo(m.objetos.tirados.size() >= antes + 2, "com o dedo no botão caem as duas: %d" % (m.objetos.tirados.size() - antes))
	_certo(achou, "há duas moitas vizinhas no sul")
	_fechar()


## Quem segurava o botao colhendo nao sai derrubando o que aparecer na frente.
func teste_segurar_nao_comeca_a_bater() -> void:
	await _abrir()
	jogo._escolher(Mira.MACHADO)
	var k := await _perto_de(["Arbusto", "Pedra"])
	_certo(k != Grade.NADA, "algo para bater")
	jogo._segurando = true                      # o dedo ja vinha no botao
	await _poses(12)
	_igual(jogo.mundo.objetos.batidas.get(k, 0), 0, "o dedo que já estava no botão não começa a bater")
	jogo._segurando = false
	await _tocar()
	_certo(jogo.mundo.objetos.batidas.get(k, 0) == 1 or not jogo.mundo.objetos.de_pe(k), "um toque novo, sim")
	_fechar()


func teste_arvore_vira_toco() -> void:
	await _abrir()
	_ferro()
	var m: Mundo = jogo.mundo
	jogo._escolher(Mira.MACHADO)
	var k := await _perto_de(["Arvore", "Ipe", "Mangueira"])
	_certo(k != Grade.NADA, "com o machado de ferro a árvore entra na mira")
	if k == Grade.NADA:
		_fechar()
		return
	_igual(jogo._mira.acao, Mira.CORTAR, "para cortar")
	var onde: Vector2 = m.objetos.lista[k].onde
	var de: Vector2 = jogo.heroi.lugar()
	jogo._golpear(k)
	_certo(not jogo.golpe._marcas.is_empty(), "o primeiro golpe deixa a marca")
	_certo(jogo.golpe._tremores.has(k) and jogo.golpe._agora(k) != Transform3D.IDENTITY, "e ela treme")
	await _poses(8)
	while m.objetos.de_pe(k):
		jogo._golpear(k)
	_igual(jogo.golpe._quedas.size(), 1, "no último ela tomba")
	var rumo: Vector2 = jogo.golpe._quedas[0].rumo
	_certo(rumo.dot((onde - de).normalized()) > 0.5, "para longe de quem bateu: %.2f" % rumo.dot((onde - de).normalized()))
	_certo(jogo.cenario.sumiu(k), "e sai do lote")
	var quedas: Array = jogo.golpe._quedas
	var fundo := 0.0
	for i in 40:
		if not jogo.golpe.caindo():
			break
		fundo = maxf(fundo, (quedas[0].nos[0] as Node3D).basis.y.angle_to(Vector3.UP)) if not quedas.is_empty() and is_instance_valid(quedas[0].nos[0]) else fundo
		quedas = jogo.golpe._quedas
		await _poses(1)
	_certo(fundo > 1.0, "deita: %.2f rad" % fundo)
	_igual(jogo.golpe.tocos(), 1, "sobra o toco")
	_certo(not jogo.cenario.dentro(onde), "que não atrapalha andar")
	jogo.heroi.levar(onde)
	await _poses(5)
	_certo(jogo.golpe._tocos[0].alto < 0.5, "e amassa embaixo do pé")
	jogo.golpe.limpar_em(Rect2(onde, Vector2.ZERO).grow(0.5))
	_igual(jogo.golpe.tocos(), 0, "construir em cima tira o toco")
	_fechar()


func teste_toco_some_de_manha() -> void:
	await _abrir()
	_ferro()
	var m: Mundo = jogo.mundo
	jogo._escolher(Mira.MACHADO)
	var k := await _perto_de(["Arvore", "Ipe", "Mangueira"])
	await _poses(15)                            # a camera chega
	while m.objetos.de_pe(k):
		jogo._golpear(k)
	_igual(jogo.golpe.tocos(), 1, "o toco está lá")
	jogo._dormir(true)
	await _ate_acordar()
	_igual(jogo.golpe.tocos(), 0, "e no dia seguinte sumiu")
	await _fechar_e_reabrir()
	_certo(not jogo.mundo.objetos.de_pe(k), "a árvore continua derrubada depois de reabrir")
	_certo(jogo.cenario.sumiu(k) and not jogo.cenario.dentro(jogo.mundo.objetos.lista[k].onde), "nem na tela nem no caminho")
	_fechar()


func _ate_acordar() -> void:
	for i in 1200:
		await _quadros(1)
		if not jogo._dormindo and i > 10:
			break
	if jogo.manha.visible:
		jogo.manha.fechou.emit()
	await _quadros(5)


func _fechar_e_reabrir() -> void:
	jogo.gravar()
	jogo.free()
	await get_tree().process_frame
	await _abrir(false)


# ---------------------------------------------------------------- fita

func teste_fita() -> void:
	await _abrir()
	E.morar(jogo.mundo, ["joao"], 0)
	var m: Mundo = jogo.mundo
	jogo._escolher(Mira.MACHADO)
	var k := await _perto_de(["Arvore", "Ipe", "Mangueira"])
	_igual(jogo._mira.acao, Mira.MARCAR, "sem o machado de ferro, o botão pede ao João")
	_igual(jogo.hud._acao_nome.text.replace("\n", " "), "Pedir ao João", "com o nome escrito")
	var caixa: Control = jogo.hud._acao_nome
	_certo(caixa.get_global_rect().end.x <= 1600.5, "que cabe na tela")
	await _tocar()
	_certo(m.objetos.marcados.has(k), "marcou")
	await _poses(2)
	_igual(jogo.golpe._presas.quantas("Fita"), 1, "a fita aparece no tronco")
	jogo._mirar()
	_igual(jogo._mira.get("nome", ""), "Tirar fita", "e o botão oferece tirar")
	await _tocar()
	await _poses(2)
	_certo(not m.objetos.marcados.has(k) and jogo.golpe._presas.quantas("Fita") == 0, "tirou")
	_fechar()


# ---------------------------------------------------------------- a sombra no chao

## Tirar uma coisa repinta so um pedaco do chao. O resultado tem de ser o mesmo de montar a fazenda ja sem ela.
func teste_sombra_repintada() -> void:
	await _abrir()
	var c: Cenario = jogo.cenario
	var tira: Array[Vector2i] = []
	for k in jogo.mundo.objetos.em("fazenda"):
		if tira.size() < 12:
			tira.append(k)
	for k in tira:
		c.tirar(k)
	await _quadros(3)
	var novo := Cenario.new()
	novo.area = c.area
	add_child(novo)
	novo.montar("fazenda", ["cenario", "fazenda", "maquinas"])
	for k in tira:
		novo.tirar(k)
	novo.viver(["fazenda"])
	await _quadros(3)
	var a: PackedFloat32Array = c._sombra["fazenda"][3]
	var b: PackedFloat32Array = novo._sombra["fazenda"][3]
	_igual(a.size(), b.size(), "o mesmo chão")
	var pior := 0.0
	var onde := []
	for i in mini(a.size(), b.size()):
		pior = maxf(pior, absf(a[i] - b[i]))
		if absf(a[i] - b[i]) > 0.02 and onde.size() < 6:
			var s: Array = c._sombra["fazenda"]
			onde.append([s[0].position + Vector2(i % int(s[1]), i / int(s[1])) * float(s[2]), a[i], b[i]])
	_certo(pior < 0.02, "a sombra repintada é igual à montada do zero: diferença de %.4f em %s" % [pior, onde])
	novo.free()
	_fechar()


# ---------------------------------------------------------------- terra em obra

func _chamar_o_sul() -> void:
	var m: Mundo = jogo.mundo
	E.morar(m, ["joao"], 0)
	E.dar(m, {"madeira": 200, "pedra": 200, "tijolo": 50}, 90000)
	_certo(m.chamar("sul"), "o João começa o sul: %s" % m.por_que_nao_chamar("sul"))
	await _poses(2)


func teste_terra_em_obra() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	await _chamar_o_sul()
	var c: Cenario = jogo.cenario
	_certo(c.em_obra.has("sul") and jogo.obra._obras.has("sul"), "a obra abre na tela")
	var porta := m.terras.entrada("sul")
	jogo.heroi.levar(porta + Vector2(0, -1.5))
	_certo(await _ir(porta + Vector2(0, 2.0), 0.3, 400), "dá para andar para dentro dela: %s" % jogo.heroi.lugar())
	_igual(jogo.heroi.altura.call(porta + Vector2(4, 5)), Cenario.FUNDO_SECO, "o chão de lá é um dedo mais baixo")
	_certo(jogo.ambiente.limite.end.y > 14.0, "e a câmera acompanha")
	var o: Dictionary = jogo.obra._obras["sul"]
	_igual(o.coisas.quantas("Placa_madeira"), 1, "a placa está na entrada")
	_igual(o.coisas.quantas("Pilha_madeira"), 0, "nenhuma pilha ainda")
	_igual(o.brotos.quantas("Tufo"), 0, "e nada verde")
	for p: Vector2 in o.pilhas + [o.placa]:
		for k in m.objetos.em("sul"):
			_certo(Mira._ate(m.objetos.lista[k], p) > 0.15, "%s não fica em cima de %s" % [p, m.objetos.lista[k].peca])
	# a moita seca sai sem trocar de ferramenta
	jogo._escolher(Mira.ENXADA)
	var k := await _perto_de(["Seco_moita"], "sul", false)
	_igual(jogo._mira.acao, Mira.CORTAR, "em terra em obra o botão já vem com o machado")
	await _tocar()
	_certo(not m.objetos.de_pe(k), "e a moita sai num golpe")
	# o Joao vai tirando
	var vistos := [[0.0, 0]]
	while m.objetos.contagem("sul")[0] > 3:
		var j := m.objetos.proximo("sul")
		m.objetos.tirar(j)
		m.objeto_caiu.emit(j, &"joao")
	await _poses(3)
	vistos.append([jogo.obra.quanto("sul"), o.brotos.quantas("Tufo")])
	_certo(vistos[1][0] > 0.8 and vistos[1][1] > 20, "quase limpa, os brotos aparecem: %s" % [vistos])
	_igual(o.coisas.quantas("Pilha_madeira"), 2, "e as pilhas cresceram")
	_igual(o.coisas.quantas("Pilha_pedra"), 1, "a de pedra também")
	# reabre no meio: tudo igual
	var de_pe := m.objetos.contagem("sul")
	await _fechar_e_reabrir()
	_igual(jogo.mundo.objetos.contagem("sul"), de_pe, "reabrindo, a obra está no mesmo ponto")
	o = jogo.obra._obras.get("sul", {})
	_certo(not o.is_empty() and o.brotos.quantas("Tufo") == vistos[1][1] and o.coisas.quantas("Pilha_madeira") == 2, "com os mesmos brotos e pilhas")
	_certo(jogo.cenario.em_obra.has("sul") and jogo.ambiente.limite.end.y > 14.0, "e aberta para andar")
	_fechar()


## Falta uma coisa so: ela cai com a pessoa em cada situacao, e a festa espera a hora certa.
func _quase_la() -> Vector2i:
	await _chamar_o_sul()
	var m: Mundo = jogo.mundo
	while m.objetos.contagem("sul")[0] > 1:
		var j := m.objetos.proximo("sul")
		m.objetos.tirar(j)
		jogo.golpe.sumir(j)
	var resta := m.objetos.proximo("sul")
	m.objetos.batidas[resta] = m.objetos.lista[resta].golpes - 1
	return resta


func _derruba_a_ultima(k: Vector2i) -> void:
	var m: Mundo = jogo.mundo
	m.objetos.tirar(k)
	m.objeto_caiu.emit(k, &"joao")
	m._ver_se_limpou("sul")                     # o que o Mundo faz depois de cada coisa que cai


func _festa_aconteceu(quando: String) -> void:
	for i in 900:
		await _quadros(1)
		if jogo.cenario.vivas.has("sul") and not jogo.cenario.festejando() and jogo._por_festejar.is_empty():
			break
	_certo(jogo.cenario.vivas.has("sul") and not jogo.cenario.em_obra.has("sul"), "%s: a terra ficou verde" % quando)
	_certo(not jogo.obra._obras.has("sul"), "%s: a placa e as pilhas foram embora" % quando)
	_igual(jogo.heroi.altura.call(Vector2(3, 17)), jogo.oficina.altura_em(Vector2(3, 17)), "%s: o chão subiu" % quando)
	await _quadros(10)
	_certo(not jogo.cenario.dentro(jogo.heroi.lugar()), "%s: a pessoa não ficou presa" % quando)
	_certo(jogo.hud._acao.is_visible_in_tree() or jogo.por_dentro.aberto, "%s: os controles voltaram" % quando)


func teste_revive_com_a_pessoa_la_dentro() -> void:
	await _abrir()
	var k := await _quase_la()
	jogo.heroi.levar(Vector2(-4, 18))
	await _quadros(4)
	_derruba_a_ultima(k)
	await _festa_aconteceu("no meio da terra")
	_fechar()


func teste_revive_com_tela_aberta() -> void:
	await _abrir()
	var k := await _quase_la()
	jogo._abrir_tela(&"caderno")
	await _quadros(20)
	_derruba_a_ultima(k)
	await _quadros(60)
	_certo(not jogo.cenario.festejando() and not jogo.cenario.vivas.has("sul"), "com a tela aberta a festa espera")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _festa_aconteceu("depois de fechar a tela")
	_fechar()


func teste_revive_dentro_de_casa() -> void:
	await _abrir()
	var k := await _quase_la()
	jogo.por_dentro.entrar(jogo.heroi)
	await _quadros(90)
	_certo(jogo.por_dentro.aberto, "dentro de casa")
	_derruba_a_ultima(k)
	await _quadros(60)
	_certo(not jogo.cenario.festejando() and not jogo.cenario.vivas.has("sul"), "dentro de casa a festa espera")
	jogo.por_dentro.sair()
	await _quadros(90)
	await _festa_aconteceu("saindo de casa")
	_fechar()


func teste_revive_dormindo() -> void:
	await _abrir()
	var k := await _quase_la()
	jogo._dormir(true)
	await _quadros(5)
	if jogo.mundo.objetos.de_pe(k):
		_derruba_a_ultima(k)
	_certo(not jogo.golpe.caindo(), "dormindo ninguém vê cair: só some")
	await _ate_acordar()
	await _festa_aconteceu("depois de acordar")
	_fechar()


func teste_revive_e_fecha_o_jogo() -> void:
	await _abrir()
	var k := await _quase_la()
	jogo._abrir_tela(&"caderno")
	_derruba_a_ultima(k)
	await _quadros(5)
	await _fechar_e_reabrir()
	_certo(jogo.mundo.terras.vivas.has("sul") and jogo.cenario.vivas.has("sul"), "quem fecha antes da festa encontra a terra verde")
	_certo(not jogo.obra._obras.has("sul") and not jogo.cenario.em_obra.has("sul"), "sem resto de obra")
	_fechar()


# ---------------------------------------------------------------- o Joao

func teste_joao_batendo() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	await _chamar_o_sul()
	var k: Vector2i = m.empreitada.agora().get("chave", Grade.NADA)
	_certo(k != Grade.NADA, "o João escolheu por onde começar")
	var o := m.objetos.lista[k]
	jogo.heroi.levar(jogo.cenario.vaga(o.onde + Vector2(0, 2)))
	for i in 60:
		jogo.ambiente.seguir(jogo.heroi.position, 0.2)
	jogo._joao_bateu(o.onde + Vector2(0.4, 0.2))
	_certo(jogo.golpe._tremores.has(k), "a árvore em que ele bate treme")
	_igual(m.objetos.batidas.get(k, 0), 0, "sem mexer na conta de ninguém")
	m.objetos.tirar(k)
	m.objeto_caiu.emit(k, &"joao")
	_certo(jogo.golpe.caindo(), "à vista, ela tomba")
	var figura: bool = jogo.efeitos._numero.visible
	await _poses(50)
	_certo(not figura and not jogo.efeitos._numero.visible, "e o número não sobe na cabeça de quem só olhava")
	# longe da camera
	jogo.heroi.levar(Vector2(0, -8))
	for i in 60:
		jogo.ambiente.seguir(jogo.heroi.position, 0.2)
	var longe := m.objetos.proximo("sul")
	m.objetos.tirar(longe)
	m.objeto_caiu.emit(longe, &"joao")
	_certo(not jogo.golpe.caindo() and jogo.cenario.sumiu(longe), "longe da câmera, só some")
	# com fita, ele larga a obra e vai na marcada, que esta em terra viva
	var viva := Grade.NADA
	for x in m.objetos.lista:
		if m.objetos.lista[x].grande and m.objetos.lista[x].terra == "fazenda" and m.objetos.de_pe(x):
			viva = x
			break
	_certo(m.marcar(viva), "a árvore viva ganha fita")
	_igual(m.empreitada.agora().get("tipo"), &"fita", "e é a vez dela")
	o = m.objetos.lista[viva]
	jogo.heroi.levar(jogo.cenario.vaga(o.onde + Vector2(0, 2)))
	for i in 60:
		jogo.ambiente.seguir(jogo.heroi.position, 0.2)
	jogo._joao_bateu(o.onde)
	_certo(jogo.golpe._tremores.has(viva), "ele bate na da fita, e ela treme")
	_fechar()


## A familia bota ate 24 por dia: o aviso toca aqui perto, e descansa antes de tocar de novo.
func teste_aviso_de_pronto() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.obras.por("granja", Vector2i(20, 9), Vector2i(2, 2))
	m.mudou_bolsa.emit()
	await _quadros(2)
	var g: Dictionary = m.obras.todas("granja")[0]
	var bota := func() -> void: m.fato.emit(&"produziu", {maquina = "granja", item = "ovo", quantos = 1, espera = true})
	jogo.heroi.levar(Obras.meio(g) + (Vector2(14, 0) if Obras.meio(g).x < 0.0 else Vector2(-14, 0)))
	bota.call()
	_certo(not jogo._ouviu.has("granja"), "longe da granja não toca")
	jogo.heroi.levar(Obras.meio(g) + Vector2(0, 2))
	bota.call()
	_certo(jogo._ouviu.has("granja"), "perto toca")
	var ate: float = jogo._ouviu.get("granja", 0.0)
	bota.call()
	_igual(jogo._ouviu.get("granja", 0.0), ate, "e o ovo seguinte, logo depois, sai calado")
	_fechar()


# ---------------------------------------------------------------- o cata-vento

func teste_catavento() -> void:
	await _abrir()
	var v: Catavento = jogo.catavento
	jogo.sinais.mostrar({}, jogo.mundo)
	await _poses(20)
	_certo(not v.travado(), "num dia calmo ele anda à toa")
	jogo.sinais.mostrar({quando = "hoje", lados = [Mapa.Lado.DIREITA]}, jogo.mundo)
	await _poses(20)
	_certo(v.travado(), "no dia ele trava")
	_certo(absf(angle_difference(deg_to_rad(v.aponta()), atan2(Mapa.RUMO[Mapa.Lado.DIREITA].x, Mapa.RUMO[Mapa.Lado.DIREITA].y))) < 0.05, "apontando para a direita: %.0f graus" % v.aponta())
	jogo.sinais.mostrar({quando = "hoje", lados = [Mapa.Lado.CIMA, Mapa.Lado.ESQUERDA]}, jogo.mundo)
	var viu := {}
	for i in 130:
		await _poses(1)
		if v.travado():
			viu[roundi(v.aponta() / 10.0)] = true
	_igual(viu.size(), 2, "vindo de dois lados, ele aponta para um e depois para o outro: %s" % [viu.keys()])
	jogo.sinais.mostrar({quando = "amanha", lados = []}, jogo.mundo)
	var menor := 999.0
	var maior := -999.0
	for i in 24:
		await _poses(1)
		menor = minf(menor, v.aponta())
		maior = maxf(maior, v.aponta())
	_certo(maior - menor > 60.0 and not v.travado(), "na véspera ele balança: %.0f graus" % (maior - menor))
	_fechar()


## O que o Joao catou de madrugada chega na manha: no recado, no resumo do ataque, e ainda depois de fechar o jogo.
func teste_manha_conta_o_que_o_joao_catou() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	var r := {cresceram = 0, prontos = 0, com_sede = 0, presente = 0, dia = 9, ataque = {},
		vila = {ajudas = [{de = "joao", tipo = &"catou", item = "madeira", n = 3, feito = true}, {de = "tatu", tipo = &"regar", n = 2, feito = true}]}}
	var fala := VilaObras.catou(m, r.vila.ajudas[0])
	jogo._virou_dia(r)
	_certo(fala in str(jogo._resumo[0]), "sem ataque, o recado conta: %s" % jogo._resumo[0])
	r.ataque = {cairam = 3, vieram = 4, plantas = 1, maquinas = 0, itens = 0, cercas = 0}
	jogo._virou_dia(r)
	_certo(not fala in str(jogo._resumo[0]), "com ataque, a frase fica para o resumo")
	_igual((jogo._resumo[2] as Array).map(func(a: Dictionary) -> String: return a.item), ["madeira"], "e so o que ele catou vai junto")
	jogo._depois_de_acordar()
	_certo(jogo.manha.visible and _le_na_manha(fala), "o resumo mostra")
	jogo.gravar()
	_fechar()
	await _abrir(false)
	_certo(jogo.manha.visible and _le_na_manha(fala), "fechou o jogo com o resumo na tela: ao voltar, ainda conta")
	# partida de antes guardava so dois, e uma estragada nao pode derrubar nada
	for x: Array in [[["bom dia", r.ataque], 0], [["bom dia", r.ataque, [{tipo = "catou", item = "nada", n = 2}, {tipo = 4}, 7, {tipo = "catou", item = "pedra", n = 2}]], 1], [["bom dia", r.ataque, "x"], 0]]:
		jogo._resumo = x[0]
		jogo.gravar()
		_fechar()
		await _abrir(false)
		_certo(jogo.manha.visible, "o resumo volta")
		_igual((jogo._resumo[2] as Array).size(), x[1], "so o que faz sentido volta")
	_fechar()


func _le_na_manha(fala: String) -> bool:
	return jogo.manha.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.is_visible_in_tree() and l.text == fala)


## O Joao da VilaViva, sem fingir: a arvore da vez treme no golpe dele e tomba; na obra da casa so voa lasca.
func teste_joao_de_verdade() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	m.com_ataques = false
	m.economia.pecas.casa_galinha = 1
	for i in 32 * 24:                           # dentro da fazenda: a camera nao vai a terra seca
		if m.impede("casa_galinha", Vector2i(i % 32, i / 32)) == "":
			_certo(m.construir("casa_galinha", Vector2i(i % 32, i / 32)), "a casa da Filó")
			break
	E.morar(m, ["joao", "galinha"], 0)
	E.dar(m, {"madeira": 200, "pedra": 200, "tijolo": 50}, 90000)
	jogo.vila_viva.refazer()
	_certo(m.chamar("sul"), "chamado")
	m.relogio.passos = 60
	var golpes := []                            # [a arvore da vez, tremeu?, o que mais tremeu]
	jogo.vila_viva.joao_golpe.connect(func(_onde: Vector2) -> void:
		var k: Vector2i = m.empreitada.agora().get("chave", Grade.NADA)
		golpes.append([k, jogo.golpe._tremores.has(k) or not m.objetos.de_pe(k), jogo.golpe._tremores.keys().filter(func(x: Vector2i) -> bool: return x != k).size()]))
	var caiu := []
	m.objeto_caiu.connect(func(k: Vector2i, quem: StringName) -> void: caiu.append([k, quem, jogo.golpe.caindo()]))
	for i in 60 * 120:
		if i % 240 == 0:                        # ele so trabalha a vista
			jogo.heroi.levar(jogo.cenario.vaga(m.empreitada.agora().get("alvo", m.terras.entrada("sul")) + Vector2(1.6, 2.2)))
		await get_tree().process_frame
		if not caiu.is_empty() and not golpes.is_empty():
			break
	_certo(not golpes.is_empty(), "o João bateu (%d)" % golpes.size())
	_certo(golpes.all(func(g: Array) -> bool: return g[1]), "a árvore da vez treme em todo golpe: %s" % [golpes])
	_certo(not caiu.is_empty() and caiu[0][1] == &"joao" and caiu[0][2], "e tomba na frente da pessoa: %s" % [caiu])
	# agora a casa da Filo
	m.empreitada.fila.clear()
	m.empreitada.por(&"casa", "galinha")
	jogo.vila_viva.refazer()
	m.relogio.passos = 60
	var casa := [0, 0, 0]
	jogo.vila_viva.joao_golpe.connect(func(_onde: Vector2) -> void:
		casa[0] += 1
		casa[1] += 1 if jogo.efeitos._soltos.any(func(s: Dictionary) -> bool: return s.peca == "Lasca_tinta") else 0)
	await _poses(30)                            # o que tremia para
	var antes: int = m.objetos.tirados.size()
	for i in 60 * 120:
		if i % 240 == 0:
			jogo.heroi.levar(jogo.vila_viva.onde("joao") + Vector2(0.8, 1.2))
		await get_tree().process_frame
		casa[2] += jogo.golpe._tremores.size()
		if casa[0] >= 3:
			break
	_certo(casa[0] >= 3 and casa[1] == casa[0], "na casa, cada martelada solta lasca: %s" % [casa])
	_igual([casa[2], m.objetos.tirados.size()], [0, antes], "e nenhuma árvore treme nem cai")
	_fechar()


## Toco e pegada nao ficam em cima do que a pessoa fez.
func teste_nada_em_cima_do_que_e_da_pessoa() -> void:
	for e in 4:                                 # as quatro vilas prontas, no dia em que o Grandao vem
		Amostra.visitando = e
		await _abrir()
		_igual(jogo.golpe.tocos(), 0, "vila pronta %d: nenhum toco" % e)
		_certo(_pegadas().size() >= 18, "as pegadas estão lá (%d)" % _pegadas().size())
		_igual(_pegadas().filter(_em_cima), [], "e nenhuma pisa em obra, caminho, canteiro ou praça")
		_fechar()
	Amostra.visitando = -1
	await _abrir()
	_ferro()
	var m: Mundo = jogo.mundo
	jogo.sinais.mostrar({quando = "hoje", lados = [Mapa.Lado.DIREITA]}, m)
	var n := _pegadas().size()
	var q := Grade.quadrado(_pegadas()[0])
	m.economia.pecas.caminho_pedra = 9
	_certo(m.construir("caminho_pedra", q), "caminho em cima da pegada")
	_igual(_pegadas().filter(_em_cima), [], "a trilha desvia na hora")
	_certo(_pegadas().size() >= n - 5, "sem sumir")
	# o toco do dia, com a arvore ainda no ar
	jogo._escolher(Mira.MACHADO)
	var k := await _perto_de(["Arvore", "Ipe", "Mangueira"])
	await _poses(15)
	while m.objetos.de_pe(k):
		jogo._golpear(k)
	_igual(jogo.golpe.tocos(), 1, "o toco está lá")
	q = Grade.quadrado(m.objetos.lista[k].onde)
	jogo.heroi.levar(jogo.cenario.vaga(m.objetos.lista[k].onde + Vector2(0, 2)))
	_igual(m.impede("caminho_pedra", q), "", "onde a árvore estava já dá para construir")
	_certo(m.construir("caminho_pedra", q), "o caminho entra")
	_igual(jogo.golpe.tocos(), 0, "e o toco sai de baixo")
	await _poses(45)
	_certo(not jogo.golpe.caindo() and jogo.golpe.tocos() == 0, "a árvore acaba de cair e não deixa outro")
	_fechar()


func _pegadas() -> Array:
	return jogo.sinais._pegadas.copias("Pegada").map(func(c: Array) -> Vector2: return Vector2(c[0].origin.x, c[0].origin.z))


func _em_cima(p: Vector2) -> bool:
	var q := Grade.quadrado(p)
	return not jogo.mundo.obras.em(q).is_empty() or jogo.mundo.cultivos.tem(q) or p.distance_to(Vector2(0, 18)) < 3.6
