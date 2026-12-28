class_name Ajustes
extends Resource
## Os numeros do jogo num lugar so: dados/ajustes.tres.

@export var cultivos: Array[Cultivo]
@export var derivados: Array[Item]              ## o que nao vem da terra
@export var receitas: Array[Receita]
@export var construcoes: Array[Construcao]
@export var pesquisas: Array[Pesquisa]
@export_group("Comeco")
@export var moedas := 90
@export var sementes := {"repolho": 6}
@export var pecas := {"besta": 1}               ## o que ja vem comprado
@export var canteiros := 12                     ## quantos a pessoa pode abrir
@export_group("Terra")
@export var lote := 6                           ## quantos canteiros vem em cada compra
@export var preco_lote := 20
@export var maximo := 36
@export_group("Tempo")
@export var dia := 240.0                        ## segundos
@export var dias := 10                          ## depois disso vem a tela do fim, e a fazenda continua
@export var noite := 60.0


@export_group("Maquinas")
@export var irriga := 24                        ## canteiros que um irrigador alcanca
@export var alcance_irriga := 7.0               ## metros
@export var esteira := 10                       ## passos para um item atravessar um quadrado
@export var fila := 20                          ## quantos de cada item cabem numa maquina
@export var conserto := {raspa = 2, moedas = 15} ## paga com um ou com outro

@export_group("Ataque")
@export var vida_farelo := 2
@export var vida_torrao := 9
@export var passo_farelo := 1.1                 ## metros por segundo
@export var passo_torrao := 0.55
@export var tempo_farelo := 4.0                 ## segundos para estragar uma planta
@export var tempo_torrao := 8.0                 ## segundos para rachar uma maquina
@export var alcance_besta := 5.0                ## metros
@export var espera_besta := 2.2                 ## segundos entre um tiro e outro
@export var dano_virote := 2                    ## com virote de pedra. Sem ele, 1
@export var vida_cerca := 40.0
@export var vida_enfeite := 12.0                ## enfeite no caminho cai mais facil, e volta de manha
@export var bate_farelo := 1.0                  ## vida que a cerca perde por segundo
@export var bate_torrao := 3.0
@export var roubo := 5                          ## itens do caixote, no maximo, por noite

var _itens: Dictionary[String, Item] = {}


## Tudo que se carrega, na ordem em que aparece nas telas.
func itens() -> Dictionary[String, Item]:
	if _itens.is_empty():
		for c in cultivos:
			var i := Item.new()
			i.id = c.id
			i.nome = c.nome
			i.plural = c.plural
			i.venda = c.venda
			i.peca = c.colhido
			_itens[c.id] = i
		for d in derivados:
			_itens[d.id] = d
	return _itens


func construcao(id: String) -> Construcao:
	for c in construcoes:
		if c.id == id:
			return c
	return null


func pesquisa(id: String) -> Pesquisa:
	for p in pesquisas:
		if p.id == id:
			return p
	return null


func cultivo(id: String) -> Cultivo:
	for c in cultivos:
		if c.id == id:
			return c
	return null
