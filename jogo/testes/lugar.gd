extends "res://testes/jogo_base.gd"
## O lugar vivo: a estacao vira em poses, a terra revive, a vila aparece construida, os bichos e as maquinas se mexem,
## a cor escolhida chega na malha, nunca ha mais de 8 luzes e nada sobra depois de refazer.

const Lugar := preload("res://testes/foto_lugar.gd")

var m: Mundo


## Abre o jogo com o Compasso parado: quem bate as poses e o teste.
func _comecar(cena := "", festa := "") -> void:
	Compasso.set_process(false)
	await _abrir()
	m = jogo.mundo
	m.com_ataques = false
	if not jogo.cenario.mudou_estacao.is_connected(jogo.ambiente.estacao):
		jogo.ambiente.ligar(jogo.cenario, m)
	if cena != "":
		jogo.ambiente.limite = Rect2(-40, -40, 80, 80)
		var olha := Lugar.cena(m, cena, festa)
		jogo.cenario.viver(m.terras.vivas.keys())
		jogo.ambiente.seguir(Vector3(olha.x, 0, olha.y), -1.0)
		jogo.oficina.refazer()
		_bater(2)


func _acabar() -> void:
	_fechar()
	Compasso.set_process(true)


func _bater(n: int) -> void:
	for i in n:
		Lugar.bater()


func _obra(id: String) -> Dictionary:
	var l := m.obras.todas(id)
	return l[0] if not l.is_empty() else {}


func _nos(de: Node) -> int:
	return de.find_children("*", "", true, false).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion()).size()


# ------------------------------------------------------------------ 1. estacoes

func teste_a_estacao_vira_em_poses() -> void:
	await _comecar()
	var c: Cenario = jogo.cenario
	c.estacao(0)
	var antes := Cenario.grama_de(0)
	var para := Cenario.grama_de(2)
	_igual(c._chao_vivo.get_shader_parameter(&"grama"), antes, "a grama comeca verde de primavera")
	var avisos := []
	c.mudou_estacao.connect(func(q: int, aos_poucos: bool) -> void: avisos.append([q, aos_poucos]))
	c.virar_estacao(2)
	_igual(avisos, [[2, true]], "avisa uma vez que virou")
	_igual(c.qual_estacao(), 2, "ja e outono para quem perguntar")
	var cores := {}
	for i in Cenario.VIRADA:
		_bater(1)
		cores[c._chao_vivo.get_shader_parameter(&"grama")] = true
		if i < Cenario.VIRADA - 1:
			_certo(c._chao_vivo.get_shader_parameter(&"grama") != para, "a grama chega so na ultima pose")
	_igual(cores.size(), Cenario.VIRADA, "uma cor por pose, sem repetir")
	_certo((c._chao_vivo.get_shader_parameter(&"grama") as Color).is_equal_approx(para), "e termina na cor do outono")
	_bater(20)
	_certo(c._virada.is_empty(), "acabou de virar")
	for x in c._troca:
		if x[1] in Cenario.SAZONAIS:
			_igual((x[0] as MultiMesh).mesh, c._malha.get("%s_outono" % x[1], c._malha.get(x[1])), "%s vestiu a copa de outono" % x[1])
			_igual((x[2] as GeometryInstance3D).get_instance_shader_parameter(&"aperta"), 1.0, "%s assentou" % x[1])
	_igual(jogo.ambiente.ceu.qual, 2, "o ceu sabe que e outono")
	_certo(is_equal_approx(jogo.ambiente._forca_sol, Ambiente.SOL[2]), "a luz do outono chegou")
	# virar para a mesma e virar no meio de outra virada
	avisos.clear()
	c.virar_estacao(3)
	_bater(3)
	c.virar_estacao(1)
	_bater(30)
	_igual(c.qual_estacao(), 1, "vale a ultima que pediram")
	_certo((c._chao_vivo.get_shader_parameter(&"grama") as Color).is_equal_approx(Cenario.grama_de(1)), "com a cor dela")
	c.estacao(9)
	_igual(c.qual_estacao(), 3, "estacao que nao existe vira a ultima")
	_acabar()


func teste_flor_e_capim_da_epoca() -> void:
	await _comecar()
	var c: Cenario = jogo.cenario
	var conta := func(peca: String) -> int:
		return c._troca.reduce(func(s: int, x: Array) -> int: return s + ((x[0] as MultiMesh).visible_instance_count if x[1] == peca else 0), 0)
	var flores := []
	var capim := []
	for e in 4:
		c.estacao(e)
		flores.append(conta.call("Flor_leve"))
		capim.append(conta.call("Tufo"))
	_certo(flores[0] > flores[1] and flores[1] > flores[2] and flores[2] > flores[3] and flores[3] > 0, "a flor vai sumindo ate o inverno: %s" % [flores])
	_certo(capim[0] == capim[1] and capim[1] > capim[2] and capim[2] > capim[3] and capim[3] > 0, "o capim tambem rareia: %s" % [capim])
	# as tres cores de flor moram no mesmo lote, cada copia com a sua
	for x in c._troca:
		if x[1] == "Flor_leve":
			_certo((x[0] as MultiMesh).use_custom_data, "a cor da petala vai em cada copia")
	var cores := {}
	for n in c._cor_da_flor:
		cores[c._cor_da_flor[n].to_html(false)] = true
		_certo(c._cor_da_flor[n].a > 0.5, "%s diz que tem cor" % n)
	_igual(cores.size(), 3, "branca, rosa e amarela")
	_certo(c._cor_da_flor["Flor_leve_rosa"].r > c._cor_da_flor["Flor_leve_rosa"].g * 2.0, "e a rosa e rosa")
	var petala: PackedVector2Array = c._malha["Flor_leve"].surface_get_arrays(0)[Mesh.ARRAY_TEX_UV2]
	var tinge := Array(petala).filter(func(v: Vector2) -> bool: return v.x > 0.5).size()
	_certo(tinge > 20 and tinge < petala.size(), "so a petala troca de cor (%d de %d pontos)" % [tinge, petala.size()])
	_acabar()


