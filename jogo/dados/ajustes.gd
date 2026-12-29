class_name Ajustes
extends Resource
## Os numeros do jogo (dados/ajustes.tres) e o conteudo (dados/conteudo/*.json) num lugar so.

## O conteudo (plantas, itens, receitas, construcoes, moradores...) mora em dados/conteudo/*.json: uma linha por coisa.
var cultivos: Array[Cultivo]:
	get: _ler(); return _cultivos
var derivados: Array[Item]:                     ## o que nao vem da terra
	get: _ler(); return _derivados
var receitas: Array[Receita]:
	get: _ler(); return _receitas
var construcoes: Array[Construcao]:
	get: _ler(); return _construcoes
var pesquisas: Array[Pesquisa]:
	get: _ler(); return _pesquisas
var moradores: Array[Morador]:                  ## na ordem em que chegam
	get: _ler(); return _moradores
var roupas: Array[Roupa]:
	get: _ler(); return _roupas

@export_group("Comeco")
@export var moedas := 90
@export var sementes := {"repolho": 6}
@export var pecas := {"besta": 1}               ## o que ja vem comprado
@export var canteiros := 12                     ## quantos a pessoa pode abrir
@export_group("Terra")
@export var lote := 6                           ## quantos canteiros vem em cada compra
@export var preco_lote := 20                    ## na fazenda do comeco
@export var maximo := 36                        ## na fazenda do comeco. Cada terra viva traz mais (terras.json: canteiros)
@export var preco_longe := 80                   ## o primeiro lote nas terras novas
@export var sobe_longe := 50                    ## e quanto cada lote seguinte custa a mais
@export_group("Tempo")
@export var dia := 240.0                        ## segundos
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

const PASTA := "res://dados/conteudo/"

var _cultivos: Array[Cultivo] = []
var _derivados: Array[Item] = []
var _receitas: Array[Receita] = []
var _construcoes: Array[Construcao] = []
var _pesquisas: Array[Pesquisa] = []
var _moradores: Array[Morador] = []
var _roupas: Array[Roupa] = []
var _itens: Dictionary[String, Item] = {}
var _onde: Dictionary[String, Resource] = {}    ## "construcao:moinho" -> recurso
static var _tabelas: Dictionary[String, Variant] = {}


## O arquivo como veio, lido uma vez so. Nao mudar o que volta.
static func tabela(nome: String) -> Variant:
	if not _tabelas.has(nome):
		_tabelas[nome] = JSON.parse_string(FileAccess.get_file_as_string(PASTA + nome + ".json"))
		assert(_tabelas[nome] != null, "nao leu %s.json" % nome)
	return _tabelas[nome]


## calendario.json: dias da semana, estacoes e festas.
static func calendario() -> Dictionary:
	return tabela("calendario")


## roupas.json: as opcoes de rosto, cabelo, corpo e cores.
static func aparencias() -> Dictionary:
	return tabela("roupas")


static func terras() -> Array:
	return tabela("terras")


## objetos.json pelo nome da peca: o que se tira do chao, com quantos golpes e o que da.
static func objetos() -> Dictionary:
	if not _tabelas.has("objetos:pela_peca"):
		var r := {}
		for d: Dictionary in tabela("objetos"):
			var o := d.duplicate()
			o.golpes = int(d.golpes)
			o.com = StringName(d.com)
			o.da = {}
			for id: String in d.da:
				o.da[id] = int(d.da[id])
			r[d.peca] = o
		_tabelas["objetos:pela_peca"] = r
	return _tabelas["objetos:pela_peca"]


## familias.json pela especie: {id, trabalho: a obra, faz: o item, cada: [sem jantar, com jantar], parentes, casa: [{moedas, custa, nivel}]}
static func familias() -> Dictionary:
	if not _tabelas.has("familias:pela_especie"):
		var r := {}
		for d: Dictionary in tabela("familias"):
			var f := d.duplicate(true)
			f.cada = d.cada.map(func(x: float) -> int: return int(x))
			for c: Dictionary in f.casa:
				c.moedas = int(c.moedas)
				c.nivel = int(c.nivel)
				for id: String in c.custa:
					c.custa[id] = int(c.custa[id])
			r[d.id] = f
		_tabelas["familias:pela_especie"] = r
	return _tabelas["familias:pela_especie"]


func _ler() -> void:
	if not _cultivos.is_empty():
		return
	for d: Dictionary in tabela("cultivos"):
		_cultivos.append(_encher(Cultivo.new(), d, "cultivo"))
	for d: Dictionary in tabela("itens"):
		var i: Item = _encher(Item.new(), d, "item")
		i.peca = "Item_" + i.id
		_derivados.append(i)
	for d: Dictionary in tabela("receitas"):
		_receitas.append(_encher(Receita.new(), d, ""))
	for d: Dictionary in tabela("construcoes"):
		_construcoes.append(_encher(Construcao.new(), d, "construcao"))
	for d: Dictionary in tabela("pesquisas"):
		_pesquisas.append(_encher(Pesquisa.new(), d, "pesquisa"))
	for d: Dictionary in tabela("moradores"):
		_moradores.append(_encher(Morador.new(), d, "morador"))
	for d: Dictionary in tabela("roupas").roupas:
		_roupas.append(_encher(Roupa.new(), d, "roupa"))


## Passa os campos do arquivo para o recurso. Campo que nao existe e erro de digitacao, e avisa.
func _encher(r: Resource, d: Dictionary, tipo: String) -> Resource:
	for k: String in d:
		assert(k in r, "%s: campo desconhecido '%s'" % [d.get("id", tipo), k])
		var v: Variant = d[k]
		var era: Variant = r.get(k)
		if era is Dictionary:
			for x: String in v:
				era[x] = int(v[x])
		elif era is PackedStringArray:
			r.set(k, PackedStringArray(v))
		elif era is PackedFloat32Array:
			r.set(k, PackedFloat32Array(v))
		elif era is int:
			r.set(k, int(v))
		else:
			r.set(k, v)
	if tipo != "":
		_onde["%s:%s" % [tipo, d.id]] = r
	return r


## Tudo que se carrega, na ordem em que aparece nas telas: a roca, a criacao, o que se faz e o que a vila faz.
func itens() -> Dictionary[String, Item]:
	if _itens.is_empty():
		for c in cultivos:
			var i := Item.new()
			i.id = c.id
			i.nome = c.nome
			i.plural = c.plural
			i.grupo = "roca"
			i.porcoes = 1
			i.venda = c.venda
			i.peca = c.colhido
			_itens[c.id] = i
		for d in derivados:
			_itens[d.id] = d
	return _itens


func construcao(id: String) -> Construcao:
	return _achar("construcao", id)


func pesquisa(id: String) -> Pesquisa:
	return _achar("pesquisa", id)


func cultivo(id: String) -> Cultivo:
	return _achar("cultivo", id)


func morador(id: String) -> Morador:
	return _achar("morador", id)


func roupa(id: String) -> Roupa:
	return _achar("roupa", id)


func _achar(tipo: String, id: String) -> Resource:
	_ler()
	return _onde.get("%s:%s" % [tipo, id])
