extends Node
## Toca os sons pelo nome do arquivo em res://som. Se faltar um, o jogo segue sem ele.

const VOZES := 12                               ## quantos efeitos ao mesmo tempo
const IGUAIS := 3                               ## quantos do mesmo nome ao mesmo tempo: o quarto toma o lugar do mais velho
const BOCAS := 3                                ## so da fala: conversa nunca rouba a vez de um efeito, nem o contrario
## Nomes com mais de uma gravacao: passo_1, passo_2...
const VARIOS := {passo = 3, cavar = 2, colher = 3, grandao_passo = 2, bater_palma = 2, casca_rola = 2,
	machado = 3, picareta = 3, martelo_joao = 3, catavento = 2}
## Milissegundos ate o mesmo som poder tocar de novo. Sem linha aqui, so nao empilha (45).
const DESCANSO := {esguicho = 700, casca_rola = 600, poeira_voa = 900, isca_come = 350, grandao_passo = 250,
	coracao = 200, pedido = 1500, presente = 400, conquista = 1500, subiu_nivel = 1500, morador_chegou = 3000, estacao = 3000, terra_revive = 3000, bater_palma = 500, porta = 300,
	arvore_cai = 250, assobio_joao = 9000, casa_cresce = 1500, catavento = 700, cuco = 900}
## Os que tem nota: mudar o tom de leve desafinaria contra a musica.
const AFINADOS := ["presente", "coracao", "subiu_nivel", "carta", "pedido", "pedido_feito", "terra_revive", "estacao", "lanterna", "foto", "morador_chegou", "conquista",
	"assobio_joao", "casa_cresce", "cuco"]

## O jeito de falar de cada vizinho.
## letras: quantas aparecem por segundo · passo: segundos entre silabas · junto: silabas ate respirar · respiro: segundos a mais nessa hora
## volume: decibeis · solto: quanto o tom passeia · fim: tom da ultima silaba (acima de 1 parece pergunta ou oferta)
const FALAS := {
	capivara = {letras = 26.0, passo = 0.165, junto = 5, respiro = 0.16, volume = -2.0, solto = 0.05, fim = 0.90},
	tatu = {letras = 28.0, passo = 0.130, junto = 3, respiro = 0.22, volume = -3.0, solto = 0.04, fim = 0.86},
	angola = {letras = 40.0, passo = 0.082, junto = 9, respiro = 0.09, volume = -6.5, solto = 0.08, fim = 1.08},
	tamandua = {letras = 21.0, passo = 0.205, junto = 4, respiro = 0.24, volume = -1.5, solto = 0.06, fim = 0.94},
	quati = {letras = 36.0, passo = 0.100, junto = 7, respiro = 0.12, volume = -4.5, solto = 0.09, fim = 1.16},
	arara = {letras = 30.0, passo = 0.145, junto = 5, respiro = 0.18, volume = -3.5, solto = 0.12, fim = 0.84},
	tucano = {letras = 25.0, passo = 0.150, junto = 4, respiro = 0.30, volume = -2.5, solto = 0.06, fim = 1.06},
	sapo = {letras = 27.0, passo = 0.170, junto = 4, respiro = 0.17, volume = -2.5, solto = 0.07, fim = 1.10},
	preguica = {letras = 17.0, passo = 0.330, junto = 3, respiro = 0.45, volume = 0.0, solto = 0.04, fim = 0.82},
	onca = {letras = 30.0, passo = 0.135, junto = 4, respiro = 0.15, volume = -3.5, solto = 0.04, fim = 0.88},
	jabuti = {letras = 22.0, passo = 0.175, junto = 6, respiro = 0.34, volume = -2.0, solto = 0.05, fim = 0.92},
	lobo = {letras = 19.0, passo = 0.230, junto = 3, respiro = 0.38, volume = -1.0, solto = 0.03, fim = 0.86},
	joao = {letras = 29.0, passo = 0.140, junto = 5, respiro = 0.20, volume = -3.0, solto = 0.07, fim = 0.94},
	galinha = {letras = 33.0, passo = 0.118, junto = 8, respiro = 0.10, volume = -4.0, solto = 0.11, fim = 1.14},
	vaca = {letras = 18.0, passo = 0.265, junto = 3, respiro = 0.42, volume = -1.0, solto = 0.03, fim = 0.88},
	ovelha = {letras = 23.0, passo = 0.170, junto = 4, respiro = 0.28, volume = -2.5, solto = 0.05, fim = 1.04},
}
const SILABAS := 4
const ABAIXA := 0.6                             ## a musica encolhe para 60% enquanto alguem fala

## Musica sem parar cansa. Depois de uns minutos ela some devagar, ficam os passarinhos, e volta.
const TOCA := 130.0                             ## pelo menos tantos segundos, sempre em voltas inteiras
const DESCANSA := 40.0
const SOME := 6.0
const SEM_DESCANSO := ["musica_ataque", "musica_grandao", "musica_fim"]
const LEMBRA := 90.0                            ## saiu de casa e voltou antes disso: a musica continua de onde estava

