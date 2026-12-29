class_name Ataque
extends RefCounted
## Uma noite de ataque, do anoitecer ate o ultimo inimigo sair. Passos fixos de um decimo de segundo e sorteio proprio:
## a mesma fazenda, com a mesma semente e as mesmas ajudas nos mesmos passos, da sempre a mesma noite, e e isso que faz o
## replay ser verdade. Nao mexe no mundo: conta o que aconteceu em `fatos`, e quem aplica e o Mundo.

enum Tipo { FARELO, TORRAO, CASCA, POEIRA, GRANDAO }
enum Estado { ESPERANDO, ANDANDO, BATENDO, COMENDO, FUGINDO, CAINDO, FORA }
enum Jeito { LEVE, PESADO, GRANDE, VOO }        ## jeitos de andar: cada um acha o caminho do seu modo

const PASSO := 0.1                              ## segundos por passo
const JEITO: Array[int] = [Jeito.LEVE, Jeito.PESADO, Jeito.LEVE, Jeito.VOO, Jeito.GRANDE] ## de cada Tipo
const RAIO: Array[float] = [0.40, 0.75, 0.42, 0.35, 1.0] ## quanto cada um empurra os vizinhos
const TEMPO_CAINDO := 1.6
const VOO := 13.0                               ## metros por segundo da flecha
const PESO_CERCA: Array[int] = [9, 6, 2, 1]     ## quantos metros a mais cada jeito anda para nao bater numa cerca
const PESO_ENFEITE: Array[int] = [4, 3, 2, 1]   ## o mesmo, para um vaso ou um banco no caminho
const SOBRA := 60                               ## passos antes de amanhecer em que todos ja vao embora

# o que e de cada tipo e nao esta em Ajustes
const VIDA_CASCA := 2                           ## depois que a casca quebra. Ela aguenta uma pancada, qualquer que seja
const PASSO_CASCA := 1.45                       ## rolando; sem a casca, anda como o Farelo
const VIDA_POEIRA := 2
const PASSO_POEIRA := 1.5
const TEMPO_POEIRA := 2.5                       ## segundos para pegar um item
const PASSO_GRANDAO := 0.5
const PASSO_GRANDAO_VERAO := 0.85
const TEMPO_GRANDAO := 6.0                      ## segundos para rachar uma maquina
const BATE: Array[float] = [0.0, 0.0, 1.5, 0.0, 20.0] ## vida que a cerca perde por segundo; zero = o numero de Ajustes
const FILHOTES := 3                             ## Farelos que o da primavera solta ao cair
const GELO := 50                                ## passos que a besta fica presa pelo do inverno
const GELA_A_CADA := 120
const GELA_ATE := 7.0                           ## metros
const DERRUBA := 3                              ## quem vem so para derrubar cerca ou enfeite vai embora depois de tantos
const RASPAS_GRANDAO := 5                       ## a mais, para quem derruba

# quem vem de longe corre ate chegar perto do que quer, ou ate ver uma besta
const PRESSA := 2.6                             ## metros por segundo
const LONGE_DAQUI := 180                        ## na medida do Campo: 18 metros

const VIDA_ISCA := 25.0                         ## cada Farelo tira 1 por segundo
const NA_ISCA := 5                              ## quantos cabem em volta
const PREFERE := 80                             ## anda ate 8 metros a mais para ir na isca em vez da planta
const RAIO_ESGUICHO := 3.0
const AGUA := 0.5                               ## o que sobra da velocidade

# as ajudas
const AJUDAS: Array[StringName] = [&"levantar", &"recarregar", &"lanterna", &"apito"]
const MAO := 1.7                                ## metros: ate onde a pessoa alcanca
const LUZ := 2.2                                ## metros da lanterna
const SUSTO := 40                               ## passos correndo dela
const FOGE := 1.25                              ## quanto corre a mais
const SUSTOS := 3                               ## depois de tantos, ele ri e nao cai mais nessa: a lanterna ganha tempo, quem segura e a defesa
const LANTERNA := 50                            ## passos para acender de novo
const LEVANTA := 20                             ## passos entre uma cerca levantada e outra
const DE_PE := 0.5                              ## parte da vida com que a cerca volta
const RAPIDA := 80                              ## passos em que a besta atira dobrado
const RECARGA := 200                            ## passos ate poder recarregar a mesma besta
const FOLEGO := 50                              ## passos entre um apito e outro
const PARA_SEMPRE := 1 << 20
const TONTO := 30                               ## passos que o Grandao para quando ouve o apito

var ajustes: Ajustes
var onda: Dictionary                            ## a linha de do_dia()
var passos := 0
var acabou := false

# um lugar por inimigo. Podem nascer mais no meio da noite (os filhotes do Grandao)
var tipo := PackedInt32Array()
var estado := PackedInt32Array()
var pos := PackedVector2Array()
var antes := PackedVector2Array()               ## posicao no passo anterior, para a tela suavizar
var giro := PackedFloat32Array()
var tempo := PackedFloat32Array()               ## ha quanto tempo esta no estado atual
var vida := PackedInt32Array()
var casca := PackedByteArray()                  ## 1 = a casca ainda esta inteira
var cheio := PackedByteArray()                  ## 1 = ja comeu, roubou ou rachou
var carga := PackedByteArray()                  ## 1 = Poeira levando um item
var susto := PackedInt32Array()                 ## ate que passo foge da lanterna, ou fica tonto. 0 = calmo
var sustos := PackedByteArray()                 ## quantos ja levou esta noite
var molhado := PackedByteArray()                ## 1 = na agua do esguicho
var correndo := PackedByteArray()               ## 1 = vindo de longe, com pressa
var lado := PackedInt32Array()                  ## Mapa.Lado por onde entrou e por onde vai embora
var _nasce := PackedInt32Array()                ## em que passo aparece
var _saida: Array[Vector2i] = []
var _alvo: Array[Vector2i] = []                 ## planta, maquina, cerca, isca ou caixote que esta estragando
var _jurado := PackedInt32Array()               ## dano que ja esta a caminho nas flechas
var _derrubou := PackedInt32Array()

