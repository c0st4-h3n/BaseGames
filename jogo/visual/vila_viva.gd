class_name VilaViva
extends Node3D
## Os vizinhos na tela: onde cada um esta, andando, trabalhando, conversando. Le `mundo.vila` e nunca muda nada nela.
##
## `vila.onde(id)` diz o lugar e o que faz ("praca", "sentar"); aqui isso vira um ponto no mapa, um caminho e uma fila de poses
## (`VizinhoRoteiro`), que o corpo (`Vizinho`) cumpre. Tudo na batida do Compasso: por quadro, nada.
##
## perto, reagir, encarar, onde, refazer, recolher: ver docs/V1_TELAS.md
## parente_perto(onde), parente_falou(morador, i)   os parentes das familias: um toque e uma frase num balao, sem abrir tela
## joao_batendo, joao_golpe                         onde o Mestre Joao bate agora, e o sinal de cada golpe na pose do contato
## trabalha_em(q)    tem alguem da familia no posto dentro deste lugar de trabalho? A roda gira
## em_casa(id)       esta dentro de casa agora? a janela acende
## chovendo          quem cuida do ceu liga: quem passeia se abriga

const OLHA := 8                                 ## cabecas por batida: a vila inteira em um quarto de segundo
const ALCANCE := 1.35                           ## metros em que da para conversar
const NA_JANELA := 0.8                          ## a mais quando ele esta na janela: a parede fica no meio
const OI := 2.7                                 ## e em que ele percebe a pessoa
const ESQUECE := 5.0                            ## afastou isto, o proximo encontro ganha outro aceno
const EM_CIMA_DO_BALAO := Vector2(0.36, 0)      ## a camera da conversa mira um pouco ao lado dele: o bico do balao aponta para a cabeca
const PASSO_FIXO := 12.0
const MAX_BALOES := 4
const FALA_COM_PARENTE := 1.25                  ## metros em que o parente responde
const VE_A_TERRA := 14.0                        ## metros em que uma terra revivendo faz o vizinho parar para ver

signal joao_golpe(onde: Vector2)                ## o machado, a picareta ou o martelo dele encostou agora

var joao_batendo: Vector2:                      ## `Vector2.INF` se ele nao esta batendo agora
	get: return roteiro.servico.batendo()
var mundo: Mundo
var chovendo := false: set = _por_chuva
var caminhos := VizinhoCaminhos.new()
var roteiro := VizinhoRoteiro.new()
var vista := VizinhoVista.new()
var gente: Dictionary[String, Vizinho] = {}
var filhos: Dictionary[String, Vizinho] = {}    ## os parentes: "vaca:0" e o primeiro que chegou na casa da vaca
var sei: Dictionary[String, Dictionary] = {}    ## o que a tela lembra de cada um, parente tambem: ver `_novo`
var _todos: Array[String] = []
var _balao := VizinhoBalao.new()
var _disse: Dictionary[String, int] = {}        ## a ultima frase de cada parente
var _agenda: Array[Array] = []                  ## [batida, o que fazer]
var _festejam: Dictionary[String, Array] = {}   ## quem vai comemorar a terra nova -> [batida, para onde olha]
var heroi := Vector2.INF                        ## a ultima vez que perguntaram quem esta perto
var ambiente: Ambiente
var _efeitos: Efeitos
var _malhas: Dictionary[String, Mesh]
var _sombra := VizinhoSombra.new()
var _pecas := Lotes.new()                       ## balao, seta, malinha e toquinho
var _mudou_peca := true
var _resto := 0.0
var _vez := 0
var _n := 0
var _recolhidos := false
var _conversa := ""
var _chega: Tween
var _quadro := []                               ## onde a camera da conversa parou: [onde, largura, inclinacao]
var _aberta := false
var _cenario: Cenario


