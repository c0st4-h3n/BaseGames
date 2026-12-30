class_name VizinhoRoteiro
extends RefCounted
## Transforma "praca, sentar" em metro, caminho e fila de poses. A `VilaViva` pergunta na hora certa; o corpo cumpre.
## O sorteio de cada um sai da semente, do dia e da hora: a mesma manha da mesma partida e sempre a mesma cena.

## Onde da para sentar: [lugar na peca, altura, giro]. Medido nas malhas de enfeites.glb.
const ASSENTOS := {
	"banco": [[Vector2(0, 0.04), 0.41, 0.0]], "banco_tronco": [[Vector2(-0.17, 0.0), 0.41, 0.0]], "cadeira_balanco": [[Vector2(0, 0.04), 0.44, 0.0]],
	"mesa_piquenique": [[Vector2(0, -0.43), 0.29, 0.0], [Vector2(0, 0.42), 0.29, PI]], "rede": [[Vector2(0, 0.0), 0.44, 0.0]], "balanco": [[Vector2(0, 0.0), 0.36, 0.0]]}
## Em volta da mesa cabem dezesseis, sem ninguem encostar: dois em cada banco e o resto no toquinho que cada um traz.
## [lugar, altura, giro, traz toquinho]. Primeiro quem fica de frente para a camera.
const MESA := [[Vector2(-0.45, -0.80), 0.37, 0.0, false], [Vector2(0.45, -0.80), 0.37, 0.0, false],
	[Vector2(-1.45, -0.42), 0.25, 1.35, true], [Vector2(1.45, -0.42), 0.25, -1.35, true], [Vector2(-1.45, 0.50), 0.25, 1.65, true], [Vector2(1.45, 0.50), 0.25, -1.65, true],
	[Vector2(-1.25, -1.42), 0.25, 0.75, true], [Vector2(1.25, -1.42), 0.25, -0.75, true], [Vector2(-0.45, 0.80), 0.37, PI, false], [Vector2(0.45, 0.80), 0.37, PI, false],
	[Vector2(-1.25, 1.48), 0.25, 2.4, true], [Vector2(1.25, 1.48), 0.25, -2.4, true],
	[Vector2(-2.45, -0.05), 0.25, 1.5, true], [Vector2(2.45, -0.05), 0.25, -1.5, true], [Vector2(-2.30, -1.10), 0.25, 1.1, true], [Vector2(2.30, -1.10), 0.25, -1.1, true]]
const LICENCA: Array[Vector2] = [Vector2(-1.9, -0.3), Vector2(1.9, -0.3), Vector2(-2.3, 0.4), Vector2(2.3, 0.4), Vector2(-1.7, -1.1), Vector2(1.7, -1.1), Vector2(-2.7, -0.4), Vector2(2.7, -0.4), Vector2(-0.6, -1.7), Vector2(0.6, -1.7),
	Vector2(-3.4, 0.3), Vector2(3.4, 0.3), Vector2(-3.1, -1.4), Vector2(3.1, -1.4), Vector2(-1.6, -2.4), Vector2(1.6, -2.4), Vector2(0.0, -2.7), Vector2(-4.2, -0.3), Vector2(4.2, -0.3)] ## as de baixo, so com a praca cheia
const AO_LADO: Array[Vector2] = [Vector2(-0.8, -0.15), Vector2(0.8, -0.15), Vector2(-0.8, 0.2), Vector2(0.8, 0.2), Vector2(-0.65, -0.6), Vector2(0.65, -0.6), Vector2(-1.1, 0.0), Vector2(1.1, 0.0), Vector2(-0.55, 0.6), Vector2(0.55, 0.6)] ## mais o raio dele, para o lado
## O vidro da janela de cada casa, medido na malha: x, altura do rosto, z.
const JANELAS := {"capivara": Vector3(0.48, 0.81, 0.84), "tatu": Vector3(0.02, 0.74, 0.56), "angola": Vector3(0.45, 0.93, 0.44), "tamandua": Vector3(0.55, 0.9, 0.62), "quati": Vector3(-0.5, 1.05, 0.7), "arara": Vector3(0.62, 0.93, 0.42),
	"tucano": Vector3(0.33, 0.95, 0.52), "sapo": Vector3(0.0, 0.85, 0.66), "preguica": Vector3(0.5, 0.95, 0.27), "onca": Vector3(0.42, 0.93, 0.46), "jabuti": Vector3(0.2, 0.72, 0.88), "lobo": Vector3(0.0, 0.6, 0.6),
	"joao": Vector3(-0.5, 1.12, 0.86), "galinha": Vector3(0.53, 0.88, 0.72), "vaca": Vector3(0.63, 0.88, 0.72), "ovelha": Vector3(0.27, 1.08, 0.84)}
const HORA_DE_JANTAR := 0.82                    ## do dia: da tempo de chegar antes de escurecer
const FLORES: Array[String] = ["canteiro_margarida", "canteiro_rosa", "canteiro_lavanda", "roseira", "vaso", "vaso_girassol", "arco_flor", "bromelia", "muda_ipe"]
const ANDAR_DA_MUSICA := {"musica_festa_flores": 108.0, "musica_festa_luau": 90.0, "musica_festa_colheita": 116.0, "musica_festa_junina": 102.0, "musica_feira": 94.0,
	"musica_dia": 84.0, "musica_dia_primavera": 88.0, "musica_dia_verao": 102.0, "musica_dia_outono": 76.0, "musica_dia_inverno": 92.0} ## batidas por minuto (arte/sons)
const PORTAO := Vector2(0, 11)
const ESPERA := Vector2(-1.5, 8.2)              ## onde se espera: na beira da estrada, antes do arco, que mais para ca do que isso esconde a cabeca
const DO_PORTAO := Vector2(-0.1, 9.9)           ## logo depois de passar por baixo do arco
const LARGO := Vector2(0, 18)

var vv: VilaViva
var mundo: Mundo
var _cenario: Cenario
var _pontos := {}                               ## casas.json
var _espera: Dictionary[String, Vector2] = {}   ## quem espera no portao, e onde
var _mala := Vector2.INF                        ## a malinha de quem chega, quando esta no chao
static var _em_volta_da_espera: Array[Vector2] = []
var _balancam := {}                             ## enfeites.json
var _assentos: Array[Dictionary] = []           ## {nome, p, alto, giro, tipo, q}
var _ocupa: Dictionary[String, String] = {}     ## assento -> quem
var _reserva: Dictionary[String, Vector2] = {}  ## quem -> onde vai ficar em pe
var _tocos: Dictionary[String, Vector2] = {}
var _sujo := true
var _embala := false                            ## a oficina ja mexe balanco, rede e cadeira?
var _jantam := []                               ## [chave, quem janta hoje]
var servico := VizinhoServico.new()             ## o Joao na obra
var familia := VizinhoFamilia.new()             ## e os parentes


func montar(de: VilaViva, cenario: Cenario) -> void:
	vv = de
	mundo = de.mundo
	_cenario = cenario
	_pontos = JSON.parse_string(FileAccess.get_file_as_string("res://arte/casas.json"))
	_embala = (Oficina as GDScript).get_script_method_list().any(func(m: Dictionary) -> bool: return m.name == "_mexer")
	_balancam = JSON.parse_string(FileAccess.get_file_as_string("res://arte/enfeites.json"))
	servico.montar(self)
	familia.montar(self)


func mudou_obra() -> void:
	_sujo = true
	mudou_espera()


## Cavaram ou construiram: talvez no lugar de quem espera, ou em cima da malinha.
func mudou_espera() -> void:
	_espera.clear()
	var id := mundo.vila.esperando
	if _mala != Vector2.INF and vv.tem(id) and not vv.caminhos.livre(_mala, 0.1):
		_largar_mala(id)


func esquecer() -> void:
	_espera.clear()
	_mala = Vector2.INF
	_ocupa.clear()
	_reserva.clear()
	_tocos.clear()
	_sujo = true


func soltar_lugar(id: String) -> void:
	_reserva.erase(id)
	if _tocos.has(id):
		_tocos.erase(id)
		vv.mudou_peca()
	for a in _ocupa.keys():
		if _ocupa[a] == id:
			_ocupa.erase(a)


# ------------------------------------------------------------------ o que cada um faz agora
## O que diz a rotina, com o que so a tela sabe: a hora de jantar, o reforco da cerca e a chuva.
func agora(id: String) -> Dictionary:
	if VizinhoFamilia.e_parente(id):
		return familia.agora(id)
	var v := mundo.vila
	var o := v.onde(id)
	if o.is_empty():
		return {lugar = &"casa", fazendo = &"sentar"}
	if v.festa.is_empty() and v.ataque_em != 0 and not v.de_noite() and _parte_do_dia() >= HORA_DE_JANTAR and jantam().has(id):
		return {lugar = &"mesa", fazendo = &"jantar"}
	if v.ataque_em == 0 and o.fazendo == &"guardar" and _parte_do_dia() < 0.81 and _reforcam().has(id):
		return {lugar = &"passeio", fazendo = &"reforcar"}
	if vv.chovendo and v.festa.is_empty() and o.lugar in [&"passeio", &"praca"] and not o.fazendo in [&"vender", &"vigiar", &"ajudar"]:
		return {lugar = &"dentro", fazendo = &"abrigar"}
	if o.lugar == &"oficio" and o.fazendo == &"trabalhar" and tem_casa(id):
		var t := trabalho_de(id)
		if not t.is_empty():                    # quem tem familia trabalha no lugar dela, que e aberto: na chuva fica vazio
			return {lugar = &"dentro", fazendo = &"abrigar"} if vv.chovendo else {lugar = &"trabalho", fazendo = &"trabalhar", alvo = t.q}
	return o


func _parte_do_dia() -> float:
	return float(mundo.relogio.passos) / mundo.relogio.duracao_dia


## Quem senta para jantar: a mesma ordem de `Vila._jantar`, quem esta ha mais tempo sem comer primeiro.
func jantam() -> Array:
	var v := mundo.vila
	var porcoes := v.porcoes_na_mesa() if v.tem_mesa() else 0
	var chave := [v.dia(), porcoes, v.estado.size()]
	if _jantam.is_empty() or _jantam[0] != chave:
		var fila: Array = v.presentes().filter(func(id: String) -> bool: return v.casa_de(id) != Grade.NADA)
		var ordem := {}
		for i in fila.size():
			ordem[fila[i]] = i
		fila.sort_custom(func(a: String, b: String) -> bool:
			return v.estado[a].jejum > v.estado[b].jejum if v.estado[a].jejum != v.estado[b].jejum else ordem[a] < ordem[b])
		_jantam = [chave, fila.slice(0, porcoes)]
	return _jantam[1]


