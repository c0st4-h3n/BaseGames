extends Node3D
## Um dia na fazenda. Junta as regras, o que aparece, os toques e o salvamento. Nenhuma regra mora aqui.

const PRIMEIROS: Array[Vector2i] = [            ## os canteiros que ja vem com repolho no ponto
	Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)]
const NOMES := {Mira.COLHER: "Colher", Mira.REGAR: "Regar", Mira.PLANTAR: "Plantar", Mira.ABRIR: "Abrir", Mira.FECHAR: "Tapar",
	Mira.CORTAR: "Cortar", Mira.QUEBRAR: "Quebrar", Mira.MARCAR: "Pedir ao João", &"caixote": "Caixote", &"dormir": "Dormir",
	&"guardar": "Guardar", &"laboratorio": "Pesquisar", &"abastecer": "Abastecer", &"pegar": "Pegar", &"consertar": "Consertar",
	&"conversar": "Conversar", &"presentear": "Presente", &"mesa": "Mesa", &"banca": "Banca", &"catavento": "Olhar", &"entrar": "Entrar", &"sair": "Sair",
	&"vestir": "Vestir", &"arrumar": "Arrumar", &"receitas": "Receitas"}
const ANIMACAO := {Mira.COLHER: &"colher", Mira.REGAR: &"regar", Mira.PLANTAR: &"plantar", Mira.ABRIR: &"cavar", Mira.FECHAR: &"cavar"}
const NA_MAO := {Mira.COLHER: "", Mira.REGAR: "Regador", Mira.PLANTAR: "Saquinho", Mira.ABRIR: "Enxada", Mira.FECHAR: "Enxada"}
const BATER := {Mira.CORTAR: ["Machado", 0.73], Mira.QUEBRAR: ["Picareta", 0.65]} ## a ferramenta e a quantos metros na frente ela bate
const CRAVA := 1                                ## poses a mais com a ferramenta presa no alvo
const DE_UM_TOQUE := [&"caixote", &"dormir", &"guardar", &"laboratorio", &"abastecer", &"pegar", &"consertar", Mira.FECHAR, Mira.MARCAR,
	&"conversar", &"mesa", &"banca", &"catavento", &"vestir", &"arrumar", &"sair", &"receitas", &"usar"] ## segurar nao repete
const SONS := {&"vendeu": "moeda", &"comprou": "comprar", &"comprou_terra": "comprar", &"comprou_peca": "comprar", &"pesquisou": "pesquisa", &"construiu": "construir",
	&"moveu": "construir", &"retirou": "remover", &"girou": "girar", &"abasteceu": "abastecer", &"guardou": "abastecer", &"pegou": "pegar", &"consertou": "construir",
	&"abriu": "cavar", &"fechou": "tapar", &"plantou": "plantar", &"regou": "regar", &"colheu": "colher",
	&"chegou": "conquista", &"no_portao": "morador_chegou", &"conversou": "coracao", &"subiu": "subiu_nivel", &"presenteou": "presente", &"pedido_feito": "pedido_feito",
	&"aceitou_encomenda": "selo", &"encomenda_feita": "pedido_feito", &"pos_na_mesa": "mesa", &"pegou_da_banca": "banca", &"comprou_na_loja": "comprar", &"levou_na_festa": "mesa",
	&"festa_ganha": "bater_palma", &"leu_carta": "carta", &"segredo": "conquista", &"pintou": "tingir",
	&"chamou": "assobio_joao", &"marcou": "selo", &"aumentou": "comprar", &"cresceu": "casa_cresce"}
const ESTACOES := ["primavera", "verao", "outono", "inverno"]
const PERTO := 1.25                             ## metros ate o caixote ou a porta
const PERTO_DO_CATAVENTO := 1.3
const PERTO_DA_OBRA := 0.85                     ## metros ate a beirada de uma maquina
const OUVE_PRONTO := 9.0                        ## metros em que se ouve uma maquina, ou uma familia, acabar
const DESCANSO := {true: 20.0, false: 3.0}      ## segundos ate o proximo aviso igual: a familia bota ate 24 por dia
const ESPERA := 0.5                             ## segundos entre mudar alguma coisa e gravar

var ajustes: Ajustes = load("res://dados/ajustes.tres")
var salvamento := Salvamento.new()
var opcoes := Opcoes.new()
var relatorio := Relatorio.new()
var folego := Folego.new()
var guia := Guia.new()
var mapa := Mapa.new()
var mundo: Mundo
var cenario := Cenario.new()
var ambiente := Ambiente.new()
var heroi := Personagem.new()
var catavento := Catavento.new()
var roca := Roca.new()
var efeitos := Efeitos.new()
var hud := Hud.new()
var caixote := PainelCaixote.new()
var pausa := PainelPausa.new()
var pergunta := Pergunta.new()
var laboratorio := PainelLaboratorio.new()
var oficina := Oficina.new()
var construir := Construir.new()
var assistir := Assistir.new()
var manha := PainelManha.new()
var sinais := Sinais.new()
var golpe := TerrenoGolpe.new()                 ## arvore, pedra e moita apanhando e caindo
var obra := TerrenoObra.new()                   ## a terra em que o Joao trabalha

var na_mao := "repolho"                         ## enxada ou qual semente
var _mira := {acao = Mira.NADA, q = Vector2i.ZERO}
var _segurando := false                         ## o dedo esta no botao de acao
var _pedido := false                            ## um toque que ainda nao virou acao
var _cavando := false                           ## comecou cavando: segurar continua cavando
var _ouviu: Dictionary[String, float] = {}      ## maquina -> de quando em diante o aviso de pronto toca de novo
var _batendo := Grade.NADA                      ## em que esta batendo: segurar continua nele ate cair, e depois no proximo
var _vendeu := false                            ## comemora quando fechar o caixote
var _dormindo := false
var _dedo := false                              ## tocou ou arrastou neste quadro
var _fora := false                              ## o app nao esta na frente (barra de avisos aberta, por exemplo): o dia espera
var _segundo := 0.0                             ## conta para o que nao precisa ser visto todo quadro
var _ritmo := [0.0, 0]                          ## tempo e quadros desde que abriu, para aliviar o grafico se precisar
var _parado := 0.0                              ## segundos sem mexer no direcional
var _fez_hoje := 0                              ## quantas coisas fez desde que acordou
static var _ja_abriu := false                   ## voltar do teste de velocidade nao e abrir o jogo de novo
var _apagou := false                            ## recomecando: nao gravar a partida velha por cima
var _lugar_caixote: Vector2
var _lugar_porta: Vector2
var _avisou_noite := false
var vila_viva := VilaViva.new()
var por_dentro := PorDentro.new()
var telas: Dictionary[StringName, Painel] = {   ## as telas da V1: todas iguais por fora (interface/painel.gd)
	&"conversa": PainelConversa.new(), &"mesa": PainelMesa.new(), &"caderno": PainelCaderno.new(), &"criar": PainelCriar.new(), &"maquina": PainelMaquina.new(), &"amostra": PainelAmostra.new()}
var _camera_da_tela := false                    ## uma tela pediu a camera (conversa, personagem): ela nao segue o heroi
var _por_festejar: Array[String] = []           ## terras que reviveram com uma tela aberta: a camera vai ver quando ela fechar
var _por_dizer: Array[String] = []              ## recados que esperam a tela fechar e o de antes sair
var _segunda := &""                             ## o que o botao pequeno faz agora
var _resumo := ["", {}, []]                     ## a frase da roca, o estrago da noite e o que o Joao catou, para o resumo da manha
var _gravar_em := -1.0
var _antes := Time.get_ticks_usec()