func montar(de: Mundo, cenario: Cenario, do_ambiente: Ambiente, efeitos: Efeitos) -> void:
	mundo = de
	ambiente = do_ambiente
	_efeitos = efeitos
	caminhos.montar(de, cenario)
	_malhas = Materiais.malhas("res://arte/vizinhos.glb")
	_malhas.merge(Acervo.malhas())
	var da_pessoa := Materiais.malhas("res://arte/personagem.glb")
	for x: String in ["Machado", "Picareta"]:   # a ferramenta do Joao e a mesma da pessoa
		_malhas[x] = da_pessoa.get(x)
	_pecas.malhas = _malhas
	_pecas.sombra = false
	_pecas.material = Materiais.marcada()       # balao, seta e malinha passam na frente do recorte
	_cenario = cenario
	add_child(_pecas)
	add_child(_sombra)
	add_child(_balao)
	_sombra.montar(do_ambiente.sol)
	_pecas.preparar(Materiais.malhas("res://arte/vizinhos.glb").keys().filter(func(p: String) -> bool: return p != "Martelo") + ["Seta"])      # nada nasce no meio da conversa
	roteiro.montar(self, cenario)
	vista.montar(de, cenario)
	mundo.mudou_obra.connect(_mudou_obra)
	mundo.mudou_canteiro.connect(caminhos.sujar)
	mundo.mudou_canteiro.connect(func(_q: Vector2i) -> void: roteiro.mudou_espera())
	mundo.fato.connect(_fato)                   # os da vila tambem saem por aqui
	mundo.objeto_caiu.connect(_caiu)
	cenario.comecou_festa.connect(_ver_a_terra)
	Compasso.bateu.connect(_bateu)
	refazer()


## O roteiro, o servico e a familia apontam um para o outro: sem isto, cada vez que a cena abre de novo a fazenda antiga inteira fica na memoria.
func _notification(o_que: int) -> void:
	if o_que == NOTIFICATION_PREDELETE:
		roteiro.servico.rot = null
		roteiro.familia.rot = null


# ------------------------------------------------------------------ grandes e pequenos
func corpo(id: String) -> Vizinho:
	return gente[id] if gente.has(id) else filhos[id]


func tem(id: String) -> bool:
	return sei.has(id)


func todos() -> Array[String]:
	return _todos


# ------------------------------------------------------------------ o que a principal pede
## Quem esta ao alcance da conversa: {id, onde: Vector2}. Vazio quando ninguem.
func perto(lugar: Vector2, frente: Vector2) -> Dictionary:
	heroi = lugar
	var melhor := {}
	var menor := INF
	for id in gente:
		var v := gente[id]
		if not v.visible or sei[id].dentro or sei[id].longe:
			continue
		var d := v.lugar() - lugar
		var longe := d.length()
		if longe < ALCANCE + (NA_JANELA if sei[id].janela else 0.0) and longe < menor and (longe < 0.4 or frente.dot(d / longe) > 0.45):
			menor = longe
			melhor = {id = id, onde = v.lugar()}
	return melhor


## O parente ao alcance do toque: {morador, i, nome, onde: Vector2}. Vazio quando nenhum. Com `frente`, so o que ela esta olhando.
func parente_perto(onde: Vector2, frente := Vector2.ZERO) -> Dictionary:
	var melhor := {}
	var menor := FALA_COM_PARENTE
	for id in filhos:
		var v := filhos[id]
		if not v.visible or sei[id].dentro or sei[id].longe or _balao.quem() == v and _balao.falando():
			continue
		var d := v.lugar().distance_to(onde)
		if d < menor and (d < 0.4 or frente == Vector2.ZERO or frente.dot((v.lugar() - onde) / d) > 0.45):
			var mae := VizinhoRoteiro.dona(id)
			var i := VizinhoFamilia.ordem(id)
			menor = d
			melhor = {morador = mae, i = i, nome = mundo.vila.parentes(mae)[i].nome, onde = v.lugar()}
	return melhor


## Ele para, vira para a pessoa e diz uma frase. Nunca a mesma duas vezes seguidas.
func parente_falou(morador: String, i: int) -> void:
	var id := "%s:%d" % [morador, i]
	if not filhos.has(id) or sei[id].dentro:
		return
	var v := filhos[id]
	var frases := _frases(morador, i)
	var qual := randi() % frases.size()
	if frases.size() > 1 and qual == _disse.get(id, -1):
		qual = (qual + 1 + randi() % (frases.size() - 1)) % frases.size()
	_disse[id] = qual
	var segundos := Som.falar(morador, (frases[qual] as String).length(), VizinhoFamilia.voz(v.tamanho))
	if segundos <= 0.0:
		segundos = (frases[qual] as String).length() / 28.0
	_balao.dizer(v, frases[qual], segundos)
	balao(id, &"")
	var poses := int(segundos * Compasso.por_segundo)
	sei[id].parte_em = maxi(sei[id].parte_em, _n + poses + 12)
	sei[id].acenou = true
	roteiro.familia.falar(id, heroi, poses)