## Na tarde do ataque, dois vao bater martelo na cerca enquanto os outros guardam as coisas.
func _reforcam() -> Array:
	var v := mundo.vila
	if not v.tarefas.is_empty():
		return v.tarefas.keys()
	if mundo.obras.todas("cerca").is_empty():
		return []
	var quem := v.presentes().filter(func(id: String) -> bool: return id != "onca")
	quem.sort_custom(func(a: String, b: String) -> bool: return (a == "tatu") or (b != "tatu" and hash([v.dia(), a]) < hash([v.dia(), b])))
	return quem.slice(0, 2)


func _sorte(id: String, vez: int) -> RandomNumberGenerator:
	var s := RandomNumberGenerator.new()
	s.seed = hash([mundo.semente, mundo.relogio.dia, mundo.vila.periodo(), id, vez])
	return s


# ------------------------------------------------------------------ os lugares
## Parente ("vaca:0") mora, trabalha e janta com a dona da casa.
static func dona(id: String) -> String:
	return id.get_slice(":", 0)


func tem_casa(id: String) -> bool:
	return mundo.vila.casa_de(dona(id)) != Grade.NADA


## Um ponto da casa dele, em metros. `ponto` esta em relacao ao meio do lote, com a frente para +z.
func da_casa(id: String, ponto: Vector2) -> Vector2:
	var o := mundo.obras.em(mundo.vila.casa_de(dona(id)))
	if o.is_empty():
		return PORTAO
	return Obras.meio(o) + ponto.rotated(int(o.giro) * PI / 2)


func frente_da_casa(id: String) -> float:
	var o := mundo.obras.em(mundo.vila.casa_de(dona(id)))
	return wrapf(-int(o.get("giro", 0)) * PI / 2, -PI, PI)


func _da_ficha(id: String, qual: String) -> Vector2:
	var p: Array = _pontos.casas[dona(id)][qual]
	return Vector2(p[0], p[2])


func porta(id: String) -> Vector2:
	return da_casa(id, _da_ficha(id, "porta") + Vector2(0, -0.45))


func oficio(id: String) -> Vector2:
	return da_casa(id, _da_ficha(id, "oficio"))


## Logo depois do lote, na calcada em frente.
func _calcada(id: String, x: float, z := 1.95) -> Vector2:
	for folga: float in [0.4, 0.2]:             # de preferencia com lugar para virar: ao virar ele sai um palmo do ponto
		for d: Vector2 in [Vector2.ZERO, Vector2(0, -0.22), Vector2(-0.6, 0), Vector2(0.6, 0), Vector2(-1.2, 0), Vector2(1.2, 0)]:
			var p := da_casa(id, Vector2(x, z) + d)
			if vv.caminhos.livre(p, 0.2) and not _no_mato(p, folga):
				return p
	var perto := vv.caminhos.perto_de(da_casa(id, Vector2(x, z)), 0.24)
	return perto if perto != Vector2.INF else da_casa(id, Vector2(x, z))


## Do lote para a calcada: se a frente esta tampada, primeiro anda de lado, rente a propria casa.
func _saida(id: String, x: float, c: Vector2) -> PackedVector2Array:
	var l := (c - da_casa(id, Vector2.ZERO)).rotated(frente_da_casa(id))
	if absf(l.x - x) < 0.3:
		return PackedVector2Array([c])
	return PackedVector2Array([da_casa(id, Vector2(clampf(l.x, -1.4, 1.4), 1.32)), c])


func _entrada(id: String, x: float, c: Vector2, ate: Vector2) -> PackedVector2Array:
	var t := _saida(id, x, c)
	return PackedVector2Array([ate]) if t.size() == 1 else PackedVector2Array([t[0], ate])


func _no_lote(id: String, p: Vector2) -> bool:
	if not tem_casa(id):
		return false
	var d := (p - da_casa(id, Vector2.ZERO)).abs()
	return d.x < 1.6 and d.y < 1.6


func no_oficio(id: String) -> bool:
	return _no_lote(id, vv.corpo(id).lugar()) or not trabalho_em(id, vv.corpo(id).lugar()).is_empty()


# ------------------------------------------------------------------ granja, leiteria e fiacao
## O lugar de trabalho da familia deste vizinho, inteiro e no chao. Vazio se ele nao tem um.
func trabalho_de(id: String) -> Dictionary:
	var m := mundo.ajustes.morador(dona(id))
	if m == null or m.especie == "":
		return {}
	var todas := mundo.obras.todas(Ajustes.familias()[m.especie].trabalho)
	return {} if todas.is_empty() or todas[0].get("rachada", false) else todas[0]


## O mesmo, so se este ponto fica dentro dele.
func trabalho_em(id: String, p: Vector2) -> Dictionary:
	var o := trabalho_de(id)
	if o.is_empty():
		return o
	var d := (p - Obras.meio(o)).abs()
	return o if maxf(d.x, d.y) < o.lado.x * 0.5 + 0.05 else {}


## [onde, giro] do lugar `i` da familia la dentro: 0 e a dona.
func posto(o: Dictionary, i: int) -> Array:
	var l: Array = Oficina.tabela("trabalho")[Acervo.peca_de(o.id)].lugares
	var x: Dictionary = l[i % l.size()]
	var p := Vector2(x.onde[0], x.onde[2])
	if i > 1:                                   # de lado para o balcao: um tantinho para tras, que ao trabalhar a cabeca vai em cima dele
		p -= Vector2(sin(x.giro), cos(x.giro)) * 0.09
	return [Obras.meio(o) + p, float(x.giro)]


## Por onde se entra e sai de um posto: [ponto do lado de fora, reto]. Quem esta na frente do balcao vai pela frente; os de tras, pelo lado.
## Tampado, vai pelo outro lado, num pulo por cima das coisas.
func _boca(o: Dictionary, p: Vector2) -> Array:
	var c := Obras.meio(o)
	var l := p - c
	var meia: float = o.lado.x * 0.5
	var perto := Vector2(signf(l.x if absf(l.x) > 0.1 else -1.0) * (meia + 0.4), l.y)
	var frente := Vector2(l.x, meia + 0.42)
	var ordem: Array[Vector2] = [perto, Vector2(perto.x, l.y + 0.5), frente, Vector2(-perto.x, l.y)]
	if l.y > 0.9:
		ordem = [frente, perto, Vector2(-perto.x, l.y)]
	for i in ordem.size():
		if vv.caminhos.livre(c + ordem[i], 0.22):
			return [c + ordem[i], i == 0 or (l.y <= 0.9 and i == 1)]
	return [vv.caminhos.perto_de(c + frente, 0.24), false]


## Vai ate o posto `i` e se vira para o que faz.
func _ao_posto(id: String, o: Dictionary, i: int) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var x := posto(o, i)
	var r: Array[Dictionary] = []
	if v.lugar().distance_to(x[0]) > 0.15:
		var b := _boca(o, x[0])
		if b[0] == Vector2.INF:
			return r
		r = _ir(id, b[0])
		if b[1]:
			r.append({faz = &"ir", pontos = PackedVector2Array([x[0]])})
		else:
			r.append({faz = &"pular", p = x[0], giro = x[1], alto = 0.0, por_cima = 0.45})
		r = _emendar(r)
	r.append({faz = &"virar", giro = x[1]})
	r.append({faz = &"chamar", f = func() -> void:
		v.no_lugar = true
		v.chao = 0.03})
	return r


## A familia no trabalho dela. De vez em quando alguem para, estica o corpo e olha o que ja fez.
func trabalhar_la(id: String, o: Dictionary, i: int, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r := _ao_posto(id, o, i)
	if r.is_empty():
		return r
	if vv.sei[id].vez % 4 == 3:
		r.append(_balao(id, [&"nota", &"coracao", &"brilho"][sorte.randi() % 3], 30))
		r.append({faz = &"ficar", nome = &"parado", poses = 24 + sorte.randi() % 24})
	r.append({faz = &"ficar", nome = &"trabalhar", poses = 150 + sorte.randi() % 90, de = sorte.randi() % 12 if vv.sei[id].vez == 0 else 0})
	return r


## O meio da vida da vila: a mesa, se ha uma; senao o largo do sul, se a terra ja reviveu; senao perto do portao.
func praca() -> Vector2:
	var m := mundo.obras.todas("mesa")
	if not m.is_empty():
		return Obras.meio(m[0])
	return LARGO if mundo.pisa(Grade.quadrado(LARGO)) else PORTAO + Vector2(-0.5, -3.5)


## Onde este espera. Com canteiro, obra ou outra pessoa ali, o lugar livre mais perto em que ele ainda aparece inteiro.
func portao(id := "") -> Vector2:
	var primeiro := mundo.vila.esperando
	if id == "":
		id = primeiro
	if _espera.has(id):
		return _espera[id]
	if id != primeiro and primeiro != "":
		portao(primeiro)                        # quem chega de mudanca escolhe antes
	if _em_volta_da_espera.is_empty():
		for y in range(-10, 11):
			for x in range(-10, 11):
				_em_volta_da_espera.append(Vector2(x, y) * 0.4)
		_em_volta_da_espera.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.length_squared() < b.length_squared())
	var melhor := Vector2.INF
	for d in _em_volta_da_espera:
		var p := ESPERA + d
		if p.y > 8.5 or not vv.caminhos.livre(p) or _espera.values().any(func(q: Vector2) -> bool: return q.distance_to(p) < 1.15):
			continue
		if melhor == Vector2.INF:
			melhor = p                          # se em nenhum ele aparece bem, este
		if not vv.vista.tampado(p):
			melhor = p
			break
	_espera[id] = melhor if melhor != Vector2.INF else vv.caminhos.perto_de(DO_PORTAO)
	return _espera[id]


## A terra de fora do portao ja reviveu: da para andar e construir nela. Vale tambem para a beira, que nao e de terra nenhuma.
func _sul_vivo() -> bool:
	return mundo.terras.viva(Grade.quadrado(PORTAO + Vector2(0, 1.6)))


## Na estrada, do lado de fora, onde a camera nao ve: e dali que se chega, e para la que vai quem nao tem casa.
func _la_fora() -> Vector2:
	var c := vv.ambiente.camera
	var r := Vector2(0, 12.6)
	for y: float in [12.6, 13.9, 15.2, 17.0, 19.0, 21.0, 23.3]:
		var p := Vector2(0, y)
		if _sul_vivo():                         # pode ter obra na estrada
			p = vv.caminhos.perto_de(p)
			if p == Vector2.INF:
				continue
		r = p
		if not c.is_position_in_frustum(Vector3(p.x, 0.0, p.y)) and not c.is_position_in_frustum(Vector3(p.x, 1.7, p.y)):
			break
	return r


