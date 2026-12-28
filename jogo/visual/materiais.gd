class_name Materiais
extends RefCounted
## Dois materiais para o jogo inteiro: massa fresca e massa seca.

static var _guardados := {}


static func fresca() -> ShaderMaterial:
	return _pegar("fresca", "res://arte/massa_normal.png", 0.0, 0.8, 1.6)


static func seca() -> ShaderMaterial:
	var m := _pegar("seca", "res://arte/massa_seca_normal.png", 1.0, 1.0, 2.4)
	m.set_shader_parameter(&"fendas", load("res://arte/massa_seca_mascara.png"))
	return m


static func _pegar(nome: String, relevo: String, seco: float, forca: float, brilho: float) -> ShaderMaterial:
	if not _guardados.has(nome):
		var m := ShaderMaterial.new()
		m.shader = load("res://visual/massa.gdshader")
		m.set_shader_parameter(&"relevo", load(relevo))
		m.set_shader_parameter(&"seca", seco)
		m.set_shader_parameter(&"forca_relevo", forca)
		m.set_shader_parameter(&"brilho", brilho)
		_guardados[nome] = m
	return _guardados[nome]


## Janela e lampiao so acendem a noite.
static func acender(quanto: float) -> void:
	fresca().set_shader_parameter(&"brilho", lerpf(0.25, 3.2, quanto))
	seca().set_shader_parameter(&"brilho", lerpf(1.2, 4.0, quanto))


## Acha todas as malhas de um .glb, pelo nome do no.
static func malhas(caminho: String) -> Dictionary[String, Mesh]:
	var saida: Dictionary[String, Mesh] = {}
	var cena: Node = (load(caminho) as PackedScene).instantiate()
	for n: MeshInstance3D in cena.find_children("*", "MeshInstance3D", true, false):
		saida[String(n.name)] = n.mesh
	cena.free()
	return saida