func _frases(morador: String, i: int) -> Array:
	var tudo: Variant = Falas.solto("parentes")
	var lista: Variant = tudo.get(mundo.ajustes.morador(morador).especie) if tudo is Dictionary else null
	if lista is Array and i < lista.size() and lista[i] is Dictionary and lista[i].get("falas") is Array and not lista[i].falas.is_empty():
		return lista[i].falas
	return ["Oi!"]


func trabalha_em(q: Vector2i) -> bool:
	var o := mundo.obras.em(q)
	if o.is_empty():
		return false
	for id in _todos:
		if not sei[id].dentro and corpo(id).no_lugar and not roteiro.trabalho_em(id, corpo(id).lugar()).is_empty() and roteiro.trabalho_de(id).q == o.q:
			return true
	return false


## Faz um gesto uma vez (acenar, presente, conversar, comer, dancar, assustar, comemorar), com o item na mao se tiver.
func reagir(id: String, gesto: StringName, item := "") -> void:
	if not gente.has(id) or sei[id].dentro:
		return
	roteiro.reagir(id, gesto, item)


## Para o que esta fazendo e olha para `lugar`. `Vector2.INF` solta.
func encarar(id: String, lugar: Vector2) -> void:
	if id == "" or lugar == Vector2.INF:
		for x in gente:
			if (id == "" or x == id) and sei[x].conversa:
				_soltar(x)
		return
	if not gente.has(id):
		return
	if _conversa != "" and _conversa != id:
		_soltar(_conversa)
	_conversa = id
	heroi = lugar
	sei[id].conversa = true
	roteiro.conversar(id, lugar)
	vista.abrir((sei[id].fim + lugar) * 0.5)


func _soltar(id: String) -> void:
	sei[id].conversa = false
	sei[id].chave = ""                          # volta para o que fazia
	sei[id].parte_em = _n + 14
	sei[id].acenou = true
	sei[id].gestos.clear()
	gente[id].fala = false
	gente[id].pressa = false
	gente[id].segurar(null)
	if _conversa == id:
		_conversa = ""
		_quadro = []
		_aberta = false
		if _chega != null:                      # a camera do jogo volta a mandar
			_chega.kill()
		vista.fechar()


## A camera da conversa. De perto e baixa, a nao ser que uma casa tampe: ai olha mais de cima.
func chegar_perto(onde: Vector2, largura: float) -> void:
	if _conversa == "":
		ambiente.chegar_perto(onde, largura)
		return
	var v := gente[_conversa]
	var incl := deg_to_rad(vista.graus((sei[_conversa].fim + heroi) * 0.5))
	var no_banco := v.chao if v.sentado and v.lugar().distance_to(sei[_conversa].fim) < 0.1 else 0.0
	onde.y -= (no_banco + maxf(v.altura() - 1.2, 0.0) * 0.6) / tan(incl)   # sentado no alto, ou alto mesmo: a camera sobe junto
	largura *= clampf(v.altura() / 1.25, 1.0, 1.15)
	_quadro = [onde, largura, incl]
	_aberta = false
	_levar_camera(onde, largura, incl)


## Quem pula de alegria precisa de ceu: a camera abre e sobe enquanto dura, e depois volta para o rosto.
func dar_espaco(sim: bool) -> void:
	if _aberta == sim or _conversa == "" or _quadro.is_empty():
		return
	_aberta = sim
	if sim:
		_levar_camera(_quadro[0] - Vector2(0, 0.28 / sin(_quadro[2])), _quadro[1] * 1.38, _quadro[2])
	else:
		_levar_camera(_quadro[0], _quadro[1], _quadro[2])