var bestas: Array[Dictionary] = []              ## {q, p, espera, rapida, pode, gelo}: os tres ultimos dizem ate que passo
var esguichos: Array[Vector2] = []
var iscas: Dictionary[Vector2i, Dictionary] = {} ## {p, vida, gente}
var flechas: Array[Dictionary] = []             ## {de, em, quem, sai, chega}
var cercas: Dictionary[Vector2i, float] = {}    ## vida de cada cerca ou enfeite em pe: os dois barram, e os dois caem
var caidas: Dictionary[Vector2i, float] = {}    ## as que cairam esta noite, com a vida que tinham
var fatos: Array[Dictionary] = []               ## os deste passo: {nome, onde, ...}
var rastros: Array[Array] = []                  ## [onde, giro, tipo]: as pegadas que ficam, para explicar o caminho
var roteiro: Array = []                         ## no replay, as ajudas que a pessoa deu, para dar de novo no mesmo passo
var _pegada := PackedVector2Array()             ## onde cada um deixou a ultima

var _plantas: Dictionary[Vector2i, bool] = {}   ## as que ainda estao no chao
var _maquinas: Dictionary[Vector2i, Dictionary] = {}
var _estoques: Dictionary[String, Dictionary] = {} ## caixote, mesa e banca: {q, p, volta, tem}
var _tomados: Dictionary[Vector2i, int] = {}    ## alvo -> quem esta nele
var _pode_comer := 0                            ## quantas plantas ainda podem ser perdidas
var _pode_roubar := 0
var _pode_rachar := 0
var _rouba := false                             ## quase sem roca, o Farelo vai atras do caixote
var _enfeites: Dictionary[Vector2i, int] = {}   ## os que ja existiam -> lado
var _quadra: Dictionary[Vector2i, Vector2i] = {} ## quadrado -> cerca ou enfeite em pe que o ocupa
var _peso: Array[PackedInt32Array] = []         ## de cada Jeito, nos lugares do Campo
var _viva := PackedByteArray()                  ## 1 = terra viva
var _vigiado := PackedByteArray()               ## 1 = ao alcance de alguma besta: ali ninguem corre
var _campos: Dictionary[int, Campo] = {}        ## Jeito -> o que quer; 10 + lado * 4 + Jeito -> por onde sai
var _mudou: Dictionary[int, bool] = {}          ## Jeitos cujos alvos mudaram
var _pesou: Dictionary[int, PackedInt32Array] = {} ## campo -> lugares que mudaram de peso desde o ultimo uso
var _portas: Dictionary[int, Dictionary] = {}   ## Mapa.Lado -> os lugares por onde se sai
var _a_fazer := PackedInt32Array()              ## campos a calcular um por passo, antes de alguem chegar
var _so_derruba := PackedByteArray([0, 0, 0, 0]) ## 1 = este Jeito esta atras de cerca ou enfeite, nao de maquina
var _lanterna := 0                              ## a partir de que passo da para usar cada ajuda
var _mao := 0
var _folego := 0
var _apitos := 0
var _fim: int
var _dano := 1
var _sorte := RandomNumberGenerator.new()


func _init(mundo: Mundo, desta: Dictionary) -> void:
	ajustes = mundo.ajustes
	onda = desta
	_sorte.seed = onda.semente
	_fim = mundo.relogio.duracao_noite - SOBRA
	_dano = ajustes.dano_virote if mundo.economia.pecas.get("virote", 0) > 0 else 1
	_apitos = mundo.economia.total("apito")
	for q in mundo.cultivos.canteiros:
		if mundo.cultivos.canteiros[q].cultivo != "":
			_plantas[q] = true
	_pode_comer = _plantas.size() / 2           # nunca mais que metade
	_rouba = _pode_comer == 0                   # uma planta sozinha nao serve de escudo para o caixote
	_ler_o_chao(mundo)
	_ler_as_obras(mundo)
	_escalar(mundo.terras)


func _ler_o_chao(mundo: Mundo) -> void:
	var chao := Campo.vazio()
	_viva.resize(chao.size())
	_vigiado.resize(chao.size())
	for id in mundo.terras.vivas:
		var r := mundo.terras.area(id)
		for y in range(r.position.y, r.end.y):
			for x in range(r.position.x, r.end.x):
				var q := Vector2i(x, y)
				var i := Campo.lugar(q)
				_viva[i] = 1
				chao[i] = int(mundo.chao.livre(q))
	for j in Jeito.size():
		_peso.append(chao.duplicate())


func _ler_as_obras(mundo: Mundo) -> void:
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		var c := ajustes.construcao(o.id)
		if o.id == "esteira" or (c != null and c.tipo == "chao"):
			continue                            # por cima se passa, e nada disso estraga
		if o.id == "cerca" or enfeite(o.id):
			if enfeite(o.id):
				_enfeites[q] = o.lado.x
			_por_de_pe(q, ajustes.vida_enfeite if _enfeites.has(q) else ajustes.vida_cerca)
			continue
		for s in Obras.quadrados(q, o.lado):
			for j in Jeito.size():
				_peso[j][Campo.lugar(s)] = 0
		match o.id:
			"besta":
				bestas.append({q = q, p = Obras.meio(o), espera = 0, rapida = 0, pode = 0, gelo = 0})
				_vigiar(Obras.meio(o))
			"isca":
				iscas[q] = {p = Obras.meio(o), vida = VIDA_ISCA, gente = 0}
			"esguicho":
				esguichos.append(Obras.meio(o))
			Obras.CAIXOTE, "mesa", "banca":
				_estoques[o.id] = {q = q, p = Obras.meio(o), volta = _volta(o), tem = _soma(mundo.estoque(o.id))}
		if mundo.producao.e_maquina(o) and not o.rachada:
			_maquinas[q] = {p = Obras.meio(o), lado = o.lado, volta = _volta(o)}
	var tem := 0
	for onde in _estoques:
		tem += _estoques[onde].tem
	_pode_roubar = mini(ajustes.roubo, tem)
	_pode_rachar = maxi(2, (_maquinas.size() + 1) / 2)


static func _soma(coisas: Dictionary) -> int:
	var n := 0
	for id: String in coisas:
		n += int(coisas[id])
	return n


## Vaso, banco, anao...: sem isso, um anel de vasos seria a melhor defesa do jogo.
func enfeite(id: String) -> bool:
	var c := ajustes.construcao(id)
	return c != null and c.tipo == "enfeite"


