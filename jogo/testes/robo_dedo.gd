extends "res://testes/jogo_base.gd"
## O robo que joga como gente: so o dedo na tela. Anda com o direcional, aperta o botao onde ele esta, le o que esta escrito.
## Pode ler o mundo para conferir, nunca para mudar. Enquanto joga, um conferidor olha tudo o que passa pela tela.
##
## Com foto: rode com tela (xvfb-run, sem --headless) e "-- so=jornada fotos=/pasta". Sem tela, a falha escreve o que estava na tela.

const PASSO := 0.5                              ## metros entre dois pontos do caminho
const PALAVRAS := 3.3                           ## por segundo: quem le devagar
const PENSA := 18                               ## quadros entre um toque e outro, para quem nao tem pressa

var relogio := 0                                ## quadros jogados: 60 por segundo de jogo
var toques := 0                                 ## cada vez que um dedo encosta
var defeitos: Dictionary[String, int] = {}      ## frase -> quantas vezes. Cada uma falha uma vez so
var fotos := ""                                 ## pasta das fotos, ou vazio
var ligado := true                              ## o conferidor da tela
var tolerar: Array[String] = []                 ## pedacos de frase de defeito ja relatado, de arquivo de outra frente
var conhecidos: Dictionary[String, int] = {}    ## os tolerados que apareceram: vao para o registro, sem falhar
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
		RenderingServer.render_loop_enabled = false     # so desenha na hora da foto: o resto do tempo joga


func _exit_tree() -> void:
	OS.remove_logger(_escuta)
	RenderingServer.render_loop_enabled = true


# ------------------------------------------------------------------ abrir, fechar, esperar

## Fazenda nova com a semente pedida (0: a que vier). E a unica coisa que o robo escolhe por fora.
func _comecar(semente := 0) -> void:
	seed(semente + 1)
	relogio = 0
	toques = 0
	_andando = false
	_agindo = false
	await _abrir()
	if semente != 0:
		jogo.mundo.semente = semente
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
	toques += 1
	_encostar(_na_janela(p), true, dedo)


func _sobe(p: Vector2, dedo := 1) -> void:
	_encostar(_na_janela(p), false, dedo)


func _arrasta(p: Vector2, dedo := 1) -> void:
	var e := InputEventScreenDrag.new()
	e.index = dedo
	e.position = _na_janela(p)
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
		for t: String in b.textos + [tudo]:
			var x := t.to_lower()
			n = maxi(n, 3 if x == quero else (2 if x.begins_with(quero) else (1 if quero in x else 0)))
		if n > nota:
			nota = n
			melhor = b
	return melhor


func _tem_botao(nome: String, so_em: Control = null) -> bool:
	return not _achar(nome, so_em).is_empty()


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
		if lista.grow(-2.0).encloses(r) or (_visto(c).get_area() > r.get_area() * 0.72 and vez > 0):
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
	for d: VirtualJoystick in [jogo.hud.direcional, jogo.assistir.painel.get(&"direcional")]:
		if d != null and d.is_visible_in_tree():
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
	var chave := hash([c.barreiras.size(), c.passeio, jogo.mundo.obras.feitas.keys(), c.vivas.keys()])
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
	while relogio < fim and _direcional() != null:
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
			_falhou("segurei \"%s\" no canteiro %s e nada mudou" % [_botao_grande(), alvo])
			break
		fez += 1
	_largar_botao()
	await _ate(func() -> bool: return not jogo.heroi.ocupado(), 120)
	return fez


## Abre canteiros com a enxada em cada quadrado pedido.
func _cavar(onde: Array[Vector2i]) -> int:
	var fez := 0
	await _escolher(Mira.ENXADA)
	for q in onde:
		var c := Grade.centro(q)
		var mira := func() -> bool: return jogo._mira.q == q and jogo._mira.acao == Mira.ABRIR
		if not mira.call():
			await _ir_ate(c + Vector2(0, 0.8), 0.15, mira)
		if not mira.call():
			await _virar(c)
		if not mira.call():
			_falhou("com a enxada na frente de %s, a mira ficou em %s (%s)" % [q, jogo._mira.q, _botao_grande()])
			continue
		await _agir()
		fez += 1 if jogo.mundo.cultivos.vazio(q) else 0
	return fez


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


# ------------------------------------------------------------------ o conferidor

func _falhou(aviso: String) -> bool:
	_defeito(aviso, true)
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
		printerr("            na tela: ", " / ".join(_escrito()).left(700))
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
	RenderingServer.render_loop_enabled = true
	for i in 3:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(caminho)
	RenderingServer.render_loop_enabled = false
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
	if l.autowrap_mode != TextServer.AUTOWRAP_OFF:
		return r
	var t := _tamanho_do_texto(l) * l.get_global_transform().get_scale()
	t = t.min(r.size)
	var x := [0.0, 0.5, 1.0, 0.0][l.horizontal_alignment] as float
	var y := [0.0, 0.5, 1.0, 0.0][l.vertical_alignment] as float
	return Rect2(r.position + (r.size - t) * Vector2(x, y), t)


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
	if not jogo.heroi.visible or jogo.por_dentro.aberto:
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

func _marco(nome: String) -> void:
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
