extends "res://testes/base.gd"
## Os sons: todo nome combinado existe e abre, a conversa nao rouba voz de ninguem, e a musica nunca toca em dobro nem deixa buraco.

const EFEITOS := ["presente", "coracao", "subiu_nivel", "carta", "selo", "mesa", "banca", "pedido", "pedido_feito", "vestir", "tingir", "terra_revive", "estacao", "lanterna", "apito", "recarregar", "levantar", "casca_rola", "casca_quebra", "poeira_voa", "poeira_solta", "grandao_passo", "grandao_bate", "grandao_cai",
	"esguicho", "isca_come", "porta", "movel", "foto", "morador_chegou", "conquista", "bater_palma",
	"toque", "escolher", "erro", "abrir", "fechar", "moeda", "comprar", "pronto", "pesquisa", "construir", "remover", "girar", "abastecer", "pegar", "plantar", "regar", "colher", "cavar", "tapar",
	"dormir", "acordar", "aviso", "passo", "racha", "defendeu", "estrago", "fim",
	"machado", "picareta", "moita_sai", "arvore_cai", "pedra_quebra", "madeira_pega", "martelo_joao", "assobio_joao", "casa_cresce", "catavento", "cuco"]
const LACOS := ["moinho_laco", "forno_laco", "tacho_laco", "queijeira_laco", "tear_laco", "fogueira_laco", "agua_laco", "granja_laco", "leiteria_laco", "fiacao_laco"]
const MUSICAS := ["musica_dia", "musica_noite", "musica_ataque", "musica_fim", "musica_dia_primavera", "musica_dia_verao", "musica_dia_outono", "musica_dia_inverno", "musica_feira", "musica_dentro",
	"musica_festa_flores", "musica_festa_luau", "musica_festa_colheita", "musica_festa_junina", "musica_grandao",
	"ambiente_dia", "ambiente_noite", "ambiente_dia_verao", "ambiente_dia_outono", "ambiente_dia_inverno"]


## Os de moradores.json e os quatro da 0.4, que podem ainda nao estar na tabela.
func _moradores() -> Array:
	var r: Array = JSON.parse_string(FileAccess.get_file_as_string("res://dados/conteudo/moradores.json"))
	for id: String in ["joao", "galinha", "vaca", "ovelha"]:
		if not r.any(func(m: Dictionary) -> bool: return m.id == id):
			r.append({id = id})
	return r


func _tocando(par: Array[AudioStreamPlayer]) -> int:
	return par.filter(func(t: AudioStreamPlayer) -> bool: return t.playing).size()


func _limpar() -> void:
	Som.calar()
	Som.musica("", 0.1)
	Som.ambiente("", 0.1)
	for v: AudioStreamPlayer in Som._vozes + Som._musica + Som._ambiente:
		v.stop()
	Som._ultimo.clear()
	Som._parou.clear()


func _espera(segundos: float) -> void:
	for i in ceili(segundos * 60.0):            # os testes rodam a 60 quadros por segundo cravados
		await get_tree().process_frame


func teste_todo_nome_existe_e_abre() -> void:
	for nome: String in EFEITOS + LACOS + MUSICAS:
		for k: int in range(1, Som.VARIOS.get(nome, 0) + 1) if Som.VARIOS.has(nome) else [0]:
			var n := nome if k == 0 else "%s_%d" % [nome, k]
			var som: AudioStream = Som._pegar(n)
			_certo(som != null and som.get_length() > 0.04, n + " existe e tem som")
	for m: Dictionary in _moradores():
		_certo(Som.FALAS.has(m.id), "%s tem jeito de falar" % m.id)
		for k: String in ["1", "2", "3", "4", "ri", "susto"]:
			var som: AudioStream = Som._pegar("voz_%s_%s" % [m.id, k])
			_certo(som != null, "voz_%s_%s existe" % [m.id, k])
			if som != null and k.is_valid_int():
				_certo(som.get_length() > 0.055 and som.get_length() < 0.145, "silaba curta: voz_%s_%s tem %.3f s" % [m.id, k, som.get_length()])
	_igual(Som.FALAS.size(), 16, "um jeito de falar por vizinho, e nenhum sobrando")
	for nome: String in Som.VARIOS:
		_certo(Som._pegar("%s_%d" % [nome, Som.VARIOS[nome] + 1]) == null, "nao sobra gravacao de %s sem tocar" % nome)


## Vaca, galinha e ovelha viraram vizinhas: falam, e nenhum mugido sobrou no jogo.
func teste_nao_sobrou_som_de_criacao() -> void:
	for nome: String in ["vaca", "vaca_nervosa", "vaquinha_1", "galinha_1", "ovelha_1", "carinho_1"]:
		_certo(Som._pegar(nome) == null, nome + " saiu")
	for nome: String in ["vaca", "galinha", "ovelha", "vaquinha", "carinho"]:
		_certo(not Som.VARIOS.has(nome) and not Som.DESCANSO.has(nome), nome + " saiu das tabelas")


