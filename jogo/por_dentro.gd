class_name PorDentro
extends Node3D
## Dentro da casa: o quarto, os moveis, a cama e o guarda-roupa. O jogo segue o mesmo, so muda o lugar.
## O quarto fica no mesmo mundo, com a porta dele em cima da porta de fora: entrar nao muda a pessoa de lugar.
## Enquanto esta aberto, o que e de fora fica escondido, parado e surdo para o `Compasso`.
##
## entrar(heroi) · sair()     a porta. `sair` e na hora quando a noite de ataque comeca
## perto(lugar, frente)       dormir, vestir, sair ou arrumar. `mirar` diz tambem de que movel se trata
## usar()                     mexe no movel que esta na mira. Tocar no movel, na tela, faz o mesmo
## arrumar()                  abre a tela de mexer nos moveis (`painel`)
## visitas(ids)               estes vizinhos estao em casa com a pessoa, sentados onde houver lugar
## musica()                   o que toca aqui dentro: o radio manda

signal saiu

const PERTO := 0.95                             ## metros ate o movel
const TAMANHO := 0.86                           ## da pessoa aqui dentro: la fora ela e grande, perto de cama e cadeira
const DEDO := 90.0                              ## pontos da tela em volta do movel que contam como tocar nele
const ARRASTO := 18.0
## O que o radio toca, uma depois da outra. Vazio = desligado
const ESTACOES: Array[Array] = [["festa_luau", "Moda da beira do rio"], ["festa_junina", "Forró do Sapo"], ["feira", "Chorinho de sábado"], ["festa_flores", "Valsa das flores"], ["noite", "Para ouvir a chuva"], ["", ""]]
## movel -> {nome no botao, icone, gesto, mao, som, frases}. O que nao esta aqui so se olha
const USOS := {
	"cadeira": {nome = "Sentar", icone = "sentar"}, "sofa": {nome = "Sentar", icone = "sentar"},
	"radio": {nome = "Música", icone = "musica", gesto = &"colher", som = "toque"},
	"mesa_jantar": {nome = "Lanchar", icone = "broa", gesto = &"comer", mao = "Item_pao", som = "mesa", frases = ["Broa com café. Agora vai.", "Comer em casa tem outro gosto.", "Sobrou farelo. Do bom."]},
	"geladeira": {nome = "Beliscar", icone = "queijo", gesto = &"comer", mao = "Item_queijo", som = "abrir", frases = ["Só um pedacinho.", "A luz da geladeira continua acendendo.", "O pinguim viu tudo."]},
	"fogao_lenha": {nome = "Passar café", icone = "fogao_lenha", gesto = &"conversar", som = "forno_laco", frases = ["Cheirinho de café pela casa inteira.", "O fogo está bom. Deixa quieto."]},
	"relogio_cuco": {nome = "Ver a hora", icone = "relogio_cuco", gesto = &"acenar", som = "passarinho"},
	"aquario": {nome = "Dar comida", icone = "aquario", gesto = &"plantar", som = "colher", frases = ["Ele veio até o vidro.", "Comeu tudo e fingiu que não.", "O peixe deu uma volta de alegria."]},
	"bau": {nome = "Abrir", icone = "bau", gesto = &"carinho", som = "porta"},
	"estante": {nome = "Olhar", icone = "estante", gesto = &"acenar", som = "escolher"},
	"luminaria": {nome = "Luz", icone = "luminaria", gesto = &"acenar", som = "toque"},
	"planta_sala": {nome = "Regar", icone = "regador", gesto = &"regar", mao = "Regador", som = "regar", frases = ["Essa sobrevive a tudo mesmo.", "Uma folha nova. Ou é a mesma?"]},
	"quadro_vaca": {nome = "Olhar", icone = "vaca", gesto = &"acenar", som = "voz_vaca_ri", frases = ["A Mimosa posou a tarde toda. O retrato levou um minuto.", "Ela está pensando em alguma coisa. Dá para ver."]},
	"quadro_fazenda": {nome = "Olhar", icone = "quadro_fazenda", gesto = &"acenar", som = "escolher", frases = ["Dá para ver a roça inteira daqui.", "Pintaram até o cata-vento. Pequenininho."]},
}
const NA_CASA := {&"dormir": ["cama", "Dormir"], &"vestir": ["guarda_roupa", "Vestir"], &"sair": ["sair", "Sair"], &"arrumar": ["arrumar", "Arrumar"]}

