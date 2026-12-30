extends "res://testes/jogo_base.gd"
## O robo que joga como gente: so o dedo na tela. Anda com o direcional, aperta o botao onde ele esta, le o que esta escrito.
## Pode ler o mundo para conferir, nunca para mudar. Enquanto joga, um conferidor olha tudo o que passa pela tela.
##
## Com foto: rode com tela (xvfb-run, sem --headless) e "-- so=jornada fotos=/pasta". Sem tela, a falha escreve o que estava na tela.

const PASSO := 0.5                              ## metros entre dois pontos do caminho
const PALAVRAS := 3.3                           ## por segundo: quem le devagar
const TROPECOS := 5
const PENSA := 18                               ## quadros entre um toque e outro, para quem nao tem pressa

var desistiu := false                           ## tropecou demais: os lacos param
var _tropecos := 0
var relogio := 0                                ## quadros jogados: 60 por segundo de jogo
var toques := 0                                 ## cada vez que um dedo encosta
var defeitos: Dictionary[String, int] = {}      ## frase -> quantas vezes. Cada uma falha uma vez so
var fotos := ""                                 ## pasta das fotos, ou vazio
var ligado := true                              ## o conferidor da tela
var tolerar: Array[String] = []                 ## pedacos de frase de defeito ja relatado, de arquivo de outra frente
var conhecidos: Dictionary[String, int] = {}    ## os tolerados que apareceram: vao para o registro, sem falhar
var marcos: Dictionary[String, Array] = {}      ## fato -> [segundos, dia, toques] da primeira vez
var _dedo_em := {}                              ## dedo -> onde ele estava, em pixels da janela
var caderneta := 0                              ## a conta de quem joga: moedas do comeco, mais e menos os precos lidos na tela
var _riscos: Dictionary[String, Array] = {}     ## esteira de uma obra a outra: o que falta riscar, vazio se acabou
var sem_ordem := 0                              ## vezes em que a dica nao disse o que fazer
var parte := ""                                 ## so esta parte da jornada longa

var _escuta := Escuta.new()
var _antes := {}                                ## o que havia na tela na olhada passada: so confere o que parou de mexer
var _olhadas: Dictionary[int, bool] = {}
var _andando := false
var _agindo := false                            ## o dedo 1 esta no botao grande
var _malha := AStarGrid2D.new()
var _malha_de := 0
var _n_foto := 0
var _revelar: Array[String] = []                ## fotos por tirar


func _ready() -> void:
	OS.add_logger(_escuta)
	for x in OS.get_cmdline_user_args():
		if x.begins_with("fotos="):
			fotos = x.trim_prefix("fotos=")
			DirAccess.make_dir_recursive_absolute(fotos)
		if x.begins_with("so=") and ":" in x:
			parte = x.get_slice(":", 1)
	if fotos != "" and DisplayServer.get_name() != "headless":
		_desenhar(false)


func _exit_tree() -> void:
	OS.remove_logger(_escuta)
	_desenhar(true)


## So desenha na hora da foto: o resto do tempo joga. Sem placa de video cada quadro custaria 0,2 s.
func _desenhar(sim: bool) -> void:
	RenderingServer.render_loop_enabled = sim
	RenderingServer.viewport_set_update_mode(get_tree().root.get_viewport_rid(), RenderingServer.VIEWPORT_UPDATE_ALWAYS if sim else RenderingServer.VIEWPORT_UPDATE_DISABLED)


# ------------------------------------------------------------------ abrir, fechar, esperar

## Fazenda nova com a semente pedida (0: a que vier). E a unica coisa que o robo escolhe por fora.
func _comecar(semente := 0) -> void:
	seed(semente + 1)
	relogio = 0
	toques = 0
	sem_ordem = 0
	_riscos.clear()
	desistiu = false
	_tropecos = 0
	_andando = false
	_agindo = false
	await _abrir()
	if semente != 0:
		jogo.mundo.semente = semente
	caderneta = jogo.mundo.economia.moedas
	await _quadros(5)


## Como quem mata o jogo e abre de novo: o sistema avisa, o jogo grava, e tudo volta do disco.
func _fechar_o_jogo(avisa := true) -> void:
	_soltar_tudo()
	if avisa:
		jogo.notification(NOTIFICATION_APPLICATION_PAUSED)
	jogo.free()
	await get_tree().process_frame


func _reabrir() -> void:
	_malha_de = 0
	await _abrir(false)


func _quadros(n: int) -> void:
	if desistiu:
		n = mini(n, 1)
	for i in n:
		await get_tree().process_frame
		relogio += 1
		if not is_instance_valid(jogo):
			continue
		while not _revelar.is_empty():
			await _foto(_revelar.pop_front())
		if relogio % 10 == 0:
			_ouvir()
			if ligado and jogo.hud.raiz.is_inside_tree():
				_conferir_tela()
		if relogio % 30 == 0:
			_conferir_mundo()


func _agora() -> float:
	return relogio / 60.0


## Espera a condicao valer. Falso se nao valeu no tempo dado (em quadros).
func _ate(vale: Callable, limite := 600) -> bool:
	for i in limite:
		if vale.call():
			return true
		await _quadros(1)
	return vale.call()


## O tempo de ler uma frase.
func _ler(frase: String) -> void:
	await _quadros(int(maxf(0.6, frase.split(" ", false).size() / PALAVRAS) * 60.0))


## Espera de relogio de verdade: ha telas que ignoram toque por milissegundos, e o teste corre mais que o relogio.
func _calma(ms := 420) -> void:
	var de := Time.get_ticks_msec()
	while Time.get_ticks_msec() - de < ms:
		OS.delay_msec(4)
		await _quadros(1)


# ------------------------------------------------------------------ o dedo

func _na_janela(p: Vector2) -> Vector2:
	return get_viewport().get_final_transform() * p


func _tela() -> Rect2:
	return get_viewport().get_visible_rect()


func _desce(p: Vector2, dedo := 1) -> void:
	_dedo_em[dedo] = _na_janela(p)
	toques += 1
	_encostar(_na_janela(p), true, dedo)


func _sobe(p: Vector2, dedo := 1) -> void:
	_encostar(_na_janela(p), false, dedo)


func _arrasta(p: Vector2, dedo := 1) -> void:
	var e := InputEventScreenDrag.new()
	e.index = dedo
	e.position = _na_janela(p)
	e.relative = e.position - _dedo_em.get(dedo, e.position)      # sem isto a lista nao rola: e ele que o ScrollContainer soma
	e.screen_relative = e.relative
	_dedo_em[dedo] = e.position
	Input.parse_input_event(e)


## Um toque de gente: encosta, treme um pouco, solta.
func _toque(p: Vector2, quadros := 5, dedo := 1) -> void:
	_desce(p, dedo)
	await _quadros(2)
	var treme := Vector2(randf_range(-3, 3), randf_range(-3, 3))
	_arrasta(p + treme, dedo)
	await _quadros(maxi(1, quadros - 2))
	_sobe(p + treme, dedo)
	await _quadros(2)


## Arrasta de um ponto ao outro e solta.
func _riscar(pontos: Array[Vector2], quadros := 14, dedo := 1) -> void:
	_desce(pontos[0], dedo)
	await _quadros(3)
	for i in range(1, pontos.size()):
		for k in quadros:
			_arrasta(pontos[i - 1].lerp(pontos[i], (k + 1.0) / quadros), dedo)
			await _quadros(1)
	await _quadros(3)
	_sobe(pontos[-1], dedo)
	await _quadros(3)


## Dois dedos juntos puxando o chao.
func _com_dois_dedos(de: Vector2, quanto: Vector2) -> void:
	var lado := Vector2(110, 0)
	_desce(de, 1)
	await _quadros(2)
	_desce(de + lado, 2)
	await _quadros(2)
	for k in 16:
		for x: Array in [[1, Vector2.ZERO], [2, lado]]:
			_arrasta(de + x[1] + quanto * (k + 1.0) / 16.0, x[0])
		await _quadros(1)
	_sobe(de + quanto, 1)
	await _quadros(1)
	_sobe(de + lado + quanto, 2)
	await _quadros(4)


func _soltar_tudo() -> void:
	_andar(Vector2.ZERO)
	_largar_botao()


# ------------------------------------------------------------------ o que esta na tela

## Tudo o que aparece: {botoes: [{c, r, texto, textos, ordem, disco}], textos: [{c, r, texto, ordem}]}. `r` e o pedaco que se ve.
func _olhar() -> Dictionary:
	var v := {botoes = [], textos = [], n = 0}
	if is_instance_valid(jogo) and jogo.hud.raiz.is_inside_tree():
		_olhar_em(jogo.hud.raiz, _tela(), 1.0, 0, null, v)
	return v


func _olhar_em(c: Control, corte: Rect2, alfa: float, z: int, botao: Variant, v: Dictionary) -> void:
	if not c.visible:
		return
	alfa *= c.modulate.a
	if alfa * c.self_modulate.a < 0.3 and alfa < 0.3:
		return
	z += c.z_index
	v.n += 1
	var r := c.get_global_rect()
	var dentro := r.intersection(corte)
	var ordem: int = z * 100000 + v.n
	if c is BaseButton and c.mouse_filter != Control.MOUSE_FILTER_IGNORE and dentro.size.x > 1.0 and dentro.size.y > 1.0:
		botao = {c = c, r = dentro, inteiro = r, textos = [], ordem = ordem, rola = corte != _tela()}
		if c is Button and c.text.strip_edges() != "":
			botao.textos.append(_limpo(c.text))
		v.botoes.append(botao)
	elif (c is Label or c is RichTextLabel) and dentro.size.x > 1.0 and dentro.size.y > 1.0:
		var t := _limpo(c.text if c is Label else c.get_parsed_text())
		if t != "":
			v.textos.append({c = c, r = dentro, texto = t, ordem = ordem, corte = corte, botao = botao})
			if botao != null:
				botao.textos.append(t)
	if c.clip_contents:
		corte = corte.intersection(r)
	for f in c.get_children():
		if f is Control:
			_olhar_em(f, corte, alfa, z, botao, v)


static func _limpo(t: String) -> String:
	t = t.replace("\n", " ").replace("\u00a0", " ").strip_edges()
	while "  " in t:
		t = t.replace("  ", " ")
	return t


## Quem recebe o dedo neste ponto: a mesma conta da Godot (Viewport::_gui_find_control_at_pos).
func _quem_pega(p: Vector2) -> Control:
	return _pega_em(jogo.hud.raiz, p)


func _pega_em(c: Control, p: Vector2) -> Control:
	if not c.visible:
		return null
	var tem := c.get_global_rect().has_point(p)
	if not c.clip_contents or tem:
		for i in range(c.get_child_count() - 1, -1, -1):
			var f := c.get_child(i)
			if f is Control and not f.top_level:
				var q := _pega_em(f, p)
				if q != null:
					return q
	return c if tem and c.mouse_filter != Control.MOUSE_FILTER_IGNORE else null


## O dedo neste ponto chega neste controle?
func _alcanca(c: Control, p: Vector2) -> bool:
	var q := _quem_pega(p)
	while q != null:
		if q == c:
			return true
		if q.mouse_filter == Control.MOUSE_FILTER_STOP:
			return false
		q = q.get_parent() as Control
	return false


## Onde encostar neste controle: o meio do que se ve, ou outro ponto dele se o meio esta tapado. INF se nao da.
func _ponto(c: Control, r: Rect2) -> Vector2:
	for x: Vector2 in [Vector2(0.5, 0.5), Vector2(0.5, 0.25), Vector2(0.5, 0.75), Vector2(0.25, 0.5), Vector2(0.75, 0.5)]:
		if _alcanca(c, r.position + r.size * x):
			return r.position + r.size * x
	return Vector2.INF


## O botao que diz isto: igual ganha de comeca com, que ganha de contem. `so_em` limita a um pedaco da tela.
func _achar(nome: String, so_em: Control = null) -> Dictionary:
	var melhor := {}
	var nota := 0
	var quero := nome.to_lower()
	for b: Dictionary in _olhar().botoes:
		if so_em != null and not so_em.is_ancestor_of(b.c):
			continue
		var tudo := " ".join(b.textos).to_lower()
		var n := 0
		var ditos: Array = b.textos + [tudo]
		if tudo == "":                          # botao so com desenho: "figura pausa"
			ditos.append("figura " + _desenho(b.c))
		for t: String in ditos:
			var x := t.to_lower()
			n = maxi(n, 3 if x == quero else (2 if x.begins_with(quero) else (1 if quero in x else 0)))
		if n > nota:
			nota = n
			melhor = b
	return melhor