func _ready() -> void:
	get_tree().create_timer(4.0).timeout.connect(folego.ligar)      # depois de aberto e jogando
	folego.mudou.connect(_por_nitidez)
	get_window().size_changed.connect(_por_nitidez)
	relatorio.folego = folego
	cenario.passeio = Rect2(-15.2, -11.2, 30.4, 22.2)
	cenario.area = Rect2(-18, -15, 36, 31)
	add_child(cenario)
	cenario.montar("fazenda", ["cenario", "fazenda", "maquinas"])
	add_child(ambiente)
	ambiente.limite = Rect2(-9.0, -7.0, 18.0, 15.0)
	ambiente.adianto = Vector2(0.4, 0.3)
	ambiente.montar(cenario.lampioes)
	ambiente.brilho(false)
	add_child(catavento)
	catavento.montar()
	var v: Array = cenario.dados.catavento
	catavento.por(Vector2(v[0], v[1]))
	cenario.barrar("Catavento", Vector2(v[0], v[1]), Vector2(0.28, 0.28), 0.0)
	_lugar_caixote = cenario.lugar("Caixote") + Vector2(0, 0.95)
	_lugar_porta = mapa.porta()

	mundo = mapa.mundo(ajustes)
	mundo.semente = randi() & 0x3fffffff
	var p: Array = cenario.dados.personagem
	var onde := Vector2(p[0], p[1])
	var guardado := salvamento.ler()
	if Amostra.aberta():                        # vila pronta para conhecer: da partida salva so vem a cara da pessoa, e nada daqui e gravado
		Amostra.montar(mundo, Amostra.visitando)
		if guardado.get("mundo") is Dictionary:
			mundo.aparencia.de_dados(guardado.mundo.get("aparencia"))
		mundo.aparencia.feito = true
		guardado = {}
		onde = Amostra.CHEGADA
		for x: Array in Guia.PASSOS:
			guia.feitos[x[0]] = x[1]
		guia.feitos[&"construiu_besta"] = 1
		guia.feitos[&"colheu_de_novo"] = 1
		guia.feitos[&"pos_na_mesa"] = 1         # a mesa ja vem posta: a dica comeca pela banca cheia
	elif guardado.get("mundo") is Dictionary and mundo.de_dados(guardado.mundo):
		var l: Variant = guardado.get("lugar")
		if l is Array and l.size() == 2 and l[0] is float and l[1] is float:
			onde = Vector2(l[0], l[1])
		na_mao = str(guardado.get("na_mao", na_mao))
		guia.feitos = _contagem(guardado.get("guia", {}))
		if guardado.get("relatorio") is Dictionary:
			relatorio.de_dados(guardado.relatorio)
	else:
		salvamento.separar("nao_lida")
		mundo.comecar(PRIMEIROS, "repolho")
	if not _ja_abriu:
		relatorio.aberturas += 1
	_ja_abriu = true

	for chave in mundo.objetos.tirados:         # antes de montar as outras terras: elas ja nascem sem o que caiu
		cenario.tirar(chave)
	cenario.viver(mundo.terras.vivas.keys())
	_por_lugar(true)
	roca.montar(mundo, cenario)
	add_child(roca)
	efeitos.montar()
	add_child(efeitos)
	add_child(oficina)
	oficina.mudaram_luzes.connect(ambiente.acender_obras)
	oficina.montar(mundo, cenario, efeitos)
	ambiente.ligar(cenario, mundo)
	cenario.festejou.connect(_festejou)
	cenario.acabou_obra.connect(func(_id: String, onde_: Rect2) -> void: golpe.limpar_em(onde_))
	add_child(golpe)
	golpe.montar(mundo, cenario, efeitos)
	add_child(obra)
	obra.montar(mundo, cenario)
	_por_lugar(false)
	heroi.altura = func(p_: Vector2) -> float: return oficina.altura_em(p_) + cenario.fundo(p_)
	heroi.cenario = cenario
	add_child(heroi)
	heroi.montar(cenario.livre(onde))
	add_child(hud)
	hud.montar(mundo)
	caixote.montar(mundo)
	caixote.pediu.connect(_pediu)
	laboratorio.pediu.connect(_pediu)
	pausa.montar(opcoes)
	pergunta.montar()
	laboratorio.montar(mundo)
	add_child(construir)
	construir.montar(mundo, ambiente, oficina, cenario)
	add_child(assistir)
	assistir.montar(mundo, mapa, ambiente, roca, oficina, efeitos, heroi, vila_viva)
	manha.montar()
	add_child(sinais)
	sinais.montar(catavento)
	add_child(vila_viva)
	vila_viva.montar(mundo, cenario, ambiente, efeitos)
	oficina.quem_esta = vila_viva.em_casa
	oficina.quem_trabalha = vila_viva.trabalha_em
	add_child(por_dentro)
	por_dentro.montar(mundo, ambiente, efeitos, self)
	por_dentro.saiu.connect(func() -> void: heroi.levar(_lugar_porta); ambiente.seguir(heroi.position, -1.0))
	for t: Painel in telas.values():
		t.montar(mundo)
		t.fechou.connect(_fechar_paineis)
		t.pediu.connect(_pediu)
	for painel: Control in _paineis() + [construir.painel, assistir.painel]:
		hud.raiz.add_child(painel)
		hud.raiz.move_child(painel, 1)
	for k in opcoes.valores:
		_aplicar(k, opcoes.valores[k])

	mundo.fato.connect(_fato)
	mundo.objeto_caiu.connect(_caiu)
	mundo.mudou_canteiro.connect(func(q: Vector2i) -> void:
		if mundo.cultivos.tem(q):
			_chao_ocupado(Rect2(Grade.centro(q), Vector2.ZERO).grow(0.5)))
	mundo.mudou_obra.connect(func(q: Vector2i) -> void:
		var o := mundo.obras.em(q)
		if not o.is_empty():
			_chao_ocupado(Rect2(Obras.meio(o) - Vector2(o.lado) * 0.5, o.lado)))
	vila_viva.joao_golpe.connect(_joao_bateu)
	mundo.mudou_bolsa.connect(func() -> void: hud.mostrar_bolsa(mundo.economia))
	mundo.virou_dia.connect(_virou_dia)
	hud.apertou.connect(func() -> void: _segurando = true; _pedido = true)
	hud.soltou.connect(func() -> void: _segurando = false)
	hud.escolheu.connect(_escolher)
	hud.pausou.connect(_abrir_pausa)
	caixote.fechou.connect(_fechar_paineis)
	pausa.fechou.connect(_fechar_paineis)
	pausa.mudou.connect(func(k: StringName, valor: Variant) -> void: opcoes.mudar(k, valor); _aplicar(k, valor))
	pausa.pediu_relatorio.connect(func() -> void: DisplayServer.clipboard_set(relatorio.texto(mundo)))
	pausa.pediu_teste.connect(_ir_para_teste)
	pausa.pediu_recomeco.connect(_pensar_em_recomecar)
	pausa.pediu_amostra.connect(func() -> void:
		if Amostra.aberta():
			_visitar(-1)
		else:
			_abrir_tela(&"amostra"))
	pergunta.fechou.connect(_fechar_paineis)
	laboratorio.fechou.connect(_fechar_paineis)
	construir.fechou.connect(_fechar_paineis)
	hud.quis_construir.connect(_abrir_construir)
	mundo.anoiteceu.connect(_comecar_ataque)
	assistir.terminou.connect(_dormir.bind(true))
	assistir.fechou.connect(_fechar_paineis)
	assistir.quer_reforcar.connect(_reforcar)
	manha.fechou.connect(_fechar_paineis)
	manha.quis_replay.connect(_ver_replay)
	pausa.pediu_replay.connect(_ver_replay)
	assistir.quadro.connect(relatorio.no_ataque)
	assistir.ajudou.connect(func() -> void: _gravar_em = ESPERA)
	mundo.vila.mudou.connect(func() -> void:    # o que muda sem virar fato: tirar um prato, deixar ou nao o Quati vender
		if _gravar_em < 0.0:
			_gravar_em = ESPERA)
	hud.apertou_segunda.connect(_agir_segunda)
	hud.quis_caderno.connect(_abrir_tela.bind(&"caderno"))
	if na_mao not in [Mira.ENXADA, Mira.MACHADO] and ajustes.cultivo(na_mao) == null:
		na_mao = Mira.ENXADA
	heroi.segurar(_ferramenta())
	hud.mostrar_escolha(na_mao)
	hud.mostrar_bolsa(mundo.economia)
	ambiente.noite = mundo.relogio.escuro()
	ambiente.seguir(heroi.position, -1.0)
	_avisar_ataque()
	if mundo.ataque != null:                    # fechou o jogo no meio da noite
		_comecar_ataque()
	else:
		var r: Variant = guardado.get("resumo")  # ou com o resumo da manha ainda na tela
		if r is Array and r.size() in [2, 3] and r[1] is Dictionary and r[1].has_all(["cairam", "vieram", "plantas", "maquinas", "itens", "cercas"]):
			var catou: Array = r[2] if r.size() == 3 and r[2] is Array else []  # partida de antes guardava so dois
			_resumo = [str(r[0]), Mundo._inteiros(r[1]), Mundo._inteiros(catou.filter(func(a: Variant) -> bool:
				return a is Dictionary and str(a.get("tipo")) == "catou" and ajustes.itens().has(str(a.get("item"))) and Mundo.numero(a.get("n")) > 0))]
		_depois_de_acordar()
	if Amostra.aberta():
		hud.recado(Amostra.boas_vindas(), 7.0)


