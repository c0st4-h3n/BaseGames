class_name Calendario
extends RefCounted
## Semana, estacao, ano, festa e feira, tudo a partir do numero do dia. O dia 1 e segunda, primeiro da primavera do ano 1.

const SEMANA := 7
const ESTACAO := 14                             ## dias em cada estacao
const ANO := 56


## 0 = segunda, 6 = domingo.
static func dia_da_semana(dia: int) -> int:
	return posmod(dia - 1, SEMANA)


## 0 = primavera, 1 = verao, 2 = outono, 3 = inverno.
static func estacao(dia: int) -> int:
	return posmod(dia - 1, ANO) / ESTACAO


## De 1 a 14.
static func dia_da_estacao(dia: int) -> int:
	return posmod(dia - 1, ESTACAO) + 1


static func ano(dia: int) -> int:
	return maxi(0, dia - 1) / ANO + 1


## A linha de calendario.json da festa de hoje, ou vazio.
static func festa(dia: int) -> Dictionary:
	for f: Dictionary in Ajustes.calendario().festas:
		if int(f.estacao) == estacao(dia) and int(f.dia) == dia_da_estacao(dia):
			return f
	return {}


## Sabado tem feira.
static func feira(dia: int) -> bool:
	return dia_da_semana(dia) == 5