func _tem_botao(nome: String, so_em: Control = null) -> bool:
	return not _achar(nome, so_em).is_empty()


## Esta semente (ou a enxada) esta na barra de baixo, a vista?
func _na_barra(id: String) -> bool:
	return jogo.hud._casas.has(id) and _visto(jogo.hud._casas[id]).has_area()


## Aperta o botao que diz `nome`, esperando ele aparecer. Falha com foto se nao achar.
func _aperte(nome: String, so_em: Control = null, limite := 90) -> bool:
	var b := {}
	for i in limite / 5:
		b = _achar(nome, so_em)
		if not b.is_empty():
			break
		if i > 2 and i % 4 == 3 and await _rolar_ate(nome, so_em):
			b = _achar(nome, so_em)
			break
		await _quadros(5)
	if b.is_empty():
		return _falhou("não achei o botão \"%s\"" % nome)
	return await _aperte_este(b.c)


## Aperta este controle, onde ele esta. Se esta meio escondido numa lista, rola antes, como gente.
func _aperte_este(c: Control, quadros := 5) -> bool:
	var nome := _nome_de(c)
	if not c.is_visible_in_tree():
		return _falhou("%s não está na tela" % nome)
	await _trazer(c)
	var r := _visto(c)
	var p := _ponto(c, r) if r.has_area() else Vector2.INF
	if p == Vector2.INF:
		return _falhou("%s está coberto por %s" % [nome, _nome_de(_quem_pega(c.get_global_rect().get_center()))])
	await _toque(p, quadros)
	await _quadros(PENSA)
	return true


func _nome_de(c: Control) -> String:
	if c == null:
		return "nada"
	var t := ""
	if c is Button or c is Label:
		t = _limpo(c.text)
	if t == "":
		for l: Label in c.find_children("*", "Label", true, false):
			if l.text.strip_edges() != "":
				t += _limpo(l.text) + " "
	for k in jogo.hud._casas:
		if jogo.hud._casas[k] == c:
			t = k
	if t == "" and c is BaseButton:
		t = "figura " + _desenho(c)
	return "\"%s\"" % t.strip_edges().left(60) if t != "" else "%s (%s)" % [c.name if not String(c.name).begins_with("@") else c.get_class(), _dono(c)]


## Em que tela mora: o nome do script mais perto.
func _dono(c: Node) -> String:
	while c != null:
		var s := c.get_script() as Script
		if s != null and s.resource_path != "":
			return s.resource_path.get_file()
		c = c.get_parent()
	return "?"


## O pedaco deste controle que aparece, depois dos cortes das listas.
func _visto(c: Control) -> Rect2:
	var r := c.get_global_rect().intersection(_tela())
	var p := c.get_parent() as Control
	while p != null:
		if p.clip_contents:
			r = r.intersection(p.get_global_rect())
		p = p.get_parent() as Control
	return r


## Rola a lista em volta do controle ate ele aparecer quase inteiro.
func _trazer(c: Control) -> void:
	var s := _lista_de(c)
	if s == null:
		return
	for vez in 14:
		var r := c.get_global_rect()
		var lista := s.get_global_rect().intersection(_tela())
		if _visto(c).get_area() > r.get_area() * 0.98 or (_visto(c).get_area() > r.get_area() * 0.72 and vez > 0):
			return
		var falta := r.get_center() - lista.get_center()
		var antes := r.position
		await _puxar(lista, -falta.limit_length(lista.size.length()))
		if c.get_global_rect().position.distance_to(antes) < 2.0:
			return


func _lista_de(c: Control) -> ScrollContainer:
	var p := c.get_parent()
	while p != null and not p is ScrollContainer:
		p = p.get_parent()
	return p


## Puxa o conteudo da lista, no eixo que ela rola, sem embalo.
func _puxar(lista: Rect2, quanto: Vector2) -> void:
	var meio := lista.get_center()
	var maximo := lista.size * 0.42
	quanto = quanto.clamp(-maximo, maximo)
	var de := meio - quanto * 0.5
	await _riscar([de, de + quanto, de + quanto], 10)
	await _quadros(14)


## Procura numa lista que rola um botao que ainda nao aparece.
func _rolar_ate(nome: String, so_em: Control = null) -> bool:
	for s: ScrollContainer in jogo.hud.raiz.find_children("*", "ScrollContainer", true, false):
		if not s.is_visible_in_tree() or (so_em != null and not so_em.is_ancestor_of(s)):
			continue
		for b: BaseButton in s.find_children("*", "BaseButton", true, false):
			if b.is_visible_in_tree() and nome.to_lower() in _nome_de(b).to_lower():
				await _trazer(b)
				return true
	return false


## O que esta escrito agora, de cima para baixo.
func _escrito() -> Array[String]:
	var lista: Array = _olhar().textos
	lista.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.r.position.y < b.r.position.y if absf(a.r.position.y - b.r.position.y) > 8.0 else a.r.position.x < b.r.position.x)
	var s: Array[String] = []
	for t: Dictionary in lista:
		s.append(t.texto)
	return s


func _le(pedaco: String) -> bool:
	return _escrito().any(func(t: String) -> bool: return pedaco.to_lower() in t.to_lower())


## A dica do comeco, como a pessoa le. Vazio se nao ha.
func _dica() -> String:
	var h: Hud = jogo.hud
	return _limpo(h._dica_texto.text) if h._area.visible and h._dica.visible and h._avisos.modulate.a > 0.5 else ""


func _botao_grande() -> String:
	return jogo.hud._acao_nome.text if jogo.hud._area.visible else ""


func _com_tela() -> bool:
	return jogo._com_painel()


# ------------------------------------------------------------------ andar

func _direcional() -> VirtualJoystick:
	if jogo.hud.direcional.is_visible_in_tree():
		return jogo.hud.direcional
	if jogo.assistir.na_rua:                    # a noite tem o dela
		for d: VirtualJoystick in jogo.assistir.painel._rua.find_children("*", "VirtualJoystick", true, false):
			if d.is_visible_in_tree():
				return d
	return null


## Empurra o direcional (tamanho 0 a 1) com o dedo 0. Zero solta.
func _andar(v: Vector2) -> void:
	var d := _direcional()
	if v == Vector2.ZERO or d == null:
		if _andando:
			_sobe(Vector2(300, 520), 0)
			_andando = false
		return
	var r := d.get_global_rect()
	var base := r.position + r.size * Vector2(0.42, 0.62)
	if not _andando:
		_desce(base, 0)
		_andando = true
	_arrasta(base + v.limit_length(1.0) * d.joystick_size * 0.5, 0)


## Da para pisar aqui? O mesmo que o jogo usa para barrar.
func _pisa(p: Vector2) -> bool:
	return not jogo.cenario.dentro(p, 0.31) and jogo.cenario._prender(p).distance_to(p) < 0.01


func _refazer_malha() -> void:
	var c: Cenario = jogo.cenario
	var chave := hash([c.barreiras.size(), c.passeio, jogo.mundo.obras.feitas.keys(), c.vivas.keys(), c.em_obra.keys()])
	if chave == _malha_de:
		return
	_malha_de = chave
	var a := Vector2i((c.passeio.position / PASSO).ceil())
	var b := Vector2i((c.passeio.end / PASSO).floor())
	_malha.region = Rect2i(a, b - a + Vector2i.ONE)
	_malha.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_malha.update()
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			_malha.set_point_solid(Vector2i(x, y), not _pisa(Vector2(x, y) * PASSO))


func _no(p: Vector2) -> Vector2i:
	var aqui := Vector2i((p / PASSO).round())
	var melhor := aqui
	var perto := INF
	for y in range(-5, 6):
		for x in range(-5, 6):
			var q := aqui + Vector2i(x, y)
			if _malha.region.has_point(q) and not _malha.is_point_solid(q):
				var d := (Vector2(q) * PASSO).distance_to(p)
				if d < perto:
					perto = d
					melhor = q
	return melhor


func _reto(a: Vector2, b: Vector2) -> bool:
	var n := int(ceilf(a.distance_to(b) / 0.12))
	for i in range(1, n + 1):
		if not _pisa(a.lerp(b, float(i) / n)):
			return false
	return true


func _caminho(de: Vector2, ate: Vector2) -> PackedVector2Array:
	_refazer_malha()
	var a := _no(de)
	var b := _no(ate)
	var s := PackedVector2Array()
	if not _malha.region.has_point(a) or not _malha.region.has_point(b):
		return s
	for q in _malha.get_id_path(a, b):
		s.append(Vector2(q) * PASSO)
	if not s.is_empty() and _pisa(ate):
		s.append(ate)
	return s


## Vai ate la com o direcional, desviando. `chega` pode terminar antes (o botao ja diz o que se quer, por exemplo).
func _ir_ate(alvo: Vector2, perto := 0.22, chega := Callable(), limite := 2400) -> bool:
	var via := _caminho(jogo.heroi.lugar(), alvo)
	if via.is_empty():
		_andar(Vector2.ZERO)
		return _falhou("não há caminho até %s" % alvo)
	var fim := via[-1]
	var i := 0
	var parado := 0
	var visto: Vector2 = jogo.heroi.lugar()
	var presas := 0
	for passo in limite:
		var eu: Vector2 = jogo.heroi.lugar()
		if (chega.is_valid() and chega.call()) or eu.distance_to(fim) < perto:
			_andar(Vector2.ZERO)
			await _quadros(2)
			return true
		if _direcional() == null:                # anoiteceu, abriu uma tela: quem chamou decide
			_andar(Vector2.ZERO)
			if jogo.cenario.festejando():       # o Joao acabou uma terra: assiste e segue
				await _ate(func() -> bool: return not jogo.cenario.festejando() and _direcional() != null, 900)
				continue
			return false
		while i < via.size() - 1 and (eu.distance_to(via[i]) < 0.3 or _reto(eu, via[i + 1])):
			i += 1
		var d := via[i] - eu
		_andar(d.normalized() * (clampf(d.length() * 1.6, 0.4, 1.0) if i == via.size() - 1 else 1.0))
		await _quadros(1)
		parado += 1
		if parado >= 45:
			parado = 0
			if jogo.heroi.lugar().distance_to(visto) < 0.08 and not jogo.heroi.ocupado():
				presas += 1
				if presas > 4:
					_andar(Vector2.ZERO)
					return _falhou("ficou preso em %s indo para %s" % [eu, alvo])
				_andar(d.normalized().rotated(PI * 0.5 if presas % 2 == 1 else -PI * 0.5))
				await _quadros(22)
				via = _caminho(jogo.heroi.lugar(), alvo)
				i = 0
				if via.is_empty():
					return _falhou("não há caminho até %s" % alvo)
			visto = jogo.heroi.lugar()
	_andar(Vector2.ZERO)
	return _falhou("não chegou em %s a tempo; parou em %s" % [alvo, jogo.heroi.lugar()])


## Um empurraozinho para virar para la, sem sair muito do lugar.
func _virar(para: Vector2) -> void:
	for i in 12:
		var d: Vector2 = para - jogo.heroi.lugar()
		if d.length() < 0.05 or jogo.heroi.frente().dot(d.normalized()) > 0.9:
			break
		_andar(d.normalized() * 0.3)
		await _quadros(3)
	_andar(Vector2.ZERO)
	await _quadros(2)


# ------------------------------------------------------------------ o botao grande

func _segurar_botao() -> void:
	if not _agindo and jogo.hud._acao.is_visible_in_tree():
		_desce(jogo.hud._acao.get_global_rect().get_center(), 1)
		_agindo = true


func _largar_botao() -> void:
	if _agindo:
		_sobe(jogo.hud._acao.get_global_rect().get_center() if is_instance_valid(jogo) else Vector2(1450, 600), 1)
		_agindo = false


## Toca no botao grande e espera o gesto acabar.
func _agir() -> bool:
	await _festa_no_meio()
	if not jogo.hud._acao.is_visible_in_tree():
		return _falhou("o botão grande não está na tela")
	await _toque(jogo.hud._acao.get_global_rect().get_center())
	await _ate(func() -> bool: return not jogo.heroi.ocupado(), 120)
	await _quadros(3)
	return true


