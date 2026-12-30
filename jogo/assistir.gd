class_name Assistir
extends Node3D
## A noite dos Ressecados. Ao vivo, a pessoa esta na rua ajudando sem lutar, ou em casa olhando pela janela. De manha da para ver
## de novo. O replay nao e gravacao de video: refaz a noite a partir da foto do anoitecer, com as mesmas regras e as mesmas ajudas,
## e por isso mostra exatamente o que aconteceu.
## Durante a noite a tela so chama `mundo.ajudar`: qualquer outro comando faria o replay contar outra historia.

signal terminou                                 ## ao vivo: o ultimo saiu, ou a pessoa quis dormir
signal fechou                                   ## saiu do replay
signal quer_reforcar(onde: Vector2)
signal quadro(delta: float)                     ## um quadro do ataque ao vivo, para o relatorio
signal ajudou                                   ## uma ajuda valeu: hora de guardar

const VELOCIDADES := [1, 2, 4]
const ESTRAGOS := [&"comeu", &"rachou", &"quebrou", &"roubou", &"levou"]
const QUEM := ["Um Farelo", "Um Torrão", "Uma Casca", "Uma Poeira", "O Grandão"] ## por Ataque.Tipo
const ROSTO := ["farelo", "torrao", "casca", "poeira", "grandao"]
const PESO := [1, 2, 2, 2, 6]                   ## quanto cada um pesa na seta da beirada
const GRANDAO := {"primavera": "da Primavera", "verao": "do Verão", "outono": "do Outono", "inverno": "do Inverno"}
const MANHA := {"primavera": "Se cair, solta três Farelos.", "verao": "É o mais ligeiro de todos.", "outono": "Gosta de derrubar enfeite.", "inverno": "Congela as bestas. Recarregue para soltar."}
const DE_ONDE := {"caixote": "do caixote", "mesa": "da mesa", "banca": "da banca"}
const RUA := 18.0                               ## metros de um lado ao outro da tela, seguindo a pessoa
const RUA_LARGA := 22.0                         ## o mesmo, com o Grandao por perto
const ESPERA_DO_TOQUE := 0.5                    ## segundos em que um toque adiantado ainda vale
const TREME := 0.075                            ## metros que a camera sai do lugar no maior tremor
const JUNTA := deg_to_rad(40.0)                 ## dois Ressecados no mesmo rumo viram uma seta so

var painel := PainelAssistir.new()
var invasao := Invasao.new()
var ajudando := Ajudando.new()
var aberto := false
var replay := false
var na_rua := false                             ## ao vivo, do lado de fora: o direcional anda
var tremor := true                              ## da para desligar: tem gente que enjoa
var mundo: Mundo                                ## o que esta na tela: o de verdade ou o refeito
var _de_verdade: Mundo
var _mapa: Mapa
var _ambiente: Ambiente
var _roca: Roca
var _oficina: Oficina
var _efeitos: Efeitos
var _heroi: Personagem
var _vila: VilaViva
var _foto := {}
var _total := 1                                 ## passos do ataque inteiro
var _velocidade := 1
var _parado := false
var _segue := true                              ## a camera vai sozinha para onde esta a acao
var _camera := Vector2.ZERO
var _largura := 16.0
var _fim := 0.0                                 ## segundos desde que o ultimo saiu
var parado_fora := false                        ## o app saiu da frente: a noite espera
var _segurando := false                         ## o dedo esta no botao grande
var _pedido := 0.0                              ## segundos que faltam para o ultimo toque deixar de valer
var _explicou := false                          ## ja disse por que este toque nao fez nada
var _abalo := 0.0                               ## o tremor de agora, de 0 a 1
var _tempo := 0.0
var _antes_do_replay := Vector2.INF             ## onde a pessoa estava antes de abrir o replay
var _ninguem_mais_ri := false                   ## ja explicou por que o Farelo riu
var _no_compasso := false


