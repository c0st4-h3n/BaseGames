class_name Opcoes
extends RefCounted
## O que a pessoa escolheu nos ajustes. Fica fora da partida: recomecar a fazenda nao apaga.

const CAMINHO := "user://opcoes.cfg"

## chave, nome, rotulos, valores, qual vale no comeco, linha do painel
const LISTA := [
	[&"som", "Sons", ["Ligados", "Mudos"], [true, false], 0, 0],
	[&"musica", "Música", ["Ligada", "Muda"], [true, false], 0, 0],
	[&"grafico", "Gráficos", ["Bonito", "Leve", "Mais leve"], [0, 1, 2], 0, 1],
	[&"tremor", "Tremor", ["Ligado", "Desligado"], [true, false], 0, 1],
	[&"passos", "Andar", ["Liso", "Em passos"], [false, true], 0, 2],
	[&"poses", "Poses por segundo", ["8", "12", "15"], [8.0, 12.0, 15.0], 1, 2],
	[&"joystick", "Joystick", ["Parado", "Onde eu tocar"], [true, false], 0, 3],
	[&"joystick_tamanho", "Tamanho dele", ["Normal", "Grande"], [1.0, 1.25], 0, 3],
]

var valores: Dictionary[StringName, Variant] = {}
var escolheu_grafico := false                   ## a pessoa mexeu: o jogo nao muda mais sozinho


func _init() -> void:
	var c := ConfigFile.new()
	c.load(CAMINHO)
	escolheu_grafico = c.has_section_key("ajustes", "grafico")
	for o: Array in LISTA:
		var padrao: Variant = o[3][o[4]] if o[0] != &"grafico" else c.get_value("medido", "grafico", 0)
		var v: Variant = c.get_value("ajustes", String(o[0]), padrao)
		valores[o[0]] = v if v in o[3] else o[3][o[4]]


func mudar(chave: StringName, valor: Variant) -> void:
	valores[chave] = valor
	if chave == &"grafico":
		escolheu_grafico = true
	_gravar()


## O jogo baixou o grafico sozinho. Lembra disso, mas nao conta como escolha da pessoa.
func aliviar(nivel: int) -> void:
	valores.grafico = nivel
	_gravar()


func _gravar() -> void:
	var c := ConfigFile.new()
	for k in valores:
		c.set_value("medido" if k == &"grafico" and not escolheu_grafico else "ajustes", String(k), valores[k])
	c.save(CAMINHO)