# ------------------------------------------------------------------ cada quadro
func _process(delta: float) -> void:
	var agora := Time.get_ticks_usec()
	relatorio.quadro((agora - _antes) / 1000.0)
	_antes = agora
	# a festa espera a pessoa estar olhando: tela fechada, acordada, fora de casa (e fora da porta) e com a ultima arvore ja no chao
	if not _por_festejar.is_empty() and not _com_painel() and not _dormindo and not por_dentro.aberto and not por_dentro.passando() and not cenario.festejando() and not golpe.caindo() and not heroi.ocupado():
		cenario.reviver_com_festa(_por_festejar.pop_front())
		hud.mostrar_controles(false)
	var solto := not _dormindo and not _fora and not _com_painel() and not cenario.festejando()
	if not assistir.replay:                     # no replay, quem anda e a noite que passou
		heroi.direcao = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down", 0.0) if solto or (assistir.na_rua and not _dormindo and not _fora) else Vector2.ZERO
	_parado = _parado + delta if heroi.direcao == Vector2.ZERO else 0.0
	if solto:
		relatorio.segundos += delta
		mundo.correr(delta)
		_olhar_o_ceu()
		if assistir.aberto:
			pass
		elif mundo.relogio.falta() < 0.8 and not _dormindo:
			_dormir(false)
		elif not heroi.ocupado():
			if not _segurando:
				_batendo = Grade.NADA           # soltou: a porta e o caixote voltam a chamar
			_mirar()
			if _pedido or _segurando:
				_agir(_pedido)
	if por_dentro.aberto:
		por_dentro.seguir(heroi.position, delta)
	elif not construir.aberto and not assistir.aberto and not _camera_da_tela:
		ambiente.seguir(heroi.position, delta)
	roca.chegou(heroi.lugar())
	cenario.abrir_para(heroi.lugar())
	efeitos.seguir(heroi.position, heroi.frente(), heroi.acao() in [&"", &"colher"])
	if _mira.has("chave"):
		var b: Dictionary = mundo.objetos.lista[_mira.chave].barras[0]
		efeitos.marcar(b.centro, solto, (b.meia as Vector2) + Vector2(0.24, 0.24), b.giro)
	else:
		efeitos.marcar(Grade.centro(_mira.q), solto and _mira.acao in ANIMACAO)
	golpe.pisar(heroi.lugar())
	_guiar(solto)
	_aliviar(delta)
	# o ataque e para assistir: segue liso mesmo sem dedo na tela
	folego.passar(delta, _dedo or _segurando or heroi.direcao != Vector2.ZERO or heroi.ocupado() or _dormindo or assistir.aberto)
	_dedo = false
	if not _por_dizer.is_empty() and solto and not hud._recado.visible:
		hud.recado(_por_dizer.pop_front())
	_segundo += delta
	if _segundo > 0.5:
		_segundo = 0.0
		_escutar()
	if _gravar_em >= 0.0:
		_gravar_em -= delta
		if _gravar_em < 0.0:
			gravar()


## A estacao do dia e ate onde a camera vai, conforme as terras que ja reviveram.
func _por_lugar(estacao: bool) -> void:
	if estacao:
		cenario.estacao(Calendario.estacao(mundo.relogio.dia))
	ambiente.limite = cenario.passeio.grow_individual(-6.2, -4.2, -6.2, -3.0)


func _olhar_o_ceu() -> void:
	var r := mundo.relogio
	var escuro := r.escuro()
	if absf(escuro - ambiente.noite) > 0.004 or (escuro != ambiente.noite and escuro in [0.0, 1.0]):
		ambiente.noite = escuro
	hud.mostrar_dia(r.dia, r.parte(), escuro)
	vila_viva.chovendo = ambiente.ceu.garoa()
	if escuro > 0.25 and not _avisou_noite:
		_avisou_noite = true
		hud.recado("Está anoitecendo. Regue o que falta e vá dormir." if mundo.sinal().get("quando") != "hoje" else "Está anoitecendo e eles vêm aí. Última chance de reforçar!", 4.0)


func _mirar() -> void:
	_mira = Mira.procurar(mundo, heroi.lugar(), heroi.frente(), na_mao, _parado > 0.4 and guia.basico())
	if _segurando and _batendo != Grade.NADA and mundo.pode_golpear(_batendo):
		var o := mundo.objetos.lista[_batendo]  # com o dedo no botao nao troca de alvo no meio
		if Mira._ate(o, heroi.lugar()) < Mira.BRACO + 0.3:
			_mira = {acao = Mira.CORTAR if o.com == &"machado" else Mira.QUEBRAR, q = Grade.quadrado(o.onde), chave = _batendo}
	if _mira.acao == Mira.MARCAR and mundo.objetos.marcados.has(_mira.chave):
		_mira.nome = "Tirar fita"
	# caixote e porta ganham quando esta virado para eles, ou quando nao ha nada para fazer na roca
	var obra := _obra_perto()
	if not obra.is_empty():
		_mira = obra
	for x: Array in [[&"guardar" if mundo.para_guardar() > 0 else &"caixote", _lugar_caixote], [&"dormir", _lugar_porta]]:
		var ate: Vector2 = x[1] + Vector2(0, -0.6) - heroi.lugar()
		if (x[1] as Vector2).distance_to(heroi.lugar()) < PERTO and _batendo == Grade.NADA and (heroi.frente().dot(ate.normalized()) > 0.4 or _mira.acao in [Mira.NADA, Mira.ABRIR, Mira.FECHAR]):
			_mira = {acao = x[0], q = Vector2i.ZERO}
	var gente := vila_viva.perto(heroi.lugar(), heroi.frente())
	var parente := vila_viva.parente_perto(heroi.lugar(), heroi.frente()) if gente.is_empty() else {}
	if _batendo != Grade.NADA and _segurando:
		pass                                    # batendo sem parar: quem passa perto nao rouba o botao
	elif not gente.is_empty():
		_mira = {acao = &"conversar", q = Grade.NADA, id = gente.id}
	elif not parente.is_empty():
		_mira = {acao = &"conversar", q = Grade.NADA, id = parente.morador, parente = parente.i}
	elif _mira.acao in [Mira.NADA, Mira.ABRIR, Mira.FECHAR]:
		var ate_ele := catavento.lugar() - heroi.lugar()
		if ate_ele.length() < PERTO_DO_CATAVENTO and heroi.frente().dot(ate_ele.normalized()) > 0.3:
			_mira = {acao = &"catavento", q = Grade.NADA}
	if por_dentro.aberto:
		_mira = por_dentro.mirar(heroi.lugar(), heroi.frente())
	_segunda = _outra_coisa()
	hud.mostrar_acao(_mira.get("icone", _icone(_mira.acao)), _mira.get("nome", NOMES.get(_mira.acao, "")))
	hud.mostrar_segunda(_icone(_segunda), NOMES.get(_segunda, ""))


