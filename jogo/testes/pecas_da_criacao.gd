extends "res://testes/base.gd"
## As pecas das maquinas novas, dos lugares de trabalho, da obra no terreno, das defesas e dos Ressecados novos: tudo existe e nenhuma pose falta.

const MOVEIS := {"Tacho": ["Tacho_colher", "colher"], "Queijeira": ["Queijeira_prensa", "prensa"], "Tear": ["Tear_pente", "pente"], "Esguicho": ["Esguicho_topo", "topo"]}
const RACHADAS: Array[String] = ["Tacho_rachado", "Queijeira_rachada", "Tear_rachado", "Granja_rachada", "Leiteria_rachada", "Fiacao_rachada"]
const TRABALHO := {"Granja": ["Granja_prato", "prato", 1.0], "Leiteria": ["Leiteria_batedeira", "batedeira", 1.5], "Fiacao": ["Fiacao_roda", "roda", 1.5]}
const FITAS := {"Arvore": "Fita", "Ipe": "Fita", "Mangueira": "Fita", "Tronco_caido": "Fita_Tronco_caido", "Rochedo": "Fita_Rochedo"}
const FIGURAS: Array[String] = ["madeira", "pedra", "tijolo", "machado", "picareta", "joao", "obra", "familia", "casa_joao", "casa_galinha", "casa_vaca", "casa_ovelha", "granja", "leiteria", "fiacao"]
const INIMIGOS := {
	"casca": {"andar": 8, "quebra": 4, "nua": 6, "bater": 3, "bater_nua": 3, "cair": 5},
	"poeira": {"voar": 6, "levar": 6, "cair": 5},
	"grandao": {"andar": 8, "bater": 6, "cair": 8},
}
const ESTACOES: Array[String] = ["primavera", "verao", "outono", "inverno"]


func _json(nome: String) -> Dictionary:
	var c := "res://arte/%s.json" % nome
	_certo(FileAccess.file_exists(c), "falta " + c)
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(c)) if FileAccess.file_exists(c) else null
	return d if d is Dictionary else {}


func _ponto(d: Dictionary, peca: String, qual: String) -> Vector3:
	var p: Variant = (d.get(peca, {}) as Dictionary).get(qual)
	_certo(p is Array and p.size() == 3, "ponto %s.%s" % [peca, qual])
	return Vector3(p[0], p[1], p[2]) if p is Array and p.size() == 3 else Vector3.INF


