class_name CriacaoViva
extends Node3D
## Os bichos dos cercados: passeiam, ciscam, comem quando tem comida, dormem a noite e pulam de alegria depois do carinho.
## Enquanto a proxima producao vai sair em dobro (obra.dobro), eles andam saltitando de vez em quando e soltam mais coracoes.
## A pose e so uma conta com o numero da batida: nada fica guardado, entao o replay e a fazenda de verdade usam a mesma coisa.
##
## montar(efeitos), ligar(mundo)
## desenhar(n, olho)                    uma pose de todos os cercados que a camera ve. A Oficina chama
## pose(o, k, n, dorme, come, feliz)    [malha, lugar no cercado] do bicho k. Estatica, para o teste

## peca da malha, quantos moram ali, metros por pose andando, e o que faz parado e comendo (poses do ciclo X_0 a X_7)
const BICHOS := {
	galinheiro = {peca = "Galinha", quantos = 2, passo = 0.055, folga = 0.30,
		parado = [0, 0, 0, 0, 1, 2, 1, 2, 0, 3, 4, 3, 4, 5, 5, 5, 6, 7, 6, 7, 6, 5, 5, 0], come = [6, 7, 6, 7, 6, 7, 5, 5, 6, 7, 6, 7, 0, 5]},
	curral = {peca = "Vaquinha", quantos = 1, passo = 0.075, folga = 0.0,
		parado = [0, 1, 2, 3, 4, 5, 6, 7], come = [0, 1, 7, 6, 5, 6, 7, 1]},
	ovelheiro = {peca = "Ovelha", quantos = 2, passo = 0.07, folga = 0.95,
		parado = [0, 0, 0, 1, 1, 0, 0, 2, 3, 2, 3, 0, 0, 0, 4, 4, 5, 6, 5, 6, 7, 0], come = [5, 6, 5, 6, 5, 6, 7, 7, 5, 6, 5, 4]},
}
const CICLO := 132                              ## poses de uma volta: passear, ficar um pouco, ir comer
const ALEGRIA := 40                             ## poses pulando depois do carinho
const PROSA := [9, 58]                          ## rendendo em dobro: pula tantas poses a cada tantas
const PULO := [0, 1, 1, 2, 2, 3, 0, 0]          ## as poses X_feliz_0 a 3

var mundo: Mundo
var _efeitos: Efeitos
var _lotes := Lotes.new()
var _prontos := {}
var _alegres: Dictionary[Vector2i, int] = {}    ## cercado -> ate que pose dura a alegria
var _carinhos: Dictionary[Vector2i, int] = {}   ## o ultimo carinho que ja foi visto


func montar(efeitos: Efeitos) -> void:
	_efeitos = efeitos
	_lotes.malhas = Acervo.malhas()
	_lotes.material = Materiais.marcada()       # na frente de uma casa, o bicho passa por cima da silhueta
	add_child(_lotes)


func ligar(de: Mundo) -> void:
	mundo = de
	_alegres.clear()
	_carinhos.clear()
	for q in mundo.obras.feitas:
		_carinhos[q] = mundo.obras.feitas[q].get("carinho", 0)


## Quantas malhas de bicho estao na tela.
func quantos() -> int:
	var r := 0
	for id: String in BICHOS:
		for m: String in _lotes.malhas:
			if m.begins_with(BICHOS[id].peca + "_"):
				r += _lotes.quantas(m)
	return r


func desenhar(n: int, olho: Rect2) -> void:
	_lotes.comecar()
	var dorme := mundo.relogio.escuro() > 0.6
	for q in mundo.obras.feitas:
		var o := mundo.obras.feitas[q]
		if not BICHOS.has(o.id):
			continue
		if not _prontos.has(o.id):              # primeiro cercado deste bicho: todas as poses dele de uma vez
			_prontos[o.id] = true
			_lotes.preparar(_lotes.malhas.keys().filter(func(x: String) -> bool: return x.begins_with(BICHOS[o.id].peca + "_")))
		var afago: int = o.get("carinho", 0)
		if afago != _carinhos.get(q, 0):
			_carinhos[q] = afago
			if afago > 0:
				_alegres[q] = n + ALEGRIA
		var c := Obras.meio(o)
		if not olho.has_point(c) or o.get("rachada", false):
			continue                            # rachou: os bichos se esconderam la dentro
		var feliz: bool = _alegres.get(q, -1) > n
		var come: bool = o.receita >= 0
		var dobro: bool = o.get("dobro", false) and not dorme
		for k: int in BICHOS[o.id].quantos:
			var x := pose(o, k, n, dorme, come, feliz or (dobro and saltita(o, k, n)))
			var t: Transform3D = x[1]
			t.origin += Vector3(c.x, 0, c.y)
			_lotes.por(x[0], t)
			if feliz and (n + k * 5) % 9 == 0:
				_efeitos.subir("Coracao", t.origin + Vector3(0, 0.95, 0.1), 1)
			elif (dobro or afago == mundo.relogio.dia) and not dorme and (n + k * 61 + absi(hash(q))) % (87 if dobro else 170) == 0: # o resto do dia ainda lembra
				_efeitos.subir("Coracao", t.origin + Vector3(0, 0.95, 0.1), 1)
	_lotes.terminar()


