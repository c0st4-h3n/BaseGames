extends Node
## Testes sem tela. Uso: godot --headless --path jogo res://testes/rodar.tscn

var _falhas := 0
var _feitos := 0


func _ready() -> void:
	for nome in ["_ataque_repete", "_enxame_anda", "_enxame_nao_trava", "_compasso", "_medidor", "_prova", "_arte", "_animacoes", "_barreiras"]:
		var antes := _falhas
		call(nome)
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


func _medidor() -> void:
	var m := Medidor.new()
	for i in 198:
		m.anotar(10.0)
	m.anotar(50.0)
	m.anotar(150.0)
	var r := m.resumo()
	_certo(is_equal_approx(r.fps, 1000.0 * 200 / 2180.0), "media errada: %f" % r.fps)
	_certo(is_equal_approx(r.fps_1, 10.0), "1%% pior errado: %f" % r.fps_1)
	_certo(is_equal_approx(r.pior, 150.0), "pior quadro errado")
	_certo(Medidor.new().resumo().quadros == 0, "medidor vazio")


func _prova() -> void:
	var p := Prova.new()
	for i in Prova.CASOS.size():
		var s := Prova.situacao(i)
		_certo(s.size() == Prova.PIOR.size(), "situacao %d com opcao desconhecida" % i)
		p.resultados.append({fps = 45.0, fps_1 = 31.0, pior = 40.0, gpu = 9.0, quadros = 400})
	_certo(p.passou(), "31 no pior deveria passar")
	p.resultados[1] = {fps = 29.98, fps_1 = 28.9, pior = 36.0, gpu = 9.0, quadros = 240}
	_certo(p.passou(), "travado certinho em 30 deveria passar")
	p.resultados[1] = {fps = 29.6, fps_1 = 24.0, pior = 42.0, gpu = 9.0, quadros = 240}
	_certo(not p.passou(), "perder uma troca de tela no 1% pior nao passa")
	p.resultados[1] = {fps = 45.0, fps_1 = 22.0, pior = 90.0, gpu = 9.0, quadros = 400}
	_certo(not p.passou() and "engasgo" in p.veredito(), "22 no pior nao passa")
	var texto := p.relatorio(Vector2i(2400, 1080), 120.0)
	_certo(texto.count("\n") >= Prova.CASOS.size() + 4, "relatorio incompleto")
	var opcoes := Tela.OPCOES.map(func(o: Array) -> StringName: return o[0])
	for o: StringName in Prova.PIOR:
		_certo(o in opcoes, "a prova usa uma opcao que a tela nao tem: %s" % o)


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
	_certo(c.plantas.size() == 15 and c.maquinas.size() == 1 and c.lampioes.size() == 3, "plantas, maquinas ou lampioes faltando")
	for b in c.barreiras:
		var p := c.livre(b.centro + Vector2(0.01, 0.0))
		_certo(p.is_finite(), "barreira quebrou a conta")
	var casa: Dictionary = c.dados.instancias.filter(func(i: Dictionary) -> bool: return i.peca == "Casa")[0]
	var dentro := Vector2(casa.x, casa.z + 0.3)
	_certo(c.livre(dentro).distance_to(dentro) > 0.5, "da para entrar na parede da casa")
	c.free()