## Apareceu alguem querendo morar aqui, com o jogo andando: vem pela estrada, com a malinha na mao.
func chegar(id: String) -> void:
	guardar(id)
	var o := agora(id)
	vv.sei[id].chave = VilaViva._chave(o)
	vv.sei[id].vez = 0
	comecar(id, o)


func _ver_assentos() -> void:
	if not _sujo:
		return
	_sujo = false
	_assentos.clear()
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if not ASSENTOS.has(o.id) or o.get("caida", false):
			continue
		var i := 0
		for a: Array in ASSENTOS[o.id]:
			_assentos.append({nome = "%s %d" % [q, i], p = Obras.meio(o) + (a[0] as Vector2).rotated(int(o.giro) * PI / 2), alto = a[1], giro = wrapf(float(a[2]) - int(o.giro) * PI / 2, -PI, PI), tipo = o.id, q = q})
			i += 1


## Um banco vazio por perto, ou vazio.
func _assento(id: String, centro: Vector2, raio: float, quais := []) -> Dictionary:
	_ver_assentos()
	var melhor := {}
	var perto := raio
	for a in _assentos:
		if _ocupa.get(a.nome, id) != id or (not quais.is_empty() and not a.tipo in quais):
			continue
		var d: float = (a.p as Vector2).distance_to(centro) + (absi(hash([id, a.nome])) % 100) * 0.02
		if a.tipo == "mesa_piquenique" and a.nome.ends_with(" 1"):       # de costas para a camera, so quem nao tampa o outro
			var outro: String = _ocupa.get(a.nome.replace(" 1", " 0"), "")
			if outro != "" and vv.tem(outro) and vv.corpo(outro).raio() + vv.corpo(id).raio() > 0.6:
				continue
		if a.tipo == "balanco" and id in ["onca", "tamandua", "jabuti", "vaca"]:
			continue                            # nao cabem na tabua
		if d < perto:
			perto = d
			melhor = a
	return melhor


## Alguem ja sentado (ou indo sentar) encostado neste ponto?
func _perto_de_sentado(id: String, p: Vector2, folga: float) -> bool:
	for nome in _ocupa:
		var outro: String = _ocupa[nome]
		if outro != id and vv.tem(outro) and vv.sei[outro].fim.distance_to(p) < vv.corpo(id).raio() + vv.corpo(outro).raio() + folga:
			return true
	return false


## Um lugar vazio em volta de um ponto, longe de quem ja escolheu o seu.
func _vaga(id: String, centro: Vector2, de: float, ate: float, sorte: RandomNumberGenerator) -> Vector2:
	var meu := vv.corpo(id).raio()
	var reserva := Vector2.INF
	for i in 22:
		var a := sorte.randf() * TAU
		var p := centro + Vector2(cos(a), sin(a)) * sorte.randf_range(de, ate + i * 0.08)
		if not vv.caminhos.livre(p, 0.34) or (tem_casa(id) and _no_lote(id, p)):
			continue
		var bom := not _perto_de_sentado(id, p, 0.15) and vv.vista.a_vista(p)
		for outro in _reserva:
			if outro != id and _reserva[outro].distance_to(p) < meu + vv.corpo(outro).raio() + 0.3:
				bom = false
				break
		if bom:
			return p
		reserva = p
	if reserva == Vector2.INF:
		reserva = vv.caminhos.perto_de(centro)
	return reserva if reserva != Vector2.INF else vv.corpo(id).lugar()


## A beira d'agua mais bonita: do lado de la do lago, de frente para a camera, se der.
func _beira(id: String, sorte: RandomNumberGenerator, de := Vector2.INF) -> Array:
	var aguas: Array[Vector2] = [Vector2(11.2, 8.0)]
	if mundo.pisa(Grade.quadrado(Vector2(21.0, 10.0))):
		aguas.append(Vector2(24.9, 7.0))
	for q in ["laguinho", "fonte"]:
		for o in mundo.obras.todas(q):
			aguas.append(Obras.meio(o))
	if de != Vector2.INF:                       # quem devia estar na praca nao vai longe
		aguas.assign(aguas.filter(func(p: Vector2) -> bool: return p.distance_to(de) < 13.0))
	if aguas.is_empty():
		return []
	var c := aguas[sorte.randi() % aguas.size()]
	var melhor := []
	var nota := INF
	for i in 14:
		var a := sorte.randf() * TAU
		var d := Vector2(cos(a), sin(a))
		var r := 0.9
		while r < 5.5 and not vv.caminhos.livre(c + d * r, 0.3):
			r += 0.25
		if r >= 5.5:
			continue
		var p := c + d * r
		var n := r + d.y * 1.6 + sorte.randf() * 1.2
		for outro in _reserva:
			if outro != id and _reserva[outro].distance_to(p) < 1.0:
				n += 9.0
		if n < nota:
			nota = n
			melhor = [p, atan2(-d.x, -d.y)]
	return melhor


## Uma flor para cheirar: canteiro plantado, vaso ou roseira. [onde ficar, onde esta a flor]
func _flor(_id: String, de: Vector2, ate: float, sorte: RandomNumberGenerator) -> Array:
	var todas: Array[Vector2] = []
	for q in mundo.obras.feitas:
		if mundo.obras.feitas[q].id in FLORES:
			todas.append(Obras.meio(mundo.obras.feitas[q]))
	for q: Vector2i in mundo.cultivos.canteiros:
		if mundo.cultivos.canteiros[q].get("cultivo", "") != "":
			todas.append(Grade.centro(q))
	for i in mini(todas.size(), 8):
		var f := todas[sorte.randi() % todas.size()]
		if f.distance_to(de) > ate:
			continue
		for d: Vector2 in [Vector2(0, -1), Vector2(-1, 0), Vector2(1, 0), Vector2(0, 1)]:
			if vv.caminhos.livre(f + d, 0.28):
				return [f + d * 0.95, f]
	return []


## Balanco, rede e cadeira levam junto quem esta neles. A mesma conta de `Oficina._mexer`, que mexe a peca.
func embalar(id: String, n: int) -> void:
	var v := vv.corpo(id)
	v.embalo = Transform3D.IDENTITY
	if not _embala or not v.sentado:
		return
	for a in _assentos:
		if _ocupa.get(a.nome, "") != id or not a.tipo in ["balanco", "rede", "cadeira_balanco"] or v.lugar().distance_to(a.p) > 0.05:
			continue
		var o := mundo.obras.em(a.q)
		var mexe: Dictionary = _balancam[Acervo.peca_de(o.id)].mexe
		var acaso := absi(hash(o.q)) % 97
		var t := 0.5 + 0.5 * sin((n / 2 + acaso) * TAU / (13 + acaso % 5))
		var m := Obras.meio(o)
		var ponto := Transform3D(Basis(Vector3.UP, -int(o.giro) * PI / 2), Vector3(m.x, 0, m.y)) * Transform3D(Basis.IDENTITY, Vector3(mexe.ponto[0], mexe.ponto[1], mexe.ponto[2]))
		v.embalo = ponto * Transform3D(Basis(Vector3.RIGHT, deg_to_rad(lerpf(mexe.graus[0], mexe.graus[1], t))), Vector3.ZERO) * ponto.affine_inverse()
		return


# ------------------------------------------------------------------ pedacos de fila
func _passou_o_portao() -> Vector2:
	var p := vv.caminhos.perto_de(DO_PORTAO, 0.24)
	return p if p != Vector2.INF else DO_PORTAO


func _ir(id: String, p: Vector2) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var r: Array[Dictionary] = []
	if p == Vector2.INF:                        # nao ha lugar nenhum la perto: fica onde esta
		return r
	var de := v.lugar()
	if v.sentado or v.chao > 0.12:
		v.no_lugar = false
		var fora := vv.caminhos.perto_de(de + v.frente() * 0.95, 0.26)
		if fora == Vector2.INF:
			fora = p
		r.append({faz = &"pular", p = fora, giro = atan2(fora.x - de.x, fora.y - de.y), alto = 0.0})
		r.append({faz = &"chamar", f = _largar_toco.bind(id)})
		de = fora
	var oficina := trabalho_em(id, de)
	if not oficina.is_empty() and trabalho_em(id, p).is_empty():
		var b := _boca(oficina, de)
		if b[0] != Vector2.INF:
			r.append({faz = &"chamar", f = func() -> void:
				v.no_lugar = false
				v.chao = 0.0})
			r.append({faz = &"ir", pontos = PackedVector2Array([b[0]])} if b[1] else {faz = &"pular", p = b[0], giro = v.giro, alto = 0.0, por_cima = 0.45})
			de = b[0]
	elif _nos_fundos(id, de):                   # atras da propria casa: sai por tras, e da a volta pela rua
		var tras := vv.caminhos.perto_de(de, 0.24)
		if tras != Vector2.INF:
			r.append({faz = &"ir", pontos = PackedVector2Array([tras])})
			de = tras
	elif _no_lote(id, de):
		var l := (de - da_casa(id, Vector2.ZERO)).rotated(frente_da_casa(id))
		de = _calcada(id, l.x)
		r.append({faz = &"ir", pontos = _saida(id, l.x, de)})
	if de.y > PORTAO.y + 0.4 and not _sul_vivo() and not vv.mundo.terras.em_obra.has("sul"): # vem de fora, onde a terra ainda e seca: pela estrada
		var c := _passou_o_portao()
		r.append({faz = &"ir", pontos = PackedVector2Array([PORTAO + Vector2(0, 0.9), c])})
		de = c
	var anda := vv.caminhos.rota(de, p)
	if anda.is_empty():                         # nao tem como chegar: some numa fumacinha e aparece la
		r.append({faz = &"chamar", f = vv.fumacinha.bind(id)})
		r.append({faz = &"levar", p = p})
		r.append({faz = &"chamar", f = vv.fumacinha.bind(id)})
	r.append_array(anda)
	r = _emendar(r)
	if not v.sentado and v.chao < 0.1 and not v.andando() and r[0].faz == &"ir" and not vv.caminhos.livre(v.lugar(), 0.5):
		var d: Vector2 = r[0].pontos[0] - v.lugar()      # de costas para o caminho e rente a uma coisa: vira num pulinho, sem pisar nela
		if d.length() > 0.45 and absf(angle_difference(v.giro, atan2(d.x, d.y))) > 1.6:
			r.push_front({faz = &"pular", p = v.lugar(), giro = atan2(d.x, d.y), alto = 0.0, miudo = true, ar = 3})
	return r