var _vozes: Array[AudioStreamPlayer] = []
var _nomes: Array[String] = []                  ## o que cada voz esta tocando
var _bocas: Array[AudioStreamPlayer] = []
var _musica: Array[AudioStreamPlayer] = []      ## duas, para uma entrar enquanto a outra sai
var _ambiente: Array[AudioStreamPlayer] = []
var _lacos: Dictionary[String, AudioStreamPlayer] = {}
var _guardados: Dictionary[String, AudioStream] = {}
var _ultimo: Dictionary[String, int] = {}       ## quando cada som tocou, para nao empilhar vinte iguais
var _qual := {musica = "", ambiente = ""}
var _muda: Dictionary[AudioStreamPlayer, Tween] = {} ## a subida ou descida de cada tocador: uma so por vez
var _parou: Dictionary[String, Array] = {}      ## musica -> [segundo onde estava, quando saiu]
var _encolhe: Tween

var _quem := ""                                 ## quem esta falando
var _agudo := 1.0
var _falta := 0.0                               ## segundos de fala que faltam
var _proxima := 0.0                             ## segundos ate a proxima silaba
var _no_folego := 0                             ## silabas ate respirar
var _silaba := 0
var _boca := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for nome: String in ["Efeitos", "Musica"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, nome)
	var teto := AudioEffectHardLimiter.new()     # dez sons juntos passam do maximo: aqui eles sao segurados sem chiar
	teto.ceiling_db = -1.0
	AudioServer.add_bus_effect(0, teto)
	for i in VOZES:
		_vozes.append(_tocador(&"Efeitos"))
		_nomes.append("")
	for i in BOCAS:
		_bocas.append(_tocador(&"Efeitos"))
	for i in 2:
		_musica.append(_tocador(&"Musica"))
		_ambiente.append(_tocador(&"Efeitos"))
	set_process(false)


func _tocador(canal: StringName) -> AudioStreamPlayer:
	var t := AudioStreamPlayer.new()
	t.bus = canal
	add_child(t)
	return t


func ligar(canal: StringName, sim: bool) -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index(canal), not sim)


## `volume` em decibeis. `varia` muda um pouco o tom a cada vez, para nao cansar.
func tocar(nome: String, volume := 0.0, varia := 0.06) -> void:
	var agora := Time.get_ticks_msec()
	if agora - _ultimo.get(nome, -100000) < DESCANSO.get(nome, 45):
		return
	_ultimo[nome] = agora
	var som := _pegar("%s_%d" % [nome, randi_range(1, VARIOS[nome])] if VARIOS.has(nome) else nome)
	if som == null:
		return
	if nome in AFINADOS:
		varia = 0.0
	var i := _vaga(nome)
	_nomes[i] = nome
	var voz := _vozes[i]
	voz.stream = som
	voz.volume_db = volume
	voz.pitch_scale = randf_range(1.0 - varia, 1.0 + varia)
	voz.play()


## Uma voz livre. Se nao houver, ou se ja houver muitos iguais, a mais velha.
func _vaga(nome: String) -> int:
	var livre := -1
	var velha := 0
	var velha_igual := -1
	var iguais := 0
	for i in VOZES:
		if not _vozes[i].playing:
			livre = i
			continue
		var idade := _vozes[i].get_playback_position()
		if idade > _vozes[velha].get_playback_position():
			velha = i
		if _nomes[i] == nome:
			iguais += 1
			if velha_igual < 0 or idade > _vozes[velha_igual].get_playback_position():
				velha_igual = i
	if iguais >= IGUAIS:
		return velha_igual
	return livre if livre >= 0 else velha


## O vizinho tagarela enquanto o texto aparece. Devolve quantos segundos vai levar: e o tempo de mostrar as `letras`.
## `agudo` acima de 1 e a mesma voz numa garganta menor: os parentes.
func falar(id: String, letras: int, agudo := 1.0) -> float:
	calar()
	if not FALAS.has(id) or letras <= 0:
		return 0.0
	for k in SILABAS:
		_pegar("voz_%s_%d" % [id, k + 1])       # tudo na mao antes da primeira silaba
	_quem = id
	_agudo = agudo
	_falta = letras / letras_por_segundo(id)
	_proxima = 0.0
	_no_folego = FALAS[id].junto
	_encolher(true)
	set_process(true)
	return _falta


## Boca fechada na hora: quem le tocou para adiantar o texto.
func calar() -> void:
	_terminar()
	for b in _bocas:
		b.stop()


func falando() -> bool:
	return _quem != ""


## A velocidade do texto de cada um: a angola despeja, a preguica... demora.
func letras_por_segundo(id: String) -> float:
	return FALAS[id].letras if FALAS.has(id) else 28.0


func _process(delta: float) -> void:
	_falta -= delta
	_proxima -= delta
	if _falta <= 0.0:
		_terminar()
	elif _proxima <= 0.0:
		_dizer(FALAS[_quem])