var mundo: Mundo
var ambiente: Ambiente
var aberto := false
var quarto: MovelQuarto                         ## este e os de baixo nascem quando alguem entra pela primeira vez
var pecas: MovelPecas
var chao: MovelChao
var previa: MovelPrevia                         ## os quadrados e a peca na mao, so ao arrumar
var painel: MovelPainel                         ## a tela de arrumar. A principal guarda em `telas`
var estacao := ESTACOES.size() - 1              ## do radio
var _efeitos: Efeitos
var _jogo: Node                                 ## a principal: de la vem o heroi, os controles e as telas
var _heroi: Personagem
var _cortina: MovelCortina
var _colchonete: MeshInstance3D
var _cabideiro: MeshInstance3D
var _fora: Array[Node3D] = []                   ## o que escondi ao entrar
var _surdos: Array[Callable] = []               ## quem ouvia o Compasso la fora
var _parados: Array[Node] = []
var _era := {}                                  ## como o personagem estava la fora
var _alvo := {}                                 ## o movel ao alcance: {id, q, ...}
var _gente: Array[MovelVisita] = []
var _quem_visita: Array[String] = []
var _toque := Vector2.INF
var _calma := CriarCalma.new()
var _falou := {}
var _deitado := false
var _barra: Control                             ## a barra de sementes: aqui dentro nao se planta


func montar(de: Mundo, amb: Ambiente, efeitos: Efeitos, jogo: Node = null) -> void:
	mundo = de
	ambiente = amb
	_efeitos = efeitos
	_jogo = jogo
	add_child(_calma)
	painel = MovelPainel.new()
	mundo.casa.mudou.connect(func() -> void:
		if visible:
			_refazer()
		_guardar())
	mundo.fato.connect(func(nome: StringName, _d: Dictionary) -> void:
		if nome == &"dormiu" and visible:
			_acordar.call_deferred())
	if jogo != null:
		jogo.heroi.usar(mundo.aparencia)
		mundo.aparencia.mudou.connect(_guardar)
		jogo.telas[&"arrumar"] = painel
	painel.casa_de(self)
	hide()


## Mudou a casa ou a roupa: a principal grava daqui a pouco.
func _guardar() -> void:
	if _jogo != null and _jogo._gravar_em < 0.0:
		_jogo._gravar_em = _jogo.ESPERA


## O quarto so existe depois da primeira vez que alguem entra. A partir dai fica pronto, escondido.
func _fazer_quarto() -> void:
	if quarto != null:
		return
	quarto = MovelQuarto.new()
	pecas = MovelPecas.new()
	chao = MovelChao.new()
	previa = MovelPrevia.new()
	_cortina = MovelCortina.new()
	_colchonete = MeshInstance3D.new()
	_cabideiro = MeshInstance3D.new()
	pecas.montar(mundo)
	var porta: Vector2 = _jogo._lugar_porta if _jogo != null else _heroi.lugar()
	position = Vector3(porta.x - MovelQuarto.PORTA.x, 0, porta.y - MovelQuarto.PORTA.y)
	add_child(quarto)
	quarto.montar()
	add_child(pecas)
	chao.casa = mundo.casa
	chao.origem = Vector2(position.x, position.z)
	add_child(chao)
	for x: Array in [[_colchonete, "Colchonete"], [_cabideiro, "Cabideiro"]]:
		(x[0] as MeshInstance3D).mesh = MovelPecas.minha(x[1])
		(x[0] as MeshInstance3D).material_override = Materiais.fresca()
		add_child(x[0])
	add_child(previa)
	previa.montar()
	add_child(_cortina)


## O personagem passa pela porta para dentro.
func entrar(heroi: Personagem) -> void:
	if aberto or passando():
		return
	_calma.comecar()
	_heroi = heroi
	_fazer_quarto()
	Som.tocar("porta")
	var porta := chao.origem + MovelQuarto.PORTA
	heroi.passear(porta + Vector2(0, -0.45))
	_ouvir(true)
	_cortina.passar(func() -> Vector2: return _na_tela(ambiente.camera, heroi), func() -> void:
		if not _pode():                         # anoiteceu com ataque, ou abriu uma tela, no meio do passo
			heroi.levar(porta)
			return
		_abrir()
		heroi.levar(porta)
		quarto.seguir(_no_quarto(heroi.position), -1.0)
		heroi.passear(chao.livre(porta + Vector2(0, 0.75))))