## Os quadrados em volta de uma obra.
static func _volta(o: Dictionary) -> Array[Vector2i]:
	var r: Array[Vector2i] = []
	for y in range(-1, o.lado.y + 1):
		for x in range(-1, o.lado.x + 1):
			if (x < 0 or x >= o.lado.x) != (y < 0 or y >= o.lado.y):
				r.append((o.q as Vector2i) + Vector2i(x, y))
	return r


func _vigiar(p: Vector2) -> void:
	var a := Grade.quadrado(p - Vector2.ONE * ajustes.alcance_besta)
	var b := Grade.quadrado(p + Vector2.ONE * ajustes.alcance_besta)
	for y in range(maxi(a.y, Grade.ORIGEM.y), mini(b.y, Grade.FIM.y - 1) + 1):
		for x in range(maxi(a.x, Grade.ORIGEM.x), mini(b.x, Grade.FIM.x - 1) + 1):
			if Grade.centro(Vector2i(x, y)).distance_to(p) <= ajustes.alcance_besta + 0.5:
				_vigiado[Campo.lugar(Vector2i(x, y))] = 1


## Quem vem, por onde e quando. Os lentos saem na frente; cada lado recebe a sua parte.
func _escalar(terras: Terras) -> void:
	var lados: Array = onda.lados
	#                          quantos         o primeiro  um a cada
	for x: Array in [
			[Tipo.FARELO, onda.farelos, 35, 9],
			[Tipo.TORRAO, onda.torroes, 10, 45],
			[Tipo.CASCA, onda.get("cascas", 0), 60, 14],
			[Tipo.POEIRA, onda.get("poeiras", 0), 90, 30],
			[Tipo.GRANDAO, int(onda.get("grandao", "") != ""), 20, 0]]:
		for i: int in x[1]:
			var l: int = lados[i % lados.size()]
			var vao := Mapa.vao(l, terras)
			var q := vao.position + Vector2i(_sorte.randi_range(0, vao.size.x - 1), _sorte.randi_range(0, vao.size.y - 1))
			var p := Grade.centro(q) + Vector2(_sorte.randf_range(-0.3, 0.3), _sorte.randf_range(-0.3, 0.3)) + Mapa.RUMO[l] * 0.8
			_por(x[0], l, q, p, x[2] + i / lados.size() * x[3] + _sorte.randi_range(0, 4))
	for l: int in lados:
		var alvos: Dictionary[int, int] = {}
		var vao := Mapa.vao(l, terras)
		for q in Obras.quadrados(vao.position, vao.size):
			alvos[Campo.lugar(q)] = 0
		_portas[l] = alvos
	var usados := {}
	for i in tipo.size():
		usados[JEITO[tipo[i]]] = true
		usados[_da_saida(i)] = true
	_a_fazer = PackedInt32Array(usados.keys())


func _por(t: Tipo, l: int, q: Vector2i, p: Vector2, nasce: int) -> void:
	tipo.append(t)
	estado.append(Estado.ESPERANDO)
	pos.append(p)
	antes.append(p)
	giro.append(0.0)
	tempo.append(0.0)
	vida.append([ajustes.vida_farelo, ajustes.vida_torrao, VIDA_CASCA, VIDA_POEIRA, onda.get("vida_grandao", 1)][t])
	casca.append(int(t == Tipo.CASCA))
	cheio.append(0)
	carga.append(0)
	susto.append(0)
	sustos.append(0)
	molhado.append(0)
	correndo.append(0)
	lado.append(l)
	_nasce.append(nasce)
	_saida.append(q)
	_alvo.append(Grade.NADA)
	_jurado.append(0)
	_derrubou.append(0)
	_pegada.append(p)


func passo() -> void:
	if acabou:
		return
	fatos.clear()
	seguir_roteiro()
	passos += 1
	antes = pos.duplicate()
	if not _a_fazer.is_empty():
		_usar(_a_fazer[-1])
		_a_fazer.remove_at(_a_fazer.size() - 1)
	_voar()
	_atirar()
	if passos >= _fim + SOBRA - 5:              # amanheceu: some quem ainda estiver no meio de qualquer coisa
		for i in pos.size():
			if estado[i] != Estado.FORA:
				_sair(i)
	var vivos := 0
	for i in pos.size():
		tempo[i] += PASSO
		var e := estado[i]
		if e == Estado.FORA:
			continue
		if e != Estado.ESPERANDO and e != Estado.CAINDO:
			if not esguichos.is_empty():
				molhado[i] = _na_agua(pos[i])
			if tipo[i] == Tipo.GRANDAO and onda.grandao == "inverno" and (passos - _nasce[i]) % GELA_A_CADA == GELA_A_CADA / 2:
				_gelar(i)
		match e:
			Estado.ESPERANDO:
				if passos >= _nasce[i]:
					_mudar(i, Estado.ANDANDO)
					fatos.append({nome = &"entrou", onde = pos[i], quem = i, tipo = tipo[i]})
			Estado.ANDANDO:
				_andar(i)
			Estado.BATENDO:
				_bater(i)
			Estado.COMENDO:
				_comer(i)
			Estado.FUGINDO:
				_fugir(i)
			Estado.CAINDO:
				if tempo[i] >= TEMPO_CAINDO:
					_mudar(i, Estado.FORA)
		if estado[i] != Estado.FORA:
			vivos += 1
	if vivos == 0:
		acabou = true
		fatos.append({nome = &"acabou", onde = Vector2.ZERO})


# ------------------------------------------------------------------ o que cada um quer
## O campo pedido, em dia com o que mudou desde a ultima vez. Um so serve para todos, e quase sempre so um pedaco dele se refaz.
func _usar(k: int) -> Campo:
	var j := _jeito_do(k)
	if not _campos.has(k):
		var alvos: Dictionary[int, int] = {}
		if k < 10:
			alvos = _alvos_de(j)
			_mudou.erase(j)
		else:
			alvos.assign(_portas[(k - 10) / 4])
		_campos[k] = Campo.new(_peso[j], alvos)
		_pesou[k] = PackedInt32Array()
		return _campos[k]
	var c := _campos[k]
	if not _pesou[k].is_empty():
		for i in _pesou[k]:
			c.pesar(i, _peso[j][i])
		_pesou[k] = PackedInt32Array()
	if _mudou.has(k):
		_mudou.erase(k)
		c.mirar(_alvos_de(j))
	return c


func _da_saida(i: int) -> int:
	return 10 + lado[i] * 4 + JEITO[tipo[i]]