## Dois "ir" seguidos viram um so: ele nao para no meio.
static func _emendar(r: Array[Dictionary]) -> Array[Dictionary]:
	var s: Array[Dictionary] = []
	for a in r:
		if a.faz == &"ir" and not s.is_empty() and s[-1].faz == &"ir":
			var pts: PackedVector2Array = s[-1].pontos
			pts.append_array(a.pontos)
			s[-1].pontos = pts
		else:
			s.append(a)
	return s


## Entra no proprio lote pela calcada e vai reto ate o ponto.
func _ao_lote(id: String, ponto: Vector2) -> Array[Dictionary]:
	var p := da_casa(id, ponto)
	if vv.corpo(id).lugar().distance_to(p) < 0.12 and not vv.corpo(id).sentado:
		return []
	return _pelo_lote(id, ponto.x, p)


## Ate um ponto do proprio lote: direto, se ja esta nele; senao, pela calcada.
func _nos_fundos(id: String, p: Vector2) -> bool:
	return _no_lote(id, p) and (p - da_casa(id, Vector2.ZERO)).rotated(frente_da_casa(id)).y < minf(_da_ficha(id, "porta").y - 0.55, 0.4) and vv.corpo(id).chao < 0.1


func _pelo_lote(id: String, x: float, p: Vector2) -> Array[Dictionary]:
	if _no_lote(id, vv.corpo(id).lugar()) and not _nos_fundos(id, vv.corpo(id).lugar()) and not vv.corpo(id).sentado:
		return [{faz = &"ir", pontos = PackedVector2Array([p])}]
	var c := _calcada(id, x)
	var r := _ir(id, c)
	r.append({faz = &"ir", pontos = _entrada(id, x, c, p)})
	return _emendar(r)


func _largar_toco(id: String) -> void:
	if _tocos.erase(id):
		vv.mudou_peca()


func _por_toco(id: String, p: Vector2) -> void:
	_tocos[id] = p
	vv.mudou_peca()


## Vai ate um assento, chega de lado e sobe num pulinho.
func _ate_assento(id: String, a: Dictionary, cima := &"") -> Array[Dictionary]:
	var v := vv.corpo(id)
	var r: Array[Dictionary] = []
	if v.sentado and v.lugar().distance_to(a.p) < 0.1:
		return r
	var f := Vector2(sin(a.giro), cos(a.giro))
	var melhor := Vector2.INF
	for d: Vector2 in ([-f, f, f.orthogonal(), -f.orthogonal()] if a.has("toco") else [f, f.orthogonal(), -f.orthogonal(), -f]):
		for longe: float in [0.8, 1.05]:
			if melhor == Vector2.INF and vv.caminhos.livre(a.p + d * longe, 0.26):
				melhor = a.p + d * longe
	if melhor == Vector2.INF:
		melhor = vv.caminhos.perto_de(a.p, 0.26)
	r = _ir(id, melhor)
	if a.get("toco", false):
		r.append({faz = &"chamar", f = _por_toco.bind(id, a.p)})
	r.append({faz = &"pular", p = a.p, giro = a.giro, alto = a.alto, nome = &"sentar", cima = cima})
	return r


func _balao(id: String, qual: StringName, poses := 30) -> Dictionary:
	return {faz = &"chamar", f = vv.balao.bind(id, qual, poses)}


# ------------------------------------------------------------------ comecar
## Monta a fila de poses do que ele faz agora. Chamado quando a rotina muda e cada vez que a fila acaba.
func comecar(id: String, o: Dictionary) -> void:
	var v := vv.corpo(id)
	var s := vv.sei[id]
	var sorte := _sorte(id, s.vez)
	if s.janela and o.fazendo == &"janela":     # ja esta la: fica olhando a rua
		v.mandar([{faz = &"ficar", nome = &"parado", poses = 90}] as Array[Dictionary])
		return
	var na_obra: bool = id == Empreitada.QUEM and o.fazendo == &"ajudar" and o.get("alvo", Grade.NADA) != Grade.NADA and o.alvo == mundo.empreitada.alvo()
	if id == Empreitada.QUEM and not na_obra:
		servico.parar()
	if s.vez == 0:
		soltar_lugar(id)
		v.no_lugar = v.no_lugar and not trabalho_em(id, v.lugar()).is_empty()
		if not na_obra:                         # de uma arvore para a outra ele leva o machado
			v.segurar(null)
		v.carrega = false
		v.pressa = false
	if o.lugar == &"dentro" or s.janela:
		if s.dentro and o.lugar == &"dentro":
			return
		if s.janela:                            # sai da janela e aparece na porta
			s.dentro = true
		s.janela = false
	if s.dentro:
		_sair(id)
	s.festa = not mundo.vila.festa.is_empty()
	var r: Array[Dictionary] = []
	if o.lugar == &"dentro" or not tem_casa(id) and o.lugar in [&"casa", &"oficio"]:
		r = _entrar(id)
		if VizinhoFamilia.e_parente(id):        # perna curta: volta para casa correndo
			v.pressa = true
	elif VizinhoFamilia.e_parente(id):
		r = familia.comecar(id, o, sorte)
	elif s.festa and o.lugar == &"praca":
		r = _na_festa(id, o, sorte)
	elif _vai_a_banca(id):
		s.banca = mundo.vila.dia()
		s.vez = -1                              # e depois comeca a manha do comeco
		r = _pela_banca(id, sorte)
	else:
		match o.fazendo:
			&"trabalhar", &"varrer", &"regar_vaso", &"guardar": r = trabalhar_la(id, trabalho_de(id), 0, sorte) if o.lugar == &"trabalho" else _trabalhar(id, sorte)
			&"ajudar":
				if na_obra:
					r = servico.comecar(sorte)
				else:
					r = _martelar(id, o.alvo) if o.get("alvo", Grade.NADA) != Grade.NADA else _trabalhar(id, sorte)
			&"reforcar": r = _reforcar(id, sorte)
			&"cafe", &"espreguicar", &"descansar": r = _na_porta(id, o.fazendo, sorte)
			&"janela": r = _na_janela(id)
			&"jantar": r = _jantar(id, sorte) if o.lugar == &"mesa" else _na_porta(id, &"cafe", sorte)
			&"conversar": r = _prosear(id, o, sorte)
			&"comer": r = _comer(id, sorte)
			&"sentar", &"cochilar": r = _sentar(id, o, sorte)
			&"olhar_agua": r = _na_agua(id, o, sorte)
			&"flores": r = _nas_flores(id, o, sorte)
			&"tocar", &"dancar": r = _tocar(id, sorte)
			&"vigiar": r = _vigiar(id, o, sorte)
			&"vender", &"comprar": r = _na_feira(id, o.fazendo, sorte)
			&"entregar": r = _entregar(id, sorte)
			&"esperar", &"visitar": r = _no_portao(id, o.fazendo)
			_: r = _passear(id, o, sorte)
	if r.is_empty():
		r = [{faz = &"ficar", nome = &"sentar" if v.sentado else &"parado", poses = 40}]
	s.fim = _onde_acaba(r, v.lugar())
	for i in range(r.size() - 1, 0, -1):
		if r[i].faz == &"virar" and r[i - 1].faz == &"ir":
			r.insert(i + 1, {faz = &"chamar", f = _desencostar.bind(id)})
	v.mandar(r)


## Ao virar ele roda em cima de um pe, e sai um palmo do lugar. Se caiu em cima de um arbusto, um passinho o tira dali.
func _desencostar(id: String) -> void:
	var v := vv.corpo(id)
	if v.sentado or v.no_lugar or v.chao > 0.05 or not _no_mato(v.lugar(), 0.0):
		return
	for longe: float in [0.15, 0.3, 0.45, 0.6]:
		for k in 8:
			var p := v.lugar() + Vector2.from_angle(k * PI / 4) * longe
			if vv.caminhos.custo(p) > 0.0 and not mundo.obras.tem(Grade.quadrado(p)) and not _cenario.dentro(p, 0.08):
				v.fila.insert(1, {faz = &"pular", p = p, giro = v.giro, alto = 0.0, miudo = true, ar = 2})
				return


## Dentro de um arbusto, de uma pedra ou de um tronco. Obra nao conta: na oficina e na porta de casa e para estar.
func _no_mato(p: Vector2, folga: float) -> bool:
	return _cenario._perto(p).any(func(b: Dictionary) -> bool: return b.peca != "obra" and VizinhoCaminhos._dentro_de(b, p, folga))


static func _onde_acaba(r: Array[Dictionary], de: Vector2) -> Vector2:
	for a in r:
		if a.faz == &"ir":
			de = a.pontos[-1]
		elif a.has("p"):
			de = a.p
	return de


## Aplica de uma vez tudo que levaria ate o lugar: quem abre o jogo ja encontra cada um onde deve estar.
func adiantar(id: String) -> void:
	var v := vv.corpo(id)
	while not v.fila.is_empty():
		var a := v.fila[0]
		match a.faz:
			&"ir":
				var pts: PackedVector2Array = a.pontos
				var antes := v.lugar() if pts.size() < 2 else pts[-2]
				v.levar(pts[-1], atan2(pts[-1].x - antes.x, pts[-1].y - antes.y))
			&"virar": v.levar(v.lugar(), a.giro)
			&"levar": v.levar(a.p, v.giro)
			&"pular":
				v.levar(a.p, a.giro, a.alto)
				v.assentar(a.get("nome", &"parado"), a.get("cima", &""))
			&"chamar": (a.f as Callable).call()
			&"clipe": pass
			_: break
		if a.faz == &"ficar":
			break
		v.fila.pop_front()
	v.passo(true)


func _sair(id: String) -> void:
	var v := vv.corpo(id)
	vv.sei[id].dentro = false
	v.levar(porta(id) if tem_casa(id) else _la_fora(), frente_da_casa(id) if tem_casa(id) else PI)
	v.show()


## De uma vez, sem andar: noite de ataque, e o comeco do dia.
func guardar(id: String) -> void:
	var v := vv.corpo(id)
	soltar_lugar(id)
	v.no_lugar = false
	v.pressa = false
	if id == Empreitada.QUEM:
		servico.parar()
	v.mandar([])
	v.assentar(&"parado")
	v.segurar(null)
	v.carrega = false
	v.levar(porta(id) if tem_casa(id) else PORTAO + Vector2(0.4, 1.6), 0.0)
	v.hide()
	vv.sei[id].dentro = true
	vv.sei[id].janela = false