## Chega perto disto ate o botao grande dizer `nome`, e aperta. `nomes` separados por "|".
func _usar(onde: Vector2, nomes: String, aperta := true) -> bool:
	var quero := nomes.split("|")
	var diz := func() -> bool: return _botao_grande() in quero and jogo.heroi.lugar().distance_to(onde) < 2.6
	if not diz.call():
		await _ir_ate(onde, 0.3, diz)
	if not diz.call():
		await _virar(onde)
	if not diz.call() and await _festa_no_meio():
		return await _usar(onde, nomes, aperta)
	if not diz.call():
		return _falhou("cheguei em %s e o botão diz \"%s\", não \"%s\"" % [onde, _botao_grande(), nomes])
	return await _agir() if aperta else true


func _escolher(id: String) -> bool:
	if jogo.na_mao == id:
		return true
	if not jogo.hud._casas.has(id):
		return _falhou("a barra não tem %s" % id)
	await _aperte_este(jogo.hud._casas[id])
	return jogo.na_mao == id or _falhou("toquei em %s na barra e na mão ficou %s" % [id, jogo.na_mao])


## Segura o botao grande e passa por todo canteiro que tem o que fazer (o que `quero` aceita), como quem cuida da roca.
## Devolve quantas coisas mudaram.
func _cuidar(quero: Array[StringName] = [Mira.COLHER, Mira.REGAR, Mira.PLANTAR], limite := 7200) -> int:
	var m: Mundo = jogo.mundo
	var fez := 0
	var fim := relogio + limite
	while relogio < fim and _direcional() != null and not desistiu:
		var alvo := Grade.NADA
		var menor := INF
		for q in m.cultivos.canteiros:
			if Mira.acao_em(m, q, jogo.na_mao) in quero:
				var d := Grade.centro(q).distance_to(jogo.heroi.lugar())
				if d < menor:
					menor = d
					alvo = q
		if alvo == Grade.NADA:
			break
		var c := Grade.centro(alvo)
		var perto := func() -> bool: return jogo._mira.q == alvo and jogo._mira.acao in quero and c.distance_to(jogo.heroi.lugar()) < 1.3
		if not perto.call():
			await _ir_ate(c, 0.5, perto)
		if not perto.call():
			if _direcional() == null:
				break
			await _virar(c)
		if not perto.call():
			_largar_botao()
			_falhou("cheguei no canteiro %s e a mira ficou em %s (%s)" % [alvo, jogo._mira.q, _botao_grande()])
			break
		var antes := Mira.acao_em(m, alvo, jogo.na_mao)
		_segurar_botao()
		if not await _ate(func() -> bool: return Mira.acao_em(m, alvo, jogo.na_mao) != antes or _direcional() == null, 90):
			_largar_botao()
			if _botao_grande() in ["Pegar", "Abastecer", "Consertar"]:      # a maquina do lado tomou a vez: resolve e volta
				await _calma()
				await _agir()
				continue
			_falhou("segurei \"%s\" no canteiro %s e nada mudou" % [_botao_grande(), alvo])
			break
		fez += 1
	_largar_botao()
	await _ate(func() -> bool: return not jogo.heroi.ocupado(), 120)
	return fez


## Abre canteiros com a enxada em cada quadrado pedido (ou no vizinho dele em que a mira cair: tanto faz para quem cava).
func _cavar(onde: Array[Vector2i]) -> int:
	var fez := 0
	await _escolher(Mira.ENXADA)
	for q in onde:
		var c := Grade.centro(q)
		var mira := func() -> bool: return jogo._mira.acao == Mira.ABRIR and Grade.centro(jogo._mira.q).distance_to(c) < 1.1
		if not mira.call():
			await _ir_ate(c + Vector2(0, 0.8), 0.15, mira)
		if not mira.call():
			await _virar(c)
		if not mira.call():
			_falhou("com a enxada na frente de %s, a mira ficou em %s (%s)" % [q, jogo._mira.q, _botao_grande()])
			continue
		var antes: int = jogo.mundo.cultivos.canteiros.size()
		await _agir()
		fez += jogo.mundo.cultivos.canteiros.size() - antes
	return fez


# ------------------------------------------------------------------ as telas

## O botao de fechar que a tela mostra: o X, "Pronto", "Continuar"... Quem nao acha usa o voltar do celular.
func _fechar_tela() -> bool:
	if not _com_tela():
		return true
	for vez in 4:
		var x := {}
		for b: Dictionary in _olhar().botoes:
			if b.textos.is_empty() and _e_o_xis(b.c) and _ponto(b.c, b.r) != Vector2.INF:
				x = b
		if x.is_empty():
			for nome: String in ["Pronto", "Continuar", "Cuidar da roça", "Tchau"]:
				x = _achar(nome) if x.is_empty() else x
		if x.is_empty():
			return _falhou("não achei como fechar a tela")
		await _aperte_este(x.c)
		await _quadros(10)
		if not _com_tela():
			return true
	return _falhou("a tela não fecha")


func _e_o_xis(c: Control) -> bool:
	return _desenho(c) in ["fechar", "vila_fechar", "vila_tchau"]


## A figura do botao que so tem figura: o nome do arquivo dela.
func _desenho(c: Control) -> String:
	for t: TextureRect in c.find_children("*", "TextureRect", true, false):
		if t.texture != null and t.is_visible_in_tree():
			return t.texture.resource_path.get_file().get_basename()
	return ""


func _abrir_caixote(aba := "") -> bool:
	if not jogo.caixote.visible:
		if not await _usar(jogo._lugar_caixote, "Caixote|Guardar"):
			return false
		if not jogo.caixote.visible:            # so guardou o que trazia: outro toque abre
			await _ate(func() -> bool: return not jogo.heroi.ocupado(), 120)
			await _usar(jogo._lugar_caixote, "Caixote")
		if not await _ate(func() -> bool: return jogo.caixote.visible, 90):
			return _falhou("apertei Caixote e ele não abriu")
		await _quadros(25)
	return await _aperte(aba, jogo.caixote) if aba != "" else true


## O numero que um pedaco de texto mostra: "Vender a sobra + 1 240" da 1240, "+6 por 20" da 20. Pega o ultimo.
static func _ultimo_numero(t: String) -> int:
	var r := RegEx.create_from_string("[0-9][0-9 .]*")
	var achados := r.search_all(t)
	return int(achados[-1].get_string().replace(".", "").replace(" ", "")) if not achados.is_empty() else 0


## Confere a compra ou a venda: entrou (ou saiu) o que o botao prometia. E anota na caderneta.
func _pagou(antes: int, prometido: int, o_que: String) -> int:
	var foi: int = jogo.mundo.economia.moedas - antes
	_certo(foi == prometido, "%s: a tela dizia %+d moedas e foram %+d [%s]" % [o_que, prometido, foi, _onde_estou()])
	caderneta += prometido
	return foi


## Vende o que a tela chama de sobra. Devolve quantas moedas entraram.
func _vender_sobra() -> int:
	await _abrir_caixote("Vender")
	var b := _achar("Vender a sobra", jogo.caixote)
	if b.is_empty():
		return 0
	var antes: int = jogo.mundo.economia.moedas
	await _aperte_este(b.c)
	await _quadros(20)
	return _pagou(antes, _ultimo_numero(" ".join(b.textos)), "vender a sobra")


## Vende `n` disto tocando no cartao, um toque para cada. O que alguem pediu ou ama pede um toque a mais.
func _vender(id: String, n: int) -> int:
	await _abrir_caixote("Vender")
	var m: Mundo = jogo.mundo
	var tinha := m.economia.total(id)
	for i in n + 3:
		if tinha - m.economia.total(id) >= n or not jogo.caixote._vender.has(id):
			break
		var cartao: Button = jogo.caixote._vender[id].botao
		await _trazer(cartao)
		var preco := _ultimo_numero(" ".join(_textos_de(cartao)))
		var antes := m.economia.moedas
		var havia := m.economia.total(id)
		await _aperte_este(cartao)
		_pagou(antes, preco * (havia - m.economia.total(id)), "vender %s" % id)
	return tinha - m.economia.total(id)


func _textos_de(c: Control) -> Array:
	for b: Dictionary in _olhar().botoes:
		if b.c == c:
			return b.textos
	return []


func _comprar_semente(id: String, n: int) -> int:
	await _abrir_caixote("Sementes")
	var m: Mundo = jogo.mundo
	var tinha: int = m.economia.sementes[id]
	for i in n:
		if m.economia.moedas < m.ajustes.cultivo(id).semente or desistiu:
			break
		var cartao: Button = jogo.caixote._comprar[id].botao
		var preco := _ultimo_numero(" ".join(_textos_de(cartao)))       # "1 por 4"
		var antes := m.economia.moedas
		await _aperte_este(cartao)
		_pagou(antes, -preco, "comprar semente de %s" % id)
	return m.economia.sementes[id] - tinha


## Compra de uma vez o que falta para todos os canteiros vazios.
func _encher_de(id: String) -> int:
	await _abrir_caixote("Sementes")
	var m: Mundo = jogo.mundo
	var tinha: int = m.economia.sementes[id]
	var b: Button = jogo.caixote._comprar[id].encher
	var t := " ".join(_textos_de(b))
	var antes := m.economia.moedas
	await _aperte_este(b)
	_pagou(antes, -_ultimo_numero(t) if "Encher" in t else 0, "encher a roça de %s" % id)
	return m.economia.sementes[id] - tinha


func _comprar_terra() -> bool:
	await _abrir_caixote("Terra")
	var tinha: int = jogo.mundo.economia.terra
	var antes: int = jogo.mundo.economia.moedas
	var t := " ".join(_textos_de(jogo.caixote._terra))
	var da: bool = jogo.mundo.pode_comprar_terra()
	await _aperte_este(jogo.caixote._terra)
	_pagou(antes, -_ultimo_numero(t) if da else 0, "comprar terra")
	return jogo.mundo.economia.terra > tinha


## Onde este quadrado esta na tela.
func _na_tela(q: Vector2i) -> Vector2:
	var c := Grade.centro(q)
	return jogo.ambiente.camera.unproject_position(Vector3(c.x, 0.0, c.y))


## O chao neste ponto esta livre para o dedo (nem barra nem botao por cima)?
func _chao_livre(p: Vector2) -> bool:
	return _tela().grow(-24.0).has_point(p) and _quem_pega(p) == jogo.construir.painel._tela


## Arrasta o chao ate o quadrado ficar num lugar bom para o dedo.
func _trazer_chao(q: Vector2i) -> bool:
	for vez in 12:
		await _quadros(20)
		var p := _na_tela(q)
		if _chao_livre(p) and Rect2(260, 150, _tela().size.x - 520, 330).has_point(p):
			return true
		var falta := (_tela().size * Vector2(0.5, 0.42) - p).limit_length(420.0)
		# longe da peca que esta na mao: perto dela o dedo pega a peca, e nao o chao
		var de := Vector2.INF
		for x: Vector2 in [Vector2(0.5, 0.45), Vector2(0.25, 0.3), Vector2(0.75, 0.3), Vector2(0.2, 0.55), Vector2(0.8, 0.55)]:
			var tenta := _tela().size * x
			if _chao_livre(tenta) and _tela().grow(-30).has_point(tenta + falta) and jogo.ambiente.no_chao(tenta).distance_to(Obras.meio_de(jogo.construir._q, Vector2i.ONE * 2)) > 2.6:
				de = tenta
				break
		if de == Vector2.INF:
			de = _tela().size * Vector2(0.5, 0.45)
		var c := jogo.ajustes.construcao(jogo.construir.id) as Construcao
		if c != null and (c.riscar or jogo.construir._fila):    # com um dedo so, risca. O mapa anda com dois
			await _com_dois_dedos(de, falta)
		else:
			await _riscar([de, de + falta], 16)
	return _chao_livre(_na_tela(q))