func montar(de: Mundo, mapa: Mapa, ambiente: Ambiente, roca: Roca, oficina: Oficina, efeitos: Efeitos, heroi: Personagem, vila: VilaViva) -> void:
	_de_verdade = de
	_mapa = mapa
	_ambiente = ambiente
	_roca = roca
	_oficina = oficina
	_efeitos = efeitos
	_heroi = heroi
	_vila = vila
	ajudando.montar(heroi, efeitos)
	add_child(ajudando)
	invasao.montar(oficina, efeitos)
	invasao.tremeu.connect(_abalar)
	add_child(invasao)
	painel.montar()
	painel.arrastou.connect(_arrastar)
	painel.tocou_pausa.connect(func() -> void:
		if not _tem_noite():
			return
		if mundo.ataque.acabou:
			_ir_para(0)
			_parado = false
		else:
			_parado = not _parado)
	painel.tocou_velocidade.connect(func() -> void: _velocidade = VELOCIDADES[(VELOCIDADES.find(_velocidade) + 1) % VELOCIDADES.size()])
	painel.quis_ir.connect(func(parte: float, soltou: bool) -> void:
		if not _tem_noite() or not replay:
			return
		var p := roundi(parte * _total)
		if soltou or p >= mundo.ataque.passos:  # para tras refaz desde o comeco: so quando soltar o dedo
			_ir_para(p))
	painel.quis_seguir.connect(func() -> void: _segue = true; painel.solta(false))
	painel.quis_reforcar.connect(func() -> void:
		var onde := _camera
		fechar()
		quer_reforcar.emit(onde))
	painel.quis_sair.connect(func() -> void:
		if replay:
			fechar()
		elif aberto:
			parar()
			terminou.emit())
	painel.quis_janela.connect(ver_da_janela)
	painel.quis_rua.connect(ir_para_a_rua)
	painel.apertou.connect(func() -> void: _segurando = true; _pedido = ESPERA_DO_TOQUE; _explicou = false)
	painel.soltou.connect(func() -> void: _segurando = false)
	painel.apitou.connect(_apitar)
	Compasso.bateu.connect(func(_n: int) -> void: _no_compasso = true)


# ------------------------------------------------------------------ abrir e fechar
## Anoiteceu. `em_casa`: a pessoa ja estava la dentro, entao comeca olhando pela janela.
func ao_vivo(em_casa := false) -> void:
	replay = false
	mundo = _de_verdade
	var o := mundo.ataque.onda
	_comecar("Noite de %s" % Hud.por_extenso(mundo.relogio.dia), PainelAssistir.Modo.JANELA if em_casa else PainelAssistir.Modo.RUA)
	na_rua = not em_casa
	if em_casa:
		ajudando.entrar()
	else:
		ajudando.sair()
	var de_onde := " e ".join((o.lados as Array).map(func(l: int) -> String: return Mapa.NOMES[l]))
	painel.falar(("O Grandão está vindo %s!" if o.get("grandao", "") != "" else "Os Ressecados estão vindo %s!") % de_onde, 4.0, _rosto_da_noite())
	Som.tocar("aviso")


## Entra em casa e olha a noite pela janela: camera livre e velocidade.
func ver_da_janela() -> void:
	if not na_rua:
		return
	na_rua = false
	_soltar()
	_camera = _ambiente.alvo()
	_segue = true
	ajudando.entrar()
	_heroi.levar(_mapa.porta())
	painel.ensinar("", "")
	painel.mudar(PainelAssistir.Modo.JANELA)
	Som.tocar("porta")


## Sai pela porta para ajudar.
func ir_para_a_rua() -> void:
	if na_rua or replay or not _tem_noite():
		return
	na_rua = true
	_soltar()
	_velocidade = 1
	ajudando.sair(_mapa.porta())
	painel.mudar(PainelAssistir.Modo.RUA)
	Som.tocar("porta")


