class_name Invasao
extends Node3D
## Desenha o ataque: inimigos por pose, flechas, pegadas e raspas. So le o ataque; o que ele conta vira pedacinho voando e som.

const POSES := ["farelo", "torrao"]
const CAIR := 4
# por Ataque.Tipo: FARELO, TORRAO, CASCA, POEIRA, GRANDAO. Enquanto casca, poeira e grandao.glb nao entram, os dois antigos fazem de duble
const DUBLE := [0, 1, 0, 0, 1]
const TAMANHO := [1.0, 1.0, 1.2, 0.75, 1.9]
const PEGADA := [0.75, 1.35, 0.9, 0.5, 2.2]
const VOA := 1.1                                ## altura da Poeira

var mundo: Mundo
var _oficina: Oficina
var _efeitos: Efeitos
var _bichos: Array[Lotes] = [Lotes.new(), Lotes.new()]
var _coisas := Lotes.new()
var _chao := Lotes.new()
var _pegadas := 0
var _n := 0


func montar(oficina: Oficina, efeitos: Efeitos) -> void:
	_oficina = oficina
	_efeitos = efeitos
	for t in 2:
		_bichos[t].malhas = Materiais.malhas("res://arte/%s.glb" % POSES[t])
		_bichos[t].material = Materiais.seca()
		_bichos[t].vivo = 1.0
		add_child(_bichos[t])
	var m := Materiais.malhas("res://arte/maquinas.glb")
	for l: Lotes in [_coisas, _chao]:
		l.malhas = m
		l.sombra = false
		add_child(l)
	Compasso.bateu.connect(func(n: int) -> void: _n = n)


func ligar(de: Mundo) -> void:
	if mundo != null and mundo.na_noite.is_connected(_fato):
		mundo.na_noite.disconnect(_fato)
	mundo = de
	_pegadas = -1
	if mundo != null:
		mundo.na_noite.connect(_fato)
		desenhar(0.0)
	else:
		for l: Lotes in [_bichos[0], _bichos[1], _coisas, _chao]:
			l.comecar()
			l.terminar()


## `f` diz quanto do passo de regra ja passou, para o movimento sair liso.
func desenhar(f: float) -> void:
	var a := mundo.ataque
	if a == null:
		return
	_bichos[0].comecar()
	_bichos[1].comecar()
	_coisas.comecar()
	for i in a.pos.size():
		if a.estado[i] == Ataque.Estado.ESPERANDO:
			continue
		if a.vida[i] <= 0 and (a.estado[i] == Ataque.Estado.FORA or a.tempo[i] > 1.0):
			_coisas.por("Item_raspa", Transform3D(Basis(Vector3.UP, i * 1.7).scaled(Vector3.ONE * 1.3), Vector3(a.pos[i].x, 0.12, a.pos[i].y)))
		if a.estado[i] == Ataque.Estado.FORA:
			continue
		var p := a.antes[i].lerp(a.pos[i], f)
		# tamanho um pouquinho diferente, para nao parecer copia
		var e := 0.93 + 0.14 * fposmod(i * 0.618, 1.0)
		var t := a.tipo[i]
		e *= TAMANHO[t]
		var alto_dele := VOA if t == Ataque.Tipo.POEIRA and a.estado[i] != Ataque.Estado.CAINDO else 0.0
		_bichos[DUBLE[t]].por(_pose(a, i), Transform3D(Basis(Vector3.UP, a.giro[i]).scaled(Vector3(e, e, e)), Vector3(p.x, alto_dele, p.y)))
	var pedra: bool = mundo.economia.pecas.get("virote", 0) > 0
	var alto := _oficina.ponto("Besta", "topo").y + 0.12
	for x in a.flechas:
		var t := clampf((a.passos + f - x.sai) / maxf(x.chega - x.sai, 0.5), 0.0, 1.0)
		var ate := Vector3(a.pos[x.quem].x, 0.4, a.pos[x.quem].y)
		var de := Vector3(x.de.x, alto, x.de.y)
		if de.distance_to(ate) > 0.1:
			_coisas.por("Virote_pedra" if pedra else "Virote", Transform3D(Basis.looking_at(de - ate), de.lerp(ate, t)))
	for l: Lotes in [_bichos[0], _bichos[1], _coisas]:
		l.terminar()
	if a.rastros.size() != _pegadas:
		_pegadas = a.rastros.size()
		_chao.comecar()
		for k in _pegadas:
			var r := a.rastros[k]
			var lado := Vector2(cos(r[1]), -sin(r[1])) * (0.1 if k % 2 == 0 else -0.1)
			var e: float = PEGADA[r[2]]
			_chao.por("Pegada", Transform3D(Basis(Vector3.UP, r[1]).scaled(Vector3(e, 1, e)), Vector3(r[0].x + lado.x, 0.03, r[0].y + lado.y)))
		_chao.terminar()


