class_name CriarRetrato
extends TextureRect
## O rosto da pessoa, do jeito que ela esta agora, para o caderno e para onde mais ela aparecer. Fotografa so quando a cara muda.
## Uso: var r := CriarRetrato.new(); r.montar(mundo, 120.0); onde.add_child(r)
## Com o nome de uma roupa no fim, a pessoa aparece com ela vestida, tenha ou nao: `r.montar(mundo, 120.0, "capa_guara")`.

var _vitrine := CriarVitrine.new()
var _mundo: Mundo
var _velho := true
var _prova := ""


func montar(de: Mundo, lado: float, prova := "") -> void:
	_mundo = de
	_prova = prova
	custom_minimum_size = Vector2(lado, lado)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_vitrine)
	_vitrine.montar(1)
	de.aparencia.mudou.connect(func() -> void:
		_velho = true
		_tirar())
	visibility_changed.connect(_tirar)
	tree_entered.connect(_tirar)


func _tirar() -> void:
	if _velho and is_visible_in_tree():
		_velho = false
		var ficha := Boneco.de(_mundo.aparencia)
		texture = _vitrine.tirar([ficha if _prova == "" else vestida(ficha, _mundo.ajustes, _prova)], "rosto" if _prova == "" else de_onde(_prova, _mundo.ajustes.roupa(_prova).parte))[0]


## A ficha com a roupa por cima. De vestido ou fantasia a peca de baixo nao aparece: na foto dela, troca por camiseta.
static func vestida(ficha: Dictionary, ajustes: Ajustes, id: String) -> Dictionary:
	var x := ficha.duplicate(true)
	var r := ajustes.roupa(id)
	x.veste[r.parte] = id
	if r.parte == "pernas" and ajustes.roupa(x.veste.tronco) != null and ajustes.roupa(x.veste.tronco).sem_pernas:
		x.veste.tronco = "camiseta"
	return x


## De onde se olha a roupa: do jeito da vaga, ou de costas para mochila, asa e capa.
static func de_onde(id: String, vaga: String) -> String:
	return (Boneco.dados().roupas.get(id, {}) as Dictionary).get("foto", vaga)