func sair() -> void:
	if not visible:
		aberto = false
		saiu.emit()
		return
	if mundo.ataque != null or _heroi == null or passando():
		_cortina.parar()
		_fechar()
		return
	_calma.comecar()                            # do lado de fora, o mesmo botao e o Dormir
	Som.tocar("porta")
	_heroi.passear(chao.origem + MovelQuarto.PORTA + Vector2(0, -0.35))
	_cortina.passar(func() -> Vector2: return _na_tela(quarto.camera, _heroi), _fechar)


func passando() -> bool:
	return _cortina != null and _cortina.visible


func _pode() -> bool:
	return mundo.ataque == null and (_jogo == null or (not _jogo._com_painel() and not _jogo._dormindo))


static func _na_tela(cam: Camera3D, quem: Node3D) -> Vector2:
	return cam.unproject_position(quem.global_position + Vector3(0, 0.8, 0))


func _abrir() -> void:
	aberto = true
	show()
	_esconder_fora()
	_era = {cenario = _heroi.cenario, altura = _heroi.altura, mao = _heroi._segurando}
	_heroi.cenario = chao
	_heroi.altura = Callable()
	_heroi.encolher(TAMANHO)
	_heroi.segurar("")                          # a enxada fica na porta
	_refazer(true)
	quarto.sol.shadow_enabled = ambiente.sol.shadow_enabled
	quarto.lentes.dof_blur_far_enabled = ambiente.lentes.dof_blur_far_enabled
	quarto.lentes.dof_blur_near_enabled = ambiente.lentes.dof_blur_near_enabled
	quarto._noite = -1.0
	_ver_a_hora()
	quarto.camera.make_current()
	visitas(_quem_visita)


func _fechar() -> void:
	if not passando():                          # a cortina ainda precisa abrir: ela solta o Compasso quando acabar
		_ouvir(false)
	_alvo = {}
	_deitado = false
	if painel.visible:
		painel.largar()
	if _heroi != null and not _era.is_empty():
		_heroi.cenario = _era.cenario
		_heroi.altura = _era.altura
		_heroi.segurar(_era.mao)
		_heroi.levantar()
	if _heroi != null:
		_heroi.encolher(1.0)
	_era = {}
	_mostrar_fora()
	ambiente.camera.make_current()
	Materiais.acender(ambiente.noite)
	aberto = false
	hide()
	saiu.emit()


# ------------------------------------------------------------------ o que e de fora
func _esconder_fora() -> void:
	_fora.clear()
	_surdos.clear()
	_parados.clear()
	if _jogo == null:
		return
	for no in _jogo.get_children():
		if not no is Node3D or no in [self, _heroi, _efeitos]:
			continue
		if (no as Node3D).visible:
			_fora.append(no)
			(no as Node3D).hide()
		if no.process_mode != Node.PROCESS_MODE_DISABLED and no not in [_jogo.assistir, _jogo.construir]:
			_parados.append(no)
			no.process_mode = Node.PROCESS_MODE_DISABLED
	for x: Dictionary in Compasso.bateu.get_connections():
		var de := (x.callable as Callable).get_object() as Node
		if de != null and de != _efeitos and _fora.any(func(no: Node3D) -> bool: return no == de or no.is_ancestor_of(de)):
			_surdos.append(x.callable)
	for c in _surdos:
		Compasso.bateu.disconnect(c)
	var hud: Hud = _jogo.hud
	hud.quis_construir.disconnect(_jogo._abrir_construir)
	hud.quis_construir.connect(arrumar)
	_barra = hud._rola


