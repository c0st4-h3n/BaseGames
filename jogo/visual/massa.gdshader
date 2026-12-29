// A massinha. Um material so para o jogo inteiro: a cor vem do vertice e o relevo de uma textura repetida.
// Alfa da cor do vertice: 1 = massa fosca, 0.5 = polida (olho), 0 = brilha (lampiao, janela, olho aceso).
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;

global uniform float pose;
global uniform float massa_mexida;
uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D fendas : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float forca_relevo : hint_range(0.0, 2.0) = 0.8;
uniform float seca : hint_range(0.0, 1.0) = 0.0;
uniform vec3 cor_fenda : source_color = vec3(0.27, 0.19, 0.15);
uniform float brilho = 1.0;
// 1 em quem esta se mexendo: a superficie muda um pouco a cada pose, como massa remexida a mao.
instance uniform float vivo : hint_range(0.0, 1.0) = 0.0;
// A cor escolhida para a parte marcada com UV2.x = 1 (pele, cabelo, roupa, parede). Entre 0 e 1, toma so um pouco da cor.
instance uniform vec4 tom : source_color = vec4(1.0);

varying float tipo;

void vertex() {
	tipo = COLOR.a;
	float ferve = vivo * massa_mexida;
	if (ferve > 0.0) {
		vec3 q = VERTEX * 5.0 + vec3(pose * 1.7, pose * 2.3, pose * 0.9);
		// empurra pela posicao, nao pela normal: assim uma quina nunca abre fresta
		vec3 onda = sin(q.yzx + 1.3 * sin(q.zxy)) + 0.5 * sin(q.zxy * 1.9 + q);
		VERTEX += onda * 0.006 * ferve;
		// a marca de dedo troca de lugar a cada duas poses
		float p = floor(pose * 0.5);
		UV += ferve * fract(vec2(p * 0.379, p * 0.617));
	}
}

void fragment() {
	float polida = 1.0 - smoothstep(0.02, 0.3, abs(tipo - 0.5));
	float acesa = 1.0 - smoothstep(0.02, 0.3, tipo);
	float massa = (1.0 - polida) * (1.0 - acesa);
	vec3 cor = COLOR.rgb * mix(vec3(1.0), tom.rgb, UV2.x);
	if (seca > 0.0) {
		cor = mix(cor, cor_fenda * (0.4 + cor), (1.0 - texture(fendas, UV).r) * seca * massa);
	}
	ALBEDO = cor;
	NORMAL_MAP = texture(relevo, UV).rgb;
	NORMAL_MAP_DEPTH = forca_relevo * massa;
	ROUGHNESS = mix(mix(0.62, 0.92, seca), 0.16, polida);
	SPECULAR = mix(0.35, 0.6, polida);
	// janela e lampiao acendem quentes; o olho do Ressecado fica com a cor dele
	EMISSION = cor * mix(vec3(1.25, 0.72, 0.30), vec3(1.0), seca) * acesa * brilho;
}
