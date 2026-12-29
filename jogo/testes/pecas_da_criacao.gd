extends "res://testes/base.gd"
## As pecas da criacao, das maquinas novas, das defesas e dos Ressecados novos: tudo existe e nenhuma pose falta.

const BICHOS := {"Galinha": 800, "Ovelha": 1200, "Vaquinha": 1500}
const MOVEIS := {"Tacho": ["Tacho_colher", "colher"], "Queijeira": ["Queijeira_prensa", "prensa"], "Tear": ["Tear_pente", "pente"], "Esguicho": ["Esguicho_topo", "topo"]}
const RACHADAS: Array[String] = ["Tacho_rachado", "Queijeira_rachada", "Tear_rachado", "Galinheiro_rachado", "Curral_rachado", "Ovelheiro_rachado"]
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


func teste_bichos() -> void:
	var m := Acervo.malhas()
	for b: String in BICHOS:
		_ciclo(m, b, 8, BICHOS[b])
		_ciclo(m, b + "_feliz", 4, BICHOS[b])
		_ciclo(m, b + "_anda", 4, BICHOS[b])
		if m.has(b + "_feliz_1") and m.has(b + "_0"):
			_certo(m[b + "_feliz_1"].get_aabb().end.y > m[b + "_0"].get_aabb().end.y + 0.1, b + " feliz nao pula")


func teste_construcoes() -> void:
	var m := Acervo.malhas()
	for c: Dictionary in Ajustes.tabela("construcoes"):
		if not (c.id as String) in ["galinheiro", "curral", "ovelheiro", "tacho", "queijeira", "tear", "isca", "esguicho"]:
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
	for x: String in ["Galinheiro", "Curral", "Ovelheiro"]:
		var meia := 1.0 if x == "Galinheiro" else 1.5
		for q: String in ["anda", "come", "cocho", "dorme", "pronto", "fumaca"]:
			var p := _ponto(d, x, q)
			_certo(absf(p.x) < meia and absf(p.z) < meia, "%s.%s fora do lote" % [x, q])
		_certo(_ponto(d, x, "come").distance_to(_ponto(d, x, "cocho")) < 1.2, x + ": longe do cocho")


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