func _levar_camera(onde: Vector2, largura: float, incl: float) -> void:
	if _chega != null:
		_chega.kill()
	_chega = create_tween()
	_chega.tween_method(func(_x: float) -> void: ambiente._levar(onde, largura, incl, get_process_delta_time(), 7.0), 0.0, 1.0, 1.0)


## Onde a camera e as setas acham o vizinho. `Vector2.INF` se nao esta na rua.
func onde(id: String) -> Vector2:
	if not gente.has(id) and id != "" and id == mundo.vila.esperando:
		return roteiro.portao(id)
	if not gente.has(id) or sei[id].dentro or not gente[id].visible:
		return Vector2.INF
	return sei[id].fim + EM_CIMA_DO_BALAO if sei[id].conversa else gente[id].lugar()


## Poe todo mundo no lugar da hora, de uma vez: abriu o jogo, dormiu, voltou do replay.
func refazer() -> void:
	if mundo == null:
		return
	_recolhidos = false
	_festejam.clear()
	caminhos.sujar()
	caminhos.atualizar()                        # ja: agora a tela esta escura ou abrindo
	vista.preparar()
	_chamar_gente(false)
	roteiro.esquecer()
	var cedo := mundo.relogio.passos < 40
	var k := 0
	_balao.hide()
	_agenda.clear()
	for id in _todos:
		var s := _novo()
		s.banca = sei[id].banca if sei.has(id) else -1
		sei[id] = s
		var o := roteiro.agora(id)
		s.chave = _chave(o)
		corpo(id).segurar(null)
		corpo(id).fala = false
		corpo(id).carrega = false
		corpo(id).assentar(&"parado")
		s.dentro = true                         # todos partem da propria porta
		if cedo and o.lugar != &"portao" and o.lugar != &"dentro" and roteiro.tem_casa(id):
			roteiro.guardar(id)                 # amanhece com todos em casa, e saem um de cada vez
			s.chave = ""
			s.parte_em = _n + 10 + k * 9
			k += 1
		else:
			roteiro.comecar(id, o)
			roteiro.adiantar(id)
		_ver(id)
		corpo(id).passo(true)
	for m in mundo.ajustes.moradores:           # o proximo a chegar ja fica pronto: ele aparece com o jogo andando
		if not mundo.vila.estado.has(m.id) and m.id != mundo.vila.esperando:
			for nome: StringName in [&"andar", &"parado", &"acenar", &"conversar"]:
				Vizinho.clipe(Vizinho.molde(m.id), m.id, nome)
			break
	_mudou_peca = true


## Na noite de ataque, e no replay, todos entram em casa.
func recolher(sim: bool) -> void:
	if not sim:
		if _recolhidos:
			refazer()
		return
	_recolhidos = true
	_balao.calar()
	for id in _todos:
		sei[id].conversa = false
		sei[id].balao = &""
		roteiro.guardar(id)
	_conversa = ""
	_mudou_peca = true


## Esta dentro de casa agora? A janela acende.
func em_casa(id: String) -> bool:
	return gente.has(id) and (sei[id].dentro or sei[id].janela)


# ------------------------------------------------------------------ a batida
static func _novo() -> Dictionary:
	return {chave = "", parte_em = 0, vez = 0, fim = Vector2.INF, dentro = false, janela = false, conversa = false, longe = false,
		acenou = false, parado_em = -999, gestos = [], pendente = &"", subiu = false, balao = &"", balao_ate = 0, balao_em = 0, espia_em = 0, assento = "", com = "", travado = 0, festa = false, banca = -1}


func _chamar_gente(chegando := true) -> void:
	var quem := mundo.vila.presentes()
	if mundo.vila.esperando != "" and not quem.has(mundo.vila.esperando):
		quem.append(mundo.vila.esperando)
	for id: String in gente.keys():
		if not quem.has(id):
			roteiro.soltar_lugar(id)
			gente[id].queue_free()
			gente.erase(id)
			sei.erase(id)
	for id: String in quem:
		if not gente.has(id):
			var v := Vizinho.new()
			add_child(v)
			v.montar(id)
			v.sombra(false)                     # a de todos sai num desenho so
			gente[id] = v
			sei[id] = _novo()
			if not chegando:
				continue
			if id == mundo.vila.esperando and not _recolhidos:
				roteiro.chegar(id)
			else:
				roteiro.guardar(id)
	_chamar_filhos()
	_todos.assign(gente.keys() + filhos.keys())