func teste_o_que_cai_do_ceu() -> void:
	await _comecar()
	var ceu: Ceu = jogo.ambiente.ceu
	m.relogio.passos = int(m.relogio.duracao_dia * 0.5)
	for e in [0, 1, 2]:
		ceu.virar(e, false)
		_bater(200)
		var n := ceu.quantos()
		_certo(n > 0 and n <= int(Ceu.CAI[e].quantos), "estacao %d: %d pedacinhos no ar" % [e, n])
		_igual(ceu._lotes.quantas(Ceu.CAI[e].peca), n, "so cai o que e da estacao %d" % e)
	# aos poucos: a folha que estava no ar ainda chega ao chao, e depois nao cai mais nenhuma
	ceu.virar(0, true)
	_bater(5)
	_certo(ceu._lotes.quantas(Ceu.CAI[2].peca) > 0, "as ultimas folhas ainda estao caindo")
	_bater(140)
	_igual(ceu._lotes.quantas(Ceu.CAI[2].peca), 0, "e acabam")
	# nevoa: so no inverno, so de manha
	ceu.virar(3, false)
	m.relogio.passos = 5
	_bater(30)
	_certo(ceu._nevoa.visible, "manha de inverno tem nevoa")
	m.relogio.passos = int(m.relogio.duracao_dia * 0.6)
	_bater(40)
	_certo(not ceu._nevoa.visible, "de tarde ela foi embora")
	ceu.virar(0, false)
	m.relogio.passos = 5
	_bater(30)
	_certo(not ceu._nevoa.visible, "e na primavera nao tem")
	_acabar()


# ------------------------------------------------------------------ o chao

## Cada metro quadrado coberto uma vez so e nenhuma emenda solta: todo lado de triangulo ou e a borda ou tem par.
func teste_chao_sem_buraco() -> void:
	var sorte := RandomNumberGenerator.new()
	for caso in 12:
		sorte.seed = caso
		var larg := 33 if caso < 8 else 30         # o ultimo pedaco pode ter numero par de pontos
		var alt := 33 if caso < 10 else 22
		var cor := PackedColorArray()
		for i in larg * alt:
			cor.append(Color.WHITE * (1.0 if caso == 0 or sorte.randf() > 0.02 * caso else 0.6))
		var ordem := Cenario._tecer(cor, larg, alt, caso == 1)
		var area := 0.0
		var lados := {}
		var virado := false
		for k in range(0, ordem.size(), 3):
			var p: Array[Vector2] = []
			for j in 3:
				p.append(Vector2(ordem[k + j] % larg, ordem[k + j] / larg))
				var a := ordem[k + j]
				var b := ordem[k + (j + 1) % 3]
				var chave := Vector2i(mini(a, b), maxi(a, b))
				lados[chave] = lados.get(chave, 0) + 1
			var x := (p[1] - p[0]).cross(p[2] - p[0]) * 0.5
			virado = virado or x <= 0.0
			area += x
		_certo(not virado, "caso %d: todo triangulo olha para cima" % caso)
		_certo(is_equal_approx(area, (larg - 1) * (alt - 1)), "caso %d: cobre tudo uma vez so (%.1f)" % [caso, area])
		var soltos := 0
		for l: Vector2i in lados:
			var a := Vector2i(l.x % larg, l.x / larg)
			var b := Vector2i(l.y % larg, l.y / larg)
			var borda := (a.x == b.x and a.x in [0, larg - 1]) or (a.y == b.y and a.y in [0, alt - 1])
			if lados[l] != (1 if borda else 2):
				soltos += 1
		_igual(soltos, 0, "caso %d: emendas soltas" % caso)
		if caso == 0:
			_certo(ordem.size() / 3 < (larg - 1) * (alt - 1) * 0.8, "chao liso gasta menos da metade: %d triangulos" % (ordem.size() / 3))
		if caso == 1:
			_igual(ordem.size() / 3, (larg - 1) * (alt - 1) * 2, "na festa usa todos os pontos")


# ------------------------------------------------------------------ 2. terra que revive

func teste_a_terra_revive_com_festa() -> void:
	await _comecar()
	var c: Cenario = jogo.cenario
	var nos := _nos(c)
	var ouvi := []
	c.comecou_festa.connect(func(id: String, r: Rect2) -> void: ouvi.append(["comecou", id, r == c._areas[id]]))
	c.festejou.connect(func(id: String) -> void: ouvi.append(["festejou", id]))
	var meio: Vector2 = c._areas.sul.get_center()
	var entra := func() -> bool: return c._prender(meio).is_equal_approx(meio)
	_certo(not entra.call(), "na terra seca nao se anda")
	c.reviver_com_festa("sul")
	_igual(ouvi, [["comecou", "sul", true]], "avisa a camera na hora")
	_certo(c.festejando(), "a festa comecou")
	_certo(not jogo.ambiente._visita.is_empty(), "a camera foi ver")
	var poses := 0
	var viu_onda := false
	while c.festejando() and poses < 400:
		if c._fatiado:
			await get_tree().process_frame
		_bater(1)
		poses += 1
		if c.festejando() and c._festa.pose >= 0:
			if not viu_onda:
				viu_onda = true
				var com := 0
				for no: Node3D in c._festa.novos + c._festa.velhos:
					for g: GeometryInstance3D in no.find_children("*", "GeometryInstance3D", true, false):
						com += 1 if absf(g.get_instance_shader_parameter(&"festa") if g.get_instance_shader_parameter(&"festa") != null else 0.0) > 0.0 else 0
				_certo(com > 5, "a onda esta nas malhas (%d)" % com)
			_certo(not entra.call(), "enquanto a onda passa ainda nao se entra")
	_certo(viu_onda, "a onda passou")
	_igual(ouvi[-1], ["festejou", "sul"], "avisa quando acaba")
	_certo(c.vivas.has("sul") and entra.call(), "agora da para andar la")
	_certo(jogo.ambiente._visita.is_empty(), "e a camera voltou")
	await _quadros(2)
	_igual(c.find_children("Velho*", "", true, false).size(), 0, "nada da terra seca ficou para tras")
	for g: GeometryInstance3D in c.find_children("*", "GeometryInstance3D", true, false):
		var f: Variant = g.get_instance_shader_parameter(&"festa")
		_certo(f == null or f == 0.0, "%s parou de ondular" % g.name)
		_certo(g.visible or g in c.rasteiro, "%s aparece" % g.name)
	# o mesmo que reviver sem festa
	var com_festa := _nos(c)
	_acabar()
	await _comecar()
	_igual(_nos(jogo.cenario), nos, "comeca igual")
	jogo.cenario.reviver("sul")
	await _quadros(2)
	_igual(_nos(jogo.cenario), com_festa, "com festa ou sem, fica a mesma quantidade de coisas")
	_acabar()