func ver_de_novo(foto: Dictionary) -> void:
	replay = true
	na_rua = false
	_foto = foto
	_antes_do_replay = _heroi.lugar()
	# passa a noite uma vez, sem mostrar, para saber quanto dura e onde por os sinais na linha
	_refazer()
	if mundo.ataque == null:                    # foto de uma versao antiga, que as regras de hoje nao reconhecem
		fechar.call_deferred()
		return
	var marcas: Array[Dictionary] = []
	mundo.rapido = true
	for i in mundo.relogio.duracao_noite:       # nunca um laco sem fim
		if mundo.ataque.acabou:
			break
		mundo.passo()
		for f in mundo.ataque.fatos:
			if f.nome in ESTRAGOS:
				marcas.append({passo = mundo.ataque.passos, nome = f.nome})
	_total = maxi(1, mundo.ataque.passos)
	var parte := func(m: Dictionary) -> Dictionary: m.parte = float(m.passo) / _total; return m
	painel.linha.marcas.assign(marcas.map(parte))
	painel.linha.ajudas.assign(_ajudas().map(func(x: Array) -> Dictionary: return {parte = clampf(float(x[0]) / _total, 0.0, 1.0), tipo = StringName(str(x[1]))}))
	painel.linha.queue_redraw()
	_refazer()
	_mostrar_refeito()
	_comecar("Replay da noite %d" % mundo.relogio.dia, PainelAssistir.Modo.REPLAY)
	ajudando.refazer(_ajudas(), _mapa.porta(), 0.0)
	painel.falar("As pegadas mostram por onde eles passaram.", 4.0)


## O que a pessoa fez naquela noite: [passo, tipo, x, y].
func _ajudas() -> Array:
	return _foto.get("ajudas", [])


func _comecar(titulo: String, modo: PainelAssistir.Modo) -> void:
	aberto = true
	_velocidade = 1
	_parado = false
	_segue = true
	_fim = 0.0
	_abalo = 0.0
	_ninguem_mais_ri = false
	_soltar()
	var lados: Array = mundo.ataque.onda.lados
	_camera = Vector2(Mapa.RUMO[lados[0]].x * 9.0, Mapa.RUMO[lados[0]].y * 6.0)
	if lados.size() > 1:
		_camera = Vector2.ZERO
	_largura = RUA
	if not mundo.na_noite.is_connected(_narrar):
		mundo.na_noite.connect(_narrar)
	_vila.recolher(true)
	invasao.ligar(mundo)
	painel.contar(mundo.estrago.cairam, mundo.estrago.vieram)
	painel.abrir(titulo, modo, _rosto_da_noite())


func _rosto_da_noite() -> String:
	return "grandao" if mundo.ataque.onda.get("grandao", "") != "" else "farelo"


## Ao vivo: some da tela, e a noite segue nas regras.
func parar() -> void:
	aberto = false
	na_rua = false
	_soltar()
	_abalo = 0.0
	_tremer(0.0)
	painel.hide()
	ajudando.largar()
	_vila.recolher(false)
	if mundo != null and mundo.na_noite.is_connected(_narrar):
		mundo.na_noite.disconnect(_narrar)
	invasao.ligar(null)


func fechar() -> void:
	parar()
	if replay:
		_roca.ligar(_de_verdade)
		_oficina.ligar(_de_verdade)
		if _antes_do_replay != Vector2.INF:
			_heroi.levar(_antes_do_replay)
			_antes_do_replay = Vector2.INF
	replay = false
	mundo = null
	fechou.emit()


func _refazer() -> void:
	mundo = _mapa.mundo(_de_verdade.ajustes)
	var f := _foto.duplicate()
	f.ate = mundo.relogio.duracao_dia           # a foto e do instante em que anoiteceu: comeca dali, sem dar um passo a mais
	mundo.de_dados(f)


func _tem_noite() -> bool:
	return aberto and mundo != null and mundo.ataque != null


func _mostrar_refeito() -> void:
	_roca.ligar(mundo)
	_oficina.ligar(mundo)
	mundo.na_noite.connect(_narrar)
	invasao.ligar(mundo)


func _ir_para(passo: int) -> void:
	if passo < mundo.ataque.passos:
		mundo.na_noite.disconnect(_narrar)
		_refazer()
		_mostrar_refeito()
	mundo.rapido = true
	while mundo.ataque.passos < passo and not mundo.ataque.acabou:
		mundo.passo()
	mundo.rapido = false
	_fim = 0.0
	_abalo = 0.0
	painel.contar(mundo.estrago.cairam, mundo.estrago.vieram)
	invasao.ressecados.esquecer()
	ajudando.pular(mundo.ataque.passos)
	_roca.refazer()
	_oficina.refazer()