func _mostrar_fora() -> void:
	for no in _fora:
		if is_instance_valid(no):
			no.show()
	for no in _parados:
		if is_instance_valid(no):
			no.process_mode = Node.PROCESS_MODE_INHERIT
	for c in _surdos:
		if c.is_valid() and not Compasso.bateu.is_connected(c):
			Compasso.bateu.connect(c)
	_fora.clear()
	_parados.clear()
	_surdos.clear()
	if _jogo == null:
		return
	var hud: Hud = _jogo.hud
	if hud.quis_construir.is_connected(arrumar):
		hud.quis_construir.disconnect(arrumar)
		hud.quis_construir.connect(_jogo._abrir_construir)
	if _barra != null:
		_barra.show()


func _ouvir(sim: bool) -> void:
	if sim and not Compasso.bateu.is_connected(_bateu):
		Compasso.bateu.connect(_bateu)
	elif not sim and Compasso.bateu.is_connected(_bateu):
		Compasso.bateu.disconnect(_bateu)


# ------------------------------------------------------------------ moveis
## Um dado da casa que a regra pode ainda nao ter (papel, piso e cor da parede).
func escolhido(campo: StringName, padrao: int) -> int:
	var v: Variant = mundo.casa.get(campo)
	return v if v is int else padrao


func _refazer(sem_pulo := false) -> void:
	pecas.lembrancas = lembrancas()
	pecas.refazer(sem_pulo)
	quarto.vestir(escolhido(&"papel", 0), escolhido(&"cor", -1), escolhido(&"piso", 0))
	_iluminar()
	# sem cama nem guarda-roupa, a casa tem o que fazer as vezes deles
	chao.cama_no_chao = Casa.NADA
	if _tem("cama").is_empty():
		for q: Vector2i in [Vector2i(0, 1), Vector2i(0, 2), Vector2i(7, 1), Vector2i(7, 3), Vector2i(0, 4), Vector2i(4, 1)]:
			if mundo.casa.pisa(q) and mundo.casa._em(mundo.casa.tapetes, q).is_empty():
				chao.cama_no_chao = q
				break
	_colchonete.visible = chao.cama_no_chao != Casa.NADA
	var c := MovelPecas.meio(chao.cama_no_chao)
	_colchonete.position = Vector3(c.x, 0.018, c.y)
	_cabideiro.visible = _tem("guarda_roupa").is_empty() and mundo.casa._em(mundo.casa.paredes, Vector2i(7, 0)).is_empty()
	var w := MovelPecas.meio(Vector2i(7, 0))
	_cabideiro.position = Vector3(w.x, 0, w.y)
	for g in _gente:
		if g.sentado_em != Casa.NADA and mundo.casa.em(g.sentado_em).is_empty():
			visitas(_quem_visita)
			break


func _iluminar() -> void:
	quarto.iluminar(pecas.lampadas())


func _tem(id: String) -> Dictionary:
	for m: Dictionary in mundo.casa.moveis.values():
		if m.id == id:
			return m
	return {}


## O que mora na estante: o trofeu do Grandao, os premios de festa e o presente de quem ja e de casa.
func lembrancas() -> Array[String]:
	var r: Array[String] = []
	var tem := func(id: String) -> bool: return mundo.economia.pecas.get(id, 0) > 0 or not mundo.obras.todas(id).is_empty()
	if tem.call("trofeu_grandao"):
		r.append(Acervo.peca_de("trofeu_grandao"))
	for f: Dictionary in Ajustes.calendario().festas:
		if mundo.vila.album.festas.has(f.id):
			r.append(Acervo.peca_de(f.premio.construcao))
	var itens := mundo.ajustes.itens()
	for m in mundo.ajustes.moradores:
		if mundo.vila.nivel(m.id) >= 3 and itens.has(m.produz) and r.size() < 27:
			var peca: String = itens[m.produz].peca
			if Acervo.tem(peca) and not r.has(peca):
				r.append(peca)
	return r


# ------------------------------------------------------------------ quem visita
## Encaixe da vila: quem esta em casa agora. Senta onde houver lugar; sem lugar, fica em pe perto da mesa.
func visitas(ids: Array) -> void:
	_quem_visita.assign(ids)
	for g in _gente:
		g.queue_free()
	_gente.clear()
	if not visible:
		return
	var lugares: Array[Dictionary] = []
	for m: Dictionary in mundo.casa.moveis.values():
		if m.id in ["sofa", "cadeira"]:
			lugares.append(m)
	lugares.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.id > b.id)
	for i in ids.size():
		var g := MovelVisita.new()
		if not g.montar(ids[i]):
			g.free()
			continue
		add_child(g)
		_gente.append(g)
		if i < lugares.size():
			var x := assento(lugares[i])
			g.sentar(x.onde, x.giro, x.alto, lugares[i].q)
		else:
			g.ficar(_no_quarto_v(chao.vaga(chao.origem + Vector2(1.5 - i * 1.0, 0.5))))