func teste_festa_que_nao_pode() -> void:
	await _comecar()
	var c: Cenario = jogo.cenario
	var ouvi := []
	c.festejou.connect(func(id: String) -> void: ouvi.append(id))
	c.reviver_com_festa(Terras.FAZENDA)
	c.reviver_com_festa("marte")
	_igual(ouvi, [Terras.FAZENDA, "marte"], "quem ja esta viva ou nao existe acaba na hora")
	_certo(not c.festejando(), "sem festa nenhuma")
	# duas de uma vez: uma espera a outra
	ouvi.clear()
	c.reviver_com_festa("sul")
	c.reviver_com_festa("leste")
	var poses := 0
	while ouvi.size() < 2 and poses < 800:
		await get_tree().process_frame
		_bater(1)
		poses += 1
	_igual(ouvi, ["sul", "leste"], "uma de cada vez, na ordem")
	_certo(c.vivas.has("sul") and c.vivas.has("leste"), "e as duas ficam vivas")
	_acabar()


# ------------------------------------------------------------------ 3. vila

func teste_as_dezesseis_casas() -> void:
	await _comecar()
	Lugar.vila(m)
	jogo.cenario.viver(m.terras.vivas.keys())
	for v in ["capivara", "tatu"]:
		m.vila.estado[v] = Vila._novo(m.relogio.dia)
	jogo.oficina.refazer()
	_bater(1)
	var o: Oficina = jogo.oficina
	var casas: Dictionary = Oficina.tabela("casas").casas.duplicate()
	casas.erase("andaime")
	_igual(casas.size(), 16, "sao 16 moradores")
	for id: String in casas:
		_igual(o._paradas.quantas(Acervo.peca_de("casa_" + id)), 1, "a casa de %s esta de pe" % id)
	# a cor escolhida chega na copia dela; -1 e a de fabrica
	var q: Vector2i = _obra("casa_capivara").q
	var pintada := func() -> Color:
		return o._paradas.copias("Casa_capivara")[0][1]
	m.obras.feitas[q].cor = 3
	m.mudou_obra.emit(q)
	_bater(8)
	var quero := Color(Ajustes.aparencias().cores[3])
	_certo(Color(pintada.call(), 1.0).is_equal_approx(quero), "a parede pegou a cor 3")
	m.obras.feitas[q].cor = -1
	m.mudou_obra.emit(q)
	_bater(8)
	_certo(Color(pintada.call(), 1.0).is_equal_approx(Color(casas.capivara.parede)), "sem escolha, a cor de fabrica")
	m.obras.feitas[q].cor = 999
	m.mudou_obra.emit(q)
	_bater(8)
	_certo(Color(pintada.call(), 1.0).is_equal_approx(Color(casas.capivara.parede)), "cor que nao existe tambem")
	# quem esta em casa: janela acesa, luz e fumaca
	o.quem_esta = func(id: String) -> bool: return id == "capivara"
	_bater(7)
	_certo(o.em_casa(q), "a capivara esta em casa")
	_igual(pintada.call().a, 1.0, "janela acesa")
	_igual(o._paradas.copias("Casa_tatu")[0][1].a, 2.0, "a do tatu apagada")
	o.quem_esta = func(_id: String) -> bool: return false
	_bater(7)
	_certo(not o.em_casa(q), "saiu")
	_igual(pintada.call().a, 2.0, "apagou a janela")
	o.quem_esta = Callable()
	_bater(7)
	_acabar()


func teste_casa_nova_no_andaime() -> void:
	await _comecar()
	m.terras.vivas["sul"] = true
	jogo.cenario.viver(["sul"])
	Lugar._rico(m)
	m.vila.estado["capivara"] = Vila._novo(m.relogio.dia)
	var casa := Lugar._por(m, "casa_capivara", Vector2(0, 17))
	_certo(not casa.is_empty(), "construiu")
	var o: Oficina = jogo.oficina
	_bater(2)
	_igual([o._paradas.quantas("Casa_andaime"), o._paradas.quantas("Casa_capivara")], [1, 0], "primeiro o andaime")
	_bater(Oficina.OBRA + 8)
	_igual([o._paradas.quantas("Casa_andaime"), o._paradas.quantas("Casa_capivara")], [0, 1], "depois a casa")
	m.mudou_obra.emit(casa.q)
	_bater(8)
	_igual(o._paradas.quantas("Casa_andaime"), 0, "pintar nao poe andaime de novo")
	o.refazer()
	_bater(1)
	_igual(o._paradas.quantas("Casa_capivara"), 1, "carregar a partida tambem nao")
	_acabar()


