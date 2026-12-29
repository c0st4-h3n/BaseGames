extends RefCounted
## Monta as cenas do lugar vivo para as fotos e para medir o peso. Quem chama e foto.gd, com as chaves lugar_*.
## lugar_vila=1        12 casas, mesa, banca e 200 obras nas 9 terras vivas
## lugar_vivas=sul,leste   estas terras ja vivas
## lugar_estacao=2     0 a 3
## lugar_noite=1       luz da noite
## lugar_em=x,y        a camera do jogo olhando para este ponto, em metros
## lugar_peso=1        conta desenhos e triangulos, e diz quem pesa


## Vila cheia: as casas em volta da praca, a criacao, as maquinas e um pouco de cada enfeite.
static func vila(m: Mundo, quantas := 200) -> int:
	for id in Terras.new().todas():
		m.terras.vivas[id] = true
	for id in m.economia.pecas:
		m.economia.pecas[id] = 99
	for p in m.ajustes.pesquisas:
		m.economia.sabe[p.id] = true
	var fila: Array[String] = []
	for c in m.ajustes.construcoes:
		if c.tipo == "vila":
			fila.append(c.id)
	fila.append_array(["moinho", "forno", "tacho", "queijeira", "tear", "galinheiro", "curral", "ovelheiro", "galinheiro", "irrigador", "besta", "isca", "esguicho", "fonte", "laguinho"])
	var enfeites := m.ajustes.construcoes.filter(func(c: Construcao) -> bool: return c.tipo in ["enfeite", "chao"] and c.lado > 0)
	var k := 0
	while fila.size() < quantas + 14:
		var c: Construcao = enfeites[k % enfeites.size()]
		for vez in (4 if c.riscar or c.id.begins_with("cerca") or c.id.begins_with("cerquinha") else 1):
			fila.append(c.id)
		k += 1
	# do meio da fazenda para fora, em espiral de quadrados
	var lugares: Array[Vector2i] = []
	for y in range(Grade.ORIGEM.y, Grade.FIM.y):
		for x in range(Grade.ORIGEM.x, Grade.FIM.x):
			lugares.append(Vector2i(x, y))
	lugares.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return (a - Vector2i(14, 15)).length_squared() < (b - Vector2i(14, 15)).length_squared())
	var feitas := 0
	for id in fila:
		for q in lugares:
			if (q.x + q.y) % 3 == 0 and not id.begins_with("ca"):
				continue
			if m.impede(id, q) == "":
				m.construir(id, q, (q.x + q.y) % 4)
				feitas += 1
				break
	return feitas


## Quem esta na vista da camera, com quantos triangulos. Conta do jeito que o motor desenha: um lote aparece inteiro.
static func pesar(raiz: Node, camera: Camera3D) -> Array:
	var planos := camera.get_frustum()
	var lista := []
	for no: GeometryInstance3D in raiz.find_children("*", "GeometryInstance3D", true, false):
		if not no.is_visible_in_tree():
			continue
		var malha: Mesh = null
		var n := 1
		if no is MultiMeshInstance3D and no.multimesh:
			malha = no.multimesh.mesh
			n = no.multimesh.visible_instance_count if no.multimesh.visible_instance_count >= 0 else no.multimesh.instance_count
		elif no is MeshInstance3D:
			malha = no.mesh
		if malha == null or n == 0:
			continue
		var caixa := no.global_transform * no.get_aabb()
		if planos.any(func(p: Plane) -> bool: return p.distance_to(caixa.get_support(-p.normal)) > 0.0):
			continue
		var t := 0
		for s in malha.get_surface_count():
			t += (malha.surface_get_array_index_len(s) if malha is ArrayMesh else malha.surface_get_arrays(s)[Mesh.ARRAY_INDEX].size()) / 3
		lista.append([t * n, n, t, str(no.get_parent().name) + "/" + str(no.name), no.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF])
	lista.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	return lista


static func contar(vp: Viewport) -> String:
	var r := []
	for t: int in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS]:
		r.append("%d/%d" % [RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), t, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
			RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), t, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)])
	return "vista %s | sombra %s | tela %s" % r