static func _jeito_do(k: int) -> int:
	return k if k < 10 else (k - 10) % 4


## Aonde este jeito quer chegar agora. Muda quando alguem pega um alvo, e por isso ninguem faz fila na mesma planta.
func _alvos_de(j: int) -> Dictionary[int, int]:
	var r: Dictionary[int, int] = {}
	match j:
		Jeito.LEVE:
			var base := 0
			for q in iscas:
				if iscas[q].vida > 0.0:
					base = PREFERE
					if iscas[q].gente < NA_ISCA:
						for v in Campo.VIZINHOS:
							r[Campo.lugar(q + v)] = 0
			if _pode_comer > 0:
				for q in _plantas:
					if not _tomados.has(q):
						r[Campo.lugar(q)] = base
			elif _rouba and _pode_roubar > 0:
				_mirar_volta(r, _estoques.get(Obras.CAIXOTE, {}), base)
		Jeito.VOO:
			if _pode_roubar > 0:
				for onde in _estoques:
					if _estoques[onde].tem > 0:
						_mirar_volta(r, _estoques[onde], 0)
		_:
			_so_derruba[j] = 1
			if onda.get("grandao", "") == "outono": # o do outono gosta de enfeite, e os Torroes vao atras dele
				_mirar_de_pe(r, true)
			if r.is_empty() and _pode_rachar > 0:
				for q in _maquinas:
					if not _tomados.has(q):
						_mirar_volta(r, _maquinas[q], 0)
				if not r.is_empty():
					_so_derruba[j] = 0
			if r.is_empty():
				_mirar_de_pe(r, false)
			if r.is_empty() and j == Jeito.GRANDE: # nada para ele: vem ate o caixote fazer cara feia e volta
				_mirar_de_pe(r, true)
				if r.is_empty():
					_mirar_volta(r, _estoques.get(Obras.CAIXOTE, {}), 0)
	return r


func _mirar_volta(r: Dictionary[int, int], x: Dictionary, base: int) -> void:
	for q: Vector2i in x.get("volta", []):
		if Grade.dentro(q):
			r[Campo.lugar(q)] = base


func _mirar_de_pe(r: Dictionary[int, int], so_enfeite: bool) -> void:
	for q in _quadra:
		if _enfeites.has(_quadra[q]) == so_enfeite:
			r[Campo.lugar(q)] = 0


func _andar(i: int) -> void:
	if susto[i] > passos:                       # o Grandao, tonto com o apito
		return
	if passos >= _fim:
		_desistir(i)
		return
	var campo := _usar(JEITO[tipo[i]])
	var q := _quadrado(i)
	var falta := campo.em(q)
	if falta >= Campo.LONGE:
		_desistir(i)
		return
	if falta <= (20 if iscas.is_empty() else PREFERE + 20): # chegou?
		var alvo := _alcanca(i, q)
		if alvo != Grade.NADA:
			_pegar(i, alvo)
			return
	_seguir(i, q, campo, falta)


## O alvo ao alcance da boca ou da mao, se houver um livre.
func _alcanca(i: int, q: Vector2i) -> Vector2i:
	var p := pos[i]
	match JEITO[tipo[i]]:
		Jeito.LEVE:
			for x in iscas:
				if iscas[x].vida > 0.0 and iscas[x].gente < NA_ISCA and p.distance_to(iscas[x].p) < 1.5: # vale tambem na quina
					return x
			if _pode_comer > 0:
				if _livre_para_comer(q, p):
					return q
				for v in Campo.VIZINHOS:
					if _livre_para_comer(q + v, p):
						return q + v
			elif _rouba and _pode_roubar > 0 and _estoques.has(Obras.CAIXOTE) and q in _estoques[Obras.CAIXOTE].volta:
				return _estoques[Obras.CAIXOTE].q
		Jeito.VOO:
			for onde in _estoques:
				if _pode_roubar > 0 and _estoques[onde].tem > 0 and q in _estoques[onde].volta:
					return _estoques[onde].q
		_:
			var perto := 0.62 if tipo[i] == Tipo.TORRAO else 0.9
			if _so_derruba[JEITO[tipo[i]]] == 0:
				for m in _maquinas:
					if not _tomados.has(m):
						var d: Vector2 = (p - _maquinas[m].p).abs() - Vector2(_maquinas[m].lado) * 0.5
						if d.max(Vector2.ZERO).length() < perto:
							return m
			elif _quadra.is_empty() and _estoques.has(Obras.CAIXOTE) and q in _estoques[Obras.CAIXOTE].volta:
				return _estoques[Obras.CAIXOTE].q
	return Grade.NADA


func _livre_para_comer(q: Vector2i, p: Vector2) -> bool:
	return _plantas.has(q) and not _tomados.has(q) and Grade.centro(q).distance_to(p) < 0.62


func _pegar(i: int, alvo: Vector2i) -> void:
	_alvo[i] = alvo
	if iscas.has(alvo):
		iscas[alvo].gente += 1
		if iscas[alvo].gente == NA_ISCA:
			_mudou[Jeito.LEVE] = true
	elif _plantas.has(alvo):
		_tomados[alvo] = i
		_pode_comer -= 1
		_mudou[Jeito.LEVE] = true
	elif _maquinas.has(alvo):
		_tomados[alvo] = i
		_pode_rachar -= 1
		_mudou[Jeito.PESADO] = true
		_mudou[Jeito.GRANDE] = true
	elif tipo[i] != Tipo.GRANDAO:               # caixote, mesa ou banca: cabe mais de um
		_pode_roubar -= 1
		_estoque_em(alvo).tem -= 1
		_mudou[Jeito.LEVE] = true
		_mudou[Jeito.VOO] = true
	_mudar(i, Estado.COMENDO)


## Desistiu no meio, por susto ou porque caiu: outro pode vir.
func _largar(i: int) -> void:
	if estado[i] != Estado.COMENDO or cheio[i]:
		return
	var a := _alvo[i]
	if iscas.has(a):
		iscas[a].gente -= 1
		_mudou[Jeito.LEVE] = true
	elif _plantas.has(a):
		_tomados.erase(a)
		_pode_comer += 1
		_mudou[Jeito.LEVE] = true
	elif _maquinas.has(a):
		_tomados.erase(a)
		_pode_rachar += 1
		_mudou[Jeito.PESADO] = true
		_mudou[Jeito.GRANDE] = true
	elif tipo[i] != Tipo.GRANDAO:
		_pode_roubar += 1
		_estoque_em(a).tem += 1
		_mudou[Jeito.LEVE] = true
		_mudou[Jeito.VOO] = true


