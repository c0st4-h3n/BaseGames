extends "res://testes/jogo_base.gd"
## Quem tem o 0.2.2 no celular instala por cima. Estes arquivos sao de verdade: o jogo 0.2.2 gravou, no comeco dos dias 2, 6 e 11.

const DIAS := [2, 6, 11]


func _guardada(dia: int) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://testes/partidas_022/dia%02d.save" % dia).split("\n", true, 1)[1]).dados


func _por(dia: int) -> void:
	Salvamento.new().apagar()
	DirAccess.copy_absolute("res://testes/partidas_022/dia%02d.save" % dia, Salvamento.new().atual())


## Quanto de cada coisa a pessoa tem, na mao ou no chao: {moinho: 1, esteira: 13}.
func _coisas(pecas: Dictionary, obras: Array) -> Dictionary:
	var r := {}
	for id: String in pecas:
		if int(pecas[id]) > 0:
			r[id] = int(pecas[id])
	for o: String in obras:
		r[o] = r.get(o, 0) + 1
	return r


func teste_abre_e_nada_se_perde() -> void:
	for dia: int in DIAS:
		var velho: Dictionary = _guardada(dia).mundo
		_por(dia)
		await _abrir(false)
		var m: Mundo = jogo.mundo
		_igual([m.relogio.dia, m.economia.moedas], [int(velho.dia), int(velho.moedas)], "dia %d: mesmo dia e mesmas moedas" % dia)
		_certo(m.economia.terra >= int(velho.terra), "dia %d: a terra que ela comprou, %d de %d" % [dia, m.economia.terra, velho.terra])
		for x: String in velho.sabe:
			_certo(m.economia.sabe.get(x, false), "dia %d: ainda sabe %s" % [dia, x])
		var antes := _coisas(velho.pecas, velho.obras.map(func(o: Dictionary) -> String: return o.id))
		var agora := _coisas(m.economia.pecas, m.obras.feitas.values().map(func(o: Dictionary) -> String: return o.id))
		for id: String in antes:
			_certo(agora.get(id, 0) >= antes[id], "dia %d: %s eram %d, agora %d" % [dia, id, antes[id], agora.get(id, 0)])
		for lugar: String in ["mochila", "caixote", "sementes"]:
			for id: String in velho[lugar]:
				var tem: Dictionary = m.economia.get(lugar)
				_certo(tem.get(id, 0) >= int(velho[lugar][id]), "dia %d: %s, %s eram %d, agora %d" % [dia, lugar, id, velho[lugar][id], tem.get(id, 0)])
		var plantas := velho.canteiros.filter(func(x: Array) -> bool: return x[2] != "").size() as int
		var tem := m.cultivos.canteiros.values().filter(func(c: Variant) -> bool: return c.cultivo != "").size() as int
		_certo(tem == plantas, "dia %d: plantas eram %d, agora %d" % [dia, plantas, tem])
		_fechar()


## E dali a fazenda segue viva: quatro dias jogados com as regras novas, com gravacao, e o primeiro vizinho chega.
func teste_e_continua() -> void:
	for dia: int in DIAS:
		_por(dia)
		await _abrir(false)
		var m: Mundo = jogo.mundo
		var j := Jogador.new(m, 0.45)
		for i in 4:
			j.viver_o_dia()
			_certo(await _ir(jogo._lugar_porta + Vector2(0.0, 1.2), 0.5), "do dia %d: chega na porta" % dia)
			jogo._dormir(true)
			for k in 4000:
				await get_tree().process_frame
				if jogo.manha.visible:
					jogo.notification(NOTIFICATION_WM_GO_BACK_REQUEST)
				if m.relogio.dia == dia + i + 1 and not jogo._dormindo and jogo.hud._area.visible and not jogo._com_painel() and m.ataque == null:
					break
			_igual(m.relogio.dia, dia + i + 1, "do dia %d: a noite passou" % dia)
		_certo(not m.vila.estado.is_empty() or m.vila.esperando != "", "do dia %d: o primeiro vizinho apareceu" % dia)
		jogo.gravar()
		var moedas: int = m.economia.moedas
		_fechar()
		await _abrir(false)
		_igual([jogo.mundo.relogio.dia, jogo.mundo.economia.moedas], [dia + 4, moedas], "do dia %d: gravou na versao nova e abriu de novo" % dia)
		_fechar()


## O personagem ela ainda nao fez: a tela de criar aparece, uma vez, por cima da fazenda que ja existe.
func teste_cria_a_pessoa() -> void:
	_por(6)
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	await _quadros(5)
	_certo(jogo.telas[&"criar"].visible and not jogo.mundo.aparencia.feito, "abre a tela de criar")
	_igual(jogo.mundo.relogio.dia, 6, "na fazenda dela")
	_fechar()


## A 0.3.3 tambem e de verdade. A tela de cartas mostra e abre a do Joao, que ainda nem chegou, e a noite passa.
func teste_da_033_com_a_carta_do_joao() -> void:
	for nome: String in ["dia20", "dia52", "vila40"]:
		Salvamento.new().apagar()
		DirAccess.copy_absolute("res://testes/partidas_033/%s.save" % nome, Salvamento.new().atual())
		await _abrir(false)
		var m: Mundo = jogo.mundo
		var dia := m.relogio.dia
		_certo(not m.vila.estado.has("joao"), "%s: o Joao ainda nao mora la" % nome)
		var qual := -1
		for i in m.vila.cartas.size():
			if m.vila.cartas[i].qual == "mudou_040":
				qual = i
		_certo(qual >= 0 and not m.vila.cartas[qual].lida, "%s: a carta esta la, fechada" % nome)
		var tijolo := m.economia.total("tijolo")
		jogo._abrir_tela(&"caderno")
		var c: PainelCaderno = jogo.telas[&"caderno"]
		c.trocar(&"cartas")
		await _quadros(5)
		var pagina: VilaPagCartas = c.paginas[&"cartas"]
		_certo(pagina.envelopes.has(qual), "%s: o envelope aparece" % nome)
		pagina.abrir_carta(qual)
		await _quadros(30)
		_certo(m.vila.cartas[qual].lida and m.economia.total("tijolo") == tijolo + 3, "%s: abre, com os tres tijolos" % nome)
		jogo._fechar_paineis()
		await _quadros(5)
		m.dormir()
		await _quadros(30)
		_certo(m.relogio.dia == dia + 1 and jogo.gravar(), "%s: a noite passa e grava" % nome)
		_fechar()
		await _abrir(false)
		_igual(jogo.mundo.vila.cartas.filter(func(x: Dictionary) -> bool: return x.qual == "mudou_040").size(), 1, "%s: uma carta so" % nome)
		_fechar()
