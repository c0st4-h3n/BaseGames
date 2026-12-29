class_name Assistir
extends Node3D
## Ver um ataque: ao vivo, de noite, ou de novo, no replay. O replay nao e gravacao de video: refaz a noite a partir da
## foto do anoitecer, com as mesmas regras, e por isso mostra exatamente o que aconteceu.

signal terminou                                 ## ao vivo: o ultimo saiu, ou a pessoa quis dormir
signal fechou                                   ## saiu do replay
signal quer_reforcar(onde: Vector2)
signal quadro(delta: float)                     ## um quadro do ataque ao vivo, para o relatorio

const VELOCIDADES := [1, 2, 4]
const ESTRAGOS := [&"comeu", &"rachou", &"quebrou", &"roubou", &"levou"]
const QUEM := ["Um Farelo", "Um Torrão", "Uma Casca", "Uma Poeira", "O Grandão"] ## por Ataque.Tipo
const DE_ONDE := {"caixote": "do caixote", "mesa": "da mesa", "banca": "da banca"}

var painel := PainelAssistir.new()
var invasao := Invasao.new()
var aberto := false
var replay := false
var mundo: Mundo                                ## o que esta na tela: o de verdade ou o refeito
var _de_verdade: Mundo
var _mapa: Mapa
var _ambiente: Ambiente
var _roca: Roca
var _oficina: Oficina
var _foto := {}
var _total := 1                                 ## passos do ataque inteiro
var _velocidade := 1
var _parado := false
var _segue := true                              ## a camera vai sozinha para onde esta a acao
var _camera := Vector2.ZERO
var _largura := 16.0
var _fim := 0.0                                 ## segundos desde que o ultimo saiu
var _cairam := 0
var parado_fora := false                        ## o app saiu da frente: a noite espera


func montar(de: Mundo, mapa: Mapa, ambiente: Ambiente, roca: Roca, oficina: Oficina, efeitos: Efeitos) -> void:
	_de_verdade = de
	_mapa = mapa
	_ambiente = ambiente
	_roca = roca
	_oficina = oficina
	invasao.montar(oficina, efeitos)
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
		if not _tem_noite():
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
		else:
			parar()
			terminou.emit())


# ------------------------------------------------------------------ abrir e fechar
func ao_vivo() -> void:
	replay = false
	mundo = _de_verdade
	_comecar("Noite %d" % mundo.relogio.dia)
	var o := mundo.ataque.onda
	var de_onde := " e ".join((o.lados as Array).map(func(l: int) -> String: return Mapa.NOMES[l]))
	painel.falar(("O Grandão está vindo %s!" if o.get("grandao", "") != "" else "Os Ressecados estão vindo %s!") % de_onde, 4.0)
	Som.tocar("aviso")


func ver_de_novo(foto: Dictionary) -> void:
	replay = true
	_foto = foto
	# passa a noite uma vez, sem mostrar, para saber quanto dura e onde por os sinais na linha
	_refazer()
	var marcas: Array[Dictionary] = []
	mundo.rapido = true
	for i in mundo.relogio.duracao_noite:       # nunca um laco sem fim
		if mundo.ataque.acabou:
			break
		mundo.passo()
		for f in mundo.ataque.fatos:
			if f.nome in ESTRAGOS:
				marcas.append({passo = mundo.ataque.passos, nome = f.nome})
	_total = mundo.ataque.passos
	painel.linha.marcas.assign(marcas.map(func(m: Dictionary) -> Dictionary: return {parte = float(m.passo) / _total, nome = m.nome}))
	painel.linha.queue_redraw()
	_refazer()
	_mostrar_refeito()
	_comecar("Replay da noite %d" % mundo.relogio.dia)
	painel.falar("As pegadas mostram por onde eles passaram.", 4.0)