## Uma coisa ficou pronta: toca so se foi aqui perto, e nao toda hora.
func _pronto(maquina: String) -> void:
	if _dormindo or por_dentro.aberto or assistir.aberto:
		return
	var d := INF
	for o in mundo.obras.todas(maquina):
		d = minf(d, Obras.distancia(o, heroi.lugar()))
	var agora := Time.get_ticks_msec() * 0.001
	if d > OUVE_PRONTO or agora < _ouviu.get(maquina, -INF):
		return
	_ouviu[maquina] = agora + float(DESCANSO[ajustes.construcao(maquina).trabalho != ""])
	Som.tocar("pronto", -4.0 - d)


## O botao pequeno: o que mais da para fazer com o que esta na mira.
func _outra_coisa() -> StringName:
	if por_dentro.aberto:
		return &"arrumar" if _mira.acao != &"arrumar" else &""
	match _mira.acao:
		&"conversar": return &"presentear" if mundo.vila.chegou(_mira.id) and not _mira.has("parente") else &""
		&"dormir": return &"entrar" if not por_dentro.aberto else &""
	var o := mundo.obras.em(_mira.q) if _mira.q != Grade.NADA else {}
	if o.is_empty():
		return &""
	return &"receitas" if _mira.acao not in [&"receitas", &"consertar"] and mundo.producao.e_maquina(o) else &""


## A maquina ou o laboratorio ao alcance, se ha o que fazer nele. Vazio quando nao.
func _obra_perto() -> Dictionary:
	var melhor := {}
	var menor := PERTO_DA_OBRA
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		var acao: StringName = {Obras.LABORATORIO: &"laboratorio", "mesa": &"mesa", "banca": &"banca"}.get(o.id, &"")
		if acao == &"":
			acao = mundo.acao_na_obra(o)
		if acao == &"" and mundo.producao.e_maquina(o):
			acao = &"receitas"
		if acao == &"":
			continue
		var d := Obras.distancia(o, heroi.lugar())
		if d < menor and (heroi.frente().dot((Obras.meio(o) - heroi.lugar()).normalized()) > 0.3 or _mira.acao in [Mira.NADA, Mira.ABRIR, Mira.FECHAR]):
			menor = d
			melhor = {acao = acao, q = q}
	return melhor


func _icone(acao: StringName) -> String:
	match acao:
		Mira.COLHER: return mundo.cultivos.canteiros[_mira.q].cultivo
		Mira.REGAR: return "regador"
		Mira.PLANTAR: return "semente_" + na_mao
		Mira.ABRIR, Mira.FECHAR: return "enxada"
		Mira.CORTAR: return "machado"
		Mira.QUEBRAR: return "picareta"
		Mira.MARCAR: return "joao"
		&"catavento": return "alerta"
		&"caixote": return "caixote"
		&"dormir", &"laboratorio", &"abastecer", &"pegar", &"consertar", &"conversar", &"presentear", &"mesa", &"banca", &"entrar", &"sair", &"vestir", &"arrumar":
			return String(acao)
		&"guardar": return "abastecer"
		&"receitas": return "livro"
	return "mao"


## `toque` e falso quando o dedo so continua no botao: ai repete o que for de roca, mas nunca comeca a cavar, a tapar,
## a derrubar nem abre painel sozinho. Quem comecou derrubando so continua derrubando.
func _agir(toque: bool) -> void:
	_pedido = false
	var acao: StringName = _mira.acao
	var q: Vector2i = _mira.q
	if not toque and (acao in DE_UM_TOQUE or (acao == Mira.ABRIR and not _cavando) or BATER.has(acao) != (_batendo != Grade.NADA)):
		return
	if not BATER.has(acao):
		_batendo = Grade.NADA
	match acao:
		Mira.NADA:
			if toque:
				_explicar()
		&"caixote":
			_segurando = false
			mundo.arrumar()
			caixote.abrir()
			_abriu_painel()
		&"dormir":
			_segurando = false
			_pensar_em_dormir()
		&"laboratorio":
			_segurando = false
			laboratorio.abrir()
			_abriu_painel()
		&"guardar", &"abastecer", &"pegar", &"consertar":
			_segurando = false
			_mexer_na_obra(acao, q)
		&"conversar", &"mesa", &"banca", &"catavento", &"vestir", &"arrumar", &"sair", &"receitas", &"usar":
			_fazer(acao)
		Mira.CORTAR, Mira.QUEBRAR:
			_cavando = false
			_batendo = _mira.chave
			heroi.agir(&"cortar", golpe.alvo(_batendo, heroi.lugar()), BATER[acao][0], _golpear.bind(_batendo), Vector2.ONE * float(BATER[acao][1]), CRAVA)
		Mira.MARCAR:
			_segurando = false
			heroi.agir(&"entregar", mundo.objetos.lista[_mira.chave].onde, "", _marcar.bind(_mira.chave), Vector2(0.7, 1.1))
		_:
			_cavando = acao == Mira.ABRIR
			heroi.agir(ANIMACAO[acao], Grade.centro(q), NA_MAO[acao], _bater.bind(acao, q, na_mao))


## O que e da vila e da casa. Vale para o botao grande e para o pequeno.
func _fazer(acao: StringName) -> void:
	_segurando = false
	match acao:
		&"conversar" when _mira.has("parente"):  # parente fala num balao, sem abrir a conversa
			vila_viva.parente_falou(_mira.id, _mira.parente)
		&"conversar", &"presentear":
			vila_viva.encarar(_mira.id, heroi.lugar())
			if vila_viva.sei.has(_mira.id):
				heroi.conversar(vila_viva.sei[_mira.id].fim)
			_abrir_tela(&"conversa", {id = _mira.id, presente = acao == &"presentear", onde = vila_viva.onde(_mira.id)})
		&"mesa", &"banca":
			_abrir_tela(&"mesa", {aba = acao})
		&"receitas":
			_abrir_tela(&"maquina", {q = _mira.q})
		&"catavento":
			heroi.agir(&"entregar", catavento.lugar(), "", _olhar_o_vento, Vector2(0.75, 0.95))
		&"vestir":
			_abrir_tela(&"criar", {primeira = false})
		&"arrumar":
			por_dentro.arrumar()
		&"entrar":
			por_dentro.entrar(heroi)
		&"sair":
			por_dentro.sair()
		&"usar":
			por_dentro.usar()


func _agir_segunda() -> void:
	if _segunda != &"" and not _dormindo and not _com_painel() and not heroi.ocupado() and not cenario.festejando():
		_fazer(_segunda)


func _abrir_tela(qual: StringName, dados := {}) -> void:
	if _dormindo:
		return
	for p in _paineis():
		p.hide()
	telas[qual].abrir(dados)
	_abriu_painel()


## O que uma tela precisa de fora dela (docs/V1_TELAS.md).
func _pediu(o_que: StringName, d: Dictionary) -> void:
	match o_que:
		&"tela": _abrir_tela(d.qual, d)
		&"recado": hud.recado(d.frase)
		&"visitar": _visitar(d.estacao)
		&"gesto": vila_viva.reagir(d.id, d.gesto, d.get("item", ""))
		&"heroi": heroi.agir(d.gesto, d.get("alvo", heroi.lugar() + heroi.frente()), d.get("mao", ""), Callable())
		&"camera":
			_camera_da_tela = d.has("onde")
			if _camera_da_tela:
				vila_viva.chegar_perto(d.onde, d.get("largura", 6.0))
		&"construir":
			_sem_festa()
			_fechar_paineis()
			construir.abrir(d.get("onde", heroi.lugar()), d.get("aba", ""), d.get("id", ""))
			_abriu_painel()


## Deu um peteleco no cata-vento: ele gira e conta o que sabe.
func _olhar_o_vento() -> void:
	catavento.cutucar()
	Som.tocar("catavento", -4.0)
	var x := mundo.sinal()
	match x.get("quando", ""):
		"hoje": hud.recado("O cata-vento girou e parou de vez.\nEles vêm hoje à noite, %s." % " e ".join((x.lados as Array).map(func(l: int) -> String: return Mapa.NOMES[l])), 4.0)
		"amanha": hud.recado(mundo.vila.narrar("catavento", "vespera"), 4.0)
		_: hud.recado("O cata-vento anda à toa. Hoje ninguém vem.")


