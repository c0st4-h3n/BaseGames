extends "res://testes/base.gd"
## O personagem em pecas: toda opcao monta, toda roupa veste em todo corpo, os gestos existem e trocar nao vaza.

const CAMPOS := {corpo = "", pele = "", olhos = "Olhos", marca = "Marca", cabelo = "Cabelo", cor_cabelo = ""}


func _boneco() -> Boneco:
	var b := Boneco.new()
	add_child(b)
	b.montar()
	return b


func _malha(b: Boneco, vaga: String) -> String:
	var m: MeshInstance3D = b._vagas[vaga]
	if not m.visible:
		return ""
	for n in Boneco.pecas():
		if Boneco.pecas()[n][0] == m.mesh:
			return n
	return "?"


func _tom(b: Boneco, vaga: String) -> Color:
	return (b._vagas[vaga] as MeshInstance3D).get_instance_shader_parameter(&"tom")


func teste_tabelas_batem() -> void:
	var t := Ajustes.aparencias()
	var j := Boneco.dados()
	_igual((j.roupas as Dictionary).size(), (t.roupas as Array).size(), "quantas roupas")
	for r: Dictionary in t.roupas:
		_certo(j.roupas.has(r.id) and j.roupas[r.id].parte == r.parte, "%s fora de arte/roupas.json, ou em outra parte" % r.id)
		_certo(Boneco.pecas().has("Roupa_" + r.id), "falta a malha Roupa_%s" % r.id)
		for e: String in j.roupas[r.id].esconde:
			_certo(e in Boneco.DO_CORPO, "%s esconde %s, que nao existe" % [r.id, e])
	for c: String in t.corpo:
		_certo(j.corpos.has(c), "falta o corpo %s" % c)
	for c: String in t.cabelo:
		_certo(Boneco.pecas().has("Cabelo_" + c) and Boneco.pecas().has("Cabelo_%s_chapeu" % c), "falta o cabelo %s" % c)
	for f in Boneco.FERRAMENTAS:
		_certo(Boneco.pecas().has(f), "falta a ferramenta %s" % f)


func teste_comeco_igual_ao_de_sempre() -> void:
	var b := _boneco()
	for par: Array in [["cabeca", "Roupa_chapeu_palha"], ["tronco", "Roupa_camiseta"], ["pernas", "Roupa_jardineira"], ["pes", "Roupa_botina"], ["extra", ""], ["Cabelo", "Cabelo_curto_chapeu"],
			["Marca", "Marca_bochecha"], ["Olhos", "Olhos_redondo"], ["Boca", "Boca_sorriso"], ["Corpo_tronco", ""], ["Corpo_pernas", ""], ["Corpo_pes", ""], ["Corpo_cabeca", "Corpo_cabeca"], ["Corpo_maos", "Corpo_maos"]]:
		_igual(_malha(b, par[0]), par[1], "conjunto do comeco, %s" % par[0])
	b.free()


func teste_toda_opcao_monta() -> void:
	var b := _boneco()
	var t := Ajustes.aparencias()
	for campo: String in CAMPOS:
		for i in (t[campo] as Array).size():
			b.vestir({campo: i, "veste": {"cabeca": ""}})
			_igual(b.aparencia[campo], i, "%s %d" % [campo, i])
			var vaga: String = CAMPOS[campo]
			if vaga != "" and t[campo][i] != "nada":
				_igual(_malha(b, vaga), "%s_%s" % [vaga, t[campo][i]], "%s %d" % [campo, i])
	_igual(_malha(b, "Marca"), "Marca_bochecha", "marca volta ao comeco quando nao vem")
	for i in (t.pele as Array).size():
		b.vestir({pele = i, cor_cabelo = 7 - i, marca = 3})
		_igual(_tom(b, "Corpo_cabeca"), Color(t.pele[i] as String), "cor da pele %d" % i)
		_igual(_tom(b, "Marca"), Color(t.cor_cabelo[7 - i] as String), "a barba segue o cabelo %d" % i)
		_igual(_tom(b, "Olhos"), Color(t.cor_cabelo[7 - i] as String), "a sobrancelha segue o cabelo %d" % i)
	b.free()


func teste_toda_roupa_em_todo_corpo() -> void:
	var b := _boneco()
	var t := Ajustes.aparencias()
	for corpo in (t.corpo as Array).size():
		for r: Dictionary in t.roupas:
			b.vestir({"corpo": corpo, "veste": {r.parte: r.id}, "cores": {r.id: 3}})
			_igual(_malha(b, r.parte), "Roupa_" + r.id, "%s no corpo %s" % [r.id, t.corpo[corpo]])
			_igual(_tom(b, r.parte), Color(t.cores[3] as String), "cor de %s" % r.id)
			for e: String in Boneco.dados().roupas[r.id].esconde:
				_igual(_malha(b, e), "", "%s esconde %s" % [r.id, e])
			_igual(_malha(b, "Cabelo").ends_with("_chapeu"), true if r.parte != "cabeca" else r.get("cobre_cabelo", false), "cabelo com %s" % r.id)
			_igual(_malha(b, "pernas") == "", r.get("sem_pernas", false), "peca de baixo com %s" % r.id)
	b.vestir({veste = {cabeca = "", tronco = "", pernas = "", pes = "", extra = ""}})
	for c in Boneco.DO_CORPO:
		_igual(_malha(b, c), c, "sem roupa, o corpo inteiro aparece")
	b.vestir({veste = {tronco = "roupa_que_nao_existe"}})
	_igual(_malha(b, "tronco"), "", "roupa desconhecida nao veste")
	_igual(_malha(b, "Corpo_tronco"), "Corpo_tronco", "e nao esconde o corpo")
	b.free()