func _estoque_em(q: Vector2i) -> Dictionary:
	for onde in _estoques:
		if _estoques[onde].q == q:
			return _estoques[onde]
	return {}


func _seguir(i: int, q: Vector2i, campo: Campo, falta: int) -> void:
	var t := tipo[i]
	var j := JEITO[t]
	var prox := campo.proximo(q)
	if j != Jeito.VOO and _quadra.has(prox) and prox != q:
		if Grade.centro(prox).distance_to(pos[i]) < [0.75, 1.0, 1.2][j]:
			_alvo[i] = _quadra[prox]
			_mudar(i, Estado.BATENDO)
			return
	var para := Grade.centro(prox) - pos[i]
	if para.length() < 0.05:
		return
	var reto := para.normalized()
	var rumo := (reto + _afastar(i) * 0.7).limit_length(1.0)
	var v := _ritmo(i, q, falta) * PASSO
	var novo := pos[i] + rumo * v
	var nq := Grade.quadrado(novo)
	if nq != q and Grade.dentro(nq) and _peso[j][Campo.lugar(nq)] != 1:
		rumo = reto                             # o empurrao ia jogar contra a parede: segue reto
		novo = pos[i] + reto * v
	pos[i] = novo
	giro[i] = rotate_toward(giro[i], atan2(rumo.x, rumo.y), 5.0 * PASSO)
	if estado[i] == Estado.ANDANDO and j != Jeito.VOO and _pegada[i].distance_to(novo) > [0.8, 1.0, 1.4][j]:
		_pegada[i] = novo
		rastros.append([novo, giro[i], t])


## Metros por segundo, agora.
func _ritmo(i: int, q: Vector2i, falta: int) -> float:
	var v := ajustes.passo_farelo
	match tipo[i]:
		Tipo.TORRAO: v = ajustes.passo_torrao
		Tipo.CASCA: v = PASSO_CASCA if casca[i] else ajustes.passo_farelo
		Tipo.POEIRA: v = PASSO_POEIRA
		Tipo.GRANDAO: v = PASSO_GRANDAO_VERAO if onda.grandao == "verao" else PASSO_GRANDAO
	correndo[i] = 0
	if susto[i] > passos:
		v *= FOGE
	elif falta > LONGE_DAQUI and _vigiado[Campo.lugar(q)] == 0:
		correndo[i] = 1
		v = PRESSA
	return v * AGUA if molhado[i] else v


func _na_agua(p: Vector2) -> int:
	for e in esguichos:
		if e.distance_to(p) <= RAIO_ESGUICHO:
			return 1
	return 0


# ------------------------------------------------------------------ cerca e enfeite
func _bater(i: int) -> void:
	var c := _alvo[i]
	if not cercas.has(c):                       # caiu: segue caminho
		var vai := cheio[i] == 1 or passos >= _fim or susto[i] > passos
		_mudar(i, Estado.FUGINDO if vai else Estado.ANDANDO)
		return
	if susto[i] > passos and tipo[i] == Tipo.GRANDAO:
		return
	_olhar(i, _meio_de_pe(c))
	cercas[c] -= _forca(tipo[i]) * PASSO
	if roundi(tempo[i] * 10.0) % 10 == 3:
		fatos.append({nome = &"bateu", onde = _meio_de_pe(c), quem = i, tipo = tipo[i]})
	if cercas[c] <= 0.0:
		_derrubar(c, i)


func _forca(t: int) -> float:
	match t:
		Tipo.FARELO: return ajustes.bate_farelo
		Tipo.TORRAO: return ajustes.bate_torrao
	return BATE[t]


func _derrubar(c: Vector2i, i: int) -> void:
	cercas.erase(c)
	caidas[c] = ajustes.vida_enfeite if _enfeites.has(c) else ajustes.vida_cerca
	for q in Obras.quadrados(c, Vector2i.ONE * _enfeites.get(c, 1)):
		_quadra.erase(q)
		_pesar(q, [1, 1, 1, 1])
	fatos.append({nome = &"quebrou", onde = _meio_de_pe(c), q = c})
	if _so_derruba[JEITO[tipo[i]]]:
		_derrubou[i] += 1
		if _derrubou[i] >= DERRUBA:             # ja fez a bagunca dele
			cheio[i] = 1


func _por_de_pe(c: Vector2i, com: float) -> void:
	cercas[c] = com
	for q in Obras.quadrados(c, Vector2i.ONE * _enfeites.get(c, 1)):
		_quadra[q] = c
		_pesar(q, PESO_ENFEITE if _enfeites.has(c) else PESO_CERCA)


func _pesar(q: Vector2i, pesos: Array) -> void:
	var i := Campo.lugar(q)
	for j in Jeito.size():
		_peso[j][i] = pesos[j]
	for k in _campos:
		if _jeito_do(k) != Jeito.VOO:           # quem voa nem repara em cerca
			_pesou[k].append(i)
	_mudou[Jeito.PESADO] = true
	_mudou[Jeito.GRANDE] = true


func _meio_de_pe(c: Vector2i) -> Vector2:
	return Obras.meio_de(c, Vector2i.ONE * _enfeites.get(c, 1))


# ------------------------------------------------------------------ estragar e ir embora
func _comer(i: int) -> void:
	var a := _alvo[i]
	var t := tipo[i]
	if iscas.has(a):
		_mastigar(i, a)
		return
	var estoque := {} if _maquinas.has(a) or _plantas.has(a) else _estoque_em(a)
	_olhar(i, _maquinas[a].p if _maquinas.has(a) else (estoque.p if not estoque.is_empty() else Grade.centro(a)))
	if JEITO[t] in [Jeito.PESADO, Jeito.GRANDE] and roundi(tempo[i] * 10.0) % 10 == 5:
		fatos.append({nome = &"bateu", onde = Grade.centro(a), quem = i, tipo = t})
	if susto[i] > passos or tempo[i] < [ajustes.tempo_farelo, ajustes.tempo_torrao, ajustes.tempo_farelo, TEMPO_POEIRA, TEMPO_GRANDAO][t]:
		return
	cheio[i] = 1
	_tomados.erase(a)
	if _plantas.has(a):
		_plantas.erase(a)
		fatos.append({nome = &"comeu", onde = Grade.centro(a), q = a, quem = i})
	elif _maquinas.has(a):
		_maquinas.erase(a)
		_mudou[Jeito.PESADO] = true
		_mudou[Jeito.GRANDE] = true
		fatos.append({nome = &"rachou", onde = Grade.centro(a), q = a, quem = i})
	elif t == Tipo.POEIRA:
		carga[i] = 1
		fatos.append({nome = &"pegou", onde = estoque.p, quem = i, de = _estoques.find_key(estoque)})
	elif t != Tipo.GRANDAO:
		fatos.append({nome = &"roubou", onde = estoque.p, quem = i})
	_mudar(i, Estado.FUGINDO)


