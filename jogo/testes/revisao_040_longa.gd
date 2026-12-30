extends "res://testes/base.gd"
## Demora: fora da lista, so quando pedido, uma sorte por vez (so=revisao_040_longa, SORTES=0,1,2 no ambiente).
## Quarenta dias do jogador automatico, com ataque, guardando e abrindo toda noite. A mesma partida sem nunca fechar tem de dar o mesmo arquivo todo dia.
## No caminho, em horas sorteadas: guardar e abrir da o mesmo texto, e passo a passo chega aonde o salto chega.

const CAOS := preload("res://testes/caos.gd")
const COMECO: Array[Vector2i] = [Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)]
var ajustes: Ajustes = load("res://dados/ajustes.tres")
var mapa := Mapa.new()
var falou := {}


func _novo() -> Mundo:
	return mapa.mundo(ajustes)


func _abre(texto: String) -> Mundo:
	var m := _novo()
	_certo(m.de_dados(JSON.parse_string(texto)), "abre")
	return m


func _reclama(o_que: String, aviso: String) -> void:
	if not falou.has(o_que) or falou[o_que] < 3:
		falou[o_que] = falou.get(o_que, 0) + 1
		_certo(false, "%s: %s" % [o_que, aviso])


func _compara(o_que: String, a: Mundo, b: Mundo, onde: String) -> bool:
	var ruim: String = CAOS._diferenca(a.para_dados(), b.para_dados())
	if ruim != "":
		_reclama(o_que, "%s %s" % [onde, ruim.left(400)])
	feitos += 1
	return ruim == ""


## O jogador de sempre, que de vez em quando fecha o jogo no meio do que faz: a copia confere, e ele segue na dele.
class Fecha extends Jogador:
	var teste: Node
	var sorte := RandomNumberGenerator.new()
	var nome := ""

	func _gastar(segundos: float) -> bool:
		if sorte.randi() % 25 == 0:
			var texto := JSON.stringify(m.para_dados())
			var n: Mundo = teste._abre(texto)
			if teste._compara("guardar e abrir de dia", n, m, "%s dia %d passo %d" % [nome, m.relogio.dia, m.relogio.passos]):
				var antes := m.relogio.passos
				var r := super(segundos)
				for i in m.relogio.passos - antes:
					n.passo()
				teste._compara("salto x passo a passo", n, m, "%s dia %d passo %d" % [nome, m.relogio.dia, antes])
				return r
		return super(segundos)


func _vida(sorte: int, foco: float, dias := 40) -> void:
	var nome := "sorte %d" % sorte
	var dado := RandomNumberGenerator.new()
	dado.seed = 7000 + sorte
	var m := _novo()
	m.semente = sorte
	m.comecar(COMECO, "repolho")
	var j := Fecha.new(m, foco)
	j.teste = self
	j.nome = nome
	j.sorte.seed = sorte
	j.viz = Vizinhanca.new(m)
	j.viz.atencao = [0.3, 0.6, 1.0][sorte % 3]
	var noites := 0
	for d in dias:
		j.viver_o_dia()
		if dado.randi() % 3 == 0:               # fitas, e golpes soltos no que e seco: o que a pessoa faz e o jogador automatico nao
			_mexer(m, dado)
		var onde := "%s dia %d" % [nome, m.relogio.dia]
		# a noite por quatro caminhos
		var texto := JSON.stringify(m.para_dados())
		var salva := _abre(texto)               # fechou, abriu e dormiu
		var fica := _abre(texto)                # nao dormiu: o dia virou sozinho, passo a passo
		var meio := _abre(texto)                # fechou no meio da noite
		var fim: int = m.relogio.duracao_dia + m.relogio.duracao_noite - 1
		m.dormir()
		salva.dormir()
		_compara("fechou e abriu antes de dormir", salva, m, onde)
		var para := dado.randi_range(meio.relogio.passos, fim - 1)
		while meio.relogio.passos < para:
			meio.passo()
		noites += int(meio.ataque != null)
		var outra := _abre(JSON.stringify(meio.para_dados()))
		_compara("guardar e abrir no passo sorteado", outra, meio, "%s passo %d" % [onde, para])
		outra.dormir()
		_compara("fechou no meio da noite", outra, m, "%s passo %d" % [onde, para])
		while fica.relogio.passos < fim:        # o passo em que o dia vira sozinho anda 0,1 s a mais que o sono: e assim desde a 0.3.3
			fica.passo()
		fica._virar(false)
		_compara("acordado ate o fim", fica, m, onde)
		var texto2 := JSON.stringify(m.para_dados())
		var de_novo := _abre(texto2)
		_compara("de manha", de_novo, m, onde)
		# a regra da casa: nada negativo, terra e gente no lugar
		for lugar: Dictionary in [m.economia.mochila, m.economia.caixote, m.economia.sementes, m.economia.pecas, m.vila.mesa, m.vila.banca, {moedas = m.economia.moedas}]:
			for id: String in lugar:
				if lugar[id] < 0:
					_reclama("negativo", "%s %s = %d" % [onde, id, lugar[id]])
	print("       %s foco %.2f: %d moedas, vivas %d, obra %s, casas %s, ataques %d" % [nome, foco, m.economia.moedas, m.terras.vivas.size(), m.terras.em_obra.keys(), ["galinha", "vaca", "ovelha"].map(func(e: String) -> int: return m.vila.familia(e)), noites])