## A terra acabou de reviver: a camera voltou, e a pessoa tambem.
func _festejou(id: String) -> void:
	_por_lugar(false)
	sinais.mostrar(mundo.sinal(), mundo)        # eles agora entram pela beirada nova
	var q := Grade.quadrado(heroi.lugar())      # nasceu uma arvore ou um lago bem ali, ou em volta: volta para onde da para ir a pe
	var fora := mundo.saida(q)
	if fora != Grade.NADA and (cenario.dentro(heroi.lugar()) or (fora - q).length() > 1.5 or cenario.dentro(Grade.centro(fora))):
		# o meio de um quadrado vazio: na beirada do lago sobra um cantinho do tamanho dela, sem saida
		heroi.levar(cenario.vaga(Grade.centro(fora) if fora != q else heroi.lugar()))
	_dizer(_primeira("terra", mundo.vila.narrar("terra", id)))
	if _por_festejar.is_empty() and not _com_painel() and not _dormindo:
		hud.mostrar_controles(true)


## A pessoa ja quer construir na terra nova: ela fica viva de uma vez.
func _sem_festa() -> void:
	for id in _por_festejar:
		cenario.reviver(id)
	_por_festejar.clear()
	_por_lugar(false)
	sinais.mostrar(mundo.sinal(), mundo)


## Abastecer, pegar, consertar e guardar: tudo de uma vez, num gesto so.
func _mexer_na_obra(acao: StringName, q: Vector2i) -> void:
	var o := mundo.obras.em(q) if acao != &"guardar" else mundo.obras.todas(Obras.CAIXOTE)[0]
	var alvo := heroi.lugar().clamp(Obras.meio(o) - Vector2(o.lado) * 0.5, Obras.meio(o) + Vector2(o.lado) * 0.5)
	var c := Obras.meio(o)
	var gesto: StringName = {&"pegar": &"colher", &"consertar": &"consertar"}.get(acao, &"entregar")
	heroi.agir(gesto, alvo, {&"pegar": "", &"consertar": "Martelo"}.get(acao, "Cesta"), _mexeu.bind(acao, q, Vector3(c.x, 0.7, c.y)))


func _mexeu(acao: StringName, q: Vector2i, dentro: Vector3) -> void:
	if mundo.ataque != null:                    # anoiteceu com o gesto no ar: ja entrou em casa
		return
	match acao:
		&"consertar":
			var com_raspa := mundo.economia.total("raspa") >= int(ajustes.conserto.raspa)
			if mundo.consertar(q):
				efeitos.soltar("Bolinha", dentro + Vector3(0, 0.6, 0), 9)
				hud.recado("Consertado com %s." % ("%d raspas" % ajustes.conserto.raspa if com_raspa else "%d moedas" % ajustes.conserto.moedas))
			else:
				hud.recado("Para consertar: %d raspas secas ou %d moedas." % [ajustes.conserto.raspa, ajustes.conserto.moedas])
		&"pegar":
			var saida: Dictionary = mundo.obras.em(q).get("saida", {})
			if not saida.is_empty():
				var id: String = saida.keys()[0]
				mundo.pegar(q)
				efeitos.erguer(ajustes.itens()[id].peca)
		_:
			var antes := mundo.economia.mochila.duplicate()
			if acao == &"guardar":
				mundo.arrumar()
			else:
				mundo.abastecer(q)
			var maos := heroi.position + Vector3(heroi.frente().x * 0.3, 1.0, heroi.frente().y * 0.3)
			for id in antes:
				var foi: int = antes[id] - mundo.economia.mochila[id]
				if foi > 0:
					efeitos.voar(ajustes.itens()[id].peca, maos, dentro, foi)


# ------------------------------------------------------------------ derrubar
## O instante em que o machado ou a picareta encosta.
func _golpear(chave: Vector2i) -> void:
	if mundo.ataque != null:                    # anoiteceu com o golpe no ar
		return
	var r := mundo.golpear(chave)
	if not r.is_empty() and not r.caiu:         # o que cai avisa por `objeto_caiu`
		golpe.bater(chave, heroi.lugar())
		if _gravar_em < 0.0:
			_gravar_em = ESPERA


func _marcar(chave: Vector2i) -> void:
	if not mundo.marcar(chave):
		return
	golpe.fitar()
	var o := mundo.objetos.lista[chave]
	efeitos.brilhar(Vector3(o.onde.x, 1.0, o.onde.y), 3)
	if not mundo.objetos.marcados.has(chave):
		hud.recado("Fita guardada. Fica como está.")
	elif mundo.objetos.marcados.size() > Empreitada.FITAS:
		hud.recado("Com fita! O Mestre João tira %d por dia, na ordem em que você pediu." % Empreitada.FITAS)
	else:
		hud.recado("Com fita! O Mestre João passa aqui e derruba.")


## Caiu, por quem quer que seja. Longe da camera, dormindo ou dentro de casa, so some.
func _caiu(chave: Vector2i, quem: StringName) -> void:
	var o := mundo.objetos.lista[chave]
	if _dormindo or por_dentro.aberto or not golpe.a_vista(chave):
		golpe.sumir(chave)
	elif quem == Empreitada.QUEM:
		var alvo := obra.pilha(o.terra) if o.seco else Vector3.INF
		golpe.derrubar(chave, _onde_o_joao(o.onde), func() -> Vector3: return alvo if alvo != Vector3.INF else _maos_do_joao(o.onde), _longe(o.onde))
	else:
		golpe.derrubar(chave, heroi.lugar())
	if o.seco:
		obra.mudou(o.terra)


## O Joao bateu, na pose do contato: treme a arvore certa, ou voa lasca da casa que ele aumenta. O som e a VilaViva que faz.
func _joao_bateu(onde: Vector2) -> void:
	if _dormindo or por_dentro.aberto or assistir.aberto:
		return
	var a := mundo.empreitada.agora()
	if a.get("tipo") == &"casa":
		efeitos.lascar(Vector3(onde.x, 0.6, onde.y), Vector3.ZERO, [Color("e0b783"), Color("c4935c"), Color("c8704e")], 3, 0.6)
		return
	var chave: Vector2i = a.get("chave", Grade.NADA)
	if chave == Grade.NADA or mundo.objetos.lista[chave].onde.distance_to(onde) > 1.6:
		var perto := mundo.objetos.perto(onde, 1.6)
		chave = perto[0] if not perto.is_empty() else Grade.NADA
	if chave != Grade.NADA and golpe.a_vista(chave):
		golpe.bater(chave, _onde_o_joao(mundo.objetos.lista[chave].onde), TerrenoGolpe.MUDO)


## Puseram obra, caminho ou canteiro aqui: toco e pegada saem de baixo.
func _chao_ocupado(r: Rect2) -> void:
	if golpe.tocos() > 0:
		golpe.limpar_em(r.grow(0.3))
	sinais.mexeram(r)


func _onde_o_joao(arvore: Vector2) -> Vector2:
	var p := vila_viva.onde(Empreitada.QUEM)
	return p if p != Vector2.INF and p.distance_to(arvore) < 4.0 else arvore + Vector2(-0.8, 0.5)


func _maos_do_joao(arvore: Vector2) -> Vector3:
	var p := _onde_o_joao(arvore)
	return Vector3(p.x, 0.9, p.y)


## Decibeis a menos para o que acontece longe do que a camera mostra.
func _longe(onde: Vector2) -> float:
	return clampf((onde.distance_to(ambiente.alvo()) - 3.0) * 1.6, 0.0, 26.0)


func _ferramenta() -> String:
	return {Mira.ENXADA: "Enxada", Mira.MACHADO: "Machado"}.get(na_mao, "")


## Um recado que pode esperar: sai quando nao ha tela aberta nem outro recado no ar.
func _dizer(frase: String) -> void:
	if frase != "" and frase not in _por_dizer:
		_por_dizer.append(frase)


## A frase da primeira vez, ou a de sempre. Cada uma sai uma vez so na partida.
func _primeira(id: String, senao := "") -> String:
	var chave := StringName("narrou_" + id)
	if guia.feitos.has(chave):
		return senao
	guia.feitos[chave] = 1
	return mundo.vila.narrar("primeira_vez", id)