func _pose(a: Ataque, i: int) -> String:
	var t: int = DUBLE[a.tipo[i]]
	var n := _n + i * 5                         # cada um comeca o passo num momento
	match a.estado[i]:
		Ataque.Estado.COMENDO:
			return "comer_%d" % (n / 3 % 2) if t == 0 else "bater_%d" % (n / 3 % 3)
		Ataque.Estado.BATENDO:
			return "comer_%d" % (n / 3 % 2) if t == 0 else "bater_%d" % (n / 3 % 3)
		Ataque.Estado.CAINDO:
			return "cair_%d" % mini(int(a.tempo[i] * 6.0), CAIR - 1)
	var anda := n / (1 if t == 0 else 2) % 6
	if t == 0 and a.cheio[i] and _bichos[0].malhas.has("cheio_0"):
		return "cheio_%d" % anda
	return "andar_%d" % anda


func _fato(f: Dictionary) -> void:
	var p := Vector3(f.onde.x, 0.3, f.onde.y)
	match f.nome:
		&"atirou":
			_oficina.mirar(f.q, mundo.ataque.pos[f.quem])
			_oficina.disparar(f.q)
			Som.tocar("besta_tiro", -4.0)
		&"acertou":
			_efeitos.soltar("Lasca", p + Vector3(0, 0.3, 0), 3)
			Som.tocar("besta_acerto", -3.0)
		&"caiu":
			_efeitos.soltar("Lasca", p, 7)
			Som.tocar("farelo_cai" if DUBLE[f.tipo] == 0 else "torrao_cai")
		&"comeu":
			_efeitos.soltar("Bolinha", p, 6)
			Som.tocar("farelo_come")
		&"bateu":
			_efeitos.soltar("Bolinha", p + Vector3(0, 0.3, 0), 2, 0.8)
			Som.tocar("cerca_bate" if DUBLE[f.tipo] == 0 else "torrao_bate", -5.0)
		&"rachou":
			_efeitos.soltar("Bolinha", p + Vector3(0.5, 0.8, 0.5), 10, 1.3)
			for i in 3:
				_efeitos.fumegar(p + Vector3(0.3 * i, 1.2, 0.5))
			Som.tocar("racha")
		&"quebrou":
			_efeitos.soltar("Bolinha", p, 8)
			Som.tocar("cerca_quebra")
		&"descascou":
			_efeitos.soltar("Lasca", p + Vector3(0, 0.3, 0), 9, 1.2)
			Som.tocar("racha", -6.0)
		&"soltou", &"assustou", &"filhote":
			_efeitos.soltar("Bolinha", p, 4)
		&"mordeu":
			_efeitos.soltar("Bolinha", p, 1, 0.6)
		&"congelou":
			_efeitos.soltar("Lasca", p + Vector3(0, 0.6, 0), 8)
		&"recarregou":
			_oficina.disparar(f.q)
		&"roubou", &"desistiu", &"pegou", &"levou", &"riu":
			Som.tocar("farelo_ri", -4.0)