func _comecar(titulo: String) -> void:
	aberto = true
	_velocidade = 1
	_parado = false
	_segue = true
	_fim = 0.0
	_cairam = 0
	var lados: Array = mundo.ataque.onda.lados
	_camera = Vector2(Mapa.RUMO[lados[0]].x * 9.0, Mapa.RUMO[lados[0]].y * 6.0)
	if lados.size() > 1:
		_camera = Vector2.ZERO
	_largura = 18.0
	if not mundo.na_noite.is_connected(_narrar):
		mundo.na_noite.connect(_narrar)
	invasao.ligar(mundo)
	painel.contar(0, mundo.ataque.pos.size())
	painel.abrir(titulo, replay)


## Ao vivo: some da tela, e a noite segue nas regras.
func parar() -> void:
	aberto = false
	painel.hide()
	if mundo != null and mundo.na_noite.is_connected(_narrar):
		mundo.na_noite.disconnect(_narrar)
	invasao.ligar(null)


func fechar() -> void:
	parar()
	if replay:
		_roca.ligar(_de_verdade)
		_oficina.ligar(_de_verdade)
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
	painel.contar(mundo.estrago.cairam, mundo.estrago.vieram)
	_roca.refazer()
	_oficina.refazer()


# ------------------------------------------------------------------ cada quadro
func _process(delta: float) -> void:
	if not aberto or parado_fora:
		return
	if not _parado and not mundo.ataque.acabou:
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
	invasao.desenhar(mundo.relogio.resto())
	painel.andar(mundo.ataque.passos, _total, _parado or mundo.ataque.acabou, _velocidade)
	_enquadrar(delta)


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
			tem = true
		if tem:
			var ate := _ate_onde(7.0)
			_camera = caixa.get_center().clamp(ate.position, ate.end)
			_largura = clampf(maxf(caixa.size.x + 7.0, (caixa.size.y + 5.0) * 2.0), 16.0, 28.0)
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
	if _segue:
		_segue = false
		_camera = _ambiente.alvo()
		painel.solta(true)
	var ate := _ate_onde(3.0)
	_camera = (_camera + _ambiente.no_chao(de) - _ambiente.no_chao(para)).clamp(ate.position, ate.end)


func _narrar(f: Dictionary) -> void:
	match f.nome:
		&"comeu":
			painel.falar(QUEM[mundo.ataque.tipo[f.quem]] + " comeu um pé de %s." % mundo.ajustes.cultivo(f.cultivo).nome.to_lower())
		&"rachou":
			painel.falar(QUEM[mundo.ataque.tipo[f.quem]] + " rachou o %s." % mundo.ajustes.construcao(mundo.obras.em(f.q).id).nome.to_lower())
		&"quebrou":
			var o := mundo.obras.em(f.q)
			painel.falar("Comeram a isca inteira." if o.id == "isca" else "Derrubaram uma cerca." if o.id == "cerca" else "Derrubaram: %s." % mundo.ajustes.construcao(o.id).nome.to_lower())
		&"roubou":
			if f.has("item"):
				painel.falar("Um Farelo levou %s do caixote." % mundo.ajustes.itens()[f.item].nome.to_lower())
		&"levou":
			if f.has("item"):
				painel.falar("Uma Poeira levou %s %s." % [mundo.ajustes.itens()[f.item].nome.to_lower(), DE_ONDE.get(f.de, "")])
		&"soltou":
			if f.has("item"):
				painel.falar("A Poeira largou %s!" % mundo.ajustes.itens()[f.item].nome.to_lower())
		&"congelou":
			painel.falar("O Grandão congelou uma besta!")
		&"filhote", &"caiu":
			if mundo.ataque.tipo[f.quem] == Ataque.Tipo.GRANDAO:
				painel.falar("O Grandão caiu!", 4.0)
			painel.contar(mundo.estrago.cairam, mundo.estrago.vieram)
		&"acabou":
			var e := mundo.estrago
			if e.cairam == e.vieram and e.plantas + e.maquinas + e.itens == 0:
				painel.falar("Nenhum passou!", 5.0)
				Som.tocar("defendeu")
			else:
				painel.falar("Acabou. %d de %d caíram." % [e.cairam, e.vieram], 5.0)
				if e.plantas + e.maquinas > 0:
					Som.tocar("estrago")