func _chamar_filhos() -> void:
	var quem: Dictionary[String, Dictionary] = {}
	for id in gente:
		var i := 0
		for p in mundo.vila.parentes(id):
			quem["%s:%d" % [id, i]] = p
			i += 1
	for id: String in filhos.keys():
		if not quem.has(id):
			roteiro.soltar_lugar(id)
			filhos[id].queue_free()
			filhos.erase(id)
			sei.erase(id)
	for id in quem:
		if filhos.has(id):
			continue
		var v := Vizinho.new()
		add_child(v)
		v.montar(VizinhoRoteiro.dona(id), VizinhoFamilia.corpo_de(VizinhoRoteiro.dona(id), quem[id]))
		v.sombra(false)
		filhos[id] = v
		sei[id] = _novo()
		roteiro.guardar(id)


func _quantos_filhos() -> int:
	var n := 0
	for id: String in mundo.vila.estado:
		n += maxi(mundo.vila.familia(id) - 1, 0)
	return n


## Quem espera no portao e ficou atras de uma obra aparece em recorte, como a pessoa.
func _recortar() -> void:
	if not is_inside_tree():
		return
	var camera := get_viewport().get_camera_3d()
	for id in gente:
		var v := gente[id]
		if camera != null and id == mundo.vila.esperando:
			v.recortar(_cenario.escondido.quanto(v.global_position, camera.global_position, v.altura() / 1.56))
		elif v.recortado():                     # ganhou casa enquanto estava aceso: apaga
			v.recortar(0.0)


func _bateu(n: int) -> void:
	_n = n
	_resto += PASSO_FIXO / Compasso.por_segundo
	var passos := mini(int(_resto), 3)
	_resto -= int(_resto)
	if passos == 0 or mundo == null or not is_inside_tree():
		return
	vista.bateu()
	if gente.size() != mundo.vila.estado.size() + (1 if mundo.vila.esperando != "" else 0) or filhos.size() != _quantos_filhos():
		_chamar_gente()
	if gente.is_empty():
		_desenhar_pecas()
		_sombrear()
		return
	_pensar()
	for x: Array in _agenda.duplicate():
		if n >= int(x[0]):
			_agenda.erase(x)
			(x[1] as Callable).call()
	var filho_fala := Som.falando() and _balao.falando()
	for id in _todos:
		var v := corpo(id)
		var s := sei[id]
		if s.dentro:
			if not filhos.has(id) and (_recolhidos or (mundo.vila.ataque_em == 0 and mundo.vila.de_noite())):
				roteiro.espiar(id, n)
			continue
		if n % 3 == 0 or s.conversa:
			_ver(id)
		if _festejam.has(id) and n >= int(_festejam[id][0]) and not s.conversa:
			roteiro.festejar(id, _festejam[id][1])
			_festejam.erase(id)
		_notar(id, v, s)
		v.fala = s.conversa and Som.falando() or filho_fala and _balao.quem() == v
		if _aberta and s.conversa and not v.em_gesto() and s.gestos.is_empty():
			dar_espaco(false)
		if v.sentado and not s.longe:
			roteiro.embalar(id, n)
		elif v.embalo != Transform3D.IDENTITY:
			v.embalo = Transform3D.IDENTITY
		if v.andando() and not s.longe and not s.conversa:
			_desviar(id, v)
		for i in passos:
			v.passo(not s.longe)
			if id == Empreitada.QUEM and not s.longe:
				roteiro.servico.bateu()
	_recortar()
	_desenhar_pecas()
	_sombrear()


## So quem esta a vista, e na rua.
func _sombrear() -> void:
	var quem: Array[Vizinho] = []
	for id in _todos:
		if corpo(id).visible and not sei[id].longe and not sei[id].janela:
			quem.append(corpo(id))
	_sombra.fazer(quem)