# ------------------------------------------------------------------ cada quadro
func _process(delta: float) -> void:
	if not aberto or parado_fora:
		return
	var anda := not _parado and not mundo.ataque.acabou
	if anda:
		var d := delta * _velocidade
		if replay:
			for i in mundo.relogio.medir(d):
				if not mundo.ataque.acabou:
					mundo.passo()
		else:
			mundo.correr(d)
	if not replay:
		quadro.emit(delta)
	if mundo.ataque == null:                    # a noite acabou junto com o ataque
		fechar()
		return
	if mundo.ataque.acabou:
		_fim += delta
		if not replay and _fim > 2.6:
			parar()
			terminou.emit()
			return
	if replay:
		ajudando.guiar(mundo.ataque, mundo.ataque.passos + mundo.relogio.resto(), _velocidade, delta if anda else 0.0)
	elif na_rua:
		_ajudar(delta)
	invasao.gente = _heroi.lugar() if ajudando.fora else Vector2.INF
	invasao.desenhar(mundo.relogio.resto(), delta)
	painel.andar(mundo.ataque.passos, _total, _parado or mundo.ataque.acabou, _velocidade)
	if _no_compasso:
		_no_compasso = false
		if not replay:
			painel.setas.mostrar(_confusao(), Time.get_ticks_msec() / 400 % 2 == 0)
	if na_rua:
		_acompanhar(delta)
	else:
		_enquadrar(delta)
	_tremer(delta)


# ------------------------------------------------------------------ na rua
func _soltar() -> void:
	_segurando = false
	_pedido = 0.0


## O botao grande mostra a ajuda mais perto; apertar faz o gesto, e a regra vale quando a mao encosta.
func _ajudar(delta: float) -> void:
	var a := mundo.ataque
	var aqui := _heroi.lugar()
	var x := mundo.ajuda_possivel(aqui)
	var besta := a._besta_perto(aqui)
	var tipo: StringName = x.get("tipo", &"recarregar" if not besta.is_empty() else &"lanterna")
	painel.mostrar_ajuda(tipo, not x.is_empty(), 0.0 if not x.is_empty() else a.espera(tipo, besta.get("q", Grade.NADA)))
	painel.mostrar_apito(mundo.economia.total("apito"), a.espera(&"apito"))
	# o que a mao vai pegar ganha a marca no chao
	var alvo := ajudando.alvo_de(a, tipo, aqui) if tipo != &"lanterna" and not x.is_empty() else Vector2.INF
	if alvo != Vector2.INF:
		_efeitos.marcar(Grade.centro(x.q), true)
	_ensinar(aqui)
	var tocou := _pedido > 0.0
	_pedido = maxf(_pedido - delta, 0.0)
	if a.acabou or _heroi.ocupado() or not (tocou or _segurando):
		return
	if x.is_empty():
		if tocou and not _explicou:             # diz por que, e o toque ainda vale por um instante
			_explicou = true
			painel.falar(mundo.por_que_nao_ajudar(tipo, aqui), 1.8)
			Som.tocar("erro", -8.0)
		return
	_pedido = 0.0
	ajudando.fazer(tipo, ajudando.alvo_de(a, tipo, aqui), _valer.bind(tipo, aqui))


## A mao encostou. Se andou um pouco no meio do gesto e saiu do alcance, vale o lugar em que o dedo tocou.
func _valer(tipo: StringName, de: Vector2) -> void:
	if not na_rua or not _tem_noite():
		return
	if mundo.ajudar(tipo, _heroi.lugar()) or mundo.ajudar(tipo, de):
		if tipo == &"lanterna":
			ajudando.clarao()
		ajudou.emit()


func _apitar() -> void:
	if not na_rua or not _tem_noite() or _heroi.ocupado():
		return
	var aqui := _heroi.lugar()
	var nao := mundo.por_que_nao_ajudar(&"apito", aqui)
	if nao != "":
		painel.falar(nao, 1.8)
		Som.tocar("erro", -8.0)
		return
	ajudando.fazer(&"apito", aqui + _heroi.frente(), _valer.bind(&"apito", aqui))