func _abrir_construir() -> void:
	if _dormindo or _com_painel():
		return
	construir.abrir(heroi.lugar())
	_abriu_painel()


## O instante em que a ferramenta encosta: aqui a regra vale e o que voa aparece.
func _bater(acao: StringName, q: Vector2i, com: String) -> void:
	if mundo.ataque != null:
		return
	var colhido: String = mundo.cultivos.canteiros[q].cultivo if acao == Mira.COLHER and mundo.cultivos.pronto(q) else ""
	if not Mira.fazer(mundo, acao, q, com):
		return
	var c := Grade.centro(q)
	var chao := Vector3(c.x, 0.12, c.y)
	match acao:
		Mira.COLHER:
			efeitos.soltar("Bolinha", chao, 5)
			efeitos.erguer(ajustes.cultivo(colhido).colhido)
		Mira.REGAR:
			var f := heroi.frente()
			# o bico do regador fica 0,54 m a frente e 0,14 m para a esquerda dele
			efeitos.jorrar(heroi.position + Vector3(f.x * 0.54 + f.y * 0.14, 0.95, f.y * 0.54 - f.x * 0.14), chao)
		Mira.PLANTAR:
			efeitos.soltar("Bolinha", chao, 3, 0.7)
			if mundo.economia.sementes[com] == 0:
				hud.recado("Acabou a semente de %s. Tem mais no caixote." % ajustes.cultivo(com).nome.to_lower())
		Mira.ABRIR, Mira.FECHAR:
			efeitos.soltar("Bolinha", chao, 7)


## Tocou no botao sem nada para fazer: diz por que.
func _explicar() -> void:
	var e := mundo.economia
	var tem_vazio := not Guia.mais_perto(mundo, &"vazio", heroi.lugar()).is_empty()
	var cheio := mundo.cultivos.canteiros.size() >= e.terra
	var frase := ""
	var perto := mundo.objetos.perto(heroi.lugar() + heroi.frente() * 0.55, 1.6)
	perto.assign(perto.filter(func(k: Vector2i) -> bool: return mundo.objetos.lista[k].seco or na_mao == Mira.MACHADO))
	if not perto.is_empty() and mundo.objetos.lista[perto[0]].grande:
		if mundo.tem_machado_de_ferro():
			frase = "Chegue mais perto para bater."
		elif mundo.objetos.lista[perto[0]].seco:
			frase = "É grande demais para o seu machado. Esta o Mestre João tira."
		elif mundo.vila.chegou(Empreitada.QUEM):
			frase = "É grande demais para o seu machado. Chegue mais perto para pedir ao Mestre João."
		else:
			frase = "É grande demais para o seu machado. Quando o Mestre João morar aqui, ele tira."
	elif na_mao == Mira.MACHADO:
		frase = "Chegue perto de um arbusto ou de uma pedra para bater." if not mundo.tem_machado_de_ferro() else "Chegue perto de uma árvore ou de uma pedra para bater."
	elif na_mao == Mira.ENXADA:
		if tem_vazio and Guia.com_semente(mundo, "") != "":
			frase = "Para plantar, toque numa semente na barra."
		elif cheio and e.terra >= mundo.maximo():
			frase = "Você já abriu os %d canteiros, que é o máximo." % e.terra
		elif cheio:
			frase = "Você já abriu os %d canteiros. Dá para comprar mais terra no caixote." % e.terra
		else:
			frase = "Aqui não dá para abrir canteiro. Procure um pedaço de grama livre."
	elif e.sementes[na_mao] == 0:
		frase = "Você está sem semente de %s. Tem no caixote." % ajustes.cultivo(na_mao).nome.to_lower()
	elif tem_vazio:
		frase = "Chegue perto de um canteiro vazio para plantar."
	elif cheio:
		frase = "Tudo plantado! Mais terra, só no caixote."
	else:
		frase = "Tudo plantado! Com a enxada você abre mais canteiros."
	hud.recado(frase)
	Som.tocar("erro", -6.0)


func _escolher(id: String) -> void:
	na_mao = id
	heroi.segurar(_ferramenta())
	hud.mostrar_escolha(id)
	if id not in [Mira.ENXADA, Mira.MACHADO] and mundo.economia.sementes[id] == 0:
		hud.recado("Sem semente de %s. Tem no caixote." % ajustes.cultivo(id).nome.to_lower())


func _guiar(solto: bool) -> void:
	var fala := {frase = "", alvo = &"", barra = ""}
	if por_dentro.aberto:                       # la dentro so uma coisa se aprende: como dormir
		if solto and guia.atual() == &"dormiu":
			fala.frase = "Deite na cama para dormir." if mundo.casa.moveis.values().any(func(m: Dictionary) -> bool: return m.id == "cama") else "Deite no colchonete para dormir."
	elif solto:
		fala = guia.dizer(mundo, na_mao)
	hud.dica(fala.frase)
	hud.apontar_barra(fala.barra)
	var a := {}
	match fala.alvo:
		&"": pass
		&"porta": a = {onde = _lugar_porta + Vector2(0, -0.6), altura = 1.9}
		&"visita": a = {onde = vila_viva.onde(mundo.vila.esperando), altura = 1.9}
		_:
			a = Guia.mais_perto(mundo, fala.alvo, heroi.lugar())
			for o in mundo.obras.todas(fala.alvo):
				a = {onde = Obras.meio(o), altura = 1.5 if o.id == Obras.CAIXOTE else 2.5}
	if a.get("onde", Vector2.ZERO) == Vector2.INF:  # o vizinho ainda nao apareceu na tela
		a = {}
	var onde: Vector2 = a.get("onde", Vector2.ZERO)
	var cam := ambiente.camera
	hud.apontar_fora(cam.unproject_position(Vector3(onde.x, 0.5, onde.y)), cam.unproject_position(heroi.position + Vector3(0, 0.8, 0)), not a.is_empty())
	# chegou perto, a seta sai da frente e quem fala e o botao
	efeitos.apontar(a.get("onde", Vector2.ZERO), a.get("altura", 0.0), not a.is_empty() and heroi.lugar().distance_to(a.onde) > 1.5)


func _fato(nome: StringName, dados: Dictionary) -> void:
	if SONS.has(nome) and not (nome == &"subiu" and telas[&"conversa"].visible):      # a conversa faz a festa dela
		Som.tocar(SONS[nome], 0.0, 0.0 if nome == &"pesquisou" else 0.06)
	match nome:
		&"reviveu":
			_por_festejar.append(dados.terra)   # a festa espera a tela fechar
		&"chamou":
			obra.abrir(dados.terra)
			_por_lugar(false)
			_dizer(_primeira("obra", "O Mestre João começou: %s. Já dá para andar lá." % mundo.terras.dados(dados.terra).get("nome", "terra nova")))
		&"cresceu":
			_dizer(_primeira("parente", mundo.vila.narrar("parente_novo")))
		&"cortou" when dados.quem == &"pessoa":
			_dizer(_primeira("arvore" if TerrenoGolpe._tipo(dados.peca) == "arvore" else ("moita" if TerrenoGolpe._tipo(dados.peca) == "moita" else "")))
	if nome == &"produziu" and dados.espera:        # sem esteira, alguem tem que ir buscar
		_pronto(dados.maquina)
	if nome == &"vendeu":
		_vendeu = true
	elif nome == &"pesquisou":
		_vendeu = true
		hud.recado("Descoberto: %s! Já dá para construir." % ajustes.pesquisa(dados.pesquisa).nome.to_lower(), 4.0)
	if nome not in [&"produziu", &"entregou"] and dados.get("quem") != Empreitada.QUEM: # isso a fazenda faz sozinha
		_fez_hoje = 0 if nome == &"dormiu" else _fez_hoje + 1
	guia.ouvir(nome, dados)
	relatorio.ouvir(nome, dados)
	if _gravar_em < 0.0:
		_gravar_em = ESPERA


