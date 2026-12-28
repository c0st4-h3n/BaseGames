class_name Relogio
extends RefCounted
## Conta o tempo em passos fixos de um decimo de segundo. Nao sabe nada de planta nem de tela.

const PASSOS_POR_SEGUNDO := 10

var dia := 1
var passos := 0                                 ## desde que o dia comecou
var duracao_dia := 2400
var duracao_noite := 600
var _resto := 0.0


func _init(ajustes: Ajustes) -> void:
	duracao_dia = roundi(ajustes.dia * PASSOS_POR_SEGUNDO)
	duracao_noite = roundi(ajustes.noite * PASSOS_POR_SEGUNDO)


## Quantos passos fixos cabem neste quadro. Um engasgo longo vale no maximo meio segundo.
func medir(delta: float) -> int:
	_resto += minf(delta, 0.5) * PASSOS_POR_SEGUNDO
	var n := int(_resto)
	_resto -= n
	return n


## Quanto do proximo passo ja passou, de 0 a 1: a tela usa para suavizar.
func resto() -> float:
	return _resto


## Anda um passo. Verdadeiro quando a noite acabou.
func passo() -> bool:
	passos += 1
	return passos >= duracao_dia + duracao_noite


func virar() -> void:
	dia += 1
	passos = 0
	_resto = 0.0


## Quanto do dia inteiro ja passou, de 0 a 1.
func parte() -> float:
	return float(passos) / (duracao_dia + duracao_noite)


## Quanto a luz ja e de noite, de 0 a 1. Escurece no ultimo sexto do dia.
func escuro() -> float:
	return smoothstep(duracao_dia * 0.84, duracao_dia * 1.04, float(passos))


## Segundos ate o dia virar sozinho.
func falta() -> float:
	return float(duracao_dia + duracao_noite - passos) / PASSOS_POR_SEGUNDO


func e_noite() -> bool:
	return passos >= duracao_dia