## Uma cabeca por batida: o que mudou na rotina, e o que fazer agora que acabou a fila. So olha OLHA de cada vez: com 25 na vila,
## perguntar a rotina de todos a cada pose custava tanto quanto as poses.
func _pensar() -> void:
	for i in mini(OLHA, _todos.size()):
		_vez = (_vez + 1) % _todos.size()
		var id := _todos[_vez]
		var s := sei[id]
		if s.conversa or _recolhidos or s.parte_em > _n or corpo(id).no_ar(): # no ar, primeiro cai: dali se decide para onde ir
			continue
		var o := roteiro.agora(id)
		var chave := _chave(o)
		if chave != s.chave:
			if s.chave != "" and s.parte_em <= _n - 200 and not s.festa:
				s.parte_em = _n + absi(hash([chave, id])) % (24 if filhos.has(id) else 60)  # ninguem sai todo mundo junto
				if s.parte_em > _n:
					continue
			s.chave = chave
			s.vez = 0
			roteiro.comecar(id, o)
			return
		if corpo(id).livre() and not s.dentro:
			s.vez += 1
			roteiro.comecar(id, o)
			return


static func _chave(o: Dictionary) -> String:
	return "%s %s %s %s" % [o.lugar, o.fazendo, o.get("com", ""), o.get("alvo", "")]


## Fora da vista ninguem posa nem faz sombra.
func _ver(id: String) -> void:
	var v := corpo(id)
	var c := ambiente.camera
	var p := Vector3(v.lugar().x, 0.7, v.lugar().y)
	var ve := c.is_position_in_frustum(p) or c.is_position_in_frustum(p + Vector3(1.4, 0, 0)) or c.is_position_in_frustum(p - Vector3(1.4, 0, 0)) \
		or c.is_position_in_frustum(p + Vector3(0, 0.6, -1)) or c.is_position_in_frustum(p + Vector3(0, 0, 1.6))
	if sei[id].longe == ve:
		sei[id].longe = not ve


## A pessoa chegou perto: olha, acena uma vez, e quem estava andando espera um pouco.
func _notar(id: String, v: Vizinho, s: Dictionary) -> void:
	if s.conversa:
		roteiro.olhar_na_conversa(id, _n)
		return
	var d := v.lugar().distance_to(heroi) if heroi != Vector2.INF else INF
	if d > ESQUECE:
		s.acenou = false
	if d > OI or v.dorme:
		if (_n + v.get_index()) % 6 == 0:
			roteiro.olhar_a_toa(id, _n)
		return
	v.olhar(heroi, 1.1)
	if id == mundo.vila.esperando and v.segurando():      # vem chegando, com a mala: o arco esconderia o aceno, ela acena quando parar
		if d < 1.0 and v.andando():             # da passagem, mas nao para sempre
			if s.parado_em < 0:
				s.parado_em = _n
			if _n - s.parado_em < 36:
				v.espera = 3
		return
	if id == Empreitada.QUEM and roteiro.servico.batendo() != Vector2.INF:
		if not s.acenou and not s.longe and not v.em_gesto():
			s.acenou = true
			s.parado_em = _n
			roteiro.servico.cumprimentar(atan2(heroi.x - v.lugar().x, heroi.y - v.lugar().y))
			balao(id, &"brilho", 20)
			Som.tocar("escolher", -16.0)
		return
	if not s.acenou and not s.longe and absf(angle_difference(v.giro, atan2(heroi.x - v.lugar().x, heroi.y - v.lugar().y))) < 1.9 and not v.em_gesto():
		s.acenou = true
		s.parado_em = _n
		if v.andando() or not v.fila.is_empty() and v.fila[0].faz == &"ir":
			var g := atan2(heroi.x - v.lugar().x, heroi.y - v.lugar().y)
			v.fila.insert(0, {faz = &"virar", giro = g})
			v.fila.insert(1, {faz = &"clipe", nome = &"acenar"})
			v.fila.insert(2, {faz = &"ficar", nome = &"parado", poses = 16})
		elif v.fazendo() != &"assustar":
			v.gesto(&"acenar")
		balao(id, &"coracao" if mundo.vila.nivel(VizinhoRoteiro.dona(id)) >= 3 else &"brilho", 20)
		if v.altura() > 0.0 and d < OI:
			Som.tocar("escolher", -16.0)
	elif d < 1.0 and v.andando() and _n - s.parado_em < 60:
		v.espera = 3                            # quase encostou: da passagem