func teste_mesa_banca_e_festa() -> void:
	await _comecar("praca")
	var p: Praca = jogo.oficina.praca
	var itens := m.ajustes.itens()
	var servidos := Praca.pratos(m.vila)
	_igual(servidos.size(), 6, "seis comidas em seis pratos")
	_igual(servidos.slice(0, 4), ["broa", "queijo", "geleia", "bolo"] as Array[String], "um de cada antes de repetir")
	for id: String in m.vila.mesa:
		_certo(p._lotes.quantas(itens[id].peca) >= 1, "%s esta na mesa" % id)
	# em cima do prato de verdade: o fundo da malha encosta na altura do prato
	var pratos: Array = Oficina.tabela("casas").mesa.pratos
	var x: Transform3D = p._lotes.copias(itens["geleia"].peca)[0][0]
	var fundo := (x * Acervo.caixa(itens["geleia"].peca)).position.y
	_certo(pratos.any(func(l: Array) -> bool: return absf(fundo - l[1]) < 0.01), "a geleia encosta no prato (%.3f)" % fundo)
	for id: String in m.vila.banca:
		_certo(p._lotes.quantas(itens[id].peca) >= 1, "%s esta na banca" % id)
	var antes := p._lotes.quantas(itens["broa"].peca)
	m.vila.mesa.erase("broa")
	m.mudou_bolsa.emit()
	_igual(p._lotes.quantas(itens["broa"].peca), antes - 2, "comeram a broa")
	m.vila.mesa.clear()
	m.vila.banca.clear()
	m.mudou_bolsa.emit()
	for id: String in ["queijo", "geleia", "bolo", "fuba", "la"]:
		_igual(p._lotes.quantas(itens[id].peca), 0, "%s sumiu" % id)
	# festa
	for f: String in ["junina", "flores", "luau", "colheita"]:
		if not Acervo.tem("Festa_" + f):
			continue
		m.vila.festa = {id = f, porcoes = 0, meta = 12, venceu = false}
		m.mudou_bolsa.emit()
		_igual(p._lotes.quantas("Festa_" + f), 1, "a festa %s enfeitou a mesa" % f)
		_certo(p.luzes().size() >= 1, "com luz")
	m.vila.festa = {}
	m.mudou_bolsa.emit()
	_igual(p._lotes.quantas("Festa_junina") + p._lotes.quantas("Festa_flores"), 0, "acabou a festa, guardou o enfeite")
	_igual(Praca._repartir({}, 6), [] as Array[String], "mesa vazia nao serve nada")
	_igual(Praca._repartir({a = 9}, 3), ["a", "a", "a"] as Array[String], "so uma coisa: repete")
	_acabar()


# ------------------------------------------------------------------ 4. lugares de trabalho e casas que crescem

func _parte(o: Dictionary) -> Transform3D:
	var l: Array = jogo.oficina._vivas.copias(TrabalhoVivo.peca_que_gira(o))
	return l[0][0] if not l.is_empty() else Transform3D.IDENTITY


func teste_lugares_de_trabalho() -> void:
	await _comecar("trabalho")
	var o: Oficina = jogo.oficina
	var no_posto := {}
	o.quem_trabalha = func(q: Vector2i) -> bool: return no_posto.has(q)
	_bater(2)
	for id: String in TrabalhoVivo.PARTE:
		var x := _obra(id)
		var antes := _parte(x)
		_igual(o._vivas.quantas(TrabalhoVivo.peca_que_gira(x)), 1, "%s tem a parte que gira, uma so" % id)
		_bater(20)
		_certo(_parte(x).is_equal_approx(antes), "%s vazia: nada gira" % id)
		no_posto[x.q] = true
		var poses := {}
		var maior := 0.0
		for i in 24:
			var a := _parte(x).basis.get_rotation_quaternion()
			_bater(1)
			var b := _parte(x).basis.get_rotation_quaternion()
			poses[b.x + b.y * 3 + b.z * 7] = true
			maior = maxf(maior, a.angle_to(b))
		_certo(poses.size() >= 8, "%s com gente: gira em varias poses (%d)" % [id, poses.size()])
		_certo(maior < 0.75, "%s nunca da um tranco (%.2f)" % [id, maior])
		_igual(o._fervendo.quantas(Acervo.peca_de(id)), 1, "%s ferve enquanto trabalha" % id)
		# rachada: sem a parte que gira, quieta, mesmo com alguem la
		x.rachada = true
		m.mudou_obra.emit(x.q)
		_bater(8)
		_igual(o._vivas.quantas(TrabalhoVivo.peca_que_gira(x)), 0, "%s rachada perde a parte que gira" % id)
		_certo(not o._andando.get(x.q, false), "e nao anda")
		x.rachada = false
		m.mudou_obra.emit(x.q)
		no_posto.erase(x.q)
		_bater(8)
		_certo(not o._andando.get(x.q, false), "%s: foram embora, parou" % id)
	# pronto a vista
	var ovo := m.ajustes.itens()["ovo"].peca
	_certo(o._itens.quantas(ovo) >= 2, "os dois ovos aparecem")
	_obra("granja").saida = {}
	_bater(1)
	_igual(o._itens.quantas(ovo), 0, "recolheu, sumiram")
	_acabar()


func teste_lugar_esperando_a_dona() -> void:
	await _comecar("espera")
	var o: Oficina = jogo.oficina
	_bater(2)
	_igual(o._paradas.quantas("Placa_madeira"), 3, "sem as familias, uma placa em cada lugar")
	_igual(o.trabalho._retratos.size(), 3, "com o retrato de quem falta")
	for id: String in TrabalhoVivo.PARTE:
		_certo(not o._andando.get(_obra(id).q, false), "%s parada" % id)
	_igual(TrabalhoVivo.espera(_obra("leiteria"), m), "vaca", "a leiteria espera a Mimosa")
	m.vila.estado["vaca"] = Vila._novo(m.relogio.dia)
	jogo.oficina.refazer()
	_bater(1)
	_igual(o._paradas.quantas("Placa_madeira"), 2, "ela chegou: a placa dela sai")
	_certo(o.trabalho._retratos.size() == 2 and not o.trabalho._retratos.has(_obra("leiteria").q), "e o retrato vai junto")
	_acabar()