func _mexer(m: Mundo, dado: RandomNumberGenerator) -> void:
	var perto := m.objetos.lista.keys()
	for i in 6:
		var k: Vector2i = perto[dado.randi() % perto.size()]
		if dado.randi() % 2 == 0:
			m.marcar(k)
	for id: String in m.terras.em_obra.keys():
		for i in dado.randi() % 5:
			var k := m.objetos.proximo(id)
			if k != Grade.NADA:
				m.golpear(k)


func teste_partidas() -> void:
	var quais := OS.get_environment("SORTES")
	for s in (quais.split(",") if quais != "" else PackedStringArray(["0"])):
		_vida(int(s), [0.35, 0.45, 0.6, 0.75][int(s) % 4], int(OS.get_environment("DIAS")) if OS.get_environment("DIAS") != "" else 40)


# ------------------------------------------------------------------ arquivo com lixo
const LIXO: Array = [null, 0, -1, 3, 1e300, -5.5, "x", "", [], {}, [null], [1, 2, 3], {"a": 1}, true, "terra", "joao", ["galinha"], [[1, 2]], 999999999.0]
const ONDE: Array[String] = ["empreitada", "objetos", "em_obra", "terras", "vila", "obras", "", ""]


func _lixo(s: RandomNumberGenerator) -> Variant:
	return str_to_var(var_to_str(LIXO[s.randi() % LIXO.size()]))


## Desce ate um lugar qualquer do arquivo e troca, apaga ou repete.
func _estragar(d: Variant, s: RandomNumberGenerator, fundo := 0) -> Variant:
	var troca := s.randf() < 0.25 + fundo * 0.1
	if d is Dictionary and not d.is_empty():
		var k: Variant = d.keys()[s.randi() % d.size()]
		if not troca:
			d[k] = _estragar(d[k], s, fundo + 1)
		else:
			match s.randi() % 3:
				0: d.erase(k)
				1: d[k] = _lixo(s)
				2: d[str(k) + "z"] = d[k]
		return d
	if d is Array and not d.is_empty():
		var i := s.randi() % (d as Array).size()
		if not troca:
			d[i] = _estragar(d[i], s, fundo + 1)
		else:
			match s.randi() % 4:
				0: d.remove_at(i)
				1: d[i] = _lixo(s)
				2: d.append(d[i])
				3: d.reverse()
		return d
	return _lixo(s)


## Estraga de um a seis lugares e abre: guardar e abrir de novo da o mesmo arquivo, a noite seguinte tambem, e nada fica negativo. QUANTOS e DE no ambiente.
func teste_arquivo_estragado() -> void:
	var bases: Array[String] = []
	for n: String in ["dia20", "dia52", "noite52", "vila40"]:
		bases.append(JSON.stringify(JSON.parse_string(FileAccess.get_file_as_string("res://testes/partidas_033/%s.save" % n).split("\n", true, 1)[1]).dados.mundo))
	for sorte in 3:
		var m := _novo()
		m.semente = sorte
		m.comecar(COMECO, "repolho")
		var j := Jogador.new(m, 0.75)
		j.viz = Vizinhanca.new(m)
		for i in 14 + sorte * 9:
			j.viver_o_dia()
			m.dormir()
		m.economia.moedas = 9999
		for id: String in ["madeira", "pedra", "muda", "tijolo", "ferragem"]:
			m.economia.mochila[id] = 99
		for id: String in ["sul", "leste"]:
			m.chamar(id)
		for id: String in ["galinha", "vaca"]:
			m.aumentar(id)
		for k in m.objetos.lista:
			if m.objetos.marcados.size() < 4:
				m.marcar(k)
		m.adiantar(900)
		bases.append(JSON.stringify(m.para_dados()))
	var de := int(OS.get_environment("DE"))
	var quantos := int(OS.get_environment("QUANTOS")) if OS.get_environment("QUANTOS") != "" else 300
	var abriram := 0
	for n in quantos:
		var s := RandomNumberGenerator.new()
		s.seed = de + n
		var d: Dictionary = JSON.parse_string(bases[n % bases.size()])
		for i in 1 + s.randi() % 6:
			var onde := ONDE[s.randi() % ONDE.size()]
			if d.has(onde):
				d[onde] = _estragar(d[onde], s)
			else:
				_estragar(d, s)
		var a := _novo()
		if not a.de_dados(JSON.parse_string(JSON.stringify(d))):
			continue
		abriram += 1
		var b := _abre(JSON.stringify(a.para_dados()))
		var quem := "semente %d" % (de + n)
		if _compara("estragado, guardar e abrir", b, a, quem):
			a.dormir()
			b.dormir()
			_compara("estragado, a noite seguinte", b, a, quem)
		for lugar: Dictionary in [a.economia.mochila, a.economia.caixote, a.economia.sementes, a.economia.pecas, a.vila.mesa, a.vila.banca, {moedas = a.economia.moedas}]:
			for id: String in lugar:
				if lugar[id] < 0:
					_reclama("negativo", "%s %s" % [quem, id])
	_certo(abriram > quantos / 2, "abriram %d de %d" % [abriram, quantos])
