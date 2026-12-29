class_name Calendario
extends RefCounted
## Que dia e hoje: semana, estacao, ano, festa e feira. So contas, sem guardar nada. O dia 1 e uma segunda de primavera.

enum { PRIMAVERA, VERAO, OUTONO, INVERNO }

const SEMANA := 7
const ESTACAO := 14                             ## dias
const ANO := 56
const SABADO := 5                               ## 0 = segunda


static func dia_da_semana(dia: int) -> int:
	return posmod(dia - 1, SEMANA)


static func estacao(dia: int) -> int:
	return posmod(dia - 1, ANO) / ESTACAO


## De 1 a 14.
static func dia_da_estacao(dia: int) -> int:
	return posmod(dia - 1, ESTACAO) + 1


static func ano(dia: int) -> int:
	return maxi(dia - 1, 0) / ANO + 1


## A linha de calendario.json da festa deste dia, ou vazio. Nao mudar o que volta.
static func festa(dia: int) -> Dictionary:
	for f: Dictionary in Ajustes.calendario().festas:
		if int(f.estacao) == estacao(dia) and int(f.dia) == dia_da_estacao(dia):
			return f
	return {}


static func feira(dia: int) -> bool:
	return dia_da_semana(dia) == SABADO


## Quantos dias esta estacao ainda tem, contando hoje.
static func restam(dia: int) -> int:
	return ESTACAO - dia_da_estacao(dia) + 1


## A linha de calendario.json desta estacao: nome, cores e o que cai do ceu.
static func da_estacao(dia: int) -> Dictionary:
	return Ajustes.calendario().estacoes[estacao(dia)]


## "na primavera", "no verão"
static func quando(qual: int) -> String:
	return ("na " if qual == PRIMAVERA else "no ") + (Ajustes.calendario().estacoes[qual].nome as String).to_lower()


static func nome_do_dia(dia: int) -> String:
	return Ajustes.calendario().dias_da_semana[dia_da_semana(dia)]