## Onde e para que lado se senta neste movel, no espaco do quarto.
func assento(m: Dictionary) -> Dictionary:
	var giro := MovelPecas.girado(m.giro)
	var c := MovelPecas.meio(m.q)
	var x: Array = {"cadeira": [0.0, 0.02], "sofa": [0.0, 0.06]}.get(m.id, [0.0, 0.0])
	var p := Vector2(x[0], x[1]).rotated(-giro) + c
	return {onde = p, giro = giro, alto = {"cadeira": 0.12, "sofa": 0.1}.get(m.id, 0.0)}


# ------------------------------------------------------------------ o que da para fazer
## O que o botao grande faz aqui dentro: dormir, vestir, arrumar ou sair.
func perto(lugar: Vector2, frente: Vector2) -> StringName:
	var m := _procurar(lugar, frente)
	return m.acao if m.acao != &"usar" else &"arrumar"


## O mesmo, com o movel: {acao, q, icone, nome}. `usar` mexe no movel que esta na mira.
func mirar(lugar: Vector2, frente: Vector2) -> Dictionary:
	var m := _procurar(lugar, frente)
	m.q = Grade.NADA
	if m.acao == &"usar":
		var u: Dictionary = USOS[m.id]
		m.icone = u.icone
		m.nome = u.nome if m.id != "radio" or estacao == ESTACOES.size() - 1 else "Trocar"
	else:
		m.icone = NA_CASA[m.acao][0]
		m.nome = NA_CASA[m.acao][1]
	return m


func _procurar(lugar: Vector2, frente: Vector2) -> Dictionary:
	_alvo = {}
	if not visible or passando():
		return {acao = &"arrumar", id = ""}
	var l := lugar - chao.origem
	var melhor := {acao = &"arrumar", id = ""}
	var menor := INF
	for x: Array in _alcancaveis():
		var p: Vector2 = x[2]
		var d := l.distance_to(p)
		var olha := frente.dot((p - l).normalized())
		var folga := 0.25 if x[1] in ["cama", "sofa", ""] else 0.0 # movel grande se alcanca de mais longe
		if d > PERTO + folga or (olha < 0.25 and d > 0.7 + folga):
			continue
		var peso := d - olha * 0.35
		if peso < menor:
			menor = peso
			melhor = {acao = x[0], id = x[1]}
			_alvo = x[3]
	return melhor


## [acao, movel, onde esta no quarto, o movel da casa] de tudo que se usa.
func _alcancaveis() -> Array:
	var r := [[&"sair", "", MovelQuarto.PORTA + Vector2(0, -0.2), {}]]
	for m in mundo.casa.todos():
		var c := MovelPecas.meio(m.q)
		match m.id:
			"cama": r.append([&"dormir", "cama", c, m])
			"guarda_roupa": r.append([&"vestir", "guarda_roupa", c, m])
			_:
				if USOS.has(m.id):
					r.append([&"usar", m.id, c, m])
	if chao.cama_no_chao != Casa.NADA:
		r.append([&"dormir", "", MovelPecas.meio(chao.cama_no_chao), {}])
	if _cabideiro.visible:
		r.append([&"vestir", "", MovelPecas.meio(Vector2i(7, 0)) + Vector2(0, -0.1), {}])
	return r


func usar(m := _alvo) -> void:
	if m.is_empty() or _heroi == null or _heroi.ocupado() or passando():
		return
	var c := MovelPecas.meio(m.q) + chao.origem
	if m.id in ["cadeira", "sofa"]:
		var x := assento(m)
		_heroi.pousar(&"sentar", (x.onde as Vector2) + chao.origem, x.giro, x.alto)
		Som.tocar("movel", -4.0)
		pecas.usar(m)
		return
	var u: Dictionary = USOS.get(m.id, {})
	if u.is_empty():
		return
	_heroi.agir(u.get("gesto", &"acenar"), c, u.get("mao", ""), _mexeu.bind(m))