func teste_casa_que_cresce() -> void:
	await _comecar("trabalho")
	var o: Oficina = jogo.oficina
	m.vila.estado["vaca"].familia = 1
	o.refazer()
	_bater(1)
	var tem := func() -> int: return range(1, 4).filter(func(k: int) -> bool: return o._paradas.quantas("Casa_vaca_mais_%d" % k) == 1).size()
	_igual(tem.call(), 0, "sozinha, sem quarto a mais")
	m.vila.estado["joao"] = Vila._novo(m.relogio.dia)
	m.empreitada.por(&"casa", "vaca")
	_bater(7)
	_igual([o._paradas.quantas("Casa_andaime"), o._paradas.quantas("Casa_vaca")], [1, 1], "na vez dela: andaime junto da casa")
	m.empreitada.fila.clear()
	for k in 3:
		m.vila.crescer("vaca")
		_bater(2)
		_igual([o._paradas.quantas("Casa_andaime"), tem.call()], [1, k], "poeira: o quarto %d ainda nao se ve" % (k + 1))
		_bater(Oficina.CRESCE - 1)
		_igual([o._paradas.quantas("Casa_andaime"), o._vivas.quantas("Casa_vaca_mais_%d" % (k + 1))], [0, 1], "e pula para fora")
		_bater(Oficina.NOVO.size() + 2)
		_igual([o._vivas.quantas("Casa_vaca"), o._paradas.quantas("Casa_vaca"), tem.call()], [0, 1, k + 1], "assentou com %d" % (k + 1))
	m.vila.crescer("vaca")
	_bater(3)
	_igual([m.vila.familia("vaca"), tem.call()], [4, 3], "de quatro nao passa")
	# a casa some no meio da obra: nada sobra
	m.fato.emit(&"cresceu", {morador = "galinha", parente = "", quantos = 4})
	_bater(3)
	m.obras.tirar(m.vila.casa_de("galinha"))
	m.mudou_obra.emit(Grade.quadrado(Vector2(-6, 20)))
	for q: Vector2i in o._crescendo.keys():
		if not m.obras.feitas.has(q):
			m.mudou_obra.emit(q)
	_bater(20)
	_igual(o._crescendo.size(), 0, "casa tirada no meio da festa nao deixa rastro")
	# fato de quem nao tem casa, ou que ninguem conhece, nao quebra
	m.fato.emit(&"cresceu", {morador = "galinha", parente = "", quantos = 4})
	m.fato.emit(&"cresceu", {morador = "ninguem", parente = "", quantos = 2})
	_bater(3)
	_certo(true, "e o jogo segue")
	_acabar()


# ------------------------------------------------------------------ 5. maquinas

func teste_maquinas_andam_param_e_pedem() -> void:
	await _comecar("maquinas")
	var o: Oficina = jogo.oficina
	_bater(1)
	_igual(o._vivas.quantas("Moinho_pas"), 1, "as pas estao no moinho parado")
	var pas: Transform3D = o._vivas.copias("Moinho_pas")[0][0]
	_bater(5)
	_igual(o._vivas.copias("Moinho_pas")[0][0], pas, "e nao giram a toa")
	_obra("moinho").receita = 0
	_obra("moinho").falta = 999999
	for x: Array in [["tacho", "Tacho_colher"], ["queijeira", "Queijeira_prensa"], ["tear", "Tear_pente"], ["moinho", "Moinho_pas"]]:
		var lugares := {}
		for i in 40:
			_bater(1)
			for c: Array in o._vivas.copias(x[1]):
				lugares[c[0]] = true
		_certo(lugares.size() >= 4, "%s se mexe em poses (%d)" % [x[1], lugares.size()])
	_certo(o._fervendo.quantas("Queijeira") == 1 and o._maquinas.quantas("Queijeira") == 0, "trabalhando, a massa ferve")
	var fogo := func() -> int: return o._vivas.quantas("Fogueira_fogo_0") + o._vivas.quantas("Fogueira_fogo_1") + o._vivas.quantas("Fogueira_fogo_2")
	_igual(fogo.call(), 2, "fogo no forno e no tacho que trabalham")
	# parada: o balao mostra o que falta
	var parado: Dictionary = m.obras.todas("tacho").filter(func(b: Dictionary) -> bool: return b.receita < 0)[0]
	var falta := o.falta(parado)
	_certo(falta.size() >= 1, "falta alguma coisa no tacho parado")
	_certo(o._itens.quantas("Balao") >= 1, "e o balao aparece")
	for peca in falta:
		_certo(o._itens.quantas(peca) >= 1, "%s esta no balao" % peca)
	for r in m.ajustes.receitas:                # completa a receita: nada mais a pedir
		if r.maquina == "tacho" and m.producao.sabe(r):
			parado.entrada = r.entra.duplicate()
			break
	_igual(o.falta(parado), [] as Array[String], "com tudo dentro nao pede nada")
	# rachou: para, troca de malha, perde a luz
	var queijeira := _obra("queijeira")
	queijeira.rachada = true
	m.mudou_obra.emit(queijeira.q)
	_bater(7)
	_igual([o._fervendo.quantas("Queijeira"), o._maquinas.quantas("Queijeira_rachada")], [0, 1], "rachada aparece rachada")
	_acabar()


func teste_item_apoiado_no_tampo() -> void:
	await _comecar("maquinas")
	var o: Oficina = jogo.oficina
	_bater(1)
	var tampo := o._tampo()
	var vistos := 0
	for e in m.obras.todas("esteira"):
		for x: Array in e.itens:
			var peca := m.ajustes.itens()[x[0]].peca
			var onde := Oficina.lugar_na_esteira(e, x, m.ajustes.esteira)
			for c: Array in o._itens.copias(peca):
				var t: Transform3D = c[0]
				if Vector2(t.origin.x, t.origin.z).distance_to(onde) < 0.01:
					vistos += 1
					_certo(absf((t * Acervo.caixa(peca)).position.y - tampo) < 0.005, "%s encosta no pano" % peca)
	var na_vista := m.obras.todas("esteira").filter(func(e: Dictionary) -> bool: return Oficina.a_vista(o).has_point(Obras.meio(e))).size()
	_certo(na_vista >= 8, "a esteira esta na frente da camera")
	_igual(vistos, na_vista, "todo item que a camera ve esta na esteira, e so esses")
	_acabar()


# ------------------------------------------------------------------ 6. enfeites