## Abre a loja do martelo e poe esta peca na roda, pela aba e pelo cartao.
func _ver_peca(id: String) -> bool:
	if not jogo.construir.aberto:
		await _aperte_este(jogo.hud._construir)
		if not await _ate(func() -> bool: return jogo.construir.aberto, 60):
			return _falhou("o martelo não abriu o construir")
		await _quadros(20)
	var p: PainelConstruir = jogo.construir.painel
	for vez in 3:
		if p.loja.visible:
			break
		await _aperte_este(p._botoes.cancelar if jogo.construir.id != "" else p._botoes.loja) # larga a outra no X
		await _quadros(20)
	if not p.loja.visible:
		return _falhou("não achei o caminho de volta para a loja")
	if not p.loja._casas.has(id):
		await _aperte_este(p.loja._abas[ConstruirLoja.aba_de(jogo.ajustes.construcao(id))])
		await _ate(func() -> bool: return p.loja._casas.has(id), 90)
	if not p.loja._casas.has(id):
		return _falhou("não achei %s em nenhuma aba do construir" % id)
	if p.loja.escolhida != id:
		await _trazer(p.loja._casas[id].botao)
		await _aperte_este(p.loja._casas[id].botao)
		await _quadros(6)
	return p.loja.escolhida == id or _falhou("toquei em %s e a roda mostra %s" % [id, p.loja.escolhida])


## Leva a peca da loja para o chao da fazenda.
func _pegar_peca(id: String) -> bool:
	if jogo.construir.aberto and jogo.construir.id == id:
		return true                             # a conversa ja abriu com ela na mao, ou acabou de por outra igual
	if not await _ver_peca(id):
		return false
	var loja: ConstruirLoja = jogo.construir.painel.loja
	if loja._dita != "":
		return _falhou("a loja não deixa levar %s: %s" % [id, loja._dita])
	await _aperte_este(loja._botoes.levar)
	await _quadros(20)
	return jogo.construir.id == id or _falhou("escolhi %s e não veio para a mão" % id)


## Poe uma obra neste quadrado (o canto de cima, na esquerda) com o dedo, e confirma. Deixa a tela aberta.
func _construir(id: String, q: Vector2i, giro := 0) -> bool:
	if not await _pegar_peca(id):
		return false
	var c: Construir = jogo.construir
	for vez in 4:
		if c._q == q:
			break
		if not await _trazer_chao(q):
			return _falhou("não consegui ver o quadrado %s para pôr %s" % [q, id])
		await _toque(_na_tela(q))
		await _quadros(6)
	if c._q != q:
		return _falhou("toquei no chão em %s e a peça foi para %s" % [q, c._q])
	while c._giro != giro:
		await _aperte_este(c.painel._botoes.girar)
	var preco := 0                              # o numero ao lado da moeda, embaixo do nome da peca
	if "Construir" in _textos_de(c.painel._botoes.confirmar):
		for l: Dictionary in _olhar().textos:
			if preco == 0 and l.botao == null and l.texto.replace(".", "").is_valid_int() and l.r.position.y > _tela().size.y * 0.7:
				preco = int(l.texto.replace(".", ""))
	var antes: int = jogo.mundo.economia.moedas
	await _aperte_este(c.painel._botoes.confirmar)
	_pagou(antes, -preco, "construir %s" % id)
	return jogo.mundo.obras.id_em(q) == id or _falhou("não deu para pôr %s em %s: %s" % [id, q, c.painel._dita])


## Risca com o dedo por estes quadrados (esteira, cerca, caminho). Se nao cabe tudo na tela, risca por pedacos, emendando.
func _riscar_no_chao(id: String, passos: Array[Vector2i]) -> bool:
	if jogo.construir.id != id and not await _pegar_peca(id):
		return false
	var de := 0
	while de < passos.size() - 1 and not desistiu:
		await _trazer_chao(passos[mini(de + 4, passos.size() - 1)])
		if not _chao_livre(_na_tela(passos[de])):   # o comeco ficou atras da barra: e ele que tem de aparecer
			await _trazer_chao(passos[de])
		var pontos: Array[Vector2] = []
		for i in range(de, passos.size()):
			var p := _na_tela(passos[i])
			if not _chao_livre(p):
				break
			pontos.append(p)
		if pontos.size() < 2:
			return _falhou("o quadrado %s está fora da tela ou coberto na hora de riscar" % passos[de])
		await _riscar(pontos, 5)
		await _quadros(10)
		de += pontos.size() - 1
	return true


## O lugar livre mais perto deste quadrado para uma peca, com espaco em volta para passar.
func _vaga(id: String, perto: Vector2i, folga := 1) -> Vector2i:
	var m: Mundo = jogo.mundo
	var lado: int = m.ajustes.construcao(id).lado
	var melhor := Grade.NADA
	var menor := INF
	for y in range(-9, 10):
		for x in range(-12, 13):
			var q := perto + Vector2i(x, y)
			var d := Vector2(x, y).length()
			if d >= menor or m.impede(id, q) != "":
				continue
			var livre := true
			for yy in range(-folga, lado + folga):
				for xx in range(-folga, lado + folga):
					var p := q + Vector2i(xx, yy)
					livre = livre and not m.obras.tem(p) and not m.cultivos.tem(p) and _pisa(Grade.centro(p))
			if livre:
				menor = d
				melhor = q
	return melhor


## Vai ate a beirada de uma obra e faz o que o botao grande oferece.
func _na_obra(o: Dictionary, nomes: String, aperta := true) -> bool:
	var meio := Obras.meio(o)
	var quero := nomes.split("|")
	var diz := func() -> bool: return _botao_grande() in quero and jogo._mira.q == o.q
	if not diz.call():
		await _ir_ate(meio + Vector2(0, o.lado.y * 0.5 + 0.45), 0.2, diz)
	if not diz.call():
		await _virar(meio)
	for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP]:  # outra obra colada tomou o botao: da a volta
		var p := meio + d * (Vector2(o.lado) * 0.5 + Vector2.ONE * 0.45)
		if not diz.call() and _pisa(p):
			await _ir_ate(p, 0.2, diz)
			await _virar(meio)
	if not diz.call() and await _festa_no_meio():
		return await _na_obra(o, nomes, aperta)
	if not diz.call():
		return _falhou("perto de %s o botão diz \"%s\", não \"%s\"" % [o.id, _botao_grande(), nomes])
	return await _agir() if aperta else true


## Leva o que tem na mochila (ou no caixote) para dentro da maquina.
func _abastecer(o: Dictionary) -> bool:
	return await _na_obra(o, "Abastecer")


## Uma pesquisa inteira: ir ate la, escolher o desenho, apertar, sair.
func _pesquisar(id: String) -> bool:
	var o: Dictionary = jogo.mundo.obras.todas(Obras.LABORATORIO)[0]
	if not await _na_obra(o, "Pesquisar"):
		return false
	await _ate(func() -> bool: return jogo.laboratorio.visible, 60)
	await _quadros(20)
	await _aperte_este(jogo.laboratorio._nos[id].botao)
	await _aperte("Pesquisar", jogo.laboratorio)
	await _quadros(30)
	var deu: bool = jogo.mundo.economia.sabe.get(id, false)
	if jogo.laboratorio.visible:
		await _fechar_tela()
	return deu or _falhou("pesquisei %s e não ficou descoberto" % id)


# ------------------------------------------------------------------ a cabeca de quem joga pela primeira vez

const MANDA := [                                ## o que a dica pede, do pedaco mais certo para o mais geral
	["vá até lá e converse", &"conversar"], ["chame o mestre joão", &"terras"], ["converse com ele: é quem abre terra", &"joao"],
	["toque na semente", &"semente"], ["toque na enxada", &"enxada"], ["abrir canteiros", &"cavar"], ["a enxada abre mais", &"enxada"],
	["compre mais terra", &"terra"], ["toque no martelo", &"martelo"], ["escolha o lugar da casa", &"martelo"], ["ponha a banca", &"martelo"], ["ela está no martelo", &"martelo"],
	["segure o botão grande, à direita", &"roca"], ["plante", &"roca"], ["regue", &"roca"], ["colha", &"roca"], ["falta regar", &"roca"], ["pode dormir", &"dormir"],
	["venda", &"vender"], ["tem semente", &"comprar"], ["compre semente", &"comprar"], ["compre mais no caixote", &"comprar"],
	["ao laboratório", &"laboratorio"], ["pegue na máquina", &"pegar"], ["para pegar", &"pegar"], ["leve", &"levar"], ["ponha comida", &"mesa"], ["na banca", &"banca"],
	["abra o caderno, em terras", &"terras"], ["ligue em volta", &"ligar"], ["durma", &"dormir"],
	["bata nas moitas", &"moita"]]


## O que esta dica manda fazer agora. Vazio: so conta alguma coisa ("Faltam 12 moedas"), e a pessoa segue a vida.
static func _ordem(frase: String) -> StringName:
	var f := (frase.get_slice(". ", 1) + " " + frase.get_slice(". ", 2) if frase.begins_with("Junte ") else frase).to_lower()
	for x: Array in MANDA:
		if x[0] in f:
			return x[1]
	return &""


## O que a frase cita, na lista dada: {palavra -> id}. A mais comprida ganha.
static func _citado(frase: String, nomes: Dictionary) -> String:
	var f := frase.to_lower()
	var melhor := ""
	for n: String in nomes:
		if n.to_lower() in f and n.length() > melhor.length():
			melhor = n
	return nomes[melhor] if melhor != "" else ""


func _planta_citada(frase: String) -> String:
	var nomes := {}
	for c in jogo.ajustes.cultivos:
		nomes[c.nome] = c.id
	return _citado(frase, nomes)


func _obra_citada(frase: String) -> String:
	var nomes := {}
	for c in jogo.ajustes.construcoes:
		if c.mora == "":
			nomes[c.nome] = c.id
			nomes[c.id.replace("_", " ")] = c.id    # "a banca", "a mesa": o jeito curto de dizer
	for m in jogo.ajustes.moradores:
		if "casa %s %s" % [m.de, m.nome] in frase:
			return "casa_" + m.id
	return _citado(frase, nomes)


## Um quadrado de grama encostado na roca, para abrir canteiro.
func _grama() -> Vector2i:
	var m: Mundo = jogo.mundo
	var melhor := Grade.NADA
	var menor := INF
	for q in m.cultivos.canteiros:
		for v: Vector2i in [Vector2i.DOWN, Vector2i.RIGHT, Vector2i.LEFT, Vector2i.UP]:
			var d := Grade.centro(q + v).distance_to(Vector2(3.0, 2.0))
			if d < menor and m.pode_abrir(q + v) and _pisa(Grade.centro(q + v)):
				menor = d
				melhor = q + v
	return melhor


## Faz o que a dica manda. Falso quando ela nao manda nada que de para fazer agora.
func _obedecer(frase: String) -> bool:
	var m: Mundo = jogo.mundo
	if frase.begins_with("Junte "):             # "Junte tal coisa para descobrir: tal. Você tem 0. Plante milho e leve ao moinho.": a ordem e o fim
		frase = ". ".join(Array(frase.split(". ")).slice(1).filter(func(x: String) -> bool: return not x.begins_with("Você tem")))
	match _ordem(frase):
		&"semente": return await _escolher(_planta_citada(frase))
		&"enxada": return await _escolher(Mira.ENXADA)
		&"cavar":
			var q := _grama()
			return q != Grade.NADA and await _cavar([q]) > 0
		&"terra":
			var deu := await _comprar_terra()
			await _fechar_tela()
			return deu
		&"roca": return await _cuidar() > 0
		&"vender":
			var ganhou := await _vender_sobra()
			await _fechar_tela()
			return ganhou > 0
		&"comprar":
			var qual := _planta_citada(frase)
			var n := await _comprar_semente(qual if qual != "" else m.da_estacao()[0].id, 4)
			await _fechar_tela()
			if n > 0 and qual != "":
				await _escolher(qual)
				await _cuidar()
			return n > 0
		&"dormir": return await _dormir_na_cama()
		&"martelo":
			var id := _obra_citada(frase)
			if id == "":
				return false
			if id == "esteira":
				return await _ligar_as_maquinas()
			var perto := Vector2i(21, 16) if id == "besta" else Vector2i(12, 14) if id.begins_with("casa_") else Vector2i(21, 9)
			var deu := await _construir(id, _vaga(id, perto))
			await _fechar_tela()
			return deu
		&"laboratorio":
			for p in jogo.ajustes.pesquisas:
				if p.nome.to_lower() in frase.to_lower() and m.pode_pesquisar(p.id):
					return await _pesquisar(p.id)
		&"levar":
			var o := m.obras.todas(_obra_citada(frase))
			if o.is_empty() or m.acao_na_obra(o[0]) != &"abastecer":
				return false
			return await _abastecer(o[0])
		&"pegar":
			for id: String in ["forno", "moinho"]:
				for o in m.obras.todas(id):
					if m.acao_na_obra(o) == &"pegar":
						return await _na_obra(o, "Pegar")
		&"terras":
			for id in m.terras.todas():
				if m.por_que_nao_chamar(id) == "":
					return await _chamar_para(id)
			return false
		&"joao": return not (await _visitar_so("joao")).is_empty()
		&"moita":
			for id in m.terras.em_obra:
				if await _limpar(id, 3) > 0:
					return true
			return false
		&"ligar": return (m.economia.moedas >= m.ajustes.construcao("esteira").preco or m.economia.pecas.get("esteira", 0) > 0) and await _ligar_as_maquinas()
		&"conversar":
			await _receber(m.vila.esperando, Vector2i(12, 14))
			return m.vila.esperando == ""
		&"mesa": return await _por_na_mesa(6) > 0
		&"banca": return await _pegar_da_banca()
	return false