## Dois no mesmo caminho: cada um sai para a sua direita. Se nao couber, quem vem depois na lista espera.
func _desviar(id: String, v: Vizinho) -> void:
	v.desvio = Vector2.ZERO
	var f := v.frente()
	for outro in _todos:
		if outro == id or sei[outro].dentro:
			continue
		var w := corpo(outro)
		var d := w.lugar() - v.lugar()
		var longe := d.length()
		var junto := v.raio() + w.raio()
		if longe > junto + 0.75 or longe < 0.01 or f.dot(d) < 0.0:
			continue
		var lado := Vector2(-f.y, f.x)          # a direita de quem anda
		if d.dot(lado) > 0.12 and not w.andando():
			lado = -lado
		v.desvio += lado * 0.55 * clampf((junto + 0.75 - longe) / 0.6, 0.2, 1.0)
		if longe < junto + 0.08 and w.andando() and id > outro and sei[id].travado < 24:
			sei[id].travado += 2
			v.espera = 2
	if v.desvio == Vector2.ZERO:
		sei[id].travado = maxi(sei[id].travado - 1, 0)
	else:
		v.desvio = v.desvio.limit_length(0.5)   # com gente dos dois lados, nao sai de vez do caminho
		for x: Vector2 in [v.desvio, v.desvio * 0.6 + f * 0.45, v.desvio + f * 0.95]:
			if not caminhos.livre(v.lugar() + x, 0.2):
				v.desvio = Vector2.ZERO
				break


# ------------------------------------------------------------------ o que acontece em volta
func _mudou_obra(q: Vector2i) -> void:
	caminhos.sujar(q)
	roteiro.mudou_obra()
	for id in _todos:                           # construiram em cima dele: um pulo para o lado
		var v := corpo(id)
		if sei[id].dentro or v.sentado or v.chao > 0.1 or sei[id].conversa or roteiro.no_oficio(id):
			continue
		var o := mundo.obras.em(Grade.quadrado(v.lugar()))
		if o.is_empty() or mundo.pisavel(o) or o.id in VizinhoCaminhos.CERCAS or o.id == "amarelinha":
			continue
		var p := caminhos.perto_de(v.lugar())
		if p != Vector2.INF and p.distance_to(v.lugar()) < 5.0:
			v.mandar([{faz = &"pular", p = p, giro = v.giro, alto = 0.0}])
			balao(id, &"exclama", 16)
			sei[id].chave = ""


func _por_chuva(sim: bool) -> void:
	if sim == chovendo:
		return
	chovendo = sim


## Uma terra revive, com a camera la: quem esta por perto vira para ver e comemora, um depois do outro.
func _ver_a_terra(_terra: String, area: Rect2) -> void:
	for id in _todos:
		var p := corpo(id).lugar()
		var ate := p.clamp(area.position, area.end)
		if p.distance_to(ate) < VE_A_TERRA and not sei[id].dentro:
			_festejam[id] = [_n + Cenario.VIAGEM + int(p.distance_to(ate) * 1.5) + absi(hash(id)) % 8, ate]


func _fato(nome: StringName, d: Dictionary) -> void:
	match nome:
		&"reviveu", &"chamou":
			caminhos.sujar()
			roteiro.mudou_obra()
		&"cresceu":
			_chamar_gente()
			var novo := "%s:%d" % [d.morador, int(d.quantos) - 2]
			if filhos.has(novo) and not _recolhidos and roteiro.tem_casa(novo):
				depois(Oficina.CRESCE + 5, func() -> void:
					if filhos.has(novo) and not _recolhidos and not mundo.vila.de_noite():
						roteiro.familia.chegar(novo))
				sei[novo].parte_em = _n + Oficina.CRESCE + 40
		&"presenteou":
			if sei.has(d.morador):
				sei[d.morador].pendente = d.reacao
		&"pedido_feito":
			if sei.has(d.morador):
				sei[d.morador].pendente = &"pedido"
		&"subiu":
			if sei.has(d.morador):
				sei[d.morador].subiu = true
		&"no_portao":                           # ja, e nao na proxima batida: a seta da dica pergunta onde
			_chamar_gente()
		&"chegou":
			if sei.has(d.morador) and not sei[d.morador].dentro:
				roteiro.correr_para_casa(d.morador)
		&"festa_ganha":
			for id in _todos:
				if not sei[id].dentro:
					corpo(id).gesto(&"comemorar", 2)
					balao(id, &"coracao", 40)