func teste_enfeites_que_se_mexem() -> void:
	await _comecar("enfeites")
	var o: Oficina = jogo.oficina
	var tabela := Oficina.tabela("enfeites")
	var testados := 0
	for q in m.obras.feitas:
		var obra := m.obras.feitas[q]
		var peca := Acervo.peca_de(obra.id)
		var mexe := Oficina._o_que_mexe(peca)
		if mexe.is_empty():
			continue
		testados += 1
		var nomes: Array = [mexe.peca] + mexe.get("poses", [])
		var estados := {}
		var cor := Lotes.SEM_COR
		for i in 90:
			_bater(1)
			for n: String in nomes:
				for c: Array in o._vivas.copias(n):
					if Vector2((c[0] as Transform3D).origin.x, (c[0] as Transform3D).origin.z).distance_to(Obras.meio(obra)) < 1.2:
						estados[[n, c[0]]] = true
						cor = c[1]
		_certo(estados.size() >= 2, "%s se mexe (%d estados)" % [obra.id, estados.size()])
		if tabela.get(peca, {}).get("cor", "") != "":
			_certo(cor.is_equal_approx(Color(Ajustes.aparencias().cores[obra.cor])), "e a parte que mexe leva a cor escolhida em %s" % obra.id)
	_certo(testados >= 10, "foram %d enfeites" % testados)
	# a previa de quem vai construir mostra a peca inteira
	for id: String in ["balanco", "galo_vento", "fonte", "tacho", "isca", "casa_onca", "caminho_pedra"]:
		_certo(not Oficina.partes({id = id, giro = 0}).is_empty(), "a previa de %s tem peca" % id)
	_acabar()


func teste_caminho_e_cerca() -> void:
	await _comecar("enfeites")
	var c: Cenario = jogo.cenario
	var giros := {}
	for q in 30:
		var x: Array = Oficina.partes({id = "caminho_pedra", giro = 0, q = Vector2i(q, 3)})[0]
		giros[(x[1] as Transform3D).basis.x.snapped(Vector3.ONE * 0.1)] = true
	_igual(giros.size(), 4, "a pedra do caminho cai para os quatro lados")
	_igual(Oficina.partes({id = "caminho_pedra", giro = 0, q = Vector2i(5, 3)}), Oficina.partes({id = "caminho_pedra", giro = 2, q = Vector2i(5, 3)}), "sempre igual no mesmo quadrado")
	for id: String in ["caminho_terra", "caminho_tijolo", "cerquinha_branca", "cerca_viva"]:
		var o := _obra(id)
		var p := Obras.meio(o)
		_certo(c.livre(p, 0.2).distance_to(p) < 0.01, "da para passar por %s" % id)
	_certo(jogo.oficina.altura_em(Obras.meio(_obra("cerquinha_branca"))) >= 0.0, "a cerquinha se pula")
	_certo(c.piso_do_quadrado(Grade.quadrado(Vector2(0, 17))) > 0.005, "no largo o ladrilho e o canteiro sobem um dedo")
	_igual(c.piso_do_quadrado(Grade.quadrado(Vector2(-9, 13))), 0.0, "na grama nao")
	# no meio da fileira a cerca liga dos dois lados; na ponta, de um so
	var fila: Array[Dictionary] = []
	var ponta := Grade.quadrado(Vector2(-6, 12.5))
	for y in 12:                                # a primeira linha com cinco quadrados livres
		if range(5).all(func(x: int) -> bool: return m.impede("cerca_viva", ponta + Vector2i(x, y)) == "" and m.obras.id_em(ponta + Vector2i(x, y + 1)) != "cerca_viva"):
			for x in 5:
				m.construir("cerca_viva", ponta + Vector2i(x, y), 0)
				fila.append(m.obras.em(ponta + Vector2i(x, y)))
			break
	_igual(fila.size(), 5, "coube a fileira")
	var bracos := fila.map(func(o: Dictionary) -> int: return Oficina.partes(o, m).size() - 1)
	_igual(bracos, [1, 2, 2, 2, 1], "a cerca viva liga nas vizinhas")
	_acabar()


func teste_so_oito_luzes() -> void:
	await _comecar()
	Lugar.vila(m)
	jogo.cenario.viver(m.terras.vivas.keys())
	jogo.oficina.refazer()
	var a: Ambiente = jogo.ambiente
	a.limite = Rect2(-40, -40, 80, 80)
	_certo(a._das_obras.size() + a._fontes.size() > 12, "ha luz de sobra para escolher (%d)" % (a._das_obras.size() + a._fontes.size()))
	jogo.set_process(false)                     # a principal acerta a noite pelo relogio
	a.noite = 0.0
	a.seguir(Vector3.ZERO, -1.0)
	_igual(a.acesas(), 0, "de dia nenhuma")
	a.noite = 1.0
	for p: Vector2 in [Vector2(0, 0), Vector2(-4, 4), Vector2(0, 17), Vector2(22, 0), Vector2(-25, -18)]:
		a.seguir(Vector3(p.x, 0, p.y), -1.0)
		for i in 12:
			await get_tree().process_frame
			a._process(0.2)
			_bater(1)
		_igual(a.luzes.size(), 8, "sao sempre as mesmas 8 lampadas")
		_certo(a.acesas() <= 8 and a.acesas() >= 1, "em %s acenderam %d" % [p, a.acesas()])
		var todas := (a._fontes + a._das_obras).map(func(x: Array) -> float: return Vector2(x[0].x, x[0].z).distance_to(a.alvo()))
		todas.sort()
		for l in a.luzes:
			if l.visible:
				_certo(Vector2(l.position.x, l.position.z).distance_to(a.alvo()) <= todas[mini(7, todas.size() - 1)] + 0.05, "so as mais perto")
	jogo.oficina.mudaram_luzes.emit([])
	_acabar()


# ------------------------------------------------------------------ 7. isca e esguicho