## A primeira noite de todas: uma coisa por vez, e o que ja fez conta mesmo se fechou o jogo no meio.
func _ensinar(aqui: Vector2) -> void:
	if int(mundo.ataque.onda.get("qual", 0)) != 1 or mundo.ataque.acabou:
		painel.ensinar("", "")
		return
	var fez := mundo.ajudas.map(func(x: Array) -> String: return str(x[1]))
	var alvo := Vector2.INF
	if not "lanterna" in fez:
		painel.ensinar("lanterna", "Chegue perto de um Farelo e use a lanterna.")
		alvo = _mais_perto(aqui, func(i: int) -> bool: return mundo.ataque.assustavel(i))
	elif not "recarregar" in fez and not "levantar" in fez:
		var a := mundo.ataque
		for q in a.caidas:
			alvo = a._meio_de_pe(q)
		for b in a.bestas:
			if b.pode <= a.passos and (alvo == Vector2.INF or b.p.distance_to(aqui) < alvo.distance_to(aqui)):
				alvo = b.p
		if alvo == Vector2.INF:
			painel.ensinar("lanterna", "Ele volta! Assuste de novo.")
		else:
			var besta := not a._besta_perto(alvo).is_empty()
			painel.ensinar("recarregar" if besta else "levantar", "Agora vá até a besta: ela atira mais rápido." if besta else "Agora levante a cerca que caiu.")
	else:
		painel.ensinar("", "")
	if alvo != Vector2.INF:
		_efeitos.apontar(alvo, 1.9, aqui.distance_to(alvo) > 1.4)


func _mais_perto(aqui: Vector2, serve: Callable) -> Vector2:
	var melhor := Vector2.INF
	for i in mundo.ataque.pos.size():
		if serve.call(i) and mundo.ataque.pos[i].distance_to(aqui) < melhor.distance_to(aqui):
			melhor = mundo.ataque.pos[i]
	return melhor


# ------------------------------------------------------------------ o que esta fora da tela
## Ate tres setas na beirada, cada uma com o rosto de quem mais preocupa naquele rumo.
func _confusao() -> Array[Dictionary]:
	var saida: Array[Dictionary] = []
	var a := mundo.ataque
	var cam := _ambiente.camera
	var area := painel.setas.get_global_rect()
	var meio := area.get_center()
	var tela := area.grow_individual(-10, -118, -10, -10) # atras das fichas de cima tambem nao se ve
	for i in a.pos.size():
		if not a.na_fazenda(i) or (a.estado[i] == Ataque.Estado.FUGINDO and a.carga[i] == 0):
			continue
		var p := cam.unproject_position(Vector3(a.pos[i].x, 0.5, a.pos[i].y))
		if tela.has_point(p):
			continue
		var peso: int = PESO[a.tipo[i]] + (3 if a.carga[i] else 0) + (2 if a.estado[i] in [Ataque.Estado.COMENDO, Ataque.Estado.BATENDO] and not a.na_isca(i) else 0)
		var ang := (p - meio).angle()
		var junto := false
		for s in saida:
			if absf(angle_difference(s.ang, ang)) < JUNTA:
				junto = true
				if peso > s.peso:
					s.merge({peso = peso, ang = ang, icone = ROSTO[a.tipo[i]]}, true)
				break
		if not junto:
			saida.append({peso = peso, ang = ang, icone = ROSTO[a.tipo[i]]})
	saida.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.peso > y.peso)
	saida = saida.slice(0, 3)
	for s in saida:
		s.rumo = Vector2.from_angle(s.ang)
		s.onde = _na_beirada(s.rumo, area.size)
		s.grave = s.peso >= 3
	return saida


## Onde o rumo corta a beirada livre: abaixo das fichas, longe do direcional e do botao grande.
func _na_beirada(rumo: Vector2, tam: Vector2) -> Vector2:
	var livre := Rect2(66, 158, tam.x - 132, tam.y - 158 - 66)
	var meio := tam * 0.5
	var t := INF
	if absf(rumo.x) > 0.001:
		t = minf(t, ((livre.end.x if rumo.x > 0.0 else livre.position.x) - meio.x) / rumo.x)
	if absf(rumo.y) > 0.001:
		t = minf(t, ((livre.end.y if rumo.y > 0.0 else livre.position.y) - meio.y) / rumo.y)
	var p := meio + rumo * t
	var baixo := tam.y - 300.0
	if p.y > baixo:
		if p.x > tam.x - 430.0:                 # o canto do polegar direito
			p = Vector2(livre.end.x, baixo) if p.x > tam.x - 160.0 else Vector2(tam.x - 430.0, p.y)
		elif p.x < 330.0 and na_rua:            # e o do esquerdo
			p = Vector2(livre.position.x, baixo) if p.x < 160.0 else Vector2(330.0, p.y)
	return p