func _malha_boa(m: Mesh, nome: String, limite: int) -> void:
	_igual(m.get_surface_count(), 1, nome + ": superficies")
	var a := m.surface_get_arrays(0)
	var t: int = (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	_certo(t > 20 and t <= limite, "%s: %d triangulos, limite %d" % [nome, t, limite])
	for x: int in [Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TANGENT, Mesh.ARRAY_NORMAL]:
		_certo(a[x] != null, "%s: sem o canal %d" % [nome, x])


## Poses seguidas tem que ser modelos diferentes: malha repetida e uma pose perdida.
func _ciclo(malhas: Dictionary[String, Mesh], nome: String, quantas: int, limite: int) -> void:
	var antes: AABB
	for i in quantas:
		var n := "%s_%d" % [nome, i]
		_certo(malhas.has(n), "falta a pose " + n)
		if not malhas.has(n):
			continue
		_malha_boa(malhas[n], n, limite)
		var c := malhas[n].get_aabb()
		_certo(i == 0 or not c.is_equal_approx(antes), n + " igual a anterior")
		antes = c
	_certo(not malhas.has("%s_%d" % [nome, quantas]), "%s tem pose sobrando" % nome)


## Cada lugar cabe no lote, a parte que mexe encaixa nele e os quatro da familia tem onde ficar, sem um em cima do outro.
func teste_lugares_de_trabalho() -> void:
	var m := Acervo.malhas()
	var d := _json("trabalho")
	for x: String in TRABALHO:
		var meia: float = TRABALHO[x][2]
		var parte: String = TRABALHO[x][0]
		for n: String in [x, x + "_rachada", parte]:
			_certo(m.has(n), "falta " + n)
			if m.has(n):
				_malha_boa(m[n], n, 520 if n == parte else 2000 if meia == 1.0 else 2800)
		if not (m.has(x) and m.has(parte)):
			continue
		var b := m[x].get_aabb()
		_certo(maxf(maxf(-b.position.x, b.end.x), maxf(-b.position.z, b.end.z)) <= meia + 0.002, "%s nao cabe no lote: %s" % [x, b])
		_certo(b.grow(0.05).intersects(Transform3D(Basis(), _ponto(d, x, TRABALHO[x][1])) * m[parte].get_aabb()), parte + " solto no ar")
		_certo((d[x] as Dictionary).get("gira") in ["x", "y", "z"], x + ": sem o eixo de girar")
		_certo(_ponto(d, x, "pronto").y > b.end.y, x + ": o balao nasce dentro da peca")
		var lugares: Array = (d[x] as Dictionary).get("lugares", [])
		_igual(lugares.size(), 4, x + ": lugares da familia")
		for i in lugares.size():
			var p := Vector3(lugares[i].onde[0], lugares[i].onde[1], lugares[i].onde[2])
			_certo(maxf(absf(p.x), absf(p.z)) < meia - 0.15 and absf(lugares[i].giro) <= TAU, "%s: lugar %d fora do lote" % [x, i])
			for j in i:
				_certo(p.distance_to(Vector3(lugares[j].onde[0], lugares[j].onde[1], lugares[j].onde[2])) > 0.5, "%s: %d em cima de %d" % [x, i, j])


## As tres familias crescem em cima da mesma casa, sem sair do 3 x 3.
func teste_puxadinhos() -> void:
	var m := Acervo.malhas()
	for x: String in ["Casa_joao", "Casa_galinha", "Casa_vaca", "Casa_ovelha"]:
		_certo(m.has(x), "falta " + x)
		for i in (0 if x == "Casa_joao" else 3):
			var n := "%s_mais_%d" % [x, i + 1]
			_certo(m.has(n), "falta " + n)
			if not (m.has(n) and m.has(x)):
				continue
			_malha_boa(m[n], n, 700)
			var b := m[n].get_aabb()
			_certo(maxf(maxf(-b.position.x, b.end.x), maxf(-b.position.z, b.end.z)) <= 1.5, "%s sai do lote: %s" % [n, b])
			_certo(m[x].get_aabb().intersects(b), n + " solto da casa")
	_certo(not m.has("Casa_vaca_mais_4"), "a familia para nos quatro")


## Limpar o terreno: a fita da a volta em cada coisa que se marca, o toco e as pilhas existem, e toda figura tem desenho.
func teste_obra_no_terreno() -> void:
	var m := Acervo.malhas()
	for x: String in FITAS:
		var alvo: String = x if m.has(x) else x + "_primavera"
		_certo(m.has(alvo) and m.has(FITAS[x]), "falta a fita de " + x)
		if m.has(alvo) and m.has(FITAS[x]):
			var f := m[FITAS[x]].get_aabb()
			var t := m[alvo].get_aabb()
			_certo(f.end.y < t.end.y and f.position.y > -0.05 and f.end.z < t.end.z + 0.4, "%s: fita fora do lugar: %s em %s" % [x, f, t])
	for x: String in ["Toco", "Pilha_madeira", "Pilha_pedra", "Item_madeira", "Item_pedra", "Item_tijolo", "Carroca", "Catavento_poste", "Catavento_galo"]:
		_certo(m.has(x), "falta " + x)
	_certo(not m.has("Cocho") and not m.has("Galinheiro") and not m.has("Vaquinha_0"), "sobrou coisa de curral")
	var p := _ponto(_json("obras"), "Catavento_poste", "galo")
	_certo(absf(p.y - m["Catavento_poste"].get_aabb().end.y) < 0.1, "o galo nao pousa no poste")
	var g := m["Catavento_galo"].get_aabb()
	_certo(g.end.z > 0.5 and g.position.z < -0.5, "a seta passa dos dois lados do eixo: %s" % g)
	var mapa: Dictionary = Mapa.ler("res://arte/fazenda.json")
	_igual((mapa.get("catavento", []) as Array).slice(0, 2), (mapa.vaca as Array).slice(0, 2), "o cata-vento fica onde a vaca ficava")
	for id in FIGURAS:
		_certo(Acervo.figura(id) != Acervo.figura("figura_que_nao_existe"), "sem figura: " + id)
	Acervo.faltaram.erase("figura:figura_que_nao_existe")


func teste_construcoes() -> void:
	var m := Acervo.malhas()
	for c: Dictionary in Ajustes.tabela("construcoes"):
		if not (c.id as String) in ["tacho", "queijeira", "tear", "isca", "esguicho"]:
			continue
		var peca := Acervo.peca_de(c.id)
		_certo(m.has(peca), "falta a peca " + peca)
		if not m.has(peca):
			continue
		var meia: float = c.get("lado", 1) * 0.5
		var b := m[peca].get_aabb()
		if peca == "Esguicho":
			meia = 0.75                         # o bico sai do quadrado, por cima
		_certo(maxf(maxf(-b.position.x, b.end.x), maxf(-b.position.z, b.end.z)) <= meia + 0.01, "%s nao cabe no lote: %s" % [peca, b])
		_certo(absf(b.position.y) < 0.03, "%s fora do chao: %.3f" % [peca, b.position.y])
	for r in RACHADAS:
		_certo(m.has(r), "falta " + r)
	for d: String in ["Isca", "Isca_comida", "Esguicho_base", "Esguicho_topo", "Jato"]:
		_certo(m.has(d), "falta " + d)
	_certo(not Acervo.tem("Tacho_que_nao_existe"), "o Acervo diz ter o que nao tem")


func teste_encaixes() -> void:
	var d := _json("criacao")
	d.merge(_json("defesas"))
	var m := Acervo.malhas()
	for peca: String in MOVEIS:
		var movel: String = MOVEIS[peca][0]
		var p := _ponto(d, peca, MOVEIS[peca][1])
		_certo(m.has(movel), "falta " + movel)
		if m.has(movel) and m.has(peca) and p.is_finite():
			_certo(m[peca].get_aabb().grow(0.05).intersects(Transform3D(Basis(), p) * m[movel].get_aabb()), movel + " solto no ar")


func teste_ressecados() -> void:
	for nome: String in INIMIGOS:
		var c := "res://arte/%s.glb" % nome
		_certo(ResourceLoader.exists(c), "falta " + c)
		if not ResourceLoader.exists(c):
			continue
		var m := Materiais.malhas(c)
		for ciclo: String in INIMIGOS[nome]:
			_ciclo(m, ciclo, INIMIGOS[nome][ciclo], 4000 if nome == "grandao" else 1500)
		if nome == "grandao":
			for e in ESTACOES:
				_certo(m.has("Grandao_chapeu_" + e), "falta o chapeu de " + e)
		if nome == "poeira" and m.has("voar_0"):
			_certo(m["voar_0"].get_aabb().get_center().y > 0.9, "o Poeira nao voa")


## O chapeu fica na cabeca em todas as poses: perto da malha, e no alto dela enquanto ele esta em pe.
func teste_chapeu() -> void:
	var d := _json("grandao")
	var m := Materiais.malhas("res://arte/grandao.glb") if ResourceLoader.exists("res://arte/grandao.glb") else {}
	for ciclo: String in INIMIGOS.grandao:
		for i: int in INIMIGOS.grandao[ciclo]:
			var n := "%s_%d" % [ciclo, i]
			var p := _ponto(d, n, "cabeca")
			var g: Array = (d.get(n, {}) as Dictionary).get("giro", [])
			_certo(g.size() == 4 and absf(Quaternion(g[0], g[1], g[2], g[3]).length() - 1.0) < 0.01, n + ": giro")
			if m.has(n):
				_certo((m[n] as Mesh).get_aabb().grow(0.1).has_point(p), n + ": chapeu fora do corpo")
	var carga := _json("poeira")
	for i in 6:
		_certo(_ponto(carga, "levar_%d" % i, "carga").y > 0.3, "carga no chao")