func teste_isca_e_esguicho_de_dia() -> void:
	await _comecar()
	m.terras.vivas["sul"] = true
	jogo.cenario.viver(["sul"])
	Lugar._rico(m)
	jogo.ambiente.limite = Rect2(-40, -40, 80, 80)
	jogo.ambiente.seguir(Vector3(0, 0, 17), -1.0)
	var isca := Lugar._por(m, "isca", Vector2(-1, 17))
	var esguicho := Lugar._por(m, "esguicho", Vector2(2, 17))
	var o: Oficina = jogo.oficina
	var jeitos := {}
	var pingou := false
	for i in 40:
		_bater(1)
		for c: Array in o._vivas.copias("Isca"):
			jeitos[c[0]] = true
		pingou = pingou or o._efeitos._lotes.quantas("Gota") > 0
	_certo(jeitos.size() >= 4, "a isca se balanca (%d)" % jeitos.size())
	_igual(o._paradas.quantas("Isca"), 0, "e nao aparece duas vezes")
	_igual(o._paradas.quantas("Esguicho"), 1, "o esguicho inteiro esta la de dia")
	_certo(pingou, "e pinga de vez em quando")
	_igual(o._paradas.quantas("Esguicho_base") + o._vivas.quantas("Esguicho_topo"), 0, "sem topo repetido")
	isca.caida = true
	m.mudou_obra.emit(isca.q)
	_bater(8)
	_igual([o._vivas.quantas("Isca"), o._paradas.quantas("Isca_comida")], [0, 1], "comida: so sobrou o resto")
	var t: Transform3D = o._paradas.copias("Isca_comida")[0][0]
	_certo(t.basis.y.normalized().is_equal_approx(Vector3.UP), "sem tombar")
	isca.caida = false
	m.mudou_obra.emit(isca.q)
	_bater(8)
	_igual([o._vivas.quantas("Isca"), o._paradas.quantas("Isca_comida")], [1, 0], "consertada volta a se mostrar")
	m.obras.tirar(esguicho.q)
	m.mudou_obra.emit(esguicho.q)
	_bater(2)
	_igual(o._paradas.quantas("Esguicho"), 0, "tirou, sumiu")
	_acabar()


# ------------------------------------------------------------------ 8. efeitos

func teste_efeitos_comecam_e_acabam() -> void:
	Compasso.set_process(false)
	var e := Efeitos.new()
	add_child(e)
	e.montar()
	var chegou := [0]
	var de := Vector3(0, 1, 0)
	var para := Vector3(4, 0.5, 2)
	e.levar("Ovo" if Acervo.tem("Ovo") else "Gota", de, para, func() -> void: chegou[0] += 1)
	var alto := 0.0
	for i in 16:
		_bater(1)
		for c: Array in e._lotes.copias("Ovo" if Acervo.tem("Ovo") else "Gota"):
			alto = maxf(alto, (c[0] as Transform3D).origin.y)
	_certo(alto > 1.2, "o item vai em arco (%.2f)" % alto)
	_igual(chegou[0], 1, "e avisa uma vez quando chega")
	e.levar("Gota", de, de)                     # sem aviso e sem sair do lugar
	e.subir("Coracao", de, 2)
	e.confete(de, 24)
	e.brilhar(de, 4)
	_bater(2)
	_igual(e._lotes.quantas("Coracao"), 2, "dois coracoes")
	_igual(e._lotes.quantas("Confete"), 24, "vinte e quatro papeizinhos")
	var cores := {}
	for c: Array in e._lotes.copias("Confete"):
		cores[c[1]] = true
	_igual(cores.size(), Efeitos.CONFETE.size(), "de todas as cores")
	_certo(e._lotes.quantas("Brilho") > 0, "e brilho")
	_bater(40)
	for n in ["Coracao", "Confete", "Brilho", "Gota", "Ovo"]:
		_igual(e._lotes.quantas(n), 0, "%s acabou" % n)
	_igual(e._soltos.size(), 0, "nada guardado")
	e.free()
	Compasso.set_process(true)


func teste_a_planta_pronta_chama_e_se_deixa_puxar() -> void:
	await _comecar("roca")
	var r: Roca = jogo.roca
	var q := Grade.quadrado(Vector2(-4.5, 15.5))
	var peca := m.ajustes.cultivo(m.cultivos.canteiros[q].cultivo).pecas[-1]
	r.chegou(Vector2(-20, 17))
	_igual(r._animadas.size(), 0, "de longe ninguem se mexe")
	r.chegou(Grade.centro(q) + Vector2(0.3, 0.8))
	_certo(r._animadas.has(q) and r._animadas.size() < m.cultivos.canteiros.size(), "so as de perto (%d)" % r._animadas.size())
	var jeitos := {}
	var juntas := 0
	for n in 46:
		jeitos[Roca.balanco(q, n)] = true
		juntas += 1 if Roca.balanco(q, n) != 0.0 and Roca.balanco(q, n) == Roca.balanco(q + Vector2i.RIGHT, n) else 0
	_certo(jeitos.size() >= 6, "balanca em poses (%d)" % jeitos.size())
	_certo(juntas < 6, "e a vizinha no tempo dela (%d juntas)" % juntas)
	_bater(3)
	var tinha := r._lotes[peca].visible_instance_count
	_certo(m.colher(q), "colheu")
	r._desenhar()
	_igual(r._lotes[peca].visible_instance_count, tinha - 1, "ja saiu da terra")
	_igual(r._colhidas.quantas(peca), 1, "mas ainda se ve, esticando")
	var alturas := []
	for i in Roca.PUXA.size():
		var l := r._colhidas.copias(peca)
		if not l.is_empty():
			alturas.append((l[0][0] as Transform3D).basis.y.length())
		_bater(1)
	_certo(alturas.size() >= 3 and alturas[1] > alturas[0], "estica: %s" % [alturas])
	_igual(r._colhidas.quantas(peca), 0, "e solta")
	r.chegou(Vector2(-20, 17))
	_bater(1)
	_igual(r._animadas.size(), 0, "foi embora: todas param")
	_acabar()