# ------------------------------------------------------------------ dormir
func _pensar_em_dormir() -> void:
	var sede := 0
	for q in mundo.cultivos.canteiros:
		if mundo.cultivos.com_sede(q):
			sede += 1
	if sede == 0 and _fez_hoje > 0:
		_dormir(true)
		return
	if sede == 0:
		# acordou na porta e tocou de novo sem querer: sem perguntar, perderia o dia
		pergunta.abrir("O dia mal começou.\nQuer dormir de novo?", "Ficar acordado", "Dormir", _dormir.bind(true))
		_abriu_painel()
		return
	var quem := "1 planta está com sede e não vai crescer." if sede == 1 else "%d plantas estão com sede e não vão crescer." % sede
	pergunta.abrir(quem + "\nDormir assim mesmo?", "Vou regar", "Dormir", _dormir.bind(true))
	_abriu_painel()


func _dormir(na_cama: bool) -> void:
	_dormindo = true
	Som.tocar("dormir")
	_segurando = false
	_pedido = false
	await hud.escurecer("Boa noite…" if na_cama else "O sono bateu…", func() -> void:
		if not Amostra.aberta():
			salvamento.guardar_dia(mundo.relogio.dia)
		heroi.show()
		hud.mostrar_controles(true)
		mundo.dormir(na_cama)
		heroi.levar(_lugar_porta)
		ambiente.seguir(heroi.position, -1.0)
		_avisou_noite = false
		_por_lugar(false)
		_olhar_o_ceu()
		roca.refazer()
		oficina.refazer()
		vila_viva.refazer()
		golpe.limpar_tocos()
		golpe.fitar()
		_avisar_ataque()
		gravar())
	if Calendario.estacao(mundo.relogio.dia) != cenario.qual_estacao():
		cenario.virar_estacao(Calendario.estacao(mundo.relogio.dia))
	_dormindo = false
	Som.tocar("acordar", -5.0)
	_depois_de_acordar()


## O resumo de quem foi atacado. Fica guardado ate a pessoa fechar.
func _depois_de_acordar() -> void:
	if not (_resumo[1] as Dictionary).is_empty():
		manha.abrir(_resumo[1], ajustes, _resumo[0], mundo, _resumo[2] if _resumo.size() > 2 else [])
		_abriu_painel()


# ------------------------------------------------------------------ Ressecados
func _comecar_ataque() -> void:
	_abriu_painel()
	efeitos.marcar(Vector2.ZERO, false)
	var em_casa := por_dentro.aberto
	if em_casa:
		por_dentro.sair()
	assistir.ao_vivo(em_casa)
	gravar()


## Vespera: pegadas e um recado. No dia: o aviso fica na tela ate anoitecer.
func _avisar_ataque() -> void:
	var s := mundo.sinal()
	sinais.mostrar(s, mundo)
	if s.is_empty():
		hud.aviso("")
		return
	var lados := " e ".join((s.lados as Array).map(func(l: int) -> String: return Mapa.NOMES[l]))
	hud.aviso("Hoje à noite, %s" % lados if s.quando == "hoje" else "")
	if s.quando == "hoje":
		Som.tocar("catavento", -8.0)


func _ver_replay() -> void:
	_leu_o_resumo()
	for p in _paineis():
		p.hide()
	heroi.hide()
	sinais.hide()
	ambiente.noite = 1.0
	assistir.ver_de_novo(mundo.foto)
	_abriu_painel()
	relatorio.ouvir(&"viu_replay")


func _reforcar(onde: Vector2) -> void:
	relatorio.ouvir(&"reforcou")
	construir.abrir(onde, "defesa")
	_abriu_painel()


func _virou_dia(r: Dictionary) -> void:
	var partes: Array[String] = []
	if r.cresceram > 0:
		partes.append("%d %s" % [r.cresceram, "planta cresceu" if r.cresceram == 1 else "plantas cresceram"])
	if r.prontos > 0:
		partes.append("%d no ponto de colher" % r.prontos)
	if r.com_sede > 0:
		partes.append("%d sem água não cresceram" % r.com_sede if r.com_sede > 1 else "1 sem água não cresceu")
	if r.presente > 0:
		partes.append("deixaram %d sementes de %s na sua porta" % [r.presente, mundo.mais_barata().nome.to_lower()])
	var frase := "%s. %s." % [Hud.por_extenso(r.dia), ", ".join(partes) if not partes.is_empty() else "A roça está esperando você"]
	if Calendario.estacao(r.dia) != Calendario.estacao(maxi(r.dia - 1, 1)) and mundo.economia.sementes.keys().any(func(id: String) -> bool: return mundo.economia.sementes[id] > 0 and not mundo.na_estacao(id)):
		frase += "\nAs sementes que sobraram ficam guardadas até a estação delas voltar."
	var sinal := mundo.sinal()
	if sinal.get("quando") in ["amanha", "depois"]:
		var lado: String = ["na beirada de cima", "na beirada direita", "na beirada de baixo", "na beirada esquerda"][sinal.lados[0]]
		var cercas: int = r.vila.ajudas.reduce(func(n: int, a: Dictionary) -> int: return n + int(a.get("cercas", 0)), 0)
		frase += "\nApareceram pegadas secas %s da fazenda… %s" % [lado, mundo.vila.narrar("catavento", "vespera")] if sinal.quando == "amanha" else "\nA Iara viu poeira %s%s. Eles chegam depois de amanhã." % [lado, " e deixou %d cercas" % cercas if cercas > 0 else ""]
	elif sinal.get("quando") == "hoje":
		frase += "\n" + mundo.vila.narrar("catavento", "dia")
	if not mundo.terras.em_obra.is_empty():
		frase += "\n" + mundo.vila.narrar("terra_em_obra")
	var vizinhos := _de_madrugada(r)
	if not vizinhos.is_empty():
		frase += "\n" + " ".join(vizinhos)
	_resumo = [frase, r.ataque, (r.vila.ajudas as Array).filter(func(a: Dictionary) -> bool: return a.tipo == &"catou")]
	if (r.ataque as Dictionary).is_empty():
		hud.recado(frase, 5.0 + 1.5 * vizinhos.size())


## O que os vizinhos mexeram nas coisas da pessoa enquanto ela dormia: sem isto, sumiria item da mochila sem ninguem contar.
func _de_madrugada(r: Dictionary) -> Array[String]:
	var frases: Array[String] = []
	for a: Dictionary in r.vila.ajudas:
		var m := ajustes.morador(a.de)
		var quem := "%s %s" % [m.de.substr(1).to_upper(), m.chama]
		match StringName(a.tipo):
			&"vendeu":
				frases.append("%s vendeu %s por %d moedas." % [quem, mundo.quantia(a.item, a.n), a.moedas])
			&"trouxe":
				var id: String = a.sementes.keys()[0]
				frases.append("%s trouxe %d sementes de %s%s." % [quem, a.sementes[id], ajustes.cultivo(id).nome.to_lower(), " e terra para 1 canteiro" if a.terra > 0 else ""])
			&"consertar" when (r.ataque as Dictionary).is_empty(): # na manha do ataque, o resumo ja mostra quem conserta
				frases.append("%s consertou uma máquina." % quem)
			&"catou" when (r.ataque as Dictionary).is_empty(): # na manha do ataque, o resumo ja mostra
				frases.append(VilaObras.catou(mundo, a) + ".")
			&"regar" when a.n > 0:
				frases.append("%s já regou %s." % [quem, "um canteiro" if a.n == 1 else "%d canteiros" % a.n])
	return frases


func _leu_o_resumo() -> void:
	if manha.visible:
		_resumo[1] = {}
		_gravar_em = ESPERA


# ------------------------------------------------------------------ paineis
func _com_painel() -> bool:
	return construir.aberto or assistir.aberto or _paineis().any(func(p: Control) -> bool: return p.visible)


func _paineis() -> Array[Control]:
	var t: Array[Control] = [caixote, laboratorio, pausa, pergunta, manha]
	t.append_array(telas.values())
	return t


func _abriu_painel() -> void:
	_segurando = false
	_pedido = false
	hud.mostrar_controles(false)