## O bicho k esta no meio de um dos pulinhos de quem vai render em dobro?
static func saltita(o: Dictionary, k: int, n: int) -> bool:
	return (n + k * 31 + absi(hash(o.q))) % PROSA[1] < PROSA[0]


## Onde esta e o que faz o bicho k deste cercado na batida n.
static func pose(o: Dictionary, k: int, n: int, dorme: bool, come: bool, feliz: bool) -> Array:
	var b: Dictionary = BICHOS[o.id]
	var pontos: Dictionary = Oficina.tabela("criacao")[Acervo.peca_de(o.id)]
	var acaso := absi(hash(o.q)) % 9973
	var ritmo := 0.93 + (acaso % 13) * 0.012     # um pouco mais rapido ou mais devagar que o cercado do lado
	var m := int(n * ritmo) + acaso
	if dorme:
		# respira devagar, encolhido: a mesma pose de olho fechado, um dedo mais alta ou mais baixa
		var cama := Oficina.vetor(pontos.dorme) + Vector3(b.folga * 1.6 * k, 0, 0.12 * k)
		if k > 0 and cama.y > 0.2:              # so uma cabe no poleiro
			cama.y = Oficina.vetor(pontos.anda).y
			cama.z = Oficina.vetor(pontos.anda).z - 0.1
		var folego: float = [1.0, 1.02, 1.045, 1.045, 1.03, 1.01][m / 5 % 6]
		return ["%s_feliz_0" % b.peca, Transform3D(Basis(Vector3.UP, 0.5 - 0.9 * k).scaled(Vector3(1.0, 0.94 * folego, 1.0)), cama)]
	var volta := m / CICLO
	var t := m % CICLO
	var de := _parada(o, k, volta, pontos, b)
	var meio := _na_comida(o, k, pontos, b) if come and (volta + k) % 2 == 0 else _parada(o, k, volta * 2 + 1001, pontos, b)
	var para := _parada(o, k, volta + 1, pontos, b)
	var ida := maxi(2, ceili(de.distance_to(meio) / b.passo))
	var volta_ := maxi(2, ceili(meio.distance_to(para) / b.passo))
	var sai := 24 + 13 * k                      # quando larga o primeiro lugar
	var torna := CICLO - volta_ - 6 - 11 * k
	var onde := de
	var olha := _rumo(o, k, volta)
	var andando := false
	if t >= torna + volta_:
		onde = para
		olha = _rumo(o, k, volta + 1)
	elif t >= torna:
		onde = meio.lerp(para, float(t - torna) / volta_)
		olha = atan2(para.x - meio.x, para.z - meio.z)
		andando = true
	elif t >= sai + ida:
		onde = meio
		if come and (volta + k) % 2 == 0:
			var c := Oficina.vetor(pontos.cocho) - meio
			olha = atan2(c.x, c.z)
		else:
			olha = _rumo(o, k, volta + 77)
	elif t >= sai:
		onde = de.lerp(meio, float(t - sai) / ida)
		olha = atan2(meio.x - de.x, meio.z - de.z)
		andando = true
	var qual := ""
	if feliz:
		qual = "%s_feliz_%d" % [b.peca, PULO[(m + k * 3) % PULO.size()]]
		olha *= 0.4                             # vira para a pessoa
	elif andando:
		qual = "%s_anda_%d" % [b.peca, t % 4]
	else:
		var lista: Array = b.come if come and (volta + k) % 2 == 0 and t >= sai + ida and t < torna else b.parado
		qual = "%s_%d" % [b.peca, lista[(m / 2 + k * 9) % lista.size()]]
	return [qual, Transform3D(Basis(Vector3.UP, olha), onde)]


## Um lugar no terreiro. Cada bicho tem a sua metade, para nao entrar um no outro.
static func _parada(o: Dictionary, k: int, vez: int, pontos: Dictionary, b: Dictionary) -> Vector3:
	var h := absi(hash([o.q, k, vez]))
	var meia := Oficina.vetor(pontos.anda_meia)
	var x := (h % 200 - 100) * 0.01
	if b.quantos > 1:
		x = (x * 0.5 + 0.5) * (0.5 if k == 0 else -0.4)
	return Oficina.vetor(pontos.anda) + Vector3(x * meia.x + (b.folga * (0.5 - k) if b.quantos > 1 else 0.0), 0, (h / 200 % 200 - 100) * 0.01 * meia.z)


static func _na_comida(_o: Dictionary, k: int, pontos: Dictionary, b: Dictionary) -> Vector3:
	return Oficina.vetor(pontos.come) + Vector3(0, 0, b.folga * 0.4 * k)


## Parado, olha mais ou menos para a camera.
static func _rumo(o: Dictionary, k: int, vez: int) -> float:
	return (absi(hash([o.q, vez, k, "rumo"])) % 200 - 100) * 0.011
