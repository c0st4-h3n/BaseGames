extends RefCounted
## As situacoes dos vizinhos para as fotos: `vizinhos=nome` no `foto.gd`. Cada uma comeca de uma partida nova.

const TODOS := ["capivara", "tatu", "angola", "tamandua", "quati", "arara", "tucano", "sapo", "preguica", "onca", "jabuti", "lobo"]


static func cena(jogo: Node3D, nome: String, a: Dictionary) -> void:
	match nome:
		"poses": _poses(jogo, a)


## Um vizinho em varias poses lado a lado: vizinhos=poses quem=capivara clipe=andar
static func _poses(jogo: Node3D, a: Dictionary) -> void:
	jogo.set_process(false)
	jogo.heroi.hide()
	var clipes: PackedStringArray = a.get("clipe", "andar").split(",")
	var quantas := int(a.get("quantas", "8"))
	var quem: PackedStringArray = a.get("quem", "capivara").split(",")
	var z := 0.0
	for q in quem:
		for c in clipes:
			for i in quantas:
				var v := Vizinho.new()
				jogo.add_child(v)
				v.montar(q)
				v.levar(Vector2((i - quantas * 0.5 + 0.5) * float(a.get("vao", "1.25")), z + float(a.get("z", "0"))), deg_to_rad(float(a.get("giro", "0"))))
				v._nome = &"" 
				v._de = []
				v._por(StringName(c), int(a.get("pula", "1")) * i)
				v._passagem = 0
				v._vestir_pose()
				v._posicionar()
			z += float(a.get("fila", "1.7"))
	jogo.ambiente.assistir(Vector2(0, z * 0.5 - 0.6 + float(a.get("z", "0"))), float(a.get("largura", "11")), -1.0)