## A planta desta estacao que acaba virando este item: ela mesma, ou o que a maquina certa faz com ela.
func _planta_para(item: String, fundo := 0) -> String:
	var m: Mundo = jogo.mundo
	for c in m.da_estacao():
		if c.id == item:
			return c.id
	if fundo < 4:
		for r in jogo.ajustes.receitas:
			if r.sai == item and not m.obras.todas(r.maquina).is_empty():
				for entra: String in r.entra:
					var p := _planta_para(entra, fundo + 1)
					if p != "":
						return p
	return ""


## Que semente a pessoa compraria depois de ler isto: a planta citada, ou a que vira o item citado.
func _semente_para(frase: String) -> String:
	var qual := _planta_citada(frase)
	if qual != "" and jogo.mundo.na_estacao(qual):
		return qual
	var nomes := {}
	for i: Item in jogo.ajustes.itens().values():
		nomes[i.nome] = i.id
		nomes[i.plural] = i.id
	var item := _citado(frase, nomes)
	qual = _planta_para(item) if item != "" else ""
	return qual if qual != "" else jogo.mundo.da_estacao()[0].id


## Um dia comum: colhe, vende a sobra, enche os vazios, abastece o que da, rega e dorme.
## E o que resta fazer quando a dica nao manda nada.
func _rotina(planta := "", dorme := true, cresce := false) -> void:
	await _colher_tudo()
	await _girar_maquinas()
	await _replantar(planta, cresce)
	if dorme:
		await _dormir_na_cama()


## O comeco do dia: colhe, rega, e gasta a semente que sobrou.
func _colher_tudo() -> void:
	if _com_tela():                             # o resumo da manha, a estacao que virou
		await _fechar_tela()
	var sem := Guia.com_semente(jogo.mundo, jogo.na_mao)
	if sem != "":
		await _escolher(sem)
	await _cuidar()


## Vende a sobra, compra semente e planta em todo canteiro vazio. `cresce`: com dinheiro na mao, abre mais roca.
func _replantar(planta := "", cresce := false) -> void:
	var m: Mundo = jogo.mundo
	if planta == "" or not m.na_estacao(planta):
		planta = m.da_estacao()[0].id
	if m.sobra() > 0:
		await _vender_sobra()
	if cresce and m.pode_comprar_terra() and m.economia.moedas > m.preco_da_terra() + 40:
		await _comprar_terra()
	await _fechar_tela()
	while cresce and m.cultivos.canteiros.size() < m.economia.terra and _grama() != Grade.NADA and not desistiu:
		if await _cavar([_grama()]) == 0:
			break
	if m.cultivos.canteiros.keys().any(m.cultivos.vazio):
		await _abrir_caixote()
		await _encher_de(planta)
		await _fechar_tela()
	var sem := Guia.com_semente(m, planta)
	if sem != "":
		await _escolher(sem)
	await _cuidar()


## Passa em cada maquina que tem o que pegar ou que aceita o que ele carrega. Rachada, conserta antes.
## `guarda` {item: quantos}: o que tem outro destino, e por isso nao vai para dentro de maquina nenhuma.
func _girar_maquinas(espera := 0, guarda := {}) -> void:
	var m: Mundo = jogo.mundo
	var fim := relogio + espera
	while not desistiu and _direcional() != null:
		var quais := m.obras.feitas.keys()          # bicho com fome primeiro: moinho e forno comem o que sobrar
		quais.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return _pressa(a) < _pressa(b))
		for q: Vector2i in quais:
			var o := m.obras.em(q)
			for vez in 2:
				var acao := m.acao_na_obra(o)
				if acao == &"consertar":
					await _consertar(o)
				elif m.producao.e_maquina(o) and (acao == &"pegar" or (acao == &"abastecer" and not _come_o_guardado(o, guarda))):
					await _na_obra(o, "Pegar|Abastecer")
		var trabalha := m.producao.maquinas().any(func(o: Dictionary) -> bool: return o.receita >= 0 or not o.saida.is_empty())
		if relogio >= fim or not trabalha or m.relogio.parte() > 0.7:
			break
		await _quadros(60)


func _pressa(q: Vector2i) -> int:
	return 0 if jogo.mundo.obras.feitas[q].id in ["granja", "leiteria", "fiacao"] else 1


func _come_o_guardado(o: Dictionary, guarda: Dictionary) -> bool:
	var m: Mundo = jogo.mundo
	var vai := m.producao.para_por(o, m.economia.mochila)
	return vai.keys().any(func(i: String) -> bool: return guarda.has(i) and m.economia.total(i) - int(vai[i]) < int(guarda[i]))


func _consertar(o: Dictionary) -> bool:
	var m: Mundo = jogo.mundo
	var com_raspa: bool = m.economia.total("raspa") >= int(m.ajustes.conserto.raspa)
	if not com_raspa and m.economia.moedas < int(m.ajustes.conserto.moedas):
		return false
	var antes := m.economia.moedas
	await _na_obra(o, "Consertar")
	_pagou(antes, 0 if com_raspa else -int(m.ajustes.conserto.moedas), "consertar %s" % o.id)
	return not o.rachada or _falhou("consertei %s e ela segue rachada" % o.id)


## Risca uma volta de esteiras: caixote, moinho, forno e de volta ao caixote. Devolve se as tres ligacoes ficaram no chao.
func _ligar_as_maquinas() -> bool:
	var m: Mundo = jogo.mundo
	var caixote: Dictionary = m.obras.todas(Obras.CAIXOTE)[0]
	var deu := not m.obras.todas("moinho").is_empty() and not m.obras.todas("forno").is_empty()
	if deu:
		var moinho := m.obras.todas("moinho")[0]
		var forno := m.obras.todas("forno")[0]
		deu = await _ligar(caixote, moinho) and await _ligar(moinho, forno) and await _ligar(forno, caixote)
	await _fechar_tela()
	return deu


## Uma linha de esteiras de uma obra ate a outra, pelo caminho livre mais curto, riscada com um dedo so.
## Sem moeda para terminar, guarda o resto do risco e volta nele depois, como qualquer um faria.
func _ligar(de: Dictionary, ate: Dictionary) -> bool:
	var qual := "%s>%s" % [de.id, ate.id]
	if _riscos.has(qual) and _riscos[qual].is_empty():
		return true
	if _riscos.has(qual):
		return await _riscar_esteira(qual, _riscos[qual])
	var m: Mundo = jogo.mundo
	var veio: Dictionary[Vector2i, Vector2i] = {}
	var fila: Array[Vector2i] = Obras.quadrados(de.q, de.lado)
	for q in fila:
		veio[q] = q
	var fim := Grade.NADA
	while not fila.is_empty() and fim == Grade.NADA:
		var q: Vector2i = fila.pop_front()
		for d in Obras.DIRECOES:
			var v := q + d
			if veio.has(v):
				continue
			if m.obras.tem(v) and m.obras.em(v).q == ate.q and m.obras.em(q).is_empty():
				veio[v] = q
				fim = v
				break
			if m.impede("esteira", v) == "" and v.distance_to(Vector2(de.q)) < 14.0:
				veio[v] = q
				fila.append(v)
	if fim == Grade.NADA:
		return _falhou("não há caminho livre para esteira de %s até %s" % [de.id, ate.id])
	var passos: Array[Vector2i] = [fim]
	while veio[passos[0]] != passos[0]:
		passos.push_front(veio[passos[0]])
	return await _riscar_esteira(qual, passos)


func _riscar_esteira(qual: String, passos: Array[Vector2i]) -> bool:
	var m: Mundo = jogo.mundo
	await _riscar_no_chao("esteira", passos)
	for i in range(1, passos.size() - 1):
		if m.obras.id_em(passos[i]) != "esteira":
			if "moeda" in jogo.construir.painel._dita:
				_riscos[qual] = passos.slice(i - 1)
				return false
			return _falhou("risquei %s e ficou um buraco em %s: %s" % [qual, passos[i], jogo.construir.painel._dita])
	for i in passos.size() - 1:                 # a primeira tambem, se for a esteira em que o risco de ontem parou
		if m.obras.id_em(passos[i]) == "esteira" and m.obras.em(passos[i]).giro != Obras.DIRECOES.find(passos[i + 1] - passos[i]):
			return _falhou("a esteira em %s não aponta para a próxima" % passos[i])
	_riscos[qual] = [] as Array[Vector2i]
	return true


## Poe comida na mesa da vila, do que mais tem, ate dar estas porcoes.
func _por_na_mesa(porcoes: int) -> int:
	var m: Mundo = jogo.mundo
	var mesas := m.obras.todas("mesa")
	if mesas.is_empty() or not await _na_obra(mesas[0], "Mesa"):
		return 0
	await _ate(func() -> bool: return jogo.telas[&"mesa"].visible, 60)
	await _quadros(25)
	var t: PainelMesa = jogo.telas[&"mesa"]
	if t.aba != &"mesa":                        # dia de festa: ela abre na aba da festa
		await _aperte_este(t.abas[&"mesa"])
		await _quadros(10)
	var pos := 0
	while pos < porcoes and not desistiu:
		var qual := ""
		for id: String in t.prateleira.casas:
			if m.economia.total(id) > (m.economia.total(qual) if qual != "" else 0):
				qual = id
		if qual == "":
			break
		if t.prateleira.escolhido != qual:
			await _aperte_este(t.prateleira.casas[qual])
		var antes := m.economia.total(qual)
		await _aperte_este(t.prateleira.botoes[&"um"])
		if m.economia.total(qual) >= antes:
			_falhou("apertei +1 com %d %s e nada foi para a mesa" % [antes, qual])
			break
		pos += m.ajustes.itens()[qual].porcoes
	await _quadros(30)
	await _fechar_tela()
	return pos


# ------------------------------------------------------------------ os vizinhos
## Ja tem gente andando na rua? Sem a frente dos vizinhos, `perto()` nunca acha ninguem e a conversa nao abre pelo botao.
func _tem_rua() -> bool:
	return jogo.vila_viva.get("gente") != null


## Vai ate o vizinho, que tambem anda, e abre a conversa. `botao`: "Conversar" (o grande) ou "Presente" (o pequeno).
func _chamar(id: String, botao := "Conversar") -> bool:
	var v: VilaViva = jogo.vila_viva
	var c: PainelConversa = jogo.telas[&"conversa"]
	var perto := func() -> bool: return jogo._mira.acao == &"conversar" and jogo._mira.get("id", "") == id
	for vez in 8:
		if v.sei[id].get("janela", false):      # na janela ele so acena: espera sair
			await _ate(func() -> bool: return not v.sei[id].janela, 3000)
		if desistiu or v.onde(id) == Vector2.INF:
			break
		if not perto.call():
			await _ir_ate(v.onde(id), 0.3, perto, 400)
		if not perto.call() and v.onde(id) != Vector2.INF:
			await _virar(v.onde(id))
		if perto.call():
			await _aperte(botao)
			if await _ate(func() -> bool: return c.visible, 40):
				await _quadros(20)
				return c.id == id or _falhou("fui falar com %s e abriu a conversa de %s" % [id, c.id])
	return _falhou("não consegui falar com %s: está em %s, eu em %s, o botão diz \"%s\"" % [id, v.onde(id), jogo.heroi.lugar(), _botao_grande()])