func _fechar_paineis() -> void:
	_leu_o_resumo()
	if _vendeu:
		_vendeu = false
		heroi.agir(&"comemorar", heroi.lugar() + Vector2(0, 1), "", Callable())
	if construir.aberto:
		construir.fechar()                      # emite `fechou`, e volta aqui ja fechado
		return
	if not por_dentro.aberto and cenario.dentro(heroi.lugar()):
		heroi.levar(heroi.lugar())              # construiu em cima dele: sai para o lado
	for p in _paineis():
		p.hide()
	_camera_da_tela = false
	vila_viva.encarar("", Vector2.INF)
	heroi.conversar(Vector2.INF)
	heroi.show()
	sinais.show()
	ambiente.noite = mundo.relogio.escuro()
	hud.mostrar_controles(not cenario.festejando()) # no meio da festa, quem devolve os botoes e o fim dela


func _abrir_pausa() -> void:
	if _dormindo or _com_painel():
		return
	pausa.abrir(not mundo.foto.is_empty())
	_abriu_painel()


func _aplicar(chave: StringName, valor: Variant) -> void:
	match chave:
		&"passos": heroi.em_passos = valor
		&"poses": Compasso.por_segundo = valor
		&"som": Som.ligar(&"Efeitos", valor)
		&"musica": Som.ligar(&"Musica", valor)
		&"grafico": _por_grafico(valor)
		&"tremor": assistir.tremor = valor
		&"joystick", &"joystick_tamanho":
			if chave == &"joystick":
				Direcional.parado = valor
			else:
				Direcional.tamanho = valor
			get_tree().call_group(&"direcional", &"ajustar")


## 0 bonito, 1 sem desfoque e com menos pontos na tela, 2 tambem sem sombra e sem mato.
func _por_grafico(nivel: int) -> void:
	ambiente.desfoque(nivel == 0)
	ambiente.sol.shadow_enabled = nivel < 2
	for no in cenario.rasteiro:
		no.visible = nivel < 2
	_por_nitidez()


func _por_nitidez() -> void:
	get_viewport().scaling_3d_scale = folego.escala(opcoes.valores.grafico, get_window().size.y)


## Nos primeiros segundos, se o celular nao da conta, baixa um degrau sozinho. So enquanto a pessoa nao escolheu.
func _aliviar(delta: float) -> void:
	if opcoes.escolheu_grafico or _ritmo[1] < 0 or Engine.max_fps < Folego.CHEIO:
		return
	_ritmo[0] += delta
	_ritmo[1] += 1
	if _ritmo[0] < 8.0:
		return
	var fps: float = _ritmo[1] / _ritmo[0]
	var nivel: int = opcoes.valores.grafico
	_ritmo = [0.0, 0]
	if fps >= 42.0 or nivel >= 2:
		_ritmo[1] = -1
		return
	opcoes.aliviar(nivel + 1)
	_por_grafico(nivel + 1)
	pausa.marcar(&"grafico", nivel + 1)
	hud.recado("Deixei os gráficos mais leves, para não engasgar. Dá para mudar na pausa.", 5.0)


## Musica, passarinho, moinho girando e forno aceso: acompanham a hora do dia e a distancia.
func _escutar() -> void:
	var noite := ambiente.noite > 0.5
	var dia := mundo.relogio.dia
	var estacao: String = ESTACOES[Calendario.estacao(dia)]
	Som.ambiente("noite" if noite else "dia_" + estacao)
	if assistir.aberto:
		Som.musica("grandao" if assistir.mundo.ataque != null and assistir.mundo.ataque.onda.get("grandao", "") != "" else "ataque")
	elif por_dentro.aberto:
		Som.musica(por_dentro.musica())
	elif not Calendario.festa(dia).is_empty():
		Som.musica("festa_%s" % Calendario.festa(dia).id)
	else:
		Som.musica("noite" if noite else ("feira" if Calendario.feira(dia) else "dia_" + estacao))
	var onde := ambiente.alvo()
	for x: Array in [["moinho", "moinho_laco"], ["forno", "forno_laco"], ["tacho", "tacho_laco"], ["queijeira", "queijeira_laco"], ["tear", "tear_laco"]]:
		var perto := 99.0
		for o in oficina.mundo.obras.todas(x[0]):
			if o.receita >= 0 and not o.rachada:
				perto = minf(perto, Obras.meio(o).distance_to(onde))
		Som.laco(x[1], perto < 9.0, -4.0 - perto * 2.2)
	oficina.escutar(onde if not por_dentro.aberto else Vector2.INF)
	catavento.ouvir(onde if not noite and not assistir.aberto and not por_dentro.aberto else Vector2.INF)


func _ir_para_teste() -> void:
	if not gravar():
		return
	Compasso.trocar_cena("res://prova/cena.tscn")


func _pensar_em_recomecar() -> void:
	pausa.hide()
	pergunta.abrir("Começar uma fazenda nova, do dia 1?\nEsta aqui sai do jogo.", "Ficar com esta", "Começar de novo", _recomecar, _abrir_pausa)


## Vai para a vila pronta desta estacao, ou volta para casa com -1. A fazenda da pessoa e gravada antes de sair; se nao der, ninguem sai.
func _visitar(estacao: int) -> void:
	if _dormindo or not gravar():
		return
	_dormindo = true
	await hud.escurecer("Indo visitar…" if estacao >= 0 else "Voltando para casa…", func() -> void:
		_apagou = true
		Amostra.visitando = estacao
		_reabrir())


func _recomecar() -> void:
	salvamento.separar("anterior")
	_ja_abriu = false
	_gravar_em = -1.0
	_apagou = true
	_reabrir()


func _reabrir() -> void:
	if get_tree().current_scene == self:        # nos testes a cena de fora e outra, e quem reabre e o teste
		Compasso.trocar_cena(scene_file_path)


# ------------------------------------------------------------------ guardar
## Falso quando nao conseguiu. Nesse caso avisa e tenta de novo sozinho.
func gravar() -> bool:
	_gravar_em = -1.0
	if _apagou or Amostra.aberta() or mundo == null or not heroi.is_inside_tree():
		return true
	var antes := Time.get_ticks_usec()
	var l := heroi.lugar()
	var deu := salvamento.gravar({mundo = mundo.para_dados(), lugar = [snappedf(l.x, 0.01), snappedf(l.y, 0.01)], na_mao = na_mao,
		guia = guia.feitos, relatorio = relatorio.para_dados(), resumo = _resumo})
	relatorio.gravou(deu, (Time.get_ticks_usec() - antes) / 1000.0)
	if not deu:
		_gravar_em = 5.0
		hud.recado("Não consegui salvar. Veja se o celular está sem espaço.", 4.5)
	return deu


static func _contagem(d: Variant) -> Dictionary[StringName, int]:
	var s: Dictionary[StringName, int] = {}
	if d is Dictionary:
		for k: Variant in d:
			s[StringName(str(k))] = Mundo.numero(d[k])
	return s


func _sair_da_frente(sim: bool) -> void:
	_fora = sim
	assistir.parado_fora = sim


## Tocou na tela, entao o app esta na frente, mesmo que o celular nao tenha avisado.
func _input(e: InputEvent) -> void:
	_dedo = true
	if _fora and e is InputEventScreenTouch and e.pressed:
		_sair_da_frente(false)


func _notification(o_que: int) -> void:
	match o_que:
		NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_WM_CLOSE_REQUEST:
			gravar()
			_sair_da_frente(o_que != NOTIFICATION_WM_CLOSE_REQUEST)
			_segurando = false
			_pedido = false
			Hud.soltar_dedos()
		NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN:
			_antes = Time.get_ticks_usec()      # o tempo que passou fora nao e engasgo
			_sair_da_frente(false)
		NOTIFICATION_WM_GO_BACK_REQUEST:
			if assistir.aberto:
				if assistir.replay:
					assistir.fechar()
			elif _com_painel():
				if not (construir.aberto and construir.voltar()) and not telas.values().any(func(t: Painel) -> bool: return t.visible and t.voltar()):
					_fechar_paineis()
			else:
				_abrir_pausa()
