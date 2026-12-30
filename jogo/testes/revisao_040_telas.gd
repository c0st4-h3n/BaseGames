extends "res://testes/jogo_base.gd"
## O que a revisao da 0.4 achou nas telas, um teste para cada conserto.

const E := preload("res://testes/fazenda_estados.gd")


func _textos(de: Node) -> String:
	var r: Array[String] = []
	for l: Node in de.find_children("*", "Label", true, false):
		if (l as Label).is_visible_in_tree():
			r.append((l as Label).text.replace("\n", " "))
	return " | ".join(r)


## "Fica pronta em um dia" so vale com o Joao livre: com uma terra na frente sao varios.
func teste_a_casa_espera_a_fila() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.familia(m, "galinha", 1)
	jogo._abrir_tela(&"caderno", {aba = &"vizinhos", id = "galinha/familia"})
	await _quadros(20)
	var f: VilaFamilia = jogo.telas[&"caderno"].paginas[&"vizinhos"].find_children("*", "Control", true, false).filter(func(x: Node) -> bool: return x is VilaFamilia)[0]
	_certo("em um dia" in _textos(f), "ele esta livre: um dia. %s" % _textos(f))
	m.economia.moedas = 99999
	_certo(m.chamar("sul"), "e agora ele tem uma terra")
	f.mostrar("galinha")
	await _quadros(4)
	_certo(m.por_que_nao_aumentar("galinha") == "", "da para pedir: %s" % m.por_que_nao_aumentar("galinha"))
	_certo(not "em um dia" in _textos(f) and "fila" in _textos(f), "a frase conta a fila: %s" % _textos(f))
	_certo(m.aumentar("galinha") and m.empreitada.servico(1).dias > 1, "e sao mais dias mesmo: %s" % m.empreitada.servico(1))
	_fechar()


## Sair da fazenda (visitar a vila pronta, comecar de novo) solta tudo: nem a partida antiga nem peca de tela solta fica na memoria.
func teste_a_cena_fechada_solta_tudo() -> void:
	await _abrir()
	_fechar()
	await _quadros(4)
	var soltos := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	await _abrir()
	jogo.mundo.vila.estado["joao"] = Vila._novo(1)
	await _quadros(30)
	var guarda: Array[WeakRef] = [weakref(jogo.mundo), weakref(jogo.vila_viva.roteiro), weakref(jogo.vila_viva.roteiro.servico)]
	_fechar()
	await _quadros(4)
	_igual(guarda.map(func(w: WeakRef) -> bool: return w.get_ref() == null), [true, true, true], "a partida, o roteiro e o servico se foram")
	_igual(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT), soltos, "nenhum no solto a mais")


func _poses(n: int) -> void:
	for i in n:
		var era := Compasso.n
		while Compasso.n == era:
			await get_tree().process_frame


## A granja perto da camera, com gente trabalhando: o barulho dela e um so, sem picotar. Dentro de casa ele cala.
func teste_o_barulho_da_granja_nao_pica() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	E.familia(m, "galinha", 1)
	m.economia.pecas.granja = 1
	for i in 32 * 24:
		if m.construir("granja", Vector2i(i % 32, i / 32)):
			break
	var granjas := m.obras.todas("granja")
	_igual(granjas.size(), 1, "a granja da Filó")
	jogo.heroi.levar(jogo.cenario.vaga(Obras.meio(granjas[0]) + Vector2(0, 2)))
	jogo.oficina.quem_trabalha = func(_q: Vector2i) -> bool: return true
	jogo.oficina.refazer()
	await _poses(30)
	var t: AudioStreamPlayer = Som._lacos.get("granja_laco")
	_certo(t != null and t.playing, "ela faz barulho")
	var parou := 0
	for i in 240:
		await get_tree().process_frame
		parou += 0 if t.playing else 1
	_igual(parou, 0, "e nao para no meio")
	jogo.por_dentro.entrar(jogo.heroi)
	for i in 240:
		await get_tree().process_frame
	_certo(jogo.por_dentro.aberto and not t.playing, "dentro de casa, silencio")
	_fechar()


## Com o Joao morando aqui, a frase de quem ficou longe da arvore nao pode dizer que ele ainda vai chegar.
func teste_a_arvore_longe_com_o_joao_aqui() -> void:
	await _abrir()
	var m: Mundo = jogo.mundo
	jogo._escolher(Mira.MACHADO)
	var arvore := Grade.NADA
	for k in m.objetos.lista:
		var o := m.objetos.lista[k]
		if o.peca == "Arvore" and m.objetos.de_pe(k) and m.objetos.perto(o.onde, 2.5).size() == 1 and not jogo.cenario.dentro(o.onde + Vector2(0, 2.0), 0.35):
			arvore = k
			break
	_certo(arvore != Grade.NADA, "uma árvore sozinha")
	jogo.heroi.levar(m.objetos.lista[arvore].onde + Vector2(0, 2.0))
	jogo.heroi._giro = PI
	for mora: bool in [false, true]:
		if mora:
			preload("res://testes/vila_estados.gd").morar(m, ["joao"], 1)
			jogo.vila_viva.refazer()
		jogo._mirar()
		_igual(jogo._mira.acao, Mira.NADA, "longe demais para a mira")
		jogo._explicar()
		var frase: String = jogo.hud._recado_texto.text
		_certo("grande demais" in frase, "diz por que: %s" % frase)
		_igual("quando" in frase.to_lower(), not mora, "ele %s: %s" % ["mora aqui" if mora else "nao chegou", frase])
	_fechar()