## Alguem no portao: com a rua viva, vai la conversar e escolhe o lugar pela conversa. Sem ela, pelo martelo, como a dica manda.
func _receber(id: String, perto: Vector2i) -> void:
	var c: PainelConversa = jogo.telas[&"conversa"]
	var casa := "casa_" + id
	var q := _vaga(casa, perto)
	if _tem_rua() and await _chamar(id):
		_certo(not (await _ouvir_falas()).is_empty(), "%s se apresenta no portão" % id)
		_certo(c.botoes.has(&"lugar"), "a conversa no portão oferece escolher o lugar")
		if not c.botoes.has(&"lugar"):
			return
		await _aperte_este(c.botoes[&"lugar"])
		await _quadros(30)
		_certo(jogo.construir.aberto and jogo.construir.id == casa, "o botão abre o chão já com a casa na mão")
	await _construir(casa, q)
	await _fechar_tela()


## Le tudo que o vizinho fala, tocando no balao para passar, ate as escolhas aparecerem. Devolve as frases.
func _ouvir_falas() -> Array[String]:
	var c: PainelConversa = jogo.telas[&"conversa"]
	var r: Array[String] = []
	var fim := relogio + 3600
	while c.visible and c.botoes.is_empty() and relogio < fim and not desistiu:
		if c._festejando != null:                # a amizade subiu
			await _quadros(50)
			r.append_array(_escrito())
			await _aperte("Que bom!")
			await _quadros(10)
			continue
		if c._balao.is_visible_in_tree() and c._texto.text != "" and (r.is_empty() or r[-1] != c._texto.text):
			r.append(c._texto.text)
			await _ler(c._texto.text)
		if c._balao.is_visible_in_tree() and c.botoes.is_empty():
			await _toque(c._balao.get_global_rect().get_center())
		await _quadros(6)
	await _quadros(25)                          # as escolhas demoram um pouco para valer: ninguem escolhe sem querer
	if relogio >= fim:
		_falhou("a conversa com %s não acaba: %s" % [c.id, _escrito()])
	return r


## Da um presente para quem esta na conversa aberta. Devolve a reacao escrita na tela.
func _dar(item: String) -> String:
	var c: PainelConversa = jogo.telas[&"conversa"]
	var b: VilaPresente = c.bandejas[&"presente"]
	if not b.visible:
		await _aperte_este(c.botoes[&"presentear"])
		await _quadros(25)
	if not b.casas.has(item):
		_falhou("%s não está na bandeja de presentes: %s" % [item, b.casas.keys()])
		return ""
	var tinha: int = jogo.mundo.economia.total(item)
	await _aperte_este(b.casas[item])
	await _aperte_este(b.dar)
	await _quadros(14)
	var disse := ""
	for x: Array in PainelConversa.REACAO.values():
		if _le(x[0]):
			disse = x[0]
	_igual(jogo.mundo.economia.total(item), tinha - 1, "o presente (%s) sai da mochila uma vez só" % item)
	return disse


## Dia de festa: leva para a mesa tudo que serve. Verdade se a mesa encheu.
func _encher_a_festa() -> bool:
	var m: Mundo = jogo.mundo
	if m.vila.festa.is_empty() or not await _na_obra(m.obras.todas("mesa")[0], "Mesa"):
		return false
	var t: PainelMesa = jogo.telas[&"mesa"]
	await _ate(func() -> bool: return t.visible, 60)
	await _quadros(25)
	_certo(t.aba == &"festa", "no dia da festa a mesa abre na festa")
	for vez in 12:
		if m.vila.festa.venceu or t.na_festa.casas.is_empty() or desistiu:
			break
		var qual: String = t.na_festa.casas.keys()[0]
		var falta: int = m.vila.festa.meta - m.vila.festa.porcoes
		var tinha := m.economia.total(qual)
		await _aperte_este(t.na_festa.casas[qual])
		await _aperte_este(t.na_festa.botoes[&"tudo"])
		await _quadros(20)
		_certo(tinha - m.economia.total(qual) <= falta, "a festa leva só o que falta: tinha %d %s, faltavam %d porções, ficaram %d" % [tinha, qual, falta, m.economia.total(qual)])
	if m.vila.festa.venceu:
		_certo(_le("A mesa encheu!"), "a festa comemora")
		await _foto("festa")
		await _quadros(50)
		await _aperte("Dançar!")
		await _quadros(20)
	await _fechar_tela()
	return m.vila.festa.venceu


## Abre o caderno e le as cartas novas. Devolve quantas.
func _ler_cartas() -> int:
	var c: PainelCaderno = jogo.telas[&"caderno"]
	await _aperte_este(jogo.hud._caderno)
	await _ate(func() -> bool: return c.visible, 60)
	await _quadros(20)
	await _aperte("Cartas", c)
	await _quadros(15)
	var n := 0
	for i in range(jogo.mundo.vila.cartas.size() - 1, -1, -1):
		if jogo.mundo.vila.cartas[i].lida or desistiu:
			continue
		var env: Dictionary = c.paginas[&"cartas"].envelopes
		if not env.has(i):
			_falhou("a carta %d não tem envelope na tela" % i)
			break
		await _aperte_este(env[i])
		await _quadros(40)
		_certo(jogo.mundo.vila.cartas[i].lida, "tocar no envelope abre a carta")
		await _ler(" ".join(_escrito()).left(300))
		await _fechar_leitura()
		n += 1
	await _fechar_tela()
	return n


## Abre o caderno no mapa das terras.
func _abrir_terras() -> VilaPagTerras:
	var c: PainelCaderno = jogo.telas[&"caderno"]
	await _aperte_este(jogo.hud._caderno)
	await _ate(func() -> bool: return c.visible, 60)
	await _quadros(20)
	await _aperte("Terras", c)
	await _quadros(20)
	return c.paginas[&"terras"]


## Chama o Mestre Joao para esta terra, pelo caderno. O preco sai uma vez so, e ela fica em obra.
func _chamar_para(id: String) -> bool:
	var m: Mundo = jogo.mundo
	var pag: VilaPagTerras = await _abrir_terras()
	await _aperte_este(pag.pedacos[id])
	await _quadros(10)
	if pag.reviver == null or not _tem_botao("Chamar o João"):
		await _fechar_tela()
		return _falhou("a página das terras não oferece chamar o João para %s: %s" % [id, _escrito()])
	var antes := m.economia.moedas
	await _aperte_este(pag.reviver)
	await _quadros(20)
	_pagou(antes, -int(m.terras.dados(id).preco), "chamar o João para %s" % id)
	_certo(m.terras.em_obra.has(id), "%s ficou em obra" % id)
	await _fechar_tela()
	return m.terras.em_obra.has(id)


## Conversa com quem mora aqui e fecha. Devolve o que ele falou.
func _visitar_so(id: String) -> Array[String]:
	var nada: Array[String] = []
	if not _tem_rua() or not await _chamar(id):
		return nada
	var falas := await _ouvir_falas()
	await _fechar_tela()
	return falas


## Vai ate a arvore, a moita ou a pedra e segura o botao grande ate ela cair.
func _derrubar(chave: Vector2i) -> bool:
	var m: Mundo = jogo.mundo
	var o := m.objetos.lista[chave]
	var perto := func() -> bool: return jogo._mira.get("chave", Grade.NADA) == chave
	if not perto.call():
		await _ir_ate(o.onde, 0.3, perto)
	if not perto.call():
		await _virar(o.onde)
	if not perto.call():
		return _falhou("fui até %s em %s, parei em %s e a mira ficou em %s (%s)" % [o.peca, o.onde, jogo.heroi.lugar(), jogo._mira, _botao_grande()])
	_segurar_botao()
	var caiu := await _ate(func() -> bool: return not m.objetos.de_pe(chave) or _direcional() == null, 600)
	_largar_botao()
	await _ate(func() -> bool: return not jogo.heroi.ocupado(), 120)
	return caiu and not m.objetos.de_pe(chave) or _falhou("bati em %s e não caiu (%s)" % [chave, _botao_grande()])


## Da para chegar ao pe disto? O que esta atras de coisa grande espera o Joao abrir caminho.
func _alcancavel(o: Dictionary) -> bool:
	var via := _caminho(jogo.heroi.lugar(), o.onde)
	return not via.is_empty() and Mira._ate(o, via[-1]) < Mira.BRACO - 0.35


## Tira o que e da pessoa numa terra em obra, sempre o mais perto. Devolve quantos cairam.
func _limpar(terra: String, quantos := 99) -> int:
	return await _bater_em(terra, quantos) if jogo.mundo.terras.em_obra.has(terra) else 0


## Na terra viva so com o machado na mao: arbusto e pedrinha viram madeira e pedra.
func _juntar(item: String, quanto: int) -> bool:
	var e: Economia = jogo.mundo.economia
	await _escolher(Mira.MACHADO)
	while e.total(item) < quanto and not desistiu and await _bater_em("fazenda", 1, item) == 1:
		pass
	return e.total(item) >= quanto


func _bater_em(terra: String, quantos: int, item := "") -> int:
	var m: Mundo = jogo.mundo
	var fez := 0
	while fez < quantos and (m.terras.em_obra.has(terra) or m.terras.vivas.has(terra) and item != "") and _direcional() != null and not desistiu:
		var alvo := Grade.NADA
		var menor := INF
		for k in m.objetos.em(terra):
			var d: float = m.objetos.lista[k].onde.distance_to(jogo.heroi.lugar())
			if d < menor and m.pode_golpear(k) and (item == "" or m.objetos.lista[k].da.has(item)) and _alcancavel(m.objetos.lista[k]):
				menor = d
				alvo = k
		if alvo == Grade.NADA or not await _derrubar(alvo):
			break
		fez += 1
	return fez


## Quando a ultima coisa sai, a festa comeca sozinha com a tela livre. Espera ela passar.
func _ver_a_festa() -> bool:
	if _com_tela():
		await _fechar_tela()
	if not await _ate(func() -> bool: return jogo.cenario.festejando(), 400):
		return _falhou("a terra reviveu e a festa não veio")
	return await _ate(func() -> bool: return not jogo.cenario.festejando(), 900)


## Uma terra reviveu bem agora: os botoes somem, e quem joga assiste. Diz se teve festa.
func _festa_no_meio() -> bool:
	if not jogo.cenario.festejando():
		return false
	await _ate(func() -> bool: return not jogo.cenario.festejando(), 900)
	await _quadros(3)
	return true


func _fechar_leitura() -> void:
	for nome: String in ["Guardar", "Pronto", "Que bom!", "Fechar"]:
		if _tem_botao(nome):
			await _aperte(nome)
			await _quadros(30)
			return


func _pegar_da_banca() -> bool:
	var m: Mundo = jogo.mundo
	var bancas := m.obras.todas("banca")
	if bancas.is_empty() or not await _na_obra(bancas[0], "Banca"):
		return false
	await _ate(func() -> bool: return jogo.telas[&"mesa"].visible, 60)
	await _quadros(25)
	var tinha := not m.vila.banca.is_empty()
	if tinha:
		await _aperte("Pegar tudo")
		await _quadros(30)
	await _fechar_tela()
	return tinha and m.vila.banca.is_empty()


## Joga so pela dica ate valer `ate`, ou ate o dia passar de `dias`. Conta quanto tempo a tela deixou a pessoa sem ordem.
func _viver_pela_dica(ate: Callable, dias: int, conta := true) -> void:
	var ultima := ""
	var teima := 0
	while not ate.call() and _dia() <= dias and not desistiu:
		if jogo.assistir.aberto:
			await _ate(func() -> bool: return not jogo.assistir.aberto, 9000)
			await _quadros(60)
		if _com_tela():
			await _ler(" ".join(_escrito()).left(120))
			await _fechar_tela()
		await _quadros(3)
		var d := _dica()
		if d != ultima:
			if conta:
				print("       %6.0f s  dia %d  %4d toques  %4d moedas   \"%s\"%s" % [_agora(), _dia(), toques, jogo.mundo.economia.moedas, d, "" if _ordem(d) != &"" else "   (nada a fazer)"])
			ultima = d
			teima = 0
			await _ler(d)
		if teima > 2 or not await _obedecer(d):
			await _rotina(_semente_para(d))
			sem_ordem += 1
		teima += 1


# ------------------------------------------------------------------ dormir

func _dia() -> int:
	return jogo.mundo.relogio.dia


## Vai ate a cama e dorme. Se perguntarem, responde que sim. Na noite de ataque devolve falso, com a noite aberta.
func _dormir_na_cama() -> bool:
	var hoje := _dia()
	if not await _usar(jogo._lugar_porta, "Dormir"):
		return _dia() != hoje
	await _quadros(4)
	if jogo.pergunta.visible:
		await _ler(jogo.pergunta._texto.text)
		await _calma()
		await _aperte("Dormir", jogo.pergunta)
	return await _acordar(hoje)