## Saiu uma arvore ou pedra do caminho, e talvez fosse a do Joao.
func _caiu(chave: Vector2i, _quem: StringName) -> void:
	var onde: Vector2 = mundo.objetos.lista[chave].onde
	caminhos.sujar(Grade.quadrado(onde))
	roteiro.servico.caiu(onde)


## Faz isto daqui a tantas batidas.
func depois(poses: int, f: Callable) -> void:
	_agenda.append([_n + poses, f])


## Sem caminho ate la: uma fumacinha onde ele some e outra onde aparece.
func fumacinha(id: String) -> void:
	if not sei[id].longe and not sei[id].dentro:
		_efeitos.soltar("Fumaca", Vector3(corpo(id).lugar().x, 0.4, corpo(id).lugar().y), 5, 0.8)


# ------------------------------------------------------------------ baloes e pecas soltas
func balao(id: String, qual: StringName, poses := 30) -> void:
	if not sei.has(id):
		return
	sei[id].balao = qual
	sei[id].balao_em = _n
	sei[id].balao_ate = _n + poses
	_mudou_peca = true


func batidas() -> int:
	return _n


func malha(nome: String) -> Mesh:
	return _malhas.get(nome)


func malha_do_item(id: String) -> Mesh:
	var i: Item = mundo.ajustes.itens().get(id)
	return Acervo.malha(i.peca) if i != null and i.peca != "" else null


func mudou_peca() -> void:
	_mudou_peca = true


func soltar(peca: String, id: String, quantos: int, forca := 1.0) -> void:
	_efeitos.soltar(peca, corpo(id).topo() + Vector3(0, 0.0, -0.3), quantos, forca)


func confete(id: String) -> void:
	_efeitos.confete(gente[id].topo() + Vector3(0, 0.0, -0.3), 20)


## So refaz a lista quando ha balao no ar ou alguma peca mudou de lugar.
func _desenhar_pecas() -> void:
	var tem := false
	for id in _todos:
		if sei[id].balao != &"":
			tem = true
			if _n >= sei[id].balao_ate:
				sei[id].balao = &""
	if mundo.vila.esperando != "" and _n % 4 == 0:
		_mudou_peca = true
	if not tem and not _mudou_peca:
		return
	_mudou_peca = false
	_pecas.comecar()
	var quantos := 0
	for id in _todos:
		var s := sei[id]
		if s.balao == &"" or s.dentro and not s.janela or s.longe or quantos >= MAX_BALOES and not s.conversa:
			continue
		if _conversa != "" and id != _conversa and corpo(id).lugar().distance_to(sei[_conversa].fim) < 2.6:
			continue                            # nao tampa o rosto de quem fala
		quantos += 1
		var k: int = _n - s.balao_em
		var falta: int = s.balao_ate - _n
		var e := 0.55 if k == 0 or falta <= 1 else (1.18 if k == 1 else (0.94 if k == 2 else 1.0))
		var torto := 0.06 if k / 4 % 2 == 0 else -0.05
		var lado := -0.75 if (heroi.x > corpo(id).lugar().x if s.conversa else sin(corpo(id).giro) > 0.3) else 0.75      # do lado de fora da conversa, ou o das costas: sem tampar o rosto
		_pecas.por("Balao_" + String(s.balao), Transform3D(Basis(Vector3.BACK, torto).scaled(Vector3.ONE * e * (0.92 if gente.has(id) else 0.74)), corpo(id).topo() + (Vector3(lado * corpo(id).raio(), 0.1, 0.0) if not s.janela else Vector3(lado * 0.6, 0.3, 0.1))))
	roteiro.desenhar(_pecas, _n)
	_pecas.terminar()
