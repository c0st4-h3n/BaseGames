extends Node
## Testes sem tela. Uso: godot --headless --path jogo res://testes/rodar.tscn

var _falhas := 0
var _feitos := 0


func _ready() -> void:
	for nome in ["_ataque_repete", "_enxame_anda", "_enxame_se_espalha", "_enxame_nao_trava", "_compasso", "_medidor", "_prova", "_arte", "_animacoes", "_barreiras", "_jogo_inteiro"]:
		var antes := _falhas
		await call(nome)
		print("%s  %s" % ["ok   " if _falhas == antes else "FALHA", nome.trim_prefix("_")])
	print("%d conferencias, %d falhas" % [_feitos, _falhas])
	get_tree().quit(1 if _falhas > 0 else 0)


func _certo(v: bool, aviso: String) -> void:
	_feitos += 1
	if not v:
		_falhas += 1
		printerr("   falhou: ", aviso)


func _enxame(semente := 7, farelos := 14, torroes := 4) -> Enxame:
	var plantas := PackedVector2Array([Vector2(1, 0), Vector2(2, 0), Vector2(3, 1), Vector2(1, 2)])
	return Enxame.new(farelos, torroes, semente, plantas, PackedVector2Array([Vector2(0.3, -1)]), Rect2(-7, -4, 16, 10.5))


## A regra que sustenta o replay: mesma semente, mesmo resultado, cem vezes.
func _ataque_repete() -> void:
	var certo := 0
	for vez in 100:
		var e := _enxame()
		for i in 120:
			e.passo()
		if vez == 0:
			certo = e.impressao()
		elif e.impressao() != certo:
			_certo(false, "vez %d deu diferente" % vez)
			return
	_certo(true, "")
	# o tamanho do quadro nao pode mudar o resultado
	var a := _enxame()
	var b := _enxame()
	for i in 1200:
		a.correr(1.0 / 60.0)
	while b.passos < a.passos:
		b.correr(0.037)
	while a.passos < b.passos:
		a.passo()
	_certo(a.impressao() == b.impressao(), "60 quadros e 27 quadros por segundo deram resultados diferentes")
	_certo(_enxame(8).pos != _enxame(7).pos, "semente diferente deveria dar outro ataque")


func _enxame_anda() -> void:
	var e := _enxame()
	var vistos := {}
	for i in 900:
		e.passo()
		for s in e.estado:
			vistos[s] = true
	_certo(vistos.size() == 4, "em 90 segundos todo estado deveria aparecer, vi %s" % [vistos.keys()])
	for p in e.pos:
		_certo(p.is_finite() and absf(p.x) < 14 and absf(p.y) < 12, "inimigo fugiu do mapa: %s" % p)


## Os que ja pararam para comer nao ficam um dentro do outro.
func _enxame_se_espalha() -> void:
	var c := Cenario.new()
	c.montar()
	var e := Enxame.new(14, 4, 2027, c.plantas, c.maquinas, Rect2(-7.0, -4.0, 16.0, 10.5))
	var colados := 0
	var comendo := 0
	for i in 900:
		e.passo()
		for a in e.pos.size():
			if e.estado[a] != Enxame.Estado.COMENDO:
				continue
			comendo += 1
			for b in a:
				if e.estado[b] == Enxame.Estado.COMENDO and e.tipo[a] == e.tipo[b] and e.pos[a].distance_to(e.pos[b]) < 0.4:
					colados += 1
	_certo(comendo > 1000, "quase ninguem chegou para comer: %d" % comendo)
	_certo(colados * 50 < comendo, "comendo um dentro do outro: %d de %d" % [colados, comendo])
	c.free()


func _enxame_nao_trava() -> void:
	var e := _enxame(3, 62, 18)
	var t := Time.get_ticks_usec()
	for i in 100:
		e.passo()
	var ms := (Time.get_ticks_usec() - t) / 100000.0
	print("         80 inimigos: %.2f ms por passo neste computador" % ms)
	_certo(ms < 20.0, "passo de regra lento demais: %.1f ms" % ms)


func _compasso() -> void:
	for fps: float in [24.0, 30.0, 60.0, 120.0]:
		var c: Node = load("res://visual/compasso.gd").new()
		var n := 0
		for i in int(fps * 10):
			n += c.avancar(1.0 / fps)
		_certo(absi(n - 120) <= 1, "a %d quadros por segundo deu %d poses em 10 s" % [fps, n])
		_certo(c.avancar(5.0) == 3, "engasgo longo deveria dar no maximo 3 poses")
		c.free()


