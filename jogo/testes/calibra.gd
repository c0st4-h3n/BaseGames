extends SceneTree
## Ferramenta de equilibrio: compara jeitos de jogar com numeros diferentes de combate. Nao faz parte dos testes.
## Uso: godot --headless --path jogo --script res://testes/calibra.gd -- [qual das combinacoes]
func _init() -> void:
	var mapa := Mapa.new()
	var qual := int(OS.get_cmdline_user_args()[0]) if not OS.get_cmdline_user_args().is_empty() else -1
	var todas: Array[Dictionary] = [{}, {espera_besta = 1.8}, {alcance_besta = 5.5}, {alcance_besta = 5.5, espera_besta = 1.9}, {vida_torrao = 7}, {vida_torrao = 7, espera_besta = 1.9}]
	for aj in todas:
		if qual >= 0 and todas[qual] != aj:
			continue
		var a: Ajustes = load("res://dados/ajustes.tres").duplicate()
		for k: String in aj: a.set(k, aj[k])
		print(aj)
		for perfil: String in ["cuidadoso", "so_compra", "parado", "sem_defesa"]:
			var s := [[0.0,0.0,0.0,0.0,0.0],[0.0,0.0,0.0,0.0,0.0],[0.0,0.0,0.0,0.0,0.0]]
			for semente in 10:
				var m := mapa.mundo(a)
				m.comecar([Vector2i(17, 12), Vector2i(18, 12), Vector2i(19, 12), Vector2i(17, 13), Vector2i(18, 13), Vector2i(19, 13)], "repolho")
				m.semente = semente
				var j := Jogador.new(m, 0.45)
				j.reage = perfil in ["cuidadoso", "so_compra"]
				j.defende = perfil != "sem_defesa"
				j.vira = perfil == "cuidadoso"
				var antes := 0
				for dia in 10:
					j.viver_o_dia()
					m.dormir()
					if j.noites.size() > antes:
						var e: Dictionary = j.noites[-1]
						var t: Array = s[antes]
						for i in 5:
							t[i] += float([e.cairam, e.plantas, e.maquinas, m.obras.todas("besta").size(), m.economia.pecas.virote][i]) / 10.0
						antes = j.noites.size()
			print("   %-11s" % perfil, " | ".join(s.map(func(t: Array) -> String: return "caiu %4.1f  plantas %4.1f  maq %3.1f  (bestas %.1f virote %.1f)" % t)))
	quit()
