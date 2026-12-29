extends RefCounted
## Cenas da silhueta para as fotos. Quem chama e foto.gd, com as chaves acabamento_* (junto com as lugar_*, se quiser uma vila montada).
## acabamento_atras=casa_capivara,0.3,0   atras desta obra, ou desta peca do mapa (Casa, Laboratorio, Caixote), tantos metros para o lado e para tras
## acabamento_em=x,y            ou neste ponto, em metros
## acabamento_gesto=andar,4     parado nesta pose
## acabamento_olha=1,0          virado para la
## acabamento_visual=5,tiara_onca,vestido,,galocha   cabelo, chapeu, tronco, pernas e pes
## acabamento_mao=Lanterna      na mao
## acabamento_sem=1             sem a silhueta, para comparar


static func cena(jogo: Node, a: Dictionary) -> void:
	var m: Mundo = jogo.mundo
	var heroi: Personagem = jogo.heroi
	for f: Array in Guia.PASSOS:
		jogo.guia.feitos[f[0]] = 9
	jogo.hud.visible = a.has("lugar_hud")
	var onde := Vector2.INF
	if a.has("acabamento_em"):
		var p: PackedStringArray = a.acabamento_em.split(",")
		onde = Vector2(float(p[0]), float(p[1]))
	if a.has("acabamento_atras"):
		var p: PackedStringArray = a.acabamento_atras.split(",")
		onde = atras(jogo, p[0]) + Vector2(float(p[1]) if p.size() > 1 else 0.0, -float(p[2]) if p.size() > 2 else 0.0)
	if onde != Vector2.INF:
		heroi.levar(onde)
		jogo.ambiente.limite = Rect2(-40, -40, 80, 80)
		jogo.ambiente.seguir(heroi.position, -1.0)
	if a.has("acabamento_visual"):
		var v: PackedStringArray = a.acabamento_visual.split(",")
		m.aparencia.cabelo = int(v[0])
		for k in range(1, v.size()):
			m.aparencia.veste[["cabeca", "tronco", "pernas", "pes"][k - 1]] = v[k]
		m.aparencia.mudou.emit()
	if a.has("acabamento_olha"):
		var p: PackedStringArray = a.acabamento_olha.split(",")
		heroi._giro = atan2(float(p[0]), float(p[1]))
		heroi._corpo.rotation.y = heroi._giro
	if a.has("acabamento_mao"):
		heroi.segurar(a.acabamento_mao)
	for i in 40:                                # esquenta o programa de video e deixa a silhueta chegar
		heroi._bateu(0)
	if a.has("acabamento_gesto"):
		var p: PackedStringArray = a.acabamento_gesto.split(",")
		heroi._corpo.tocar(StringName(p[0]))
		heroi._corpo.pose(float(p[1]))
		Compasso.set_process(false)
	if a.has("acabamento_sem"):
		heroi._silhueta.bateu(0.0)
		heroi._corpo.cobrir(null)
		Compasso.set_process(false)
	print("GPU escondido %.2f" % heroi.escondido())


## Logo atras do meio desta obra, ou desta peca do mapa.
static func atras(jogo: Node, qual: String) -> Vector2:
	for o: Dictionary in jogo.mundo.obras.todas(qual):
		return Obras.meio(o) - Vector2(0, o.lado.y * 0.5 + 0.35)
	return jogo.cenario.lugar(qual) - Vector2(0, (Mapa.BARRA.get(qual, Vector2.ONE) as Vector2).y + 0.35)