func teste_laco_ligado_no_que_repete() -> void:
	for nome: String in LACOS + MUSICAS:
		var som: AudioStream = Som._pegar(nome)
		_certo(som.loop if som is AudioStreamOggVorbis else (som as AudioStreamWAV).loop_mode == AudioStreamWAV.LOOP_FORWARD, nome + " da a volta")
	for nome: String in ["presente", "terra_revive", "grandao_cai", "voz_lobo_ri", "toque", "porta", "arvore_cai", "assobio_joao", "casa_cresce", "machado_1"]:
		var som: AudioStream = Som._pegar(nome)
		_certo(not som.loop if som is AudioStreamOggVorbis else (som as AudioStreamWAV).loop_mode == AudioStreamWAV.LOOP_DISABLED, nome + " toca uma vez so")


## Quem escreveu Som.tocar("x") em algum lugar do jogo tem que ter o x gravado.
func teste_o_codigo_so_pede_o_que_existe() -> void:
	if not FileAccess.file_exists("res://principal.gd"):     # dentro do APK o codigo vai compilado: este so vale no projeto
		return
	var pede := RegEx.create_from_string("Som\\.(tocar|laco|musica|ambiente)\\(\"([a-z_0-9]+)\"")
	var vistos := 0
	for c: String in _roteiros("res://"):
		for x in pede.search_all(FileAccess.get_file_as_string(c)):
			var nome := x.get_string(2)
			vistos += 1
			match x.get_string(1):
				"tocar": _certo(Som._pegar(nome + "_1" if Som.VARIOS.has(nome) else nome) != null, "%s pede o som %s" % [c, nome])
				"laco": _certo(Som._pegar(nome) != null, "%s pede o laco %s" % [c, nome])
				_: _certo(Som._servir(x.get_string(1), nome) != "", "%s pede %s %s" % [c, x.get_string(1), nome])
	_certo(vistos > 10, "achou os pedidos de som no codigo")


func _roteiros(pasta: String) -> Array[String]:
	var r: Array[String] = []
	for f in DirAccess.get_files_at(pasta):
		if f.ends_with(".gd"):
			r.append(pasta.path_join(f))
	for d in DirAccess.get_directories_at(pasta):
		if d != "testes" and not d.begins_with("."):
			r.append_array(_roteiros(pasta.path_join(d)))
	return r


func teste_cada_vizinho_fala_sem_roubar_voz() -> void:
	_limpar()
	Som.tocar("terra_revive")
	for m: Dictionary in _moradores():
		var dura := Som.falar(m.id, 90)
		_igual(Som.falando(), true, m.id + " comecou")
		_certo(absf(dura - 90.0 / Som.letras_por_segundo(m.id)) < 0.001 and dura > 1.5 and dura < 6.0, "%s leva %.1f s para 90 letras" % [m.id, dura])
		var ditas := 0
		var maximo := 0
		var antes: int = Som._boca
		for i in ceili(dura * 60.0) - 1:
			Som._process(1.0 / 60.0)
			maximo = maxi(maximo, _tocando(Som._bocas))
			ditas += int(Som._boca != antes)
			antes = Som._boca
		_certo(ditas >= 6 and ditas <= 32, "%s disse %d silabas" % [m.id, ditas])
		_certo(maximo >= 1 and maximo <= Som.BOCAS, "%s usou %d bocas" % [m.id, maximo])
		_igual(_tocando(Som._vozes), 1, "a conversa de %s nao mexe nos efeitos" % m.id)
		for i in 4:
			Som._process(1.0 / 60.0)
		_igual(Som.falando(), false, m.id + " terminou sozinho")
	_limpar()


func teste_calar_cala() -> void:
	_limpar()
	Som.falar("arara", 200)
	for i in 30:
		Som._process(1.0 / 60.0)
	_certo(_tocando(Som._bocas) > 0, "a arara esta falando")
	Som.calar()
	_igual(_tocando(Som._bocas), 0, "calou na hora")
	_igual(Som.falando(), false, "e nao fala mais")
	_igual(Som.is_processing(), false, "nem gasta quadro")
	await _espera(1.0)
	_igual(_tocando(Som._bocas), 0, "continua calada")
	_certo(AudioServer.get_bus_volume_linear(AudioServer.get_bus_index(&"Musica")) > 0.99, "a musica voltou ao tamanho dela")
	Som.falar("lobo", 40)
	Som.falar("quati", 40)
	_igual(Som._quem, "quati", "quem fala por ultimo fica com a vez")
	_limpar()


func teste_trocar_vinte_vezes_nao_toca_duas() -> void:
	_limpar()
	var nomes := ["dia_primavera", "dentro", "feira", "ataque", "dia_inverno", "festa_junina"]
	for i in 20:
		Som.musica(nomes[i % nomes.size()])
		Som.ambiente(["dia", "noite", "dia_verao"][i % 3])
		for k in i % 5:
			await get_tree().process_frame
		_certo(_tocando(Som._musica) <= 2 and _tocando(Som._ambiente) <= 2, "nunca mais que a que entra e a que sai")
	var ficou: String = nomes[19 % nomes.size()]
	await _espera(3.0)
	_igual(_tocando(Som._musica), 1, "sobrou uma musica")
	_igual(_tocando(Som._ambiente), 1, "sobrou um ambiente")
	_certo(Som._musica[0].playing and Som._musica[0].stream == Som._pegar("musica_" + ficou), "e a ultima pedida: " + ficou)
	_certo(Som._musica[0].volume_linear > 0.99, "no volume cheio, sem ter sido levada pela descida da outra")
	_limpar()