## A mao encostou no movel.
func _mexeu(m: Dictionary) -> void:
	if not visible:
		return
	var u: Dictionary = USOS[m.id]
	var c := MovelPecas.meio(m.q)
	var alto := Vector3(position.x + c.x, 1.0, position.z + c.y)
	pecas.usar(m)
	if u.som not in ["passarinho", "forno_laco"]:
		Som.tocar(u.som, -4.0)
	var frase := ""
	match m.id:
		"radio":
			estacao = (estacao + 1) % ESTACOES.size()
			pecas.tocando = ESTACOES[estacao][0] != ""
			Som.musica(musica(), 0.6)
			frase = "No rádio: %s." % ESTACOES[estacao][1] if pecas.tocando else "Rádio desligado."
		"luminaria":
			if pecas.apagadas.has(m.q):
				pecas.apagadas.erase(m.q)
			else:
				pecas.apagadas[m.q] = true
			_iluminar()
		"relogio_cuco":
			Som.tocar("cuco", -8.0)
			frase = _que_horas()
		"fogao_lenha":
			for i in 4:
				_efeitos.fumegar(alto + Vector3(randf_range(-0.12, 0.12), 0.15 + 0.1 * i, 0.1))
		"aquario":
			_efeitos.soltar("Gota", alto + Vector3(0, -0.1, 0), 4, 0.6)
		"planta_sala":
			_efeitos.jorrar(_heroi.position + Vector3(_heroi.frente().x * 0.5, 0.95, _heroi.frente().y * 0.5), alto + Vector3(0, -0.7, 0))
		"bau", "estante":
			frase = _saudade(m.id)
	if frase == "" and u.has("frases"):
		var k: int = _falou.get(m.id, randi() % (u.frases as Array).size())
		frase = u.frases[k % (u.frases as Array).size()]
		_falou[m.id] = k + 1
	if frase != "" and _jogo != null:
		_jogo.hud.recado(frase)


func _que_horas() -> String:
	var r := mundo.relogio
	if r.escuro() > 0.6:
		return "Cuco! Já é noite. Mais ou menos."
	return "Cuco! Falta %s para escurecer. Mais ou menos." % ("um tempão" if r.parte() < 0.35 else ("um bocado" if r.parte() < 0.65 else "pouco"))


## O que o bau e a estante contam: numeros da propria pessoa, e nunca os mesmos dois.
func _saudade(id: String) -> String:
	var v := mundo.vila
	var r: Array[String] = []
	if id == "estante":
		var n := lembrancas().size()
		r.append("Ainda cabe muita lembrança aqui." if n == 0 else ("Uma lembrança, e cabe mais." if n == 1 else "%d lembranças. Cada uma tem história." % n))
	else:
		r.append("Você chegou faz %d dias." % (mundo.relogio.dia - 1) if mundo.relogio.dia > 2 else "Um baú novinho. Vai enchendo com o tempo.")
		var gente := v.presentes().size()
		if gente > 1:
			r.append("Quando você chegou não morava ninguém. Agora são %d vizinhos." % gente)
		var receitas: int = (v.album.receitas as Dictionary).size()
		if receitas > 1:
			r.append("Um papel com %d receitas, todas com mancha de massa." % receitas)
	var k: int = _falou.get(id, 0)
	_falou[id] = k + 1
	return r[k % r.size()]


func musica() -> String:
	return ESTACOES[estacao][0] if ESTACOES[estacao][0] != "" else "dentro"


## Enquanto se arruma, a pessoa e as visitas saem da frente dos moveis.
func recolher(sim: bool) -> void:
	if _heroi != null:
		_heroi.visible = not sim
	for g in _gente:
		g.visible = not sim


func arrumar() -> void:
	if visible and not passando() and _jogo != null and not _jogo._com_painel() and not _jogo._dormindo and not _heroi.ocupado():
		_heroi.levantar()
		painel.pediu.emit(&"tela", {qual = &"arrumar"})