## A isca segura quem esta nela ate acabar. Quem sobrar vai atras de planta de verdade.
func _mastigar(i: int, a: Vector2i) -> void:
	var isca := iscas[a]
	if isca.vida <= 0.0 or passos >= _fim:
		_mudar(i, Estado.FUGINDO if passos >= _fim else Estado.ANDANDO)
		return
	_olhar(i, isca.p)
	isca.vida -= ajustes.bate_farelo * PASSO
	if roundi(tempo[i] * 10.0) % 20 == 5:
		fatos.append({nome = &"mordeu", onde = isca.p, q = a, quem = i})
	if isca.vida <= 0.0:
		_mudou[Jeito.LEVE] = true
		fatos.append({nome = &"quebrou", onde = isca.p, q = a})


## Nao sobrou nada para ele, ou esta amanhecendo.
func _desistir(i: int) -> void:
	fatos.append({nome = &"desistiu", onde = pos[i], quem = i})
	_mudar(i, Estado.FUGINDO)


func _fugir(i: int) -> void:
	if susto[i] > 0 and susto[i] <= passos:     # passou o susto
		susto[i] = 0
		if not cheio[i]:
			_mudar(i, Estado.ANDANDO)
			return
	var q := _quadrado(i)
	var campo := _usar(_da_saida(i))
	var falta := campo.em(q)
	if falta == 0 and susto[i] > 0 and susto[i] != PARA_SEMPRE:
		return                                  # so se assustou: espera na beirada e volta
	if falta == 0 or falta >= Campo.LONGE:
		_sair(i)
		return
	_seguir(i, q, campo, falta)


func _sair(i: int) -> void:
	if carga[i]:
		carga[i] = 0
		fatos.append({nome = &"levou", onde = pos[i], quem = i})
	if estado[i] == Estado.FUGINDO:
		fatos.append({nome = &"saiu", onde = pos[i], quem = i})
	_mudar(i, Estado.FORA)


# ------------------------------------------------------------------ bestas
func _atirar() -> void:
	for b in bestas:
		if b.gelo > passos:
			continue
		b.espera -= 2 if b.rapida > passos else 1
		if b.espera > 0:
			continue
		var quem := -1
		var perto := ajustes.alcance_besta
		for i in pos.size():
			var e := estado[i]
			if e == Estado.ESPERANDO or e >= Estado.CAINDO or _jurado[i] >= _aguenta(i):
				continue
			var d := pos[i].distance_to(b.p)
			if d <= perto:
				perto = d
				quem = i
		if quem < 0:
			b.espera = 0
			continue
		b.espera = roundi(ajustes.espera_besta / PASSO)
		_jurado[quem] += _dano
		flechas.append({de = b.p, q = b.q, quem = quem, sai = passos, chega = passos + maxi(1, roundi(perto / VOO / PASSO))})
		fatos.append({nome = &"atirou", onde = b.p, q = b.q, quem = quem})


## Quanto de flecha ainda faz falta. A casca engole uma inteira.
func _aguenta(i: int) -> int:
	return vida[i] + (_dano if casca[i] else 0)


func _voar() -> void:
	if flechas.is_empty():
		return
	for f in flechas:
		if passos < f.chega:
			continue
		var i: int = f.quem
		_jurado[i] -= _dano
		if estado[i] == Estado.CAINDO or estado[i] == Estado.FORA:
			continue
		if casca[i]:
			casca[i] = 0
			fatos.append({nome = &"descascou", onde = pos[i], quem = i, tipo = tipo[i]})
			continue
		vida[i] -= _dano
		fatos.append({nome = &"acertou", onde = pos[i], quem = i, tipo = tipo[i]})
		_soltar(i)
		if vida[i] <= 0:
			_cair(i)
	flechas = flechas.filter(func(f: Dictionary) -> bool: return passos < f.chega)


func _cair(i: int) -> void:
	_largar(i)
	_mudar(i, Estado.CAINDO)
	fatos.append({nome = &"caiu", onde = pos[i], quem = i, tipo = tipo[i]})
	if tipo[i] == Tipo.GRANDAO and onda.grandao == "primavera":
		for k in FILHOTES:
			var p := pos[i] + Vector2.from_angle(TAU * k / FILHOTES + 0.5) * 0.7
			if _peso[Jeito.LEVE][Campo.lugar(_dentro(p, i))] != 1:
				p = pos[i]
			_por(Tipo.FARELO, lado[i], _saida[i], p, passos)
			giro[-1] = giro[i]
			fatos.append({nome = &"filhote", onde = p, quem = pos.size() - 1, de = i})


## A Poeira larga o que levava. O item fica no chao e volta para o lugar de manha.
func _soltar(i: int) -> void:
	if carga[i] == 0:
		return
	carga[i] = 0
	_pode_roubar += 1
	_mudou[Jeito.LEVE] = true
	_mudou[Jeito.VOO] = true
	fatos.append({nome = &"soltou", onde = pos[i], quem = i})


## O do inverno sopra na besta mais perto.
func _gelar(i: int) -> void:
	var qual := {}
	var perto := GELA_ATE
	for b in bestas:
		var d := pos[i].distance_to(b.p)
		if d <= perto and b.gelo <= passos:
			perto = d
			qual = b
	if not qual.is_empty():
		qual.gelo = passos + GELO
		fatos.append({nome = &"congelou", onde = qual.p, q = qual.q, quem = i})