# ------------------------------------------------------------------ a camera
## Na rua: segue a pessoa. Com o Grandao perto, abre e chega um pouco para o lado dele, para ele caber inteiro.
func _acompanhar(delta: float) -> void:
	var onde := _heroi.lugar() + _ambiente.adianto
	var largura := RUA
	var a := mundo.ataque
	for i in a.pos.size():
		if a.tipo[i] == Ataque.Tipo.GRANDAO and a.na_fazenda(i):
			var d := a.pos[i] + Vector2(0, -1.4) - onde # os 3 metros dele sobem na tela
			var perto := smoothstep(13.0, 8.0, d.length())
			onde += (d * 0.45).limit_length(3.6) * perto
			largura = lerpf(RUA, RUA_LARGA, perto)
			break
	var ate := _ambiente.limite
	_ambiente.assistir(onde.clamp(ate.position, ate.end), largura, delta, 4.0 if largura == RUA else 2.5)


## Abre a camera so o quanto precisa para caber quem esta na fazenda.
func _enquadrar(delta: float) -> void:
	if _segue:
		var caixa := Rect2()
		var tem := false
		var a := mundo.ataque
		for i in a.pos.size():
			if a.estado[i] in [Ataque.Estado.ESPERANDO, Ataque.Estado.FORA] or (a.estado[i] == Ataque.Estado.FUGINDO and _ha_quem_ameace()):
				continue
			caixa = caixa.expand(a.pos[i]) if tem else Rect2(a.pos[i], Vector2.ZERO)
			if a.tipo[i] == Ataque.Tipo.GRANDAO: # a cabeca dele fica 3 m acima, e em cima estao as fichas
				caixa = caixa.expand(a.pos[i] + Vector2(0, -4.5))
			tem = true
		if tem:
			if replay and ajudando.fora and caixa.get_center().distance_to(_heroi.lugar()) < 14.0:
				caixa = caixa.expand(_heroi.lugar())
			var ate := _ate_onde(7.0)
			_camera = caixa.get_center().clamp(ate.position, ate.end)
			_largura = clampf(maxf(caixa.size.x + 7.0, (caixa.size.y + 5.0) * 2.0), 16.0, 28.0)
			if replay:                          # a linha do tempo cobre a parte de baixo
				_camera.y += _largura * 0.07
	_ambiente.assistir(_camera, _largura, delta, 1.6 if _segue else 12.0)


## Ate onde a camera vai: a fazenda viva inteira, menos a margem. Com a fazenda do comeco da o mesmo de antes.
func _ate_onde(margem: float) -> Rect2:
	var c := mundo.terras.contorno()
	var de := Grade.centro(c.position) - Vector2(0.5, 0.5)
	return Rect2(de, Vector2(c.size)).grow_individual(-margem, -margem + 2.0, -margem, -margem + 2.0)


func _ha_quem_ameace() -> bool:
	for e in mundo.ataque.estado:
		if e in [Ataque.Estado.ANDANDO, Ataque.Estado.BATENDO, Ataque.Estado.COMENDO]:
			return true
	return false


func _arrastar(de: Vector2, para: Vector2) -> void:
	if na_rua:
		return
	if _segue:
		_segue = false
		_camera = _ambiente.alvo()
		painel.solta(true)
	var ate := _ate_onde(3.0)
	_camera = (_camera + _ambiente.no_chao(de) - _ambiente.no_chao(para)).clamp(ate.position, ate.end)


## Um baque: some com a distancia, e nunca soma mais que um tremor inteiro.
func _abalar(quanto: float, onde: Vector2) -> void:
	_abalo = maxf(_abalo, quanto * clampf(1.15 - _ambiente.alvo().distance_to(onde) / 16.0, 0.0, 1.0))