func teste_gestos() -> void:
	var b := _boneco()
	var quero := {parado = 24, andar = 8, cavar = 6, plantar = 5, regar = 6, colher = 6, comemorar = 10}
	for n: String in ["acenar", "conversar", "presente", "entregar", "trabalhar", "comer", "dancar", "sentar", "assustar", "carinho", "consertar", "lanterna"]:
		quero[n] = int(Boneco.dados().animacoes.get(n, {poses = 0}).poses)
	for n: String in quero:
		_certo(b.tem(n) and b.poses(n) == quero[n] and quero[n] >= 5, "gesto %s com %d poses, esperava %d" % [n, b.poses(n) if b.tem(n) else 0, quero[n]])
		if not b.tem(n):
			continue
		b.tocar(n)
		var voltas := 1
		while b.avancar() and voltas < 60:
			voltas += 1
		_igual(voltas, 60 if b.em_laco() else quero[n], "%s: %s" % [n, "laco nao acaba" if b.em_laco() else "toca uma vez"])
	b.tocar(&"gesto_que_nao_existe")
	_igual(b.tocando(), &"parado", "gesto desconhecido vira parado")
	b.free()


## A escala do corpo entra depois de cada pose, sem somar, e o gesto que acaba nao deixa resto no seguinte.
func teste_corpo_nao_acumula() -> void:
	var b := _boneco()
	var e: Skeleton3D = b._esqueleto
	for corpo in 4:
		b.vestir({corpo = corpo})
		b.tocar(&"andar")
		var antes: Array[Transform3D] = []
		for i in e.get_bone_count():
			antes.append(e.get_bone_global_pose(i))
		for i in 80:
			b.pose(i % 8)
		b.tocar(&"comemorar")
		b.pose(2)
		b.tocar(&"andar")
		for i in e.get_bone_count():
			_certo(antes[i].is_equal_approx(e.get_bone_global_pose(i)), "corpo %d, osso %s mudou sozinho" % [corpo, e.get_bone_name(i)])
	b.vestir({corpo = 1})
	b.tocar(&"parado")
	var baixo := e.get_bone_global_pose(e.find_bone("cabeca")).origin.y
	b.vestir({corpo = 2})
	_certo(e.get_bone_global_pose(e.find_bone("cabeca")).origin.y > baixo * 1.2, "comprido nao e mais alto que baixinho")
	b.free()


## Saia e vestido trocam de peca para sentar e agachar, e voltam sozinhos.
func teste_saia_sentada() -> void:
	var b := _boneco()
	b.vestir({"veste": {"pernas": "saia"}, "cores": {"saia": 2}})
	for par: Array in [["andar", "Roupa_saia"], ["sentar", "Roupa_saia_sentada"], ["cavar", "Roupa_saia"], ["plantar", "Roupa_saia_sentada"], ["parado", "Roupa_saia"]]:
		b.tocar(StringName(par[0]))
		_igual(_malha(b, "pernas"), par[1], "saia em %s" % par[0])
	b.tocar(&"sentar")
	b.vestir({"veste": {"tronco": "vestido"}})
	_igual(_malha(b, "tronco"), "Roupa_vestido_sentada", "vestir ja sentado")
	b.vestir({})
	_igual(_malha(b, "pernas"), "Roupa_jardineira", "calca nao tem peca de sentar")
	b.free()


func teste_na_mao_e_rosto() -> void:
	var b := _boneco()
	for f in Boneco.FERRAMENTAS:
		b.na_mao(f)
		_igual(_malha(b, "Mao"), f, "na mao")
	b.na_mao("")
	_igual(_malha(b, "Mao"), "", "mao vazia")
	b.rosto(true, true)
	_igual(_malha(b, "Olhos") + _malha(b, "Boca"), "Olhos_fechadosBoca_aberta", "rosto")
	b.vestir({olhos = 3})
	_igual(_malha(b, "Olhos"), "Olhos_fechados", "trocar de roupa nao abre o olho")
	b.rosto()
	_igual(_malha(b, "Olhos") + _malha(b, "Boca"), "Olhos_estrelaBoca_sorriso", "rosto volta")
	b.free()


func teste_trocar_200_vezes_nao_vaza() -> void:
	var b := _boneco()
	var t := Ajustes.aparencias()
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 11
	var trocar := func() -> void:
		var a := {veste = {}, cores = {}}
		for campo: String in CAMPOS:
			a[campo] = sorte.randi() % (t[campo] as Array).size()
		for p in Boneco.PARTES:
			var r: Dictionary = t.roupas[sorte.randi() % (t.roupas as Array).size()]
			a.veste[r.parte] = r.id
			a.cores[r.id] = sorte.randi() % 10
		b.vestir(a)
		b.tocar(StringName(["andar", "cavar", "dancar"][sorte.randi() % 3]))
	for i in 20:
		trocar.call()
	await get_tree().process_frame
	var nos := Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	var coisas := Performance.get_monitor(Performance.OBJECT_COUNT)
	var recursos := Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)
	for i in 200:
		trocar.call()
	await get_tree().process_frame
	_igual(Performance.get_monitor(Performance.OBJECT_NODE_COUNT), nos, "nos")
	_certo(Performance.get_monitor(Performance.OBJECT_COUNT) <= coisas + 4, "objetos: %d viraram %d" % [coisas, Performance.get_monitor(Performance.OBJECT_COUNT)])
	_igual(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT), recursos, "recursos")
	b.free()
	_certo(Boneco.pecas().size() > 60, "as malhas continuam guardadas")