func _tempos(listas: Array) -> Dictionary:
	var m := Medidor.new()
	for par: Array in listas:                   # [quantos quadros, milissegundos]
		for i in par[0]:
			m.anotar(par[1])
	return m.resumo()


func _medidor() -> void:
	var r := _tempos([[198, 10.0], [1, 50.0], [1, 150.0]])
	_certo(is_equal_approx(r.fps, 1000.0 * 200 / 2180.0), "media errada: %f" % r.fps)
	_certo(is_equal_approx(r.lentos, 1.0), "quadros lentos errados: %f" % r.lentos)
	_certo(is_equal_approx(r.pior, 150.0), "pior quadro errado")
	_certo(Medidor.new().resumo().quadros == 0, "medidor vazio")
	# o veredito sai de tempos de verdade, passando pelo medidor
	for c: Array in [
		[true, "travado certinho em 30", [[600, 33.33]]],
		[true, "30 com tremidinha", [[300, 31.5], [300, 35.2]]],
		[true, "30 com um quadro perdido em 20 s", [[599, 33.33], [1, 50.0]]],
		[true, "120 liso", [[2400, 8.33]]],
		[false, "60 com um engasgo de 150 ms", [[1190, 16.67], [1, 150.0]]],
		[false, "30 perdendo 3% dos quadros", [[582, 33.33], [18, 50.0]]],
		[false, "28 constante", [[560, 35.7]]],
	]:
		_certo(Prova.segura(_tempos(c[2])) == c[0], "%s deveria dar %s" % [c[1], c[0]])


func _prova() -> void:
	var opcoes := Tela.OPCOES.map(func(o: Array) -> StringName: return o[0])
	for o: StringName in Prova.PIOR:
		_certo(o in opcoes, "a prova usa uma opcao que a tela nao tem: %s" % o)
	var bom := _tempos([[600, 20.0]])
	var ruim := _tempos([[400, 50.0]])
	var p := Prova.new()
	p.renderizador = "mobile"
	for i in Prova.CASOS.size():
		_certo(Prova.situacao(i).size() == Prova.PIOR.size(), "situacao %d com opcao desconhecida" % i)
		p.resultados.append(bom)
	_certo(p.passou() and "Passou" in p.veredito(), "tudo bom deveria passar")
	p.renderizador = "gl_compatibility"
	_certo(not p.passou() and "Vulkan" in p.veredito(), "sem Vulkan nao pode passar")
	p.renderizador = "mobile"
	p.resultados[Prova.QUENTE] = ruim
	_certo(not p.passou() and "esquenta" in p.veredito(), "cair depois de quente nao passa")
	p.resultados[Prova.FRIO] = ruim
	_certo(not p.passou() and "modo leve" in p.veredito(), "deveria indicar o modo leve")
	p.resultados[Prova.LEVE] = ruim
	_certo("Pesado" in p.veredito(), "deveria dizer que e pesado")
	_certo(p.relatorio(Vector2i(2400, 1080)).count("\n") == Prova.CASOS.size() + 5, "relatorio incompleto")
	_certo(p.tabela().size() == Prova.CASOS.size() + 1, "tabela incompleta")
	if FileAccess.file_exists("/proc/meminfo"):
		var real: int = OS.get_memory_info().physical / 1048576
		_certo(absi(Prova.memoria_do_sistema() - real) < 64, "memoria lida do sistema nao bate: %d e %d" % [Prova.memoria_do_sistema(), real])


