class_name CriarNomes
extends RefCounted
## Ideias de nome para quem nao quer escrever. Servem para qualquer pessoa.

const GENTE: Array[String] = ["Duda", "Cris", "Sol", "Noa", "Rafa", "Ariel", "Jô", "Val", "Nico", "Lu", "Dani", "Gabi", "Juni", "Alex", "Amora", "Caju", "Cacau", "Pipoca", "Bê", "Mel", "Zazá", "Kim"]
const FAZENDA: Array[String] = ["Sítio do Sol", "Broa Quente", "Pé de Milho", "Sítio Pipoca", "Recanto do Sapo", "Vento Feliz", "Terra Fofa", "Boa Colheita", "Sítio da Lua", "Cheiro de Café", "Farelo de Ouro", "Dois Coqueiros", "Bicho do Mato", "Sombra e Água", "Rancho Fubá", "Porteira Azul"]


## `quantos` nomes diferentes, sem repetir os de `menos`.
static func ideias(lista: Array[String], quantos: int, menos: Array[String] = []) -> Array[String]:
	var r := lista.filter(func(n: String) -> bool: return not menos.has(n))
	r.shuffle()
	var s: Array[String] = []
	s.assign(r.slice(0, quantos))
	return s