func teste_cai_para_a_geral() -> void:
	_limpar()
	_igual(Som._servir("musica", "dia_outono"), "musica_dia_outono", "a do outono existe")
	_igual(Som._servir("musica", "dia_outono_chuva"), "musica_dia_outono", "a mais perto que existe")
	_igual(Som._servir("musica", "dia_nublado"), "musica_dia", "a geral")
	_igual(Som._servir("ambiente", "dia_primavera"), "ambiente_dia", "primavera usa o de sempre")
	_igual(Som._servir("ambiente", "noite_inverno"), "ambiente_noite", "noite de inverno tambem")
	Som.musica("dia")
	await _espera(2.0)
	var t: AudioStreamPlayer = Som._musica[0]
	Som.musica("dia_nublado")
	_certo(Som._musica[0] == t and t.playing and t.volume_linear > 0.99, "a mesma musica segue, sem recomecar")
	Som.musica("festa_do_nada")
	_certo(Som._musica[0] == t and t.playing, "pediram o que nao existe: fica a que estava")
	Som.musica("")
	await _espera(2.0)
	_igual(_tocando(Som._musica), 0, "vazio para")
	_limpar()


func teste_entrar_e_sair_de_casa_continua_a_musica() -> void:
	_limpar()
	Som.musica("dia_verao")
	await _espera(0.3)
	Som._musica[0].seek(20.0)
	await _espera(0.2)
	Som.musica("dentro")
	await _espera(2.0)
	Som.musica("dia_verao")
	_certo(Som._musica[0].get_playback_position() > 15.0, "voltou de onde estava: %.1f s" % Som._musica[0].get_playback_position())
	Som.musica("ataque")
	Som.musica("dia_verao")                     # voltou antes de a outra sumir
	await _espera(2.0)
	_igual(_tocando(Som._musica), 1, "uma so")
	_certo(Som._musica[0].volume_linear > 0.99, "de volta ao volume cheio")
	_limpar()


func teste_musica_descansa_e_volta() -> void:
	_limpar()
	Som.musica("dia_primavera")
	var t: AudioStreamPlayer = Som._musica[0]
	var volta := t.stream.get_length()
	var toca := ceilf(Som.TOCA / volta) * volta
	var tempos := {}
	for s in ceili(toca + Som.DESCANSA + 12.0):
		tempos[s] = t.playing
		Som._muda[t].custom_step(1.0)
	_certo(tempos[int(toca) - 10], "toca voltas inteiras")
	_certo(not tempos[int(toca) + 10], "depois descansa")
	_certo(t.playing and t.volume_linear > 0.9, "e volta sozinha")
	Som.musica("ataque")
	var a: AudioStreamPlayer = Som._musica[0]
	for s in 400:
		if Som._muda[a].is_valid():
			Som._muda[a].custom_step(1.0)
	_certo(a.playing, "a do ataque nao descansa")
	_limpar()


func teste_descanso_nao_ressuscita_a_que_saiu() -> void:
	_limpar()
	Som.musica("dia")
	var t: AudioStreamPlayer = Som._musica[0]
	while t.playing:
		Som._muda[t].custom_step(1.0)
	Som.musica("noite")
	await _espera(2.5)
	_igual(_tocando(Som._musica), 1, "so a noite toca")
	_certo(not Som._muda[t].is_valid(), "o descanso da outra foi cancelado")
	_limpar()


func teste_iguais_nao_enchem_as_vozes() -> void:
	_limpar()
	for i in 10:
		Som._ultimo.clear()
		Som.tocar("farelo_cai")
	_certo(_tocando(Som._vozes) <= Som.IGUAIS, "no maximo %d do mesmo" % Som.IGUAIS)
	for i in 3:
		Som.tocar("catavento")
	_igual(Som._nomes.count("catavento"), 1, "o cata-vento tem descanso")
	for nome: String in EFEITOS:
		Som.tocar(nome)
	_certo(_tocando(Som._vozes) <= Som.VOZES, "cabe tudo nas vozes que existem")
	_limpar()


func teste_nome_que_nao_existe_nao_quebra() -> void:
	_limpar()
	Som.tocar("nao_existe")
	Som.laco("nao_existe_laco", true)
	Som.laco("nao_existe_laco", false)
	Som.musica("nao_existe")
	Som.ambiente("nao_existe")
	_igual(Som.falar("ninguem", 50), 0.0, "ninguem nao fala")
	_igual(Som.falar("tatu", 0), 0.0, "texto vazio nao tem voz")
	_igual(Som.falando(), false, "silencio")
	_igual(_tocando(Som._vozes) + _tocando(Som._musica) + _tocando(Som._bocas), 0, "nada tocou")
	_certo(Som.letras_por_segundo("ninguem") > 0.0, "texto de quem nao tem voz anda mesmo assim")
	_limpar()