func _entrar(id: String) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	if tem_casa(id):
		r = _pelo_lote(id, _da_ficha(id, "porta").x, porta(id))
	else:                                       # ainda nao tem casa: dorme do lado de fora do portao
		var fora := _la_fora()
		if _sul_vivo():
			r = _ir(id, fora)
		else:
			r = _ir(id, _passou_o_portao())
			r.append({faz = &"ir", pontos = PackedVector2Array([PORTAO + Vector2(0, 0.9), fora])})
	r.append({faz = &"chamar", f = guardar.bind(id)})
	r.append({faz = &"ficar", nome = &"parado", poses = 2})
	return r


## De manha, quem deixou alguma coisa na banca passa por la antes de comecar o dia. Uma vez.
func _vai_a_banca(id: String) -> bool:
	if vv.sei[id].banca == mundo.vila.dia() or mundo.vila.periodo() != &"manha" or mundo.vila.de_noite() or not mundo.vila.festa.is_empty() or mundo.vila.tarefas.has(id):
		return false
	if not mundo.vila.tem_banca() or not tem_casa(id) or mundo.vila.visita.get("de", "") == id:
		return false
	if int(mundo.vila.banca.get(mundo.ajustes.morador(id).produz, 0)) <= 0:
		return false
	var c := Obras.meio(mundo.obras.todas("banca")[0])          # tres de cada vez, para nao virar fila
	return _reserva.keys().filter(func(x: String) -> bool: return x != id and _reserva[x].distance_to(c) < 3.0).size() < 3


func _pela_banca(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var c := Obras.meio(mundo.obras.todas("banca")[0])
	var p := _vaga(id, c + Vector2(0.0, 1.35), 0.0, 1.0, sorte)
	_reserva[id] = p
	var r := _ir(id, p)
	r.append({faz = &"virar", giro = atan2(c.x - p.x, c.y - p.y)})
	r.append({faz = &"chamar", f = vv.corpo(id).olhar.bind(c, 0.8)})
	r.append({faz = &"clipe", nome = &"presente"})
	r.append(_balao(id, &"coracao", 30))
	r.append({faz = &"virar", giro = 0.4 if p.x < c.x else -0.4})
	r.append({faz = &"clipe", nome = &"acenar"})
	r.append({faz = &"ficar", nome = &"parado", poses = 16})
	return r


# ------------------------------------------------------------------ os oficios de cada hora
func _trabalhar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r := _ao_lote(id, _da_ficha(id, "oficio"))
	r.append({faz = &"virar", giro = frente_da_casa(id)})
	if vv.sei[id].vez % 3 == 2:                 # para um pouco, olha em volta
		r.append({faz = &"ficar", nome = &"parado", poses = 26 + sorte.randi() % 20})
	r.append({faz = &"ficar", nome = &"trabalhar", poses = 170 + sorte.randi() % 80})
	return r


## Ao lado da obra, de martelo na mao.
func _martelar(id: String, alvo: Vector2i) -> Array[Dictionary]:
	var o := mundo.obras.em(alvo)
	var c := Obras.meio(o) if not o.is_empty() else Grade.centro(alvo)
	var meia := Vector2(o.lado) * 0.5 if not o.is_empty() else Vector2(0.5, 0.5)
	var v := vv.corpo(id)
	var melhor := Vector2.INF
	var nota := INF
	for x: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1), Vector2(-1, -0.5), Vector2(1, 0.5)]:
		var p := c + x * (meia + Vector2.ONE * 0.24)            # bem encostado, para o martelo chegar
		if not vv.caminhos.livre(p, 0.12) or Grade.quadrado(p) == alvo:
			p = c + x * (meia + Vector2.ONE * 0.42)
			if not vv.caminhos.livre(p, 0.22):
				continue
		var n := p.distance_to(v.lugar()) * 0.2 + (2.0 if x.y > 0.6 else 0.0) + (1.0 if x.y < -0.6 else 0.0)
		for outro in _reserva:
			if outro != id and _reserva[outro].distance_to(p) < 0.8:
				n += 9.0
		if n < nota:
			nota = n
			melhor = p
	if melhor == Vector2.INF:
		melhor = vv.caminhos.perto_de(c)
	_reserva[id] = melhor
	var r := _ir(id, melhor)
	var d := c - melhor
	r.append({faz = &"virar", giro = atan2(d.x, d.y)})
	r.append({faz = &"chamar", f = v.segurar.bind(vv.malha("Martelo"), &"martelo")})
	r.append({faz = &"ficar", nome = &"parado", cima = &"martelo", poses = 96})
	r.append({faz = &"ficar", nome = &"parado", poses = 14})
	return r


func _reforcar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var c := mundo.obras.todas("cerca")
	if c.is_empty():
		return _trabalhar(id, sorte)
	var melhor: Vector2i = c[0].q
	var nota := INF
	for i in mini(c.size(), 8):                 # uma perto, mas longe de onde o outro ja esta batendo
		var q: Vector2i = c[sorte.randi() % c.size()].q
		var p := Grade.centro(q)
		var n := p.distance_to(vv.corpo(id).lugar())
		for outro in _reserva:
			if outro != id and _reserva[outro].distance_to(p) < 3.0:
				n += 30.0
		if n < nota:
			nota = n
			melhor = q
	return _martelar(id, melhor)


