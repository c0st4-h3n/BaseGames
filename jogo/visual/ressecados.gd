class_name Ressecados
extends Node3D
## Desenha o enxame. Cada pose e um modelo pronto, como no stop motion de verdade: nada de esqueleto.
## Um lote por pose, entao 18 ou 60 inimigos custam a mesma quantidade de chamadas de desenho.

const ANDAR := 6
const CAIR := 4

var em_passos := false                          ## a posicao tambem anda em 12 por segundo
var _lotes := [{}, {}]                          ## [farelo, torrao] -> {nome da pose: MultiMesh}
var _pose_n := 0


func montar(maximo: int) -> void:
	for t in 2:
		var malhas := Materiais.malhas("res://arte/%s.glb" % ["farelo", "torrao"][t])
		for nome in malhas:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = malhas[nome]
			mm.instance_count = maximo
			mm.visible_instance_count = 0
			# eles andam pelo mapa todo, entao a caixa do lote cobre a fazenda
			mm.custom_aabb = AABB(Vector3(-16, -0.5, -14), Vector3(36, 4, 30))
			var no := MultiMeshInstance3D.new()
			no.name = "%s_%s" % [["farelo", "torrao"][t], nome]
			no.multimesh = mm
			no.material_override = Materiais.seca()
			no.set_instance_shader_parameter(&"vivo", 1.0)
			add_child(no)
			_lotes[t][nome] = mm
	Compasso.bateu.connect(func(n: int) -> void: _pose_n = n)


## So le o enxame. `f` diz quanto do passo de regra ja passou, para o movimento sair liso.
func desenhar(enxame: Enxame, f: float) -> void:
	var usados := {}
	for i in enxame.pos.size():
		if enxame.estado[i] == Enxame.Estado.FORA:
			continue
		var mm: MultiMesh = _lotes[enxame.tipo[i]][pose_de(enxame, i)]
		var p := enxame.antes[i].lerp(enxame.pos[i], f)
		if em_passos:
			p = enxame.pos[i].snapped(Vector2(0.09, 0.09))
		# tamanho um pouquinho diferente, para nao parecer copia
		var e := 0.93 + 0.14 * fposmod(i * 0.618, 1.0)
		var k: int = usados.get(mm, 0)
		mm.set_instance_transform(k, Transform3D(Basis(Vector3.UP, enxame.giro[i]).scaled(Vector3(e, e, e)), Vector3(p.x, 0, p.y)))
		usados[mm] = k + 1
	for t in 2:
		for nome: String in _lotes[t]:
			var mm: MultiMesh = _lotes[t][nome]
			mm.visible_instance_count = usados.get(mm, 0)


func pose_de(enxame: Enxame, i: int) -> String:
	var t := enxame.tipo[i]
	var n := _pose_n + i * 5                    # cada um comeca o passo num momento
	match enxame.estado[i]:
		Enxame.Estado.COMENDO:
			return "comer_%d" % (n / 3 % 2) if t == 0 else "bater_%d" % (n / 3 % 3)
		Enxame.Estado.CAINDO:
			return "cair_%d" % mini(int(enxame.tempo[i] * 6.0), CAIR - 1)
	return "andar_%d" % (n / (1 if t == 0 else 2) % ANDAR)