# ------------------------------------------------------------------ as ajudas de quem esta acordado
## Da uma ajuda agora: [passo, tipo, x, y], com a posicao em milimetros inteiros para o arquivo guardar exatamente a mesma conta.
## Devolve o que aconteceu, para o Mundo aplicar. Vazio: nao valeu.
func ajudar(x: Array) -> Array[Dictionary]:
	var novos: Array[Dictionary] = []
	var tipo_dela := StringName(str(x[1]))
	var onde := Vector2(x[2], x[3]) / 1000.0
	if por_que_nao(tipo_dela, onde) != "":
		return novos
	var de_antes := fatos
	fatos = novos
	match tipo_dela:
		&"levantar":
			var q := _caida_perto(onde)
			_por_de_pe(q, caidas[q] * DE_PE)
			caidas.erase(q)
			_mao = passos + LEVANTA
			fatos.append({nome = &"levantou", onde = _meio_de_pe(q), q = q})
		&"recarregar":
			var b := _besta_perto(onde)
			b.gelo = 0                          # e quebra o gelo, se tiver
			b.rapida = passos + RAPIDA
			b.pode = passos + RECARGA
			fatos.append({nome = &"recarregou", onde = b.p, q = b.q})
		&"lanterna":
			_lanterna = passos + LANTERNA
			fatos.append({nome = &"lanterna", onde = onde})
			for i in _na_luz(onde):
				sustos[i] += 1
				_assustar(i, passos + SUSTO)
			for i in pos.size():
				if na_fazenda(i) and sustos[i] >= SUSTOS and susto[i] == 0 and estado[i] != Estado.FUGINDO and pos[i].distance_to(onde) <= LUZ:
					fatos.append({nome = &"riu", onde = pos[i], quem = i})
		&"apito":
			_apitos -= 1
			_folego = passos + FOLEGO
			var l := _lado_perto(onde)
			fatos.append({nome = &"apitou", onde = onde, lado = l})
			for i in pos.size():
				if lado[i] == l and na_fazenda(i):
					if tipo[i] == Tipo.GRANDAO: # esse so fica tonto
						susto[i] = passos + TONTO
					else:
						_assustar(i, PARA_SEMPRE)
	fatos = de_antes
	return novos


## No replay: da as ajudas guardadas para este passo.
func seguir_roteiro() -> void:
	while not roteiro.is_empty() and int(roteiro[0][0]) <= passos:
		fatos.append_array(ajudar(roteiro.pop_front()))


func _assustar(i: int, ate: int) -> void:
	_largar(i)
	_soltar(i)
	susto[i] = ate
	fatos.append({nome = &"assustou", onde = pos[i], quem = i, tipo = tipo[i]})
	if estado[i] != Estado.FUGINDO:
		_mudar(i, Estado.FUGINDO)


## A frase do que impede, ou vazio se da para ajudar assim, daqui, agora.
func por_que_nao(qual: StringName, onde: Vector2) -> String:
	if acabou:
		return "Já acabou."
	match qual:
		&"levantar":
			if passos < _mao:
				return "Calma, uma de cada vez."
			if _caida_perto(onde) == Grade.NADA:
				return "Não tem nada caído por perto."
		&"recarregar":
			var b := _besta_perto(onde)
			if b.is_empty():
				return "Chegue perto de uma besta."
			if b.pode > passos:
				return "Essa besta ainda está carregada."
		&"lanterna":
			if passos < _lanterna:
				return "A lanterna está acendendo."
			if _na_luz(onde).is_empty():
				return "Ninguém aqui se assusta com a luz."
		&"apito":
			if _apitos <= 0:
				return "Você não tem apito."
			if passos < _folego:
				return "Respire antes de apitar de novo."
			if _lado_perto(onde) < 0:
				return "Ninguém para ouvir."
		_:
			return "Isso não ajuda."
	return ""


## O melhor a fazer daqui, para o botao grande: {tipo, q}. O apito nao entra: gasta, entao tem botao so dele.
func ajuda_possivel(onde: Vector2) -> Dictionary:
	if por_que_nao(&"lanterna", onde) == "":
		for i in _na_luz(onde):
			if not na_isca(i):
				return {tipo = &"lanterna", q = Grade.quadrado(pos[i])}
	if por_que_nao(&"recarregar", onde) == "":
		return {tipo = &"recarregar", q = _besta_perto(onde).q}
	if por_que_nao(&"levantar", onde) == "":
		return {tipo = &"levantar", q = _caida_perto(onde)}
	return {}


## Quanto falta para poder de novo, de 1 (acabou de usar) a 0 (pronta). Para desenhar no botao.
func espera(qual: StringName, q := Grade.NADA) -> float:
	match qual:
		&"levantar": return clampf(float(_mao - passos) / LEVANTA, 0.0, 1.0)
		&"lanterna": return clampf(float(_lanterna - passos) / LANTERNA, 0.0, 1.0)
		&"apito": return clampf(float(_folego - passos) / FOLEGO, 0.0, 1.0)
		&"recarregar":
			for b in bestas:
				if b.q == q:
					return clampf(float(b.pode - passos) / RECARGA, 0.0, 1.0)
	return 0.0


func _caida_perto(onde: Vector2) -> Vector2i:
	var melhor := Grade.NADA
	var perto := MAO
	for q in caidas:
		var d := _meio_de_pe(q).distance_to(onde)
		if d <= perto and not _tem_gente(q):
			perto = d
			melhor = q
	return melhor


## Ninguem fica preso dentro da cerca que levantou.
func _tem_gente(c: Vector2i) -> bool:
	var n: int = _enfeites.get(c, 1)
	var r := Rect2(Grade.centro(c) - Vector2(0.75, 0.75), Vector2.ONE * (n + 0.5))
	for i in pos.size():
		if na_fazenda(i) and r.has_point(pos[i]):
			return true
	return false


## A que da para recarregar primeiro; se nenhuma, a mais perto.
func _besta_perto(onde: Vector2) -> Dictionary:
	var melhor := {}
	var perto := INF
	for b in bestas:
		var d: float = b.p.distance_to(onde)
		if d <= MAO:
			d += 10.0 if b.pode > passos else 0.0
			if d < perto:
				perto = d
				melhor = b
	return melhor


## A lanterna funciona com este? Casca fechada nao ve a luz, Torrao e Grandao nem ligam, e quem ja foge nao foge mais.
func assustavel(i: int) -> bool:
	if not na_fazenda(i) or tipo[i] == Tipo.TORRAO or tipo[i] == Tipo.GRANDAO or casca[i] == 1:
		return false
	return carga[i] == 1 or (estado[i] != Estado.FUGINDO and sustos[i] < SUSTOS)


