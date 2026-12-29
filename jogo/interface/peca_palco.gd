class_name PecaPalco
extends TextureRect
## A peca da loja na roda de quem faz massinha, girando em stop motion. A mesma mesa do boneco (CriarPalco.por_mesa), em outro mundo a parte.
## So desenha quando troca de pose. O dedo gira; solta, e ela volta a rodar sozinha.
##
## ligar(sim) · mostrar(construcao) · girar(pontos) · soltar() · comemorar() · `janela`: onde a peca aparece, em pontos

const PASSO := TAU / 96.0                       ## uma volta a cada oito segundos
const LONGE := CriarPalco.LONGE
const RODA := CriarPalco.RODA                   ## altura de onde a peca pisa
const RAIO := 0.86                              ## o que cabe em cima da roda
const ALTO := 1.95
const LARGURA := 2.05                           ## metros que a janela mostra de lado a lado, no minimo
const ALTURA := 2.42                            ## e de cima a baixo
const MESA := 2.9                               ## metros: dali para a direita so ha tampo e parede, que se repetem ate o fim da tela
const DE_LADO := 0.24                           ## radianos: em pe se ve quase de frente
const DE_CIMA := 0.72                           ## o que e chato (caminho, tapete, esteira) se ve do alto
const ESPERA := 20                              ## poses parada depois que o dedo solta

var janela := Rect2(0, 0, 500, 400)
var _vp := SubViewport.new()
var _camera := Camera3D.new()
var _prato := Node3D.new()
var _peca := Node3D.new()
var _giro := 0.0
var _solto := 0.0                               ## quanto ainda gira do embalo do dedo
var _pego := false
var _parada := 0
var _amassa := 99
var _incl := DE_LADO
var _quer_incl := DE_LADO


func montar() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_SCALE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	VilaPecas.cheio(self)
	_vp.own_world_3d = true
	_vp.size = Vector2i(2, 2)
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vp.positional_shadow_atlas_size = 0
	add_child(_vp)
	texture = _vp.get_texture()
	CriarPalco.por_mesa(_vp, _prato, _camera)
	(_camera.attributes as CameraAttributesPractical).dof_blur_far_distance = LONGE + 1.7 # a peca inteira nitida; so a parede do fundo borra
	_prato.add_child(_peca)
	_peca.position.y = RODA
	var m := ShaderMaterial.new()
	m.shader = load("res://interface/peca_palco.gdshader")
	material = m
	resized.connect(_medir)


func ligar(sim: bool) -> void:
	if sim == ligado():
		return
	if sim:
		Compasso.bateu.connect(_bateu)
	else:
		Compasso.bateu.disconnect(_bateu)
	_medir()


func ligado() -> bool:
	return Compasso.bateu.is_connected(_bateu)


## Poe a peca na roda, inteira, do tamanho que cabe.
func mostrar(c: Construcao) -> void:
	for f in _peca.get_children():
		_peca.remove_child(f)
		f.queue_free()
	var partes := PecaInteira.partes(c.id, 0, c.lado) + PecaInteira.bicho(c)
	if c.id == "virote":
		partes = [["Virote_pedra", Transform3D.IDENTITY]]
	var caixa := AABB()
	for x: Array in partes:
		var malha := Acervo.malha(x[0])
		var no := MeshInstance3D.new()
		no.mesh = malha
		no.transform = x[1]
		no.material_override = Materiais.fresca()
		no.set_instance_shader_parameter(&"tom", PecaInteira.cor(c.id))
		_peca.add_child(no)
		var dela: AABB = (x[1] as Transform3D) * malha.get_aabb()
		caixa = dela if caixa.size == Vector3.ZERO else caixa.merge(dela)
	var raio := maxf(Vector2(caixa.size.x, caixa.size.z).length() * 0.5, 0.05)
	var k := minf(RAIO / raio, ALTO / maxf(caixa.size.y, 0.05))
	for no: Node3D in _peca.get_children():
		no.transform = Transform3D(Basis.from_scale(Vector3.ONE * k), -k * Vector3(caixa.get_center().x, caixa.position.y, caixa.get_center().z)) * no.transform
	_quer_incl = lerpf(DE_CIMA, DE_LADO, clampf((caixa.size.y / (raio * 2.0) - 0.12) / 0.4, 0.0, 1.0))
	_giro = -0.42                               # chega de tres quartos, como na foto do cartao
	_solto = 0.0
	_parada = ESPERA / 2
	_amassa = 0
	_desenhar()