func teste_cabem_as_96_plantas() -> void:
	await _comecar()
	for id in m.terras.todas():
		m.terras.vivas[id] = true
	jogo.cenario.viver(m.terras.vivas.keys())
	var cabem := m.ajustes.maximo
	for id in m.terras.todas():
		cabem += int(m.terras.dados(id).get("canteiros", 0))
	_igual(cabem, 96, "com tudo vivo sao 96 canteiros")
	m.cultivos.canteiros.clear()
	for k in cabem:                             # todas da mesma planta: e o pior caso do lote
		var q := Grade.quadrado(Vector2(-7.5 + k % 16, 13.5 + k / 16))
		m.cultivos.abrir(q)
		m.cultivos.plantar(q, "repolho")
		m.cultivos.canteiros[q].idade = 99
	jogo.roca.refazer()
	_bater(1)
	_igual(jogo.roca._lotes[m.ajustes.cultivo("repolho").pecas[-1]].visible_instance_count, m.cultivos.canteiros.size(), "todas aparecem")
	_certo(m.cultivos.canteiros.size() >= 96, "e sao 96 (%d)" % m.cultivos.canteiros.size())
	_acabar()


# ------------------------------------------------------------------ 9. peso e sobra

func teste_nada_sobra_depois_de_refazer() -> void:
	await _comecar()
	Lugar.vila(m)
	jogo.cenario.viver(m.terras.vivas.keys())
	jogo.ambiente.seguir(Vector3.ZERO, -1.0)
	jogo.oficina.refazer()
	jogo.roca.refazer()
	_bater(60)                                  # as malhas que se revezam aparecem todas uma vez
	await _quadros(2)
	var nos := _nos(jogo)
	var refeitas: int = jogo.oficina._paradas.refeitas
	for i in 50:
		jogo.oficina.refazer()
		jogo.roca.refazer()
		if i % 10 == 0:
			_bater(1)
	_bater(3)
	await _quadros(2)
	_igual(_nos(jogo), nos, "cinquenta vezes depois ha o mesmo numero de nos")
	_igual(jogo.oficina._paradas.refeitas, refeitas, "e nenhuma sombra foi refeita sem mudar nada")
	for q: Vector2i in m.obras.feitas.keys():
		if not Obras.fixa(m.obras.feitas[q]):
			m.obras.tirar(q)
	jogo.oficina.refazer()
	_bater(40)                                  # a sombra se refaz um pedaco por pose
	await _quadros(2)
	var sobrou := []
	for l: Lotes in [jogo.oficina._paradas, jogo.oficina._maquinas, jogo.oficina._fervendo, jogo.oficina._vivas, jogo.oficina._itens]:
		for n: String in l.malhas:
			if l.quantas(n) > 0:
				sobrou.append(n)
	_igual(sobrou, [], "sem obra nenhuma, nenhuma malha")
	_igual(jogo.oficina._paradas._sombras.size(), 0, "nem sombra sem dono")
	_igual(jogo.oficina._paradas.get_child_count(), 0, "nem no vazio")
	_acabar()


func teste_so_se_mexe_no_que_mudou() -> void:
	await _comecar()
	Lugar.vila(m)
	jogo.cenario.viver(m.terras.vivas.keys())
	jogo.oficina.refazer()
	_bater(3)
	var p: Lotes = jogo.oficina._paradas
	var antes := p.refeitas
	_bater(60)
	_igual(p.refeitas, antes, "parado, nenhuma sombra e refeita")
	var o := _obra("poste_luz")
	m.mudou_obra.emit(o.q)
	_igual(jogo.oficina._pulando.has(o.q), true, "mudou: da um pulinho")
	jogo.oficina._desenhar_paradas()
	_igual(p.quantas("Poste_luz") + 1, m.obras.todas("poste_luz").size(), "enquanto pula sai do lote dos parados")
	_bater(1)
	_igual(jogo.oficina._vivas.quantas("Poste_luz"), 1, "e vai com os que se mexem")
	_bater(12)
	_igual(p.quantas("Poste_luz"), m.obras.todas("poste_luz").size(), "depois volta")
	_igual(jogo.oficina._vivas.quantas("Poste_luz"), 0, "sem ficar em dobro")
	_certo(p.refeitas - antes <= 2, "so a sombra do pedaco dele foi refeita (%d)" % (p.refeitas - antes))
	# quantas malhas ha em cena: o que passa disto vira desenho a mais no celular
	var malhas := jogo.find_children("*", "GeometryInstance3D", true, false).size()
	_certo(malhas <= 1400, "com tudo construido e tudo vivo ha %d malhas em cena" % malhas)
	_acabar()


func teste_a_malha_simples_so_na_distancia_do_jogo() -> void:
	_igual(Lotes.folga(0.0), 1.0, "sem erro aceito fica a malha inteira")
	_certo(Lotes.folga(0.1) < 1.0 and Lotes.folga(0.35) < Lotes.folga(0.1), "quanto mais erro aceita, mais cedo troca")
	var no := MultiMeshInstance3D.new()
	no.multimesh = MultiMesh.new()
	Lotes.sombrear(no)
	_igual(no.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "a peca deixa de fazer sombra")
	var s: MultiMeshInstance3D = no.get_child(0)
	_igual(s.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY, "quem faz e a gemea dela")
	_igual(s.multimesh, no.multimesh, "com as mesmas copias")
	no.free()


## A arvore na frente de quem joga se abaixa: todo lote de arvore sabe disso, o resto nao, e a posicao so anda na batida da pose.
func teste_arvore_se_abaixa() -> void:
	await _comecar()
	var altas := 0
	for no: MultiMeshInstance3D in jogo.cenario.find_children("*", "MultiMeshInstance3D", true, false):
		var cede: Variant = no.get_instance_shader_parameter(&"cede")
		if String(no.name).rstrip("0123456789") in Cenario.ALTAS:
			altas += 1
			_igual(cede, 1.0, "%s se abaixa" % no.name)
		else:
			_certo(cede == null or cede == 0.0, "%s fica como esta" % no.name)
	_certo(altas > 0, "ha arvore no cenario")
	var antes: Vector2 = jogo.cenario._quem_estava
	jogo.heroi.levar(Vector2(1.0, 3.0))
	await _quadros(3)
	_igual(jogo.cenario._quem_estava, antes, "entre uma pose e outra nada muda")
	_bater(1)
	_certo(jogo.cenario._quem_estava.distance_to(Vector2(1.0, 3.0)) < 0.05, "na batida, a arvore sabe onde a pessoa esta")
	_acabar()