## Distraido com a isca: melhor deixar quieto.
func na_isca(i: int) -> bool:
	return estado[i] == Estado.COMENDO and iscas.has(_alvo[i])


## Quem a lanterna assusta daqui, com o mais perto na frente.
func _na_luz(onde: Vector2) -> PackedInt32Array:
	var r := PackedInt32Array()
	var menor := INF
	for i in pos.size():
		if not assustavel(i):
			continue
		var d := pos[i].distance_to(onde)
		if d <= LUZ:
			r.append(i)
			if d < menor:
				menor = d
				r[-1] = r[0]
				r[0] = i
	return r


## De que lado veio o mais perto que ainda nao esta indo embora. -1 = ninguem.
func _lado_perto(onde: Vector2) -> int:
	var melhor := -1
	var perto := INF
	for i in pos.size():
		if not na_fazenda(i) or (estado[i] == Estado.FUGINDO and carga[i] == 0 and (susto[i] == 0 or susto[i] == PARA_SEMPRE)):
			continue
		var d := pos[i].distance_squared_to(onde)
		if d < perto:
			perto = d
			melhor = lado[i]
	return melhor


# ------------------------------------------------------------------ miudezas
## Ja entrou e ainda nao caiu nem foi embora.
func na_fazenda(i: int) -> bool:
	return estado[i] != Estado.ESPERANDO and estado[i] < Estado.CAINDO


## Onde este esta. Quem ainda vem de fora, na terra seca, conta como na entrada.
func _quadrado(i: int) -> Vector2i:
	return _dentro(pos[i], i)


func _dentro(p: Vector2, i: int) -> Vector2i:
	var q := Grade.quadrado(p)
	return q if Grade.dentro(q) and _viva[Campo.lugar(q)] else _saida[i]


func _mudar(i: int, novo: Estado) -> void:
	estado[i] = novo
	tempo[i] = 0.0


func _olhar(i: int, onde: Vector2) -> void:
	var d := onde - pos[i]
	giro[i] = rotate_toward(giro[i], atan2(d.x, d.y), 6.0 * PASSO)


func _afastar(i: int) -> Vector2:
	var soma := Vector2.ZERO
	var p := pos[i]
	var meu := RAIO[tipo[i]]
	for j in pos.size():
		var d := p - pos[j]
		if absf(d.x) > 2.0 or absf(d.y) > 2.0 or j == i or estado[j] == Estado.ESPERANDO or estado[j] >= Estado.CAINDO:
			continue
		if tipo[i] == Tipo.GRANDAO and tipo[j] != Tipo.GRANDAO:
			continue                            # os pequenos e que saem da frente
		var perto := meu + RAIO[tipo[j]]
		var dist := d.length()
		if dist < perto and dist > 0.001:
			soma += d / dist * (1.0 - dist / perto) * 1.6
	return soma


## Numero que resume a situacao inteira. Duas noites iguais dao o mesmo numero.
func impressao() -> int:
	return hash([passos, estado, pos, giro, tempo, vida, cheio, flechas, cercas, casca, carga, susto, sustos, molhado, caidas, bestas, iscas, _apitos])


func vivos() -> int:
	var n := 0
	for e in estado:
		if e != Estado.FORA and e != Estado.CAINDO:
			n += 1
	return n


# ------------------------------------------------------------------ o calendario
## Um por semana. No primeiro ano, uma linha por semana: cada tipo novo chega sozinho, para dar tempo de entender.
## [farelos, torroes, cascas, poeiras, lados, vida do Grandao]
const ONDAS: Array[Array] = [
	[4, 0, 0, 0, 1, 0], [5, 1, 0, 0, 1, 14],
	[8, 2, 1, 0, 1, 0], [6, 1, 2, 0, 1, 24],
	[8, 2, 3, 2, 2, 0], [7, 2, 2, 1, 1, 34],
	[9, 3, 3, 2, 2, 0], [7, 3, 2, 2, 2, 42]]
const DEPOIS: Array[Array] = [[10, 3, 4, 3, 2, 0], [8, 3, 3, 2, 2, 50]] ## do segundo ano em diante: e o teto
const GRANDOES := ["primavera", "verao", "outono", "inverno"]


## O ataque da noite deste dia, ou vazio. Sai todo da semente da partida, entao o aviso da vespera nunca mente.
## {dia, semente, qual, lados, farelos, torroes, cascas, poeiras, grandao: "" ou a estacao dele, vida_grandao}
static func do_dia(semente: int, dia: int, ano := 0) -> Dictionary:
	if dia < 1:
		return {}
	var semana := (dia - 1) / Calendario.SEMANA
	if dia != dia_do(semente, semana + 1) or not Calendario.festa(dia).is_empty():
		return {}
	var x := ONDAS[semana] if semana < ONDAS.size() else DEPOIS[semana % 2]
	var r := {dia = dia, semente = hash([semente, dia]), qual = semana + 1, farelos = x[0], torroes = x[1], cascas = x[2], poeiras = x[3],
		lados = _lados(semente, semana, x[4]), grandao = "", vida_grandao = 0}
	if x[5] > 0:
		r.grandao = GRANDOES[Calendario.estacao(dia)]
		r.vida_grandao = mini(x[5] + 10 * maxi(0, (ano if ano > 0 else Calendario.ano(dia)) - 2), 76)
	return r


## Em que dia cai o ataque numero `qual`, contando do 1: quarta, quinta ou sexta da semana dele.
static func dia_do(semente: int, qual: int) -> int:
	var s := RandomNumberGenerator.new()
	s.seed = hash([semente, "semana", qual])
	return (qual - 1) * Calendario.SEMANA + s.randi_range(3, 5)


## Em cada quatro semanas, uma por cada lado, fora de ordem.
static func _lados(semente: int, semana: int, quantos: int) -> Array:
	var s := RandomNumberGenerator.new()
	s.seed = hash([semente, "lados", semana / 4])
	var ordem := [0, 1, 2, 3]
	for i in range(3, 0, -1):
		var j := s.randi_range(0, i)
		var x: int = ordem[i]
		ordem[i] = ordem[j]
		ordem[j] = x
	return range(quantos).map(func(k: int) -> int: return ordem[(semana + k) % 4])