func _dizer(f: Dictionary) -> void:
	var ultima: bool = _falta <= f.passo * 1.5
	_no_folego -= 1
	_silaba = (_silaba + randi_range(1, SILABAS - 1)) % SILABAS     # nunca a mesma duas vezes seguidas
	_boca = (_boca + 1) % BOCAS
	var b := _bocas[_boca]
	b.stream = _pegar("voz_%s_%d" % [_quem, _silaba + 1])
	b.volume_db = f.volume + randf_range(-1.5, 0.5)
	b.pitch_scale = (f.fim if ultima else randf_range(1.0 - f.solto, 1.0 + f.solto) + 0.012 * _no_folego) * _agudo     # a voz cai ate o respiro
	if b.stream != null:
		b.play()
	_proxima = f.passo * randf_range(0.92, 1.08)
	if _no_folego <= 0:
		_no_folego = maxi(2, f.junto + randi_range(-1, 1))
		_proxima += f.respiro


func _terminar() -> void:
	if _quem != "":
		_quem = ""
		_encolher(false)
	set_process(false)


func _encolher(sim: bool) -> void:
	if _encolhe != null:
		_encolhe.kill()
	_encolhe = create_tween()
	var canal := AudioServer.get_bus_index(&"Musica")
	_encolhe.tween_method(func(v: float) -> void: AudioServer.set_bus_volume_linear(canal, v), AudioServer.get_bus_volume_linear(canal), ABAIXA if sim else 1.0, 0.25 if sim else 0.7)


## Troca a musica com calma. Vazio para. Se nao houver a especifica, toca a geral: dia_outono -> dia.
func musica(nome: String, segundos := 1.6) -> void:
	_trocar("musica", _musica, nome, segundos)


func ambiente(nome: String, segundos := 2.5) -> void:
	_trocar("ambiente", _ambiente, nome, segundos)


## Barulho que fica enquanto dura: moinho girando, forno aceso.
func laco(nome: String, ligado: bool, volume := -8.0) -> void:
	if not _lacos.has(nome):
		if not ligado:
			return
		var t := _tocador(&"Efeitos")
		t.stream = _pegar(nome)
		_lacos[nome] = t
	var t := _lacos[nome]
	t.volume_db = volume
	if ligado and not t.playing and t.stream != null:
		t.play()
	elif not ligado and t.playing:
		t.stop()


## O nome do arquivo que serve para este pedido, do mais especifico ao mais geral. Vazio se nenhum.
func _servir(tipo: String, nome: String) -> String:
	while nome != "":
		if _pegar(tipo + "_" + nome) != null:
			return tipo + "_" + nome
		nome = nome.substr(0, maxi(nome.rfind("_"), 0))
	return ""


func _trocar(tipo: String, par: Array[AudioStreamPlayer], pedido: String, segundos: float) -> void:
	var nome := _servir(tipo, pedido)
	if nome == _qual[tipo] or (nome == "" and pedido != ""):     # pediram o que nao existe: fica a que esta tocando
		return
	var antes: String = _qual[tipo]
	_qual[tipo] = nome
	var sai := par[0]
	par.reverse()
	var entra := par[0]
	if sai.playing:
		_parou[antes] = [sai.get_playback_position(), Time.get_ticks_msec()]
		var t := _mudar(sai)
		t.tween_property(sai, "volume_linear", 0.0, segundos).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		t.tween_callback(sai.stop)
	else:
		_mudar(sai).kill()                       # estava no descanso: nao volta mais
	if nome == "":
		return
	var som := _pegar(nome)
	if not (entra.playing and entra.stream == som):              # se ainda estava saindo, so sobe de novo
		entra.stop()
		entra.stream = som
		entra.volume_linear = 0.0
		entra.play(_onde_parou(nome))
	_subir(entra, nome, segundos)


## Sobe o volume e, se for musica de ficar ouvindo, marca o descanso.
func _subir(t: AudioStreamPlayer, nome: String, segundos: float) -> void:
	var m := _mudar(t)
	m.tween_property(t, "volume_linear", 1.0, segundos).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	if not nome.begins_with("musica_") or nome in SEM_DESCANSO:
		return
	var volta := t.stream.get_length()
	var toca := ceilf(TOCA / volta) * volta - t.get_playback_position()
	m.tween_interval(maxf(toca - segundos - SOME, 1.0))
	m.tween_property(t, "volume_linear", 0.0, SOME).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	m.tween_callback(t.stop)
	m.tween_interval(DESCANSA)
	m.tween_callback(func() -> void:
		t.play()
		_subir(t, nome, 1.0))


func _mudar(t: AudioStreamPlayer) -> Tween:
	if _muda.has(t):
		_muda[t].kill()
	_muda[t] = create_tween()
	return _muda[t]


func _onde_parou(nome: String) -> float:
	if nome in SEM_DESCANSO or not _parou.has(nome) or Time.get_ticks_msec() - _parou[nome][1] > LEMBRA * 1000.0:
		return 0.0
	return _parou[nome][0]


func _exit_tree() -> void:
	for t in get_children():
		(t as AudioStreamPlayer).stop()


func _pegar(nome: String) -> AudioStream:
	if not _guardados.has(nome):
		_guardados[nome] = null
		for fim: String in ["wav", "ogg"]:
			var c := "res://som/%s.%s" % [nome, fim]
			if ResourceLoader.exists(c):
				_guardados[nome] = load(c)
	return _guardados[nome]