## Espera a cortina abrir no dia seguinte.
func _acordar(hoje: int) -> bool:
	if not await _ate(func() -> bool: return _dia() != hoje or jogo.assistir.aberto, 400):
		return _falhou("dormi e o dia não virou")
	if jogo.assistir.aberto:
		return false
	if not await _ate(func() -> bool: return not jogo._dormindo and not jogo.hud._cortina.visible, 300):
		return _falhou("a cortina da noite não abriu")
	await _quadros(12)
	return true


# ------------------------------------------------------------------ o personagem e a casa por dentro
## Ja tem a tela de criar e o quarto? Sem as frentes deles, a tela e um aviso e o quarto nao abre.
func _tem_criar() -> bool:
	return jogo.telas[&"criar"].get("palco") != null


func _tem_quarto() -> bool:
	return "chao" in jogo.por_dentro


## O jogo como ele abre pela primeira vez na vida, sem ninguem ter feito o personagem.
func _abrir_pela_primeira_vez(semente: int) -> void:
	await _comecar(semente)
	Salvamento.new().apagar()
	jogo.free()
	(load("res://principal.gd") as GDScript).set("_ja_abriu", false)
	jogo = load("res://principal.tscn").instantiate()
	add_child(jogo)
	jogo.mundo.semente = semente
	await _quadros(40)


## Anda la dentro, em linha reta: o quarto e pequeno, e a parede e os moveis seguram.
func _andar_dentro(ate: Vector2, chega := Callable(), limite := 300) -> bool:
	for i in limite:
		var falta: Vector2 = ate - (jogo.heroi.lugar() - jogo.por_dentro.chao.origem)
		if (chega.is_valid() and chega.call()) or falta.length() < 0.12:
			break
		_andar(falta.normalized())
		await _quadros(1)
	_andar(Vector2.ZERO)
	await _quadros(12)
	return not chega.is_valid() or chega.call()


## Entra em casa pelo botao pequeno da porta.
func _entrar_em_casa() -> bool:
	if not await _usar(jogo._lugar_porta, "Dormir", false):
		return false
	await _aperte("Entrar")
	return await _ate(func() -> bool: return jogo.por_dentro.aberto and not jogo.por_dentro.passando() and not jogo.heroi.ocupado(), 400) or _falhou("não entrei em casa")


## Vai ate o movel (ou a porta) em que o botao grande diz isto, parando do lado dele que esta livre.
func _achar_dentro(diz: String) -> bool:
	var vale := func() -> bool: return _botao_grande() == diz
	var quarto: Node = jogo.por_dentro
	var acao: StringName = {"Dormir": &"dormir", "Vestir": &"vestir", "Sair": &"sair"}.get(diz, &"")
	for x: Array in quarto._alcancaveis():
		if x[0] != acao:
			continue
		for lado: Vector2 in [Vector2(0, 0.8), Vector2(-0.8, 0), Vector2(0.8, 0), Vector2(0, -0.8), Vector2(0, 1.0), Vector2(-1.1, 0)]:
			await _andar_dentro(Vector2(0, 0.6), vale)
			if vale.call() or await _andar_dentro(x[2] + lado, vale):
				return true
			_andar(-lado.normalized())
			await _quadros(4)
			_andar(Vector2.ZERO)
			await _quadros(12)
			if vale.call():
				return true
	for p: Vector2 in [Vector2(0, 0.6), Vector2(1.4, 1.0), Vector2(-1.4, 1.0), Vector2(0, -0.4)]:
		if vale.call() or await _andar_dentro(p, vale):
			return true
	return _falhou("andei pelo quarto todo e o botão grande nunca disse \"%s\"" % diz)


# ------------------------------------------------------------------ a noite
## Uma linha para cada passo da noite que a tela mostrou: onde esta cada bicho e o que faz. Serve para comparar com o replay.
func _anotar_a_noite(em: Dictionary) -> void:
	var a: Ataque = jogo.assistir.mundo.ataque if jogo.assistir.mundo != null else null
	if a == null or a.passos in em:
		return
	var l := []
	for i in a.pos.size():
		l.append([roundi(a.pos[i].x * 1000), roundi(a.pos[i].y * 1000), a.estado[i]])
	em[a.passos] = hash(l)


## Na rua, de lanterna: corre para quem ameaca, levanta o que caiu e recarrega a besta, sempre pelo botao grande.
## Volta quando a noite acaba. `em` recebe as anotacoes da noite. Devolve {Espantar, Levantar, Recarregar}: quantas vezes.
func _ajudar_na_rua(em: Dictionary, limite := 5400) -> Dictionary:
	var assistir: Assistir = jogo.assistir
	var fez := {"Espantar": 0, "Levantar": 0, "Recarregar": 0}
	var solta := 0
	for i in limite:
		if not assistir.na_rua or assistir.mundo.ataque == null or assistir.mundo.ataque.acabou or desistiu:
			break
		_anotar_a_noite(em)
		var a := assistir.mundo.ataque
		var aqui: Vector2 = jogo.heroi.lugar()
		var diz := assistir.painel._acao_nome.text
		var alvo := Vector2.INF
		for q in a.caidas:
			if fez["Levantar"] < 2 and a._meio_de_pe(q).distance_to(aqui) < alvo.distance_to(aqui):
				alvo = a._meio_de_pe(q)
		if alvo == Vector2.INF and fez["Recarregar"] < 1 and fez["Espantar"] > 0:
			for b in a.bestas:
				if b.pode <= a.passos and b.p.distance_to(aqui) < alvo.distance_to(aqui):
					alvo = b.p
		if alvo == Vector2.INF:
			for k in a.pos.size():
				if a.na_fazenda(k) and a.estado[k] != Ataque.Estado.FUGINDO and a.pos[k].distance_to(aqui) < alvo.distance_to(aqui):
					alvo = a.pos[k]
		if diz != "" and solta <= 0 and not jogo.heroi.ocupado():
			_andar(Vector2.ZERO)
			await _aperte_este(assistir.painel._acao, 3)
			fez[diz] = fez.get(diz, 0) + 1
			solta = 40
		elif alvo == Vector2.INF or aqui.distance_to(alvo) < 0.7:
			_andar(Vector2.ZERO)
		else:
			var via := _caminho(aqui, alvo)
			var vai := alvo if via.size() < 2 else via[1]
			_andar((vai - aqui).normalized())
		solta -= 1
		await _quadros(1)
	_andar(Vector2.ZERO)
	return fez


## Espera anoitecer do lado de fora, sem fazer nada. Verdade quando eles chegaram.
func _esperar_a_noite() -> bool:
	return await _ate(func() -> bool: return jogo.assistir.aberto, 20000) or _falhou("esperei anoitecer e o ataque não começou")


# ------------------------------------------------------------------ o celular em volta do jogo
## Alguem ligou: o app sai da frente e volta. `dedos`: ainda tinha dedo na tela, e o sistema nunca conta que ele saiu.
func _ligacao(quadros := 30) -> void:
	for o_que: int in [NOTIFICATION_APPLICATION_FOCUS_OUT, NOTIFICATION_APPLICATION_PAUSED]:
		get_tree().root.propagate_notification(o_que)
	await _quadros(quadros)
	for o_que: int in [NOTIFICATION_APPLICATION_RESUMED, NOTIFICATION_APPLICATION_FOCUS_IN]:
		get_tree().root.propagate_notification(o_que)
	await _quadros(10)


## A janela muda de tamanho com o jogo aberto: girou, abriu a dobra, dividiu a tela.
func _girar(tamanho: Vector2i) -> void:
	get_window().size = tamanho
	await _quadros(25)


## Dedo nervoso: toca `vezes` no mesmo lugar, sem esperar a tela responder. Se outra coisa aparecer embaixo do dedo, leva o toque.
## No tempo do relogio de verdade, porque ha telas que contam milissegundos para nao aceitar o toque seguinte.
func _martelar(p: Vector2, vezes := 8, folga := 3) -> void:
	for i in vezes:
		var de := Time.get_ticks_msec()
		_desce(p)
		await _quadros(3)
		_sobe(p)
		await _quadros(folga)
		var falta := (3 + folga) * 1000 / 60 - (Time.get_ticks_msec() - de)
		if falta > 0:
			OS.delay_msec(falta)


## O que a pessoa tem: o que o dedo nervoso nao pode duplicar nem gastar sem querer.
func _bens() -> Dictionary:
	var m: Mundo = jogo.mundo
	var cheios := func(d: Dictionary) -> Dictionary:
		var r := {}
		for id: String in d:
			if d[id]:
				r[id] = d[id]
		return r
	return {moedas = m.economia.moedas, mochila = cheios.call(m.economia.mochila), sementes = cheios.call(m.economia.sementes), sabe = cheios.call(m.economia.sabe),
		pecas = cheios.call(m.economia.pecas), obras = m.obras.feitas.size(), mesa = cheios.call(m.vila.mesa), banca = cheios.call(m.vila.banca), dia = m.relogio.dia}


func _voltar_do_celular() -> void:
	get_tree().root.propagate_notification(NOTIFICATION_WM_GO_BACK_REQUEST)
	await _quadros(12)


# ------------------------------------------------------------------ o conferidor

## O robo nao conseguiu fazer o que uma pessoa faria. Depois de algumas, desiste da jornada: o resto seria so eco da primeira.
func _falhou(aviso: String) -> bool:
	if desistiu:
		return false
	_defeito(aviso, true)
	_tropecos += 1
	if _tropecos >= TROPECOS:
		desistiu = true
		printerr("   o robô desistiu desta jornada")
	return false


## Um defeito conta uma vez, com foto (ou com o que estava escrito na tela, quando nao ha tela).
func _defeito(aviso: String, no_ato := false) -> void:
	defeitos[aviso] = defeitos.get(aviso, 0) + 1
	if defeitos[aviso] > 1 and not no_ato:
		return
	for t in tolerar:
		if t in aviso:
			conhecidos[aviso] = conhecidos.get(aviso, 0) + 1
			return
	_certo(false, "%s [%s]" % [aviso, _onde_estou()])
	if fotos == "":
		printerr("            na tela: ", " / ".join(_escrito()).left(500))
		printerr("            botões: ", ", ".join(_olhar().botoes.map(func(b: Dictionary) -> String: return "%s %d,%d%s" % [_nome_de(b.c).left(40), b.r.get_center().x, b.r.get_center().y, "" if _ponto(b.c, b.r) != Vector2.INF else " coberto"])).left(900))
	else:
		_revelar.append("falha_" + aviso.left(40))      # a foto sai no proximo quadro


func _onde_estou() -> String:
	if not is_instance_valid(jogo):
		return "jogo fechado"
	return "dia %d, %.0f s, %d toques, semente %d" % [_dia(), _agora(), toques, jogo.mundo.semente]


## Guarda uma foto da tela agora. Devolve o caminho, ou vazio sem tela.
func _foto(nome: String) -> String:
	if fotos == "" or DisplayServer.get_name() == "headless":
		return ""
	_n_foto += 1
	var caminho := fotos.path_join("%s_%02d_%s.png" % [parte if parte != "" else "j", _n_foto, nome.validate_filename().replace(" ", "_").replace("\"", "")])
	_desenhar(true)
	for i in 3:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(caminho)
	_desenhar(false)
	print("       foto: ", caminho)
	return caminho


## Erro ou aviso de script no registro.
func _ouvir() -> void:
	for e in _escuta.tirar():
		_defeito("registro: " + e)


