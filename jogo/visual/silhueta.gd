class_name Silhueta
extends RefCounted
## A parte da pessoa que uma casa tampa aparece como um recorte de massa clara, com a beirada mais forte. So existe enquanto precisa:
## fora disso nao ha nenhum desenho a mais.
##
## Silhueta.new(cobrir)      `cobrir` e func(material: Material): poe este material por cima do corpo (null tira). Ver Boneco.cobrir
## bateu(escondido)          a cada pose: quanto do corpo esta escondido (Escondido.quanto), de 0 a 1
##
## O corpo tem que usar Materiais.marcada(), que diz onde a pessoa aparece. Balao e seta tambem usam, para o recorte passar por tras deles.

const ACENDE := 0.5                             ## escondeu metade do corpo: aparece
const APAGA := 0.3                              ## e so some quando quase todo ele ja voltou, para nao piscar na beirada
const POSES: Array[float] = [0.0, 0.4, 0.75, 1.0] ## entra e sai em poses, como tudo o que e massa
const ESQUENTA := 24                            ## poses desenhada sem cor, logo ao abrir: a Godot compila o programa de video aqui, e nao na primeira casa
const DIA := [Color(1.2, 1.01, 0.72, 0.76), Color(1.3, 1.17, 0.95, 1.0)] ## recheio e beirada. Passa de 1 porque a exposicao da cena baixa o branco
const NOITE := [Color(0.62, 0.66, 0.82, 0.5), Color(0.80, 0.83, 0.95, 0.9)]
const BEIRADA := 0.045                         ## metros

var _cobrir: Callable
var _recheio := ShaderMaterial.new()
var _beirada := ShaderMaterial.new()
var _pose := 0                                  ## em que pose de POSES esta
var _quer := false
var _esquenta := ESQUENTA


func _init(cobrir: Callable) -> void:
	_cobrir = cobrir
	for m: ShaderMaterial in [_recheio, _beirada]:
		m.shader = load("res://visual/silhueta.gdshader")
	_beirada.set_shader_parameter(&"grossura", BEIRADA)
	# a beirada vem depois do recheio inteiro: ele deixa a marca, e ela so sobra para fora. Os dois antes de tudo que e transparente
	_beirada.render_priority = -1
	_recheio.render_priority = -2
	_recheio.next_pass = _beirada
	_pintar(0.0)
	_cobrir.call(_recheio)


func acesa() -> bool:
	return _pose > 0


func bateu(escondido: float) -> void:
	_quer = escondido >= (APAGA if _quer else ACENDE)
	var antes := _pose
	_pose = clampi(_pose + (1 if _quer else -1), 0, POSES.size() - 1)
	if _esquenta > 0:
		_esquenta -= 1
		if _esquenta == 0 and _pose == 0:
			_cobrir.call(null)
	elif antes == 0 and _pose > 0:
		_cobrir.call(_recheio)
	elif antes > 0 and _pose == 0:
		_cobrir.call(null)
	if _pose > 0:                               # a noite cai com ela acesa: a cor acompanha
		_pintar(POSES[_pose])


func _pintar(quanto: float) -> void:
	for k in 2:
		var cor: Color = (DIA[k] as Color).lerp(NOITE[k], Materiais.noite)
		cor.a *= quanto
		([_recheio, _beirada][k] as ShaderMaterial).set_shader_parameter(&"cor", cor)