# ------------------------------------------------------------------ a roda
func girar(pontos: float) -> void:
	_pego = true
	_giro += pontos * CriarPalco.DEDO
	_solto = lerpf(_solto, pontos * CriarPalco.DEDO * 3.0, 0.4)


func soltar() -> void:
	_pego = false
	_parada = ESPERA


func comemorar() -> void:
	_amassa = 0
	_solto = PASSO * 7.0
	_parada = ESPERA


func angulo() -> float:
	return _prato.rotation.y


func _bateu(_n: int) -> void:
	if not is_visible_in_tree():
		return
	if not _pego:
		_giro += _solto
		_solto = 0.0 if absf(_solto) < PASSO * 0.5 else _solto * 0.82
		if _parada > 0:
			_parada -= 1
		elif _solto == 0.0:
			_giro += PASSO
	_amassa += 1
	_desenhar()


func _desenhar() -> void:
	_prato.rotation.y = snappedf(_giro, PASSO)
	var a: Vector2 = CriarPalco.AMASSA[_amassa - 1] if _amassa > 0 and _amassa <= CriarPalco.AMASSA.size() else Vector2.ONE
	_peca.scale = Vector3(a.x, a.y, a.x)
	if ligado():
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


# ------------------------------------------------------------------ a camera
func _medir() -> void:
	if not ligado() or not is_inside_tree():
		_vp.size = Vector2i(2, 2)
		_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	var raiz := get_tree().root
	var meu := _quadro()
	_vp.size = Vector2i((meu * raiz.get_stretch_transform().get_scale()).round()).max(Vector2i(2, 2))
	_vp.msaa_3d = Viewport.MSAA_4X              # um terco da tela, 12 vezes por segundo e sem o mundo atras: da para caprichar
	(material as ShaderMaterial).set_shader_parameter(&"ate", meu.x / maxf(size.x, 1.0))
	olhar()


func _por_ponto() -> float:
	return maxf(LARGURA / maxf(janela.size.x, 1.0), ALTURA / maxf(janela.size.y, 1.0))


## O pedaco da esquerda que se desenha de verdade.
func _quadro() -> Vector2:
	return Vector2(clampf(janela.get_center().x + MESA / _por_ponto(), 2.0, size.x), size.y)


## A janela mudou de lugar ou de tamanho.
func olhar(onde := janela) -> void:
	if onde != janela:
		janela = onde
		_medir()                                # chama de volta, ja na janela nova
		return
	_incl = _quer_incl
	_por_camera()
	_desenhar()


func _process(delta: float) -> void:
	if not ligado() or is_equal_approx(_incl, _quer_incl):
		return
	_incl = _quer_incl if absf(_incl - _quer_incl) < 0.004 else lerpf(_incl, _quer_incl, 1.0 - exp(-7.0 * delta))
	_por_camera()
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


## A roda inteira e a peca mais alta cabem na janela, e o meio delas fica no meio dela.
func _por_camera() -> void:
	var meu := _quadro()
	if size.y <= 0.0 or janela.size.x <= 0.0 or janela.size.y <= 0.0:
		return
	var por_ponto := _por_ponto()
	_camera.fov = rad_to_deg(2.0 * atan(por_ponto * size.y * 0.5 / LONGE))
	var falta := (janela.get_center() - meu * 0.5) * por_ponto
	var giro := Basis(Vector3.RIGHT, -_incl)
	var alvo := Vector3(0, RODA + ALTO * 0.46, 0) - giro * Vector3(falta.x, -falta.y, 0)
	_camera.transform = Transform3D(giro, alvo + giro * Vector3(0, 0, LONGE))