## Abre o jogo de verdade e faz a prova inteira, so que com menos tempo por situacao.
func _jogo_inteiro() -> void:
	DirAccess.remove_absolute(Prova.GUARDADO)
	Prova.pressa = 0.06
	var jogo: Node3D = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await get_tree().process_frame
	var antes: Dictionary = jogo.valores.duplicate()
	jogo.tela.pediu_medicao.emit()
	_certo(jogo._prova != null, "a prova nao comecou")
	var visto := {}
	var fim := Time.get_ticks_msec() + 30000
	while jogo._prova != null and Time.get_ticks_msec() < fim:
		visto[jogo._caso] = jogo.valores.duplicate()
		await get_tree().process_frame
	_certo(visto.size() == Prova.CASOS.size(), "passou por %d situacoes" % visto.size())
	for i: int in visto:
		_certo(visto[i] == Prova.situacao(i), "situacao %d com ajuste trocado" % i)
	_certo(jogo.valores == antes, "os ajustes nao voltaram")
	_certo(jogo.tela._resultado.visible and "Pior ataque" in jogo.tela._relatorio, "o resultado nao apareceu")
	_certo(FileAccess.get_file_as_string(Prova.GUARDADO) == jogo.tela._relatorio, "o relatorio nao foi guardado")
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_certo(not jogo.tela._resultado.visible, "voltar deveria fechar o resultado, nao o jogo")
	jogo.tela.pediu_medicao.emit()
	await get_tree().process_frame
	jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	_certo(jogo._prova == null and jogo.valores == antes, "voltar deveria parar a prova")
	# polegar a 30% do curso ja anda
	var x: float = jogo.heroi.position.x
	Input.action_press(&"ui_right", 0.3)
	for i in 20:
		await get_tree().process_frame
	Input.action_release(&"ui_right")
	_certo(jogo.heroi.position.x > x + 0.01, "o heroi ignora o comeco do direcional")
	jogo.free()


func _arte() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://arte/cenario.json"))
	var pecas := Materiais.malhas("res://arte/cenario.glb")
	for i: Dictionary in d.instancias:
		if not pecas.has(i.peca):
			_certo(false, "falta a peca %s" % i.peca)
			return
	_certo(d.instancias.size() > 100, "cenario vazio")
	for par: Array in [["farelo", ["comer_0", "comer_1"]], ["torrao", ["bater_0", "bater_1", "bater_2"]]]:
		var m := Materiais.malhas("res://arte/%s.glb" % par[0])
		var nomes: Array = par[1].duplicate()
		for k in Ressecados.ANDAR: nomes.append("andar_%d" % k)
		for k in Ressecados.CAIR: nomes.append("cair_%d" % k)
		for n: String in nomes:
			_certo(m.has(n), "%s sem a pose %s" % [par[0], n])
		for n in m:
			_certo(m[n].get_surface_count() == 1, "%s/%s com mais de uma superficie" % [par[0], n])
	for n in pecas:
		var a := pecas[n].surface_get_arrays(0)
		_certo(a[Mesh.ARRAY_COLOR] != null and a[Mesh.ARRAY_TEX_UV] != null and a[Mesh.ARRAY_TANGENT] != null, "%s sem cor, UV ou tangente" % n)


func _animacoes() -> void:
	var cena: Node = (load("res://arte/personagem.glb") as PackedScene).instantiate()
	var pl: AnimationPlayer = cena.find_children("*", "AnimationPlayer", true, false)[0]
	for par: Array in [["parado", 24], ["andar", 8]]:
		_certo(pl.has_animation(par[0]), "falta a animacao %s" % par[0])
		if pl.has_animation(par[0]):
			var poses: float = pl.get_animation(par[0]).length * 12.0
			_certo(absf(poses - par[1]) < 1.1, "%s com %.2f poses" % [par[0], poses])
	cena.free()


func _barreiras() -> void:
	var c := Cenario.new()
	c.montar()
	_certo(c.plantas.size() == 15 and c.maquinas.size() == 3 and c.lampioes.size() == 3, "plantas, maquinas ou lampioes faltando")
	# quem comeca do lado de fora nunca entra em nada, por mais que insista
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 5
	var p := c.livre(Vector2(c.dados.personagem[0], c.dados.personagem[1]))
	_certo(not c.dentro(p, 0.0), "o heroi nasce dentro de uma barreira")
	var rumo := 0.0
	var minimo := p
	var maximo := p
	var parado := 0
	for i in 60000:
		if i % 45 == 0:
			rumo = sorte.randf_range(-PI, PI)
		var antes := p
		p = c.andar(p, p + Vector2.from_angle(rumo) * 0.05)
		parado = parado + 1 if p == antes else 0
		minimo = minimo.min(p)
		maximo = maximo.max(p)
		if c.dentro(p, 0.0) or parado > 2000:
			_certo(false, "preso ou dentro de uma barreira em %s, passo %d" % [p, i])
			break
	_certo((maximo - minimo).x > 9.0 and (maximo - minimo).y > 5.0, "quase nao da para passear: %s" % (maximo - minimo))
	var casa: Dictionary = c.dados.instancias.filter(func(i: Dictionary) -> bool: return i.peca == "Casa")[0]
	var dentro := Vector2(casa.x, casa.z + 0.3)
	_certo(c.livre(dentro).distance_to(dentro) > 0.5, "da para entrar na parede da casa")
	c.free()