## De leve: ao quadrado, para o passo quase nao aparecer e a queda aparecer bem. So mexe o quadro, o alvo da camera nao sai do lugar.
func _tremer(delta: float) -> void:
	_tempo += delta
	_abalo = maxf(_abalo - delta * 1.7, 0.0)
	var q := _abalo * _abalo * TREME if tremor else 0.0
	_ambiente.camera.h_offset = q * (sin(_tempo * 41.0) + sin(_tempo * 67.0 + 1.3)) * 0.5
	_ambiente.camera.v_offset = q * (sin(_tempo * 53.0 + 0.7) + sin(_tempo * 79.0)) * 0.5


# ------------------------------------------------------------------ o que aconteceu
func _narrar(f: Dictionary) -> void:
	var t: int = mundo.ataque.tipo[f.quem] if f.has("quem") else 0
	match f.nome:
		&"entrou":
			var g := str(mundo.ataque.onda.get("grandao", ""))
			if t == Ataque.Tipo.GRANDAO and GRANDAO.has(g):
				painel.falar("O Grandão %s chegou! %s" % [GRANDAO[g], MANHA[g]], 5.0, "grandao")
				_abalar(0.9, _ambiente.alvo())
				Som.tocar("grandao_bate")
		&"comeu":
			painel.falar(QUEM[t] + " comeu um pé de %s." % mundo.ajustes.cultivo(f.cultivo).nome.to_lower(), 3.0, "planta_perdida")
		&"rachou":
			painel.falar(QUEM[t] + " rachou uma máquina: %s." % mundo.ajustes.construcao(mundo.obras.em(f.q).id).nome.to_lower(), 3.0, "maquina_rachada")
		&"quebrou":
			var o := mundo.obras.em(f.q)
			painel.falar("Comeram a isca inteira." if o.id == "isca" else "Derrubaram uma cerca." if o.id == "cerca" else "Derrubaram: %s." % mundo.ajustes.construcao(o.id).nome.to_lower())
		&"roubou":
			if f.has("item"):
				painel.falar("Um Farelo levou %s do caixote." % mundo.ajustes.itens()[f.item].nome.to_lower(), 3.0, "caixote")
		&"pegou":
			if f.get("item", "") != "":
				painel.falar("Uma Poeira pegou %s! Espante para ela largar." % mundo.ajustes.itens()[f.item].nome.to_lower(), 3.0, "poeira")
		&"levou":
			if f.has("item"):
				painel.falar("Uma Poeira levou %s %s." % [mundo.ajustes.itens()[f.item].nome.to_lower(), DE_ONDE.get(f.de, "")], 3.0, "poeira")
		&"soltou":
			if f.has("item"):
				painel.falar("A Poeira largou %s!" % mundo.ajustes.itens()[f.item].nome.to_lower(), 3.0, "poeira")
		&"congelou":
			painel.falar("O Grandão congelou uma besta! Recarregue para quebrar o gelo.", 3.5, "grandao")
		&"riu":
			if not _ninguem_mais_ri:
				_ninguem_mais_ri = true
				painel.falar("Esse já perdeu o medo da lanterna.", 3.0, ROSTO[t])
		&"filhote":
			painel.contar(mundo.estrago.cairam, mundo.estrago.vieram)
		&"caiu":
			if t == Ataque.Tipo.GRANDAO:
				painel.falar("O Grandão caiu!", 4.0, "grandao")
			painel.contar(mundo.estrago.cairam, mundo.estrago.vieram)
		&"acabou":
			var e := mundo.estrago
			if e.cairam == e.vieram and e.plantas + e.maquinas + e.itens == 0:
				painel.falar("Nenhum passou!", 5.0, "estrela")
				Som.tocar("defendeu")
				if na_rua and not _heroi.ocupado():
					_heroi.agir(&"comemorar", _heroi.lugar() + Vector2(0, 1), "Lanterna", Callable())
			else:
				painel.falar("Acabou. %d de %d caíram." % [e.cairam, e.vieram], 5.0, _rosto_da_noite())
				if e.plantas + e.maquinas > 0:
					Som.tocar("estrago")
