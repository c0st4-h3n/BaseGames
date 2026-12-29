class_name Materiais
extends RefCounted
## Os materiais do jogo inteiro: massa fresca, massa seca, e o chao vivo e o seco, que sabem fazer a onda da terra que revive.

static var _guardados := {}
static var noite := 0.0                         ## o ultimo `acender`: quem nao brilha tambem escurece (Silhueta)


static func fresca() -> ShaderMaterial:
	return _pegar("fresca", "res://arte/massa_normal.png", 0.0, 0.8, 1.6)


## A massa do que a silhueta nunca pode cobrir: a propria pessoa, bicho, Ressecado, balao, seta. Deixa uma marca na tela onde aparece.
static func marcada() -> ShaderMaterial:
	return _pegar("marcada", "res://arte/massa_normal.png", 0.0, 0.8, 1.6, "massa_marcada")


static func seca_marcada() -> ShaderMaterial:
	return _pegar("seca_marcada", "res://arte/massa_seca_normal.png", 1.0, 1.0, 2.4, "massa_marcada")


static func seca() -> ShaderMaterial:
	return _pegar("seca", "res://arte/massa_seca_normal.png", 1.0, 1.0, 2.4)


static func chao_vivo() -> ShaderMaterial:
	return _pegar("chao_vivo", "res://arte/massa_normal.png", 0.0, 0.8, 1.0, "chao")


static func chao_seco() -> ShaderMaterial:
	return _pegar("chao_seco", "res://arte/massa_seca_normal.png", 1.0, 1.0, 1.0, "chao")


static func _pegar(nome: String, relevo: String, seco: float, forca: float, brilho: float, feitio := "massa") -> ShaderMaterial:
	if not _guardados.has(nome):
		var m := ShaderMaterial.new()
		m.shader = load("res://visual/%s.gdshader" % feitio)
		m.set_shader_parameter(&"relevo", load(relevo))
		m.set_shader_parameter(&"seca", seco)
		m.set_shader_parameter(&"forca_relevo", forca)
		if feitio != "chao":
			m.set_shader_parameter(&"brilho", brilho)
		if seco > 0.0:
			m.set_shader_parameter(&"fendas", load("res://arte/massa_seca_mascara.png"))
		_guardados[nome] = m
	return _guardados[nome]


## Janela e lampiao so acendem a noite.
static func acender(quanto: float) -> void:
	noite = quanto
	for m in [fresca(), marcada()]:
		m.set_shader_parameter(&"brilho", lerpf(0.25, 3.2, quanto))
	for m in [seca(), seca_marcada()]:
		m.set_shader_parameter(&"brilho", lerpf(1.2, 4.0, quanto))


## Acha todas as malhas de um .glb, pelo nome do no.
static func malhas(caminho: String) -> Dictionary[String, Mesh]:
	var saida: Dictionary[String, Mesh] = {}
	var cena: Node = (load(caminho) as PackedScene).instantiate()
	for n: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		saida[String(n.name)] = n.mesh
	cena.free()
	return saida