func _conferir_tela() -> void:
	var v := _olhar()
	var agora := {}
	for b: Dictionary in v.botoes:
		agora[b.c.get_instance_id()] = b.inteiro
	for t: Dictionary in v.textos:
		agora[t.c.get_instance_id()] = [t.r, t.texto]
	if agora != _antes:                          # ainda mexendo: espera parar
		_antes = agora
		return
	var chave := hash(agora)
	if _olhadas.has(chave):
		return
	_olhadas[chave] = true
	if jogo.hud._cortina.visible:
		return
	var tela := _tela()
	var vivos: Array[Dictionary] = []
	for b: Dictionary in v.botoes:
		var c: Control = b.c
		if not b.rola and not tela.grow(1.0).encloses(b.inteiro) and _ponto(c, b.r) != Vector2.INF:
			_defeito("botão %s sai da tela: %s (%s)" % [_nome_de(c), b.inteiro, _dono(c)])
		if _alcanca(c, b.r.get_center()):
			vivos.append(b)
	for i in vivos.size():
		for k in range(i + 1, vivos.size()):
			var a: Dictionary = vivos[i]
			var b: Dictionary = vivos[k]
			var x: Rect2 = a.r.intersection(b.r)
			if x.size.x > 6.0 and x.size.y > 6.0 and not a.c.is_ancestor_of(b.c) and not b.c.is_ancestor_of(a.c) and _se_tapam(a, b, x):
				_defeito("botão %s em cima de %s: %s (%s)" % [_nome_de(b.c), _nome_de(a.c), x.size, _dono(b.c)])
	var limpos: Array[Dictionary] = []
	for t: Dictionary in v.textos:
		var em_cima := _quem_pega(t.r.get_center())
		var l := t.c as Label
		if l == null:
			continue
		t.escrito = _area_escrita(l)
		if _tapado(em_cima, t, v):
			continue
		if t.corte == tela and not tela.grow(2.0).encloses(t.escrito):
			_defeito("texto \"%s\" sai da tela: %s (%s)" % [t.texto.left(50), t.escrito, _dono(l)])
		if _cortado(l):
			_defeito("texto cortado: \"%s\" (%s)" % [t.texto.left(80), _dono(l)])
		if t.botao != null and not (t.botao.inteiro as Rect2).grow(10.0).encloses(t.escrito):
			_defeito("texto \"%s\" sai do botão dele: %s em %s (%s)" % [t.texto.left(50), t.escrito, t.botao.inteiro, _dono(l)])
		limpos.append(t)
	for i in limpos.size():
		for k in range(i + 1, limpos.size()):
			var x: Rect2 = (limpos[i].escrito as Rect2).intersection(limpos[k].escrito).intersection(limpos[i].r).intersection(limpos[k].r)
			var menor := minf(limpos[i].escrito.get_area(), limpos[k].escrito.get_area())
			if x.has_area() and x.size.y > 10.0 and x.get_area() > menor * 0.2:
				_defeito("texto \"%s\" em cima de \"%s\" (%s, %s)" % [limpos[k].texto.left(40), limpos[i].texto.left(40), _dono(limpos[k].c), _dono(limpos[i].c)])


## Botao redondo so ocupa o circulo: canto de quadrado em cima de canto de quadrado nao atrapalha ninguem.
func _se_tapam(a: Dictionary, b: Dictionary, x: Rect2) -> bool:
	for u: Vector2 in [Vector2(0.5, 0.5), Vector2(0.1, 0.1), Vector2(0.9, 0.1), Vector2(0.1, 0.9), Vector2(0.9, 0.9)]:
		var p := x.position + x.size * u
		if _no_desenho(a.c, p) and _no_desenho(b.c, p):
			return true
	return false


func _no_desenho(c: Control, p: Vector2) -> bool:
	var r := c.get_global_rect()
	if absf(r.size.x - r.size.y) < 2.0 and c.get_theme_stylebox(&"normal") is StyleBoxFlat and (c.get_theme_stylebox(&"normal") as StyleBoxFlat).corner_radius_top_left >= int(r.size.x * 0.45):
		return p.distance_to(r.get_center()) < r.size.x * 0.5
	return r.has_point(p)


## Este texto esta debaixo de outra coisa que nao e dele?
func _tapado(em_cima: Control, t: Dictionary, v: Dictionary) -> bool:
	if em_cima == null or em_cima == t.c or em_cima.is_ancestor_of(t.c) or (t.c as Node).is_ancestor_of(em_cima):
		return false
	for b: Dictionary in v.botoes:
		if b.c == em_cima:
			return b.ordem > t.ordem
	return em_cima.is_greater_than(t.c) and em_cima.z_index >= (t.c as Control).z_index


static func _cortado(l: Label) -> bool:
	if l.autowrap_mode != TextServer.AUTOWRAP_OFF:
		return l.get_visible_line_count() < l.get_line_count()
	if l.clip_text or l.text_overrun_behavior != TextServer.OVERRUN_NO_TRIMMING:
		return _tamanho_do_texto(l).x > l.size.x + 1.5
	return false


static func _tamanho_do_texto(l: Label) -> Vector2:
	return l.get_theme_font(&"font").get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size(&"font_size"))


## O retangulo do que esta escrito, dentro do Label, que pode ser bem maior.
static func _area_escrita(l: Label) -> Rect2:
	var r := l.get_global_rect()
	if l.autowrap_mode != TextServer.AUTOWRAP_OFF and l.get_line_count() > 1:
		return r
	var t := _tamanho_do_texto(l) * l.get_global_transform().get_scale()
	t = t.min(r.size)
	var x := [0.0, 0.5, 1.0, 0.0][l.horizontal_alignment] as float
	var y := [0.0, 0.5, 1.0, 0.0][l.vertical_alignment] as float
	var linha := t.y / maxi(1, l.get_line_count())      # a letra tem ar em cima e embaixo: so o miolo conta
	return Rect2(r.position + (r.size - t) * Vector2(x, y), t).grow_individual(0, -linha * 0.22, 0, -linha * 0.22)


## Moeda e item nunca negativos, ninguem dentro de parede, camera nunca dentro de obra.
func _conferir_mundo() -> void:
	var m: Mundo = jogo.mundo
	var e := m.economia
	if e.moedas < 0:
		_defeito("moedas negativas: %d" % e.moedas)
	for x: Array in [["mochila", e.mochila], ["caixote", e.caixote], ["semente", e.sementes], ["peça", e.pecas], ["banca", m.vila.banca]]:
		for id: Variant in x[1]:
			if (x[1][id] is int or x[1][id] is float) and x[1][id] < 0:
				_defeito("%s negativa: %s %s" % [x[0], id, x[1][id]])
	for q in m.obras.feitas:
		var o := m.obras.feitas[q]
		for d: Dictionary in [o.entrada, o.saida]:
			for id: Variant in d:
				if d[id] < 0:
					_defeito("%s com %s negativo" % [o.id, id])
	if not jogo.heroi.visible or jogo.por_dentro.aberto or (jogo.por_dentro.has_method("passando") and jogo.por_dentro.passando()):
		return
	var eu: Vector2 = jogo.heroi.lugar()
	if jogo.cenario.dentro(eu, 0.1) and not jogo.construir.aberto:
		_defeito("o personagem está dentro de uma coisa em %s" % eu)
	var cam: Vector3 = jogo.ambiente.camera.global_position
	for q in m.obras.feitas:
		var o := m.obras.feitas[q]
		if o.id != "esteira" and cam.y < 2.2 and Obras.distancia(o, Vector2(cam.x, cam.z)) < 0.05:
			_defeito("a câmera entrou em %s" % o.id)


## O que esta no disco e a fazenda viva, exato. Usa o mesmo aviso que o celular da quando a pessoa sai do jogo.
func _conferir_guardado(quando: String) -> void:
	jogo.notification(NOTIFICATION_APPLICATION_PAUSED)
	var no_disco: Variant = Salvamento.new().ler().get("mundo")
	var viva: Variant = JSON.parse_string(JSON.stringify(jogo.mundo.para_dados()))
	var d := _diferenca(no_disco, viva, "mundo")
	_certo(d == "", "%s: a fazenda do disco não é a viva: %s" % [quando, d])
	var outro: Mundo = Mapa.new().mundo(jogo.ajustes)
	_certo(outro.de_dados(no_disco), "%s: a fazenda do disco abre" % quando)
	d = _diferenca(JSON.parse_string(JSON.stringify(outro.para_dados())), viva, "mundo")
	_certo(d == "", "%s: abrir o que foi guardado muda a fazenda: %s" % [quando, d])
	jogo.notification(NOTIFICATION_APPLICATION_RESUMED)
	await _quadros(2)


## A primeira diferenca entre dois montes de dados, ou vazio.
static func _diferenca(a: Variant, b: Variant, onde: String) -> String:
	if a is Dictionary and b is Dictionary:
		for k: Variant in a:
			if not b.has(k):
				return "%s.%s sumiu (era %s)" % [onde, k, str(a[k]).left(60)]
			var d := _diferenca(a[k], b[k], "%s.%s" % [onde, k])
			if d != "":
				return d
		for k: Variant in b:
			if not a.has(k):
				return "%s.%s apareceu (%s)" % [onde, k, str(b[k]).left(60)]
		return ""
	if a is Array and b is Array:
		if a.size() != b.size():
			return "%s: %d contra %d" % [onde, a.size(), b.size()]
		for i in a.size():
			var d := _diferenca(a[i], b[i], "%s[%d]" % [onde, i])
			if d != "":
				return d
		return ""
	if (a is float or a is int) and (b is float or b is int):
		return "" if is_equal_approx(a, b) else "%s: %s contra %s" % [onde, a, b]
	return "" if a == b else "%s: %s contra %s" % [onde, str(a).left(60), str(b).left(60)]


## Quantos nos ha, por tipo, nas telas e no mundo. Para comparar o mesmo momento em dois dias.
func _contar_nos() -> Dictionary:
	var c := {}
	var fila: Array[Node] = [jogo]
	while not fila.is_empty():
		var n: Node = fila.pop_back()
		var s := n.get_script() as Script
		var k := s.resource_path.get_file() if s != null and s.resource_path != "" else n.get_class()
		c[k] = c.get(k, 0) + 1
		fila.append_array(n.get_children())
	c["soltos"] = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	return c


# ------------------------------------------------------------------ no fim

## Anota a primeira vez de cada coisa: quando foi, em que dia, com quantos toques.
func _ouvir_marcos() -> void:
	marcos.clear()
	jogo.mundo.fato.connect(func(nome: StringName, d: Dictionary) -> void:
		var k := String(nome)
		for c: String in ["peca", "pesquisa", "item", "cultivo", "maquina", "semente", "terra"]:
			if d.has(c):
				k += " " + str(d[c])
				break
		if not marcos.has(k):
			marcos[k] = [_agora(), _dia(), toques])


func _tabela(quais: Array[String]) -> void:
	for k in quais:
		var qual := k                           # "presenteou" vale o primeiro presente, de qualquer coisa
		for x: String in marcos:
			if not marcos.has(qual) and x.begins_with(k + " "):
				qual = x
		if marcos.has(qual):
			print("       %-26s %4.0f s  dia %-2d %4d toques" % [qual, marcos[qual][0], marcos[qual][1], marcos[qual][2]])
		else:
			print("       %-26s   nunca" % k)


func _marco(nome: String) -> void:
	if not marcos.has(nome):
		marcos[nome] = [_agora(), _dia(), toques]
	print("       %6.0f s  dia %d  %4d toques  %4d moedas   %s" % [_agora(), _dia(), toques, jogo.mundo.economia.moedas, nome])


func _terminar() -> void:
	_soltar_tudo()
	await _quadros(4)
	_ouvir()
	for c in conhecidos:
		print("       já relatado: %s" % c)
	conhecidos.clear()
	_certo(true, "terminou")
	Input.flush_buffered_events()
	jogo.free()
	_malha_de = 0
	_antes = {}


## Ouve o registro da Godot: erro de motor, de script, de shader, e aviso.
class Escuta extends Logger:
	const DE_FORA := ["ObjectDB", "resources still in use", "leaked at exit"]
	var _ouvidos: PackedStringArray = []
	var _trava := Mutex.new()

	func _log_error(funcao: String, arquivo: String, linha: int, codigo: String, razao: String, _editor: bool, tipo: int, rastro: Array[ScriptBacktrace]) -> void:
		var frase := "%s: %s em %s:%d (%s)" % [["erro", "aviso", "erro de script", "erro de shader"][clampi(tipo, 0, 3)], razao if razao != "" else codigo, arquivo.get_file(), linha, funcao]
		for r in rastro:
			if r.get_frame_count() > 0:
				frase += " <- %s:%d" % [r.get_frame_file(0).get_file(), r.get_frame_line(0)]
		_trava.lock()
		_ouvidos.append(frase)
		_trava.unlock()

	func tirar() -> PackedStringArray:
		_trava.lock()
		var s := _ouvidos
		_ouvidos = PackedStringArray()
		_trava.unlock()
		for x: String in DE_FORA:
			for i in range(s.size() - 1, -1, -1):
				if x in s[i]:
					s.remove_at(i)
		return s