func _na_porta(id: String, o_que: StringName, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var x := _da_ficha(id, "porta").x
	var r: Array[Dictionary] = []
	match o_que:
		&"descansar":
			var a := _assento(id, _calcada(id, 0.0), 4.0)
			if not a.is_empty():
				_ocupa[a.nome] = id
				r = _ate_assento(id, a)
			else:
				var p := vv.caminhos.perto_de(_calcada(id, -x * 1.6, 2.1), 0.28)
				r = _ir(id, p)
				r.append({faz = &"virar", giro = 0.0})
				_reserva[id] = p
			r.append({faz = &"ficar", nome = &"sentar", poses = 200})
		&"espreguicar":
			r = _ir(id, _calcada(id, x))
			r.append({faz = &"virar", giro = 0.0})
			if vv.sei[id].vez % 4 == 0:
				r.append({faz = &"clipe", nome = &"comemorar"})
			r.append({faz = &"ficar", nome = &"parado", poses = 60 + sorte.randi() % 60})
		_:
			r = _ir(id, _calcada(id, x))
			r.append({faz = &"virar", giro = 0.0})
			r.append({faz = &"ficar", nome = &"comer", poses = 70 + sorte.randi() % 40})
			r.append({faz = &"ficar", nome = &"parado", poses = 30})
	return r


## Entra e aparece na janela, com os cotovelos para fora.
func _na_janela(id: String) -> Array[Dictionary]:
	var r := _entrar(id)
	r.resize(r.size() - 2)
	r.append({faz = &"chamar", f = por_na_janela.bind(id)})
	r.append({faz = &"ficar", nome = &"parado", poses = 60})
	return r


func por_na_janela(id: String) -> void:
	var v := vv.corpo(id)
	var j: Vector3 = JANELAS[id]
	var p := da_casa(id, Vector2(j.x, j.z + 0.04))
	v.mandar([{faz = &"ficar", nome = &"parado", poses = 90}] as Array[Dictionary])
	v.assentar(&"parado")
	v.debrucar(Vector3(p.x, j.y, p.y), frente_da_casa(id))
	v.show()
	vv.sei[id].dentro = false
	vv.sei[id].janela = true


## Na noite do ataque: um olhinho na janela de vez em quando.
func espiar(id: String, n: int) -> void:
	if not tem_casa(id):
		return
	var v := vv.corpo(id)
	var k := (n + absi(hash(id)) % 220) % 220
	if k == 0:
		por_na_janela(id)
		vv.sei[id].dentro = true
		vv.sei[id].janela = true
		vv.balao(id, &"exclama", 18)
	elif k == 84:
		guardar(id)
	if k < 84 and v.visible:
		var lado: float = [-3.0, 0.0, 3.0, 0.5][k / 14 % 4]
		v.olhar(v.lugar() + Vector2(lado, 3.0), 0.6)
		vv._ver(id)
		v.passo(not vv.sei[id].longe)


func _prosear(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var com: String = o.get("com", "")
	var s := vv.sei[id]
	if com == "" or not vv.tem(com):
		return _passear(id, o, sorte)
	var centro := praca() if o.lugar == &"praca" else (_calcada(id, 0.0, 2.6) if tem_casa(id) else praca())
	var primeiro := id if id < com else com
	var w := vv.corpo(com)
	var v := vv.corpo(id)
	var meio := v.raio() + w.raio() + 0.42
	if s.vez == 0 or not _reserva.has(id):
		if _reserva.has(com) and vv.sei[com].com == id:      # o outro ja escolheu: fica de frente para ele
			var p := _reserva[com] + Vector2(meio if id > com else -meio, 0.0)
			_reserva[id] = p if vv.caminhos.livre(p, 0.26) else _ao_lado(_reserva[com], meio)
		else:
			_reserva[id] = _vaga(id, centro, 1.9, 4.0, _sorte(primeiro, 0))
			for i in 6:                         # com espaco para o outro
				var p := _reserva[id] + Vector2(meio if com > id else -meio, 0.0)
				if vv.caminhos.livre(p, 0.26):
					break
				_reserva[id] = _vaga(id, centro, 1.9, 4.5, _sorte(primeiro, i + 1))
		s.com = com
	var p: Vector2 = _reserva[id]
	var r: Array[Dictionary] = []
	if v.lugar().distance_to(p) > 0.4:
		r = _ir(id, p)
	var d: Vector2 = (_reserva[com] if _reserva.has(com) and vv.sei[com].com == id else p + Vector2(1 if com > id else -1, 0)) - p
	r.append({faz = &"virar", giro = atan2(d.x, d.y + 0.35)})      # um pouco para a camera, para dar para ver os dois rostos
	# um fala, o outro escuta: a mesma conta para os dois
	var rodada := int(vv.batidas() / 40)
	var falo := (rodada % 2 == 0) == (id == primeiro)
	var perto := w.lugar().distance_to(p) < 1.8
	if falo and perto:
		r.append(_balao(id, [&"fala", &"fala", &"nota", &"coracao", &"brilho"][sorte.randi() % 5], 26))
		r.append({faz = &"ficar", nome = &"conversar", poses = 40 - int(vv.batidas()) % 40})
	else:
		if perto:
			r.append({faz = &"chamar", f = v.responder.bind(&"sim")})
		r.append({faz = &"ficar", nome = &"parado", poses = 40 - int(vv.batidas()) % 40})
	return r


func _ao_lado(p: Vector2, longe: float) -> Vector2:
	for a: float in [0.0, PI, PI / 4, -PI / 4, 3 * PI / 4, -3 * PI / 4, PI / 2, -PI / 2]:
		var x := p + Vector2(cos(a), sin(a)) * longe
		if vv.caminhos.livre(x, 0.26):
			return x
	return vv.caminhos.perto_de(p + Vector2(longe, 0))


func _sentar(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var dorme: bool = o.fazendo == &"cochilar"
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0:
		var centro := praca() if o.lugar == &"praca" else (_calcada(id, 0.0) if tem_casa(id) else v.lugar())
		var a := _assento(id, centro, 8.0 if o.lugar == &"praca" else 14.0, ["rede", "cadeira_balanco", "banco", "banco_tronco"] if dorme else [])
		if a.is_empty() and o.lugar == &"praca" and mundo.vila.tem_mesa():
			a = _cadeira_da_mesa(id)
		if not a.is_empty():
			_ocupa[a.nome] = id
			r = _ate_assento(id, a)
		else:
			var p := _vaga(id, centro, 1.8, 4.2, sorte)
			_reserva[id] = p
			r = _ir(id, p)
			r.append({faz = &"virar", giro = sorte.randf_range(-0.6, 0.6)})
	if dorme:
		r.append(_balao(id, &"zzz", 50))
	elif sorte.randf() < 0.4:
		r.append(_balao(id, &"nota", 30))
	r.append({faz = &"ficar", nome = &"sentar", dorme = dorme, poses = 110 + sorte.randi() % 90})
	return r


## O lugar dele na mesa. Quem ja tem um fica; os outros pegam na ordem, que comeca por quem aparece de frente.
func _cadeira_da_mesa(id: String) -> Dictionary:
	var m := mundo.obras.todas("mesa")
	if m.is_empty():
		return {}
	var c := Obras.meio(m[0])
	for i in MESA.size():
		var nome := "mesa %d" % i
		var a: Array = MESA[i]
		var p: Vector2 = c + a[0]
		if _ocupa.get(nome, id) != id or (a[3] and not vv.caminhos.livre(p, 0.24)):
			continue
		return {nome = nome, p = p, alto = a[1], giro = a[2], tipo = "mesa", toco = a[3]}
	return {}


func _jantar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0 or not vv.corpo(id).sentado:
		var a := _cadeira_da_mesa(id)
		if a.is_empty():
			return _comer(id, sorte)
		_ocupa[a.nome] = id
		r = _ate_assento(id, a)
	match (vv.sei[id].vez + absi(hash(id))) % 4:
		0, 1: r.append({faz = &"ficar", nome = &"sentar", cima = &"comer", poses = 60 + sorte.randi() % 40})
		2:
			r.append(_balao(id, [&"coracao", &"nota", &"brilho"][sorte.randi() % 3], 26))
			r.append({faz = &"ficar", nome = &"sentar", cima = &"rir", poses = 26})
			r.append({faz = &"ficar", nome = &"sentar", poses = 18})
		3: r.append({faz = &"ficar", nome = &"sentar", cima = &"conversar", poses = 46})
	return r


func _comer(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0:
		var a := _cadeira_da_mesa(id)
		if a.is_empty():
			a = _assento(id, praca(), 7.0, ["mesa_piquenique", "banco", "banco_tronco"])
		if not a.is_empty():
			_ocupa[a.nome] = id
			r = _ate_assento(id, a)
		else:
			_reserva[id] = _vaga(id, praca(), 1.8, 3.6, sorte)
			r = _ir(id, _reserva[id])
			r.append({faz = &"virar", giro = 0.0})
	if _ocupa.values().has(id):
		r.append({faz = &"ficar", nome = &"sentar", cima = &"comer", poses = 80 + sorte.randi() % 40})
		r.append({faz = &"ficar", nome = &"sentar", poses = 30})
	else:
		r.append({faz = &"ficar", nome = &"comer", poses = 80})
		r.append({faz = &"ficar", nome = &"parado", poses = 30})
	return r


func _na_agua(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0 or not _reserva.has(id):
		var b := _beira(id, sorte, praca() if o.lugar == &"praca" else Vector2.INF)
		if b.is_empty():
			return _sentar(id, o, sorte)
		_reserva[id] = b[0]
		r = _ir(id, b[0])
		r.append({faz = &"virar", giro = b[1]})
	r.append(_balao(id, &"nota", 36))
	r.append({faz = &"ficar", nome = &"sentar", poses = 150 + sorte.randi() % 80})
	return r


func _nas_flores(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var f := _flor(id, praca() if o.lugar == &"praca" else v.lugar(), 7.0 if o.lugar == &"praca" else 16.0, sorte)
	if f.is_empty():
		return _passear(id, o, sorte)
	_reserva[id] = f[0]
	var r := _ir(id, f[0])
	var d: Vector2 = f[1] - f[0]
	r.append({faz = &"virar", giro = atan2(d.x, d.y)})
	r.append({faz = &"chamar", f = v.olhar.bind(f[1], 0.1)})
	r.append({faz = &"ficar", nome = &"parado", poses = 20})
	r.append(_balao(id, &"coracao", 30))
	r.append({faz = &"clipe", nome = &"conversar"})
	r.append({faz = &"ficar", nome = &"parado", poses = 30 + sorte.randi() % 40})
	return r


## Um passeio ate algum canto, com uma paradinha. Metade das vezes passa por onde a pessoa esta: e para serem vistos.
func _passear(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var centro := v.lugar()
	var ate := 9.0
	if o.lugar == &"praca":
		centro = praca()
		ate = 4.5
	elif vv.heroi != Vector2.INF and sorte.randf() < 0.5 and vv.heroi.distance_to(centro) < 26.0:
		centro = vv.heroi
		ate = 6.0
	var p := _vaga(id, centro, 2.2, ate, sorte)
	_reserva[id] = p
	var r := _ir(id, p)
	if sorte.randf() < 0.25:
		r.append(_balao(id, &"nota", 30))
	r.append({faz = &"ficar", nome = &"parado", poses = 26 + sorte.randi() % 50})
	return r


func _tocar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0:
		_reserva[id] = _vaga(id, praca(), 1.9, 3.2, sorte)
		r = _ir(id, _reserva[id])
		r.append({faz = &"virar", giro = 0.0})
	r.append(_balao(id, &"nota", 40))
	r.append({faz = &"ficar", nome = &"dancar", fase = _fase.bind(0.0), poses = 130})
	return r


func _vigiar(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var c := praca() if o.lugar == &"praca" else Vector2.ZERO
	var a: float = (vv.sei[id].vez * 0.7 + 0.4) * PI
	var p := vv.caminhos.perto_de(c + Vector2(cos(a), sin(a)) * (4.0 if o.lugar == &"praca" else 9.0))
	if p == Vector2.INF:
		return _passear(id, o, sorte)
	_reserva[id] = p
	var r := _ir(id, p)
	r.append({faz = &"virar", giro = atan2(cos(a), sin(a))})
	r.append({faz = &"ficar", nome = &"parado", poses = 60})
	return r


func _na_feira(id: String, o_que: StringName, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var b := mundo.obras.todas("banca")
	var c := Obras.meio(b[0]) if not b.is_empty() else praca()
	var r: Array[Dictionary] = []
	if vv.sei[id].vez == 0:
		var p := vv.caminhos.perto_de(c + Vector2(1.55, 0.55), 0.26) if o_que == &"vender" else _vaga(id, c + Vector2(-0.4, 2.0), 0.0, 1.4, sorte)
		_reserva[id] = p
		r = _ir(id, p)
		r.append({faz = &"virar", giro = -0.35 if o_que == &"vender" else atan2(c.x - p.x, c.y - p.y)})
	if o_que == &"vender":
		r.append_array([_balao(id, &"brilho", 26), {faz = &"clipe", nome = &"acenar"}, {faz = &"ficar", nome = &"conversar", poses = 46}, {faz = &"ficar", nome = &"parado", poses = 40 + sorte.randi() % 40}])
	else:
		r.append_array([_balao(id, &"fala", 26), {faz = &"ficar", nome = &"conversar", poses = 46}, {faz = &"ficar", nome = &"parado", poses = 40 + sorte.randi() % 60}])
	return r


## Leva o que faz de casa em casa.
func _entregar(id: String, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var outros: Array = vv.gente.keys().filter(func(x: String) -> bool: return x != id and tem_casa(x))
	if outros.is_empty():
		return _passear(id, {lugar = &"passeio"}, sorte)
	var para: String = outros[sorte.randi() % outros.size()]
	var r: Array[Dictionary] = []
	r.append({faz = &"chamar", f = pegar.bind(id, mundo.ajustes.morador(id).produz)})
	r.append_array(_ir(id, vv.caminhos.perto_de(_calcada(para, _da_ficha(para, "porta").x, 2.1))))
	r.append({faz = &"virar", giro = PI})
	r.append({faz = &"chamar", f = pegar.bind(id, "")})
	r.append({faz = &"clipe", nome = &"presente"})
	r.append(_balao(id, &"coracao", 24))
	r.append({faz = &"ficar", nome = &"parado", poses = 30})
	return r


## Anda com o item nas duas maos, ou larga.
func pegar(id: String, item: String) -> void:
	var v := vv.corpo(id)
	v.carrega = item != ""
	v.segurar(vv.malha_do_item(item) if item != "" else null)


func _no_portao(id: String, o_que: StringName) -> Array[Dictionary]:
	var v := vv.corpo(id)
	var p := portao(id)
	var muda := id == mundo.vila.esperando      # quer morar aqui, e trouxe a malinha
	var r: Array[Dictionary] = []
	var chega := v.lugar().distance_to(p) > 0.4
	if chega:
		if muda:
			r.append({faz = &"chamar", f = _pegar_mala.bind(id)})
		r.append_array(_ir(id, p))
	_reserva[id] = p
	r.append({faz = &"virar", giro = 0.0})
	if muda:
		r.append({faz = &"chamar", f = _largar_mala.bind(id)})
	if o_que == &"visitar" and str(mundo.vila.visita.get("item", "")) != "":
		r.append({faz = &"chamar", f = pegar.bind(id, mundo.vila.visita.item)})
	elif vv.heroi != Vector2.INF and (chega or vv.heroi.distance_to(p) < 13.0):      # acena de longe
		r.append_array([{faz = &"virar", giro = clampf(atan2(vv.heroi.x - p.x, vv.heroi.y - p.y), -1.1, 1.1)}, _balao(id, &"exclama", 30), {faz = &"clipe", nome = &"acenar"}])
	r.append({faz = &"ficar", nome = &"parado", poses = 70})
	return r


func _pegar_mala(id: String) -> void:
	_mala = Vector2.INF
	vv.corpo(id).segurar(vv.malha("Malinha"), &"mala")
	vv.mudou_peca()


## Poe a malinha no chao, do lado em que couber.
func _largar_mala(id: String, onde := Vector2.INF, lado := -1.0) -> void:
	vv.corpo(id).segurar(null)
	if onde == Vector2.INF:
		onde = vv.corpo(id).lugar()
	_mala = onde + Vector2(lado * 0.62, 0.12)
	if not vv.caminhos.livre(_mala, 0.12) and vv.caminhos.livre(onde + Vector2(lado * -0.62, 0.12), 0.12):
		_mala = onde + Vector2(lado * -0.62, 0.12)
	vv.mudou_peca()


## Uma terra reviveu ali perto: para o que fazia, vira para ver e comemora.
func festejar(id: String, para: Vector2) -> void:
	var v := vv.corpo(id)
	var d := para - v.lugar()
	var antes := v.giro
	var faz: StringName = v.fila[0].faz if not v.fila.is_empty() else &"ficar"
	v.gesto(&"comemorar", 3)
	if not v.sentado and v.fazendo() != &"trabalhar" and faz in [&"ficar", &"ir", &"virar", &"clipe"]:
		v.fila.push_front({faz = &"virar", giro = atan2(d.x, d.y)})
		if faz == &"ficar":
			v.fila.insert(2, {faz = &"virar", giro = antes})
	vv.sei[id].parte_em = maxi(vv.sei[id].parte_em, vv.batidas() + 50)     # a rotina espera ele acabar
	vv.balao(id, &"brilho", 30)


## A casa ficou pronta: comemora, corre ate la e festeja na porta.
func correr_para_casa(id: String) -> void:
	var v := vv.corpo(id)
	var s := vv.sei[id]
	soltar_lugar(id)
	var r: Array[Dictionary] = [{faz = &"clipe", nome = &"comemorar"}, {faz = &"chamar", f = func() -> void: v.pressa = true; v.segurar(vv.malha("Malinha"), &"mala")}]
	r.append_array(_ir(id, _calcada(id, _da_ficha(id, "porta").x, 2.0)))
	r.append({faz = &"virar", giro = 0.0})
	r.append({faz = &"chamar", f = func() -> void: v.pressa = false; v.segurar(null); vv.soltar("Coracao", id, 7); vv.confete(id); vv.balao(id, &"coracao", 50)})
	r.append({faz = &"clipe", nome = &"comemorar", vezes = 3})
	r.append({faz = &"ficar", nome = &"parado", poses = 40})
	vv.balao(id, &"exclama", 20)
	s.fim = _onde_acaba(r, v.lugar())
	s.chave = ""
	s.parte_em = vv.batidas() + 420
	v.mandar(r)


# ------------------------------------------------------------------ festa
## Em que tempo da musica estamos.
func tempo_da_musica() -> float:
	var t: AudioStreamPlayer = Som._musica[0]
	var andar: float = ANDAR_DA_MUSICA.get(Som._qual.musica, 100.0)
	return (t.get_playback_position() if t.playing else vv.batidas() / 12.0) * andar / 60.0


## Uma danca inteira a cada dois tempos.
func _fase(atraso: float) -> float:
	return fposmod(tempo_da_musica() * 0.5 + atraso, 1.0)


func _palma() -> float:
	return fposmod(tempo_da_musica(), 1.0)


## Todos em volta da mesa. Metade danca, metade bate palma, e trocam a cada oito tempos.
func _na_festa(id: String, o: Dictionary, sorte: RandomNumberGenerator) -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	var v := vv.corpo(id)
	var lugar := mundo.vila.presentes().find(id)
	if vv.sei[id].vez == 0:
		var a := _cadeira_da_mesa(id) if o.fazendo == &"comer" else {}
		if not a.is_empty():
			_ocupa[a.nome] = id
			r = _ate_assento(id, a)
		else:
			var c := praca()
			var p := Vector2.INF
			var roda := maxi(mundo.vila.presentes().size(), 12)     # a roda abre um lugar para cada um
			for k in roda:
				var ang := (lugar * 5 + k) % roda * TAU / roda + 0.26
				var x := c + Vector2(cos(ang) * 2.95, sin(ang) * 2.6)
				var bom := vv.caminhos.livre(x, 0.26) and not _perto_de_sentado(id, x, 0.2)
				for outro in _reserva:
					bom = bom and (outro == id or _reserva[outro].distance_to(x) > 0.95)
				if bom:
					p = x
					break
			_reserva[id] = p if p != Vector2.INF else _vaga(id, c, 2.6, 4.2, sorte)
			r = _ir(id, _reserva[id])
	if _ocupa.values().has(id):
		if vv.sei[id].vez % 2 == 0:
			r.append({faz = &"ficar", nome = &"sentar", cima = &"comer", poses = 60})
		else:
			r.append({faz = &"ficar", nome = &"sentar", cima = &"palma", fase_cima = _palma, poses = 60})
		return r
	var vira: Vector2 = praca() - _reserva[id]
	var danca := id == "sapo" or (int(tempo_da_musica() / 8.0) + lugar) % 2 == 0
	r.append({faz = &"virar", giro = atan2(vira.x, vira.y) if vv.sei[id].vez % 3 == 1 else clampf(atan2(vira.x, absf(vira.y)), -0.7, 0.7)})
	if sorte.randf() < 0.3 or id == "sapo":
		r.append(_balao(id, &"nota", 40))
	var falta := ceili((8.0 - fposmod(tempo_da_musica(), 8.0)) * 60.0 / ANDAR_DA_MUSICA.get(Som._qual.musica, 100.0) * 12.0)
	if danca:
		r.append({faz = &"ficar", nome = &"dancar", fase = _fase.bind(0.5 * (lugar % 2)), poses = maxi(falta, 24)})
	else:
		r.append({faz = &"ficar", nome = &"parado", cima = &"palma", fase_cima = _palma, poses = maxi(falta, 24)})
	return r


# ------------------------------------------------------------------ conversa
## Chega para o lado da pessoa, onde ela nao o esconde da camera, e fica meio de frente para as duas.
func conversar(id: String, onde: Vector2) -> void:
	var v := vv.corpo(id)
	var s := vv.sei[id]
	var cai := v.pouso()                        # pego no meio de um pulo, conta de onde ele vai cair
	var de: Vector2 = cai[0]
	var no_ar: bool = de != v.lugar()
	var senta: bool = v.sentado or (no_ar and cai[1] > 0.05)
	var p := de
	var d := p - onde
	var da_janela: bool = s.janela               # quem joga tamparia a janela: ele pula para fora e fica do lado
	var fica: bool = v.sentado and not no_ar and cos(v.giro) > 0.25 and (absf(d.x) > 0.7 or d.y > 0.1)
	var r: Array[Dictionary] = []
	var com_mala := id == mundo.vila.esperando and v.segurando()
	if v.carrega or v.segurando():
		pegar(id, "")
	if not fica:
		if absf(d.x) < 0.65 + v.raio() or d.y > 0.35 or d.y < -0.5 or senta or da_janela or vv.vista.tampado(p) or _atras_de_alguem(id, p):
			var menor := INF
			for folga: float in [0.24, 0.04]:       # se nao couber em lugar nenhum, encosta no arbusto
				if menor < INF:
					break
				for x: Vector2 in AO_LADO:          # a esquerda da pessoa fica bem em cima do balao da fala
					var c := onde + x + Vector2(signf(x.x) * v.raio(), 0)
					var n := c.distance_to(de) + (0.0 if x.x < 0.0 else 0.35) + (0.9 if x.y < -0.4 else 0.0) + (4.0 if vv.vista.tampado(c) else 0.0)
					for outro in vv.todos():
						if outro != id and not vv.sei[outro].dentro and vv.corpo(outro).lugar().distance_to(c + Vector2(0, 0.2)) < 0.8:
							n += 0.4 if _pode_sair(outro) else 1.0 if vv.corpo(outro).lugar().distance_to(c) > (v.raio() + vv.corpo(outro).raio()) * 0.8 else 4.0
					if _atras_de_alguem(id, c):
						n += 3.0
					if _cruza(de, c, onde):
						n += 1.4                    # dar a volta na pessoa demora
					if n < menor and (vv.caminhos.livre(c, folga) or (_no_lote(id, c) and not _cenario.dentro(c, folga * 0.66))):
						menor = n
						p = c
			if da_janela and menor == INF:
				p = vv.caminhos.perto_de(v.lugar() + v.frente() * 1.3, 0.26)
		if da_janela and p != Vector2.INF:
			s.janela = false
			r.append({faz = &"pular", p = p, giro = 0.0, alto = 0.0, por_cima = -0.04 - 0.12 * p.distance_to(v.lugar()), ar = 5})   # rente, por baixo do toldo
		elif senta:
			r.append({faz = &"pular", p = p, giro = 0.0, alto = 0.0})
			r.append({faz = &"chamar", f = _largar_toco.bind(id)})
		elif p.distance_to(de) > 0.15:
			r.append({faz = &"virar", giro = atan2(p.x - de.x, p.y - de.y)})    # vira antes, para chegar no ponto certo
			r.append({faz = &"ir", pontos = _em_volta(de, p, onde)})
		var olha := onde - p
		r.append({faz = &"virar", giro = clampf(atan2(olha.x, olha.y + 0.6), -0.6, 0.6)})
		r.append({faz = &"chamar", f = _acertar.bind(id)})     # por ultimo: ao virar, ele roda em cima de um pe
	r.append({faz = &"ficar", nome = &"sentar" if fica and v.sentado else &"parado"})
	s.fim = p
	if com_mala:                                # abordada no caminho: a malinha espera no chao
		_largar_mala(id, p, 1.0 if p.x > onde.x else -1.0)
	s.gestos.clear()
	v.pressa = true
	v.mandar(r)
	_pedir_licenca(id, p, onde)
	vv.balao(id, &"exclama" if mundo.vila.esperando == id else &"brilho", 12)



static func _cruza(de: Vector2, p: Vector2, pessoa: Vector2) -> bool:
	return Geometry2D.get_closest_point_to_segment(pessoa, de, p).distance_to(pessoa) < 0.6


## Trocar de lado e dar a volta na pessoa, por tras se der.
func _em_volta(de: Vector2, p: Vector2, pessoa: Vector2) -> PackedVector2Array:
	var r := PackedVector2Array([p])
	if _cruza(de, p, pessoa):
		for lado: float in [-1.0, 1.0]:
			var c := pessoa + Vector2(0, lado * 0.95)
			if vv.caminhos.livre(c, 0.16):
				r.insert(0, c + Vector2(signf(p.x - de.x) * 0.5, 0))
				r.insert(0, c - Vector2(signf(p.x - de.x) * 0.5, 0))
				break
	return r


## Quem esta de pe na rua, sem pulo nem festa, pode dar um passo para o lado.
func _pode_sair(id: String) -> bool:
	var v := vv.corpo(id)
	var s := vv.sei[id]
	return not (s.dentro or s.janela or s.festa or s.conversa or v.sentado or v.dorme or v.chao > 0.05 or v.pouso()[0] != v.lugar() or mundo.vila.esperando == id)


## Quem ficou entre os dois e a camera da licenca: sai para o lado e fica olhando a conversa.
func _pedir_licenca(id: String, p: Vector2, pessoa: Vector2, so_parado := false) -> void:
	var meio := (p + pessoa) * 0.5
	var ocupados: Array[Vector2] = [p, pessoa]
	for outro in vv.todos():
		if outro != id and not vv.sei[outro].dentro:
			ocupados.append(vv.corpo(outro).lugar())
	for outro in vv.todos():
		if outro == id or not _pode_sair(outro) or so_parado and not _chegou(vv.corpo(outro)):
			continue
		var v := vv.corpo(outro)
		var esta := v.lugar()
		if not [p, pessoa].any(func(q: Vector2) -> bool: return absf(esta.x - q.x) < 0.85 and esta.y > q.y - 0.55 and esta.y < q.y + 1.9):
			continue
		var melhor := Vector2.INF
		var menor := INF
		for x: Vector2 in LICENCA:
			var c := meio + x
			var n := c.distance_to(esta) + (1.5 if _cruza(esta, c, pessoa) or _cruza(esta, c, p) else 0.0)
			if n < menor and vv.caminhos.livre(c, 0.24) and not ocupados.any(func(q: Vector2) -> bool: return q != esta and q.distance_to(c) < 0.75):
				menor = n
				melhor = c
		if melhor == Vector2.INF:
			continue
		ocupados.append(melhor)
		var vai: Array[Dictionary] = [{faz = &"virar", giro = atan2(melhor.x - esta.x, melhor.y - esta.y)}, {faz = &"ir", pontos = _em_volta(esta, melhor, pessoa)}]
		vai.append({faz = &"virar", giro = atan2(meio.x - melhor.x, meio.y - melhor.y)})
		vai.append({faz = &"ficar", nome = &"parado"})
		v.mandar(vai)
		v.pressa = true                         # ate a rotina chamar de novo
		vv.sei[outro].parte_em = maxi(vv.sei[outro].parte_em, vv.batidas() + 90)


## Parou um pouco fora do lugar: um pulinho, e a camera acha ele onde combinaram.
func _acertar(id: String) -> void:
	var v := vv.corpo(id)
	if v.lugar().distance_to(vv.sei[id].fim) > 0.1:
		v.fila.insert(1, {faz = &"pular", p = vv.sei[id].fim, giro = v.giro, alto = 0.0, miudo = true, ar = 2})


## Alguem que nao pode sair entre este ponto e a camera: a conversa ficaria com a cabeca do outro no lugar do rosto.
func _atras_de_alguem(id: String, p: Vector2) -> bool:
	for outro in vv.todos():
		if outro != id and not vv.sei[outro].dentro and not _pode_sair(outro):
			var f := vv.corpo(outro).lugar() - p
			if absf(f.x) < 0.6 and f.y > 0.15 and f.y < 1.7:
				return true
	return false


## Conversando, olha quase sempre para quem joga, e de vez em quando para a pessoa ao lado.
func olhar_na_conversa(id: String, n: int) -> void:
	var v := vv.corpo(id)
	if n % 70 < 14:
		v.olhar(vv.heroi, 1.2)
	else:
		v.olhar(v.lugar() + Vector2(0.4, 6.0), 2.6)
	var s := vv.sei[id]
	if vv.batidas() % 24 == 0:                  # passar na frente pode, parar ali nao
		_pedir_licenca(id, s.fim, vv.heroi, true)
	if not s.gestos.is_empty() and _chegou(v) and not v.em_gesto():
		_um_gesto(id, s.gestos.pop_front())


## Ja esta parado ao lado da pessoa? Ate la, os gestos esperam.
static func _chegou(v: Vizinho) -> bool:
	return v.fila.is_empty() or v.fila[0].faz == &"ficar"


func olhar_a_toa(id: String, n: int) -> void:
	var v := vv.corpo(id)
	var s := vv.sei[id]
	if s.com != "" and vv.tem(s.com) and vv.corpo(s.com).lugar().distance_to(v.lugar()) < 2.2:
		v.olhar(vv.corpo(s.com).lugar(), vv.corpo(s.com).altura() * 0.75)
	elif v.andando() or v.fazendo() == &"trabalhar":
		v.olhar(Vector2.INF)
	elif not v.fila.is_empty() and v.fila[0].faz == &"ficar" and v.fazendo() == &"parado" and (n / 30 + absi(hash(id))) % 3 == 0:
		var a := (absi(hash([id, n / 30])) % 200 - 100) * 0.009 + v.giro
		v.olhar(v.lugar() + Vector2(sin(a), cos(a)) * 4.0, 1.0)


# ------------------------------------------------------------------ reacoes
func reagir(id: String, gesto: StringName, item: String) -> void:
	var s := vv.sei[id]
	const REACAO: Array[StringName] = [&"presente", &"ama", &"gosta", &"normal", &"nao_curte", &"pedido", &"subiu"]
	var reagindo: bool = s.gestos.any(func(g: Array) -> bool: return g[0] in REACAO)
	if gesto == &"presente" and item == "" and (reagindo or vv.corpo(id).segurando()):
		return                                  # a frase dele tambem pede o gesto: ja esta com o presente na mao
	if gesto == &"presente":
		s.gestos.clear()
		s.gestos.append([&"presente", item])
		if s.pendente != &"":
			s.gestos.append([s.pendente, ""])
			s.pendente = &""
	elif gesto in REACAO:
		s.gestos.append([gesto, ""])
	elif gesto == &"comemorar" and s.subiu:
		s.subiu = false
		s.gestos.clear()
		s.gestos.append([&"subiu", ""])
	elif reagindo:
		return                                  # a reacao ao presente ja diz tudo
	elif vv.corpo(id).em_gesto() and vv.corpo(id).fazendo() == &"presente":
		s.gestos.assign([[gesto, item]])
		return
	else:
		s.gestos.assign([[gesto, item]])
	if s.conversa and not _chegou(vv.corpo(id)) and not vv.corpo(id).em_gesto():
		return
	if not s.conversa or not vv.corpo(id).em_gesto() or gesto == &"subiu":
		_um_gesto(id, s.gestos.pop_front())


## Cada reacao tem um jeito: quem ama pula duas vezes, quem gosta comemora, quem tanto faz agradece com a cabeca,
## quem nao gostou disfarca. Subir de nivel e o maior de todos.
func _um_gesto(id: String, g: Array) -> void:
	var v := vv.corpo(id)
	v.segurar(null)
	if vv.sei[id].conversa and g[0] in [&"subiu", &"ama", &"gosta", &"comemorar"]:
		vv.dar_espaco(true)
	match g[0]:
		&"presente":
			if g[1] != "":
				v.segurar(vv.malha_do_item(g[1]))
			v.gesto(&"presente")
		&"ama":
			v.gesto(&"comemorar", 2)
			vv.balao(id, &"coracao", 60)
			vv.soltar("Coracao", id, 8, 1.1)
		&"gosta":
			v.gesto(&"comemorar")
			vv.balao(id, &"coracao", 36)
			vv.soltar("Coracao", id, 3, 0.8)
		&"normal":
			v.responder(&"sim")
			v.gesto(&"conversar")
			vv.balao(id, &"brilho", 26)
		&"nao_curte":
			v.responder(&"nao")
			v.gesto(&"assustar")
			vv.balao(id, &"gota", 40)
		&"pedido":
			v.gesto(&"dancar", 2)
			vv.balao(id, &"brilho", 50)
			vv.soltar("Coracao", id, 4, 0.9)
		&"subiu":
			v.rodopiar()
			vv.balao(id, &"coracao", 90)
			vv.soltar("Coracao", id, 14, 1.4)
			vv.confete(id)
			for outro in vv.todos():              # quem esta por perto festeja junto
				if outro != id and not vv.sei[outro].dentro and vv.corpo(outro).lugar().distance_to(v.lugar()) < 7.0:
					vv.corpo(outro).gesto(&"palma", 4)
		_:
			if g[1] != "":
				v.segurar(vv.malha_do_item(g[1]))
			v.gesto(g[0])
			if g[0] == &"assustar":
				vv.balao(id, &"gota", 24)
			elif g[0] == &"dancar":
				vv.balao(id, &"nota", 40)


# ------------------------------------------------------------------ pecas soltas
## O toquinho de cada um na mesa, a malinha ao pe de quem espera e a seta discreta em cima dele.
func desenhar(l: Lotes, n: int) -> void:
	for id in _tocos:
		l.por("Toquinho", Transform3D(Basis(Vector3.UP, absi(hash(id)) % 6).scaled(Vector3.ONE * vv.corpo(id).tamanho), Vector3(_tocos[id].x, 0, _tocos[id].y)))
	var id := mundo.vila.esperando
	if id == "" or not vv.tem(id) or vv.sei[id].dentro or vv.corpo(id).pressa:
		return
	var v := vv.corpo(id)
	if _mala != Vector2.INF:
		l.por("Malinha", Transform3D(Basis(Vector3.UP, -0.3), Vector3(_mala.x, 0, _mala.y)))
	if vv.sei[id].balao == &"" and not vv.sei[id].conversa:
		l.por("Seta", Transform3D(Basis.from_scale(Vector3.ONE * 0.62), v.topo() + Vector3(0, 0.34 + (0.08 if n / 4 % 2 == 0 else 0.0), 0)))