## Dormiu aqui dentro: acorda ao lado da cama, e nao na porta.
func _acordar() -> void:
	if not visible or _heroi == null:
		return
	var cama := _tem("cama")
	var q: Vector2i = cama.q if not cama.is_empty() else chao.cama_no_chao
	_heroi.levar(chao.vaga(chao.origem + MovelPecas.meio(q) + Vector2(0.3, 0.2)))
	quarto._noite = -1.0
	_ver_a_hora()
	quarto.seguir(_no_quarto(_heroi.position), -1.0)


func _deitar() -> void:
	var cama := _tem("cama")
	var q: Vector2i = cama.q if not cama.is_empty() else chao.cama_no_chao
	if q == Casa.NADA:
		return
	var giro := MovelPecas.girado(cama.get("giro", 0))
	_heroi.deitar(chao.origem + MovelPecas.meio(q) + Vector2(0, 0.40).rotated(-giro), 0.42 if not cama.is_empty() else 0.2, giro)


# ------------------------------------------------------------------ cada quadro
## A camera do quarto, no lugar de `ambiente.seguir`.
func seguir(quem: Vector3, delta: float) -> void:
	if not visible:
		return
	if _jogo != null and (_jogo.construir.aberto or _jogo.assistir.aberto):
		_cortina.parar()
		_fechar()
		return
	for no in _fora:                            # a principal reacende um ou outro ao fechar painel
		if no.visible:
			no.hide()
	if _barra != null and _barra.visible:
		_barra.hide()
	if _jogo != null and _jogo._dormindo != _deitado and not passando():
		_deitado = _jogo._dormindo
		if _deitado:
			_deitar()
	if painel.visible:
		quarto.olhar(painel.sobra(), delta, maxf(painel.area.global_position.x - 40.0, 0.0)) # a parede pode ficar embaixo do furo; o movel nao
	else:
		quarto.seguir(_no_quarto(quem), delta)
	_ver_a_hora()


## Depois da principal, porque e filho dela: aqui dentro a seta da roca e a dica nao valem.
func _process(_delta: float) -> void:
	if not visible or _jogo == null:
		return
	_efeitos.apontar(Vector2.ZERO, 0.0, false)
	var hud: Hud = _jogo.hud
	hud.apontar_fora(Vector2.ZERO, Vector2.ZERO, false)
	hud.apontar_barra("")
	if pecas.tocando and Som._qual.musica != "musica_" + musica():
		Som.musica(musica(), 0.6)


func _ver_a_hora() -> void:
	var r := mundo.relogio
	quarto.hora(r.parte(), r.escuro(), r.dia)
	Materiais.acender(maxf(r.escuro(), 0.25))


func _bateu(n: int) -> void:
	if _cortina.visible and not _cortina.mexer(n) and not visible:
		_ouvir(false)
	if visible:
		pecas.mexer(n)
		for g in _gente:
			g.mexer(n)


func _no_quarto(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z) - chao.origem


func _no_quarto_v(p: Vector2) -> Vector2:
	return p - chao.origem


# ------------------------------------------------------------------ o dedo no movel
func _unhandled_input(e: InputEvent) -> void:
	if not visible or not e is InputEventScreenTouch:
		return
	if e.pressed:
		_toque = e.position
		return
	if _toque == Vector2.INF or e.canceled or e.position.distance_to(_toque) > ARRASTO:
		_toque = Vector2.INF
		return
	_toque = Vector2.INF
	if _jogo != null and (_jogo._com_painel() or _jogo._dormindo):
		return
	var m := movel_em(e.position)
	if not m.is_empty() and USOS.has(m.id):
		_heroi.levantar()
		usar(m)


## O movel embaixo de um ponto da tela, ou vazio. Com `tapete`, o que esta no chao tambem conta.
func movel_em(tela: Vector2, tapete := false) -> Dictionary:
	var melhor := {}
	var perto_de := DEDO
	for m in mundo.casa.todos():
		var c := MovelPecas.meio(m.q)
		var no := pecas.no_de(m)
		var x := mundo.ajustes.construcao(m.id)
		if no == null or (x.plano and (not tapete or not mundo.casa._em(mundo.casa.moveis, m.q).is_empty())):
			continue
		var alto := 1.28 if x.parede else (0.0 if x.plano else 0.45)
		var d := quarto.na_tela(Vector3(c.x, alto, c.y - (0.45 if x.parede else 0.0))).distance_to(tela)
		if d < perto_de:
			perto_de = d
			melhor = m
	return melhor
