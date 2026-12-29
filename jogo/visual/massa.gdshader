// A massinha. Um material so para o jogo inteiro: a cor vem do vertice e o relevo de uma textura repetida.
// Alfa da cor do vertice: 1 = massa fosca, 0.5 = polida (olho), 0 = brilha (lampiao, janela, olho aceso).
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;

global uniform float pose;
global uniform float massa_mexida;
global uniform vec2 quem;                       // x e z de quem joga, trocado a cada pose (visual/cenario.gd)
uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D fendas : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float forca_relevo : hint_range(0.0, 2.0) = 0.8;
uniform float seca : hint_range(0.0, 1.0) = 0.0;
uniform vec3 cor_fenda : source_color = vec3(0.27, 0.19, 0.15);
uniform float brilho = 1.0;
// 1 em quem esta se mexendo: a superficie muda um pouco a cada pose, como massa remexida a mao.
instance uniform float vivo : hint_range(0.0, 1.0) = 0.0;
// A cor escolhida para a parte marcada com UV2.x = 1 (pele, cabelo, roupa, parede). Vale para a malha solta;
// num lote a cor vem de cada copia, no dado dela (INSTANCE_CUSTOM: rgb, e alfa 1 = acesa a noite, 2 = apagada).
instance uniform vec4 tom : source_color = vec4(1.0);
// Estica (> 1) ou amassa (< 1) cada copia do lote, do chao para cima.
instance uniform float aperta = 1.0;
// A onda da terra que revive (visual/cenario.gd). A pose em que ela sai da divisa: positiva faz nascer, negativa faz sumir, 0 = parado.
instance uniform float festa = 0.0;
instance uniform vec4 bordas = vec4(-10000.0, 10000.0, -10000.0, 10000.0); // x e z de onde a onda sai: esquerda, direita, cima, baixo
instance uniform float passo = 1.5;                                        // poses que ela leva em cada metro

// 1 nas arvores: a que fica entre a camera e a pessoa se abaixa, como massa apertada pela mao, e levanta quando ela sai de tras.
instance uniform float cede : hint_range(0.0, 1.0) = 0.0;

const float NASCE[9] = float[](0.35, 0.95, 1.42, 1.12, 0.80, 1.10, 0.95, 1.03, 1.0);
const float SOME[4] = float[](1.0, 1.18, 0.55, 0.22);

varying float tipo;

// Quantas poses faz que a onda passou por aqui. Cada copia espera um pouco diferente das vizinhas.
float desde(vec3 o) {
	float longe = min(min(o.x - bordas.x, bordas.y - o.x), min(o.z - bordas.z, bordas.w - o.z));
	float acaso = fract(sin(dot(o.xz, vec2(12.9898, 78.233))) * 43758.5);
	// quem nasce espera a grama assentar; quem some vai logo
	return mod(pose - abs(festa) + 1024.0, 1024.0) - floor(longe * passo + acaso * (festa > 0.0 ? 7.0 : 2.0)) - (festa > 0.0 ? 3.0 : 0.0);
}

void vertex() {
	tipo = COLOR.a;
	bool tem_dado = INSTANCE_CUSTOM.a > 0.5;
	COLOR.rgb *= mix(vec3(1.0), tem_dado ? INSTANCE_CUSTOM.rgb : tom.rgb, UV2.x);
	if (INSTANCE_CUSTOM.a > 1.5 && tipo < 0.25) {
		tipo = 0.5;                             // janela de quem saiu: vidro escuro
		COLOR.rgb *= 0.55;
	}
	float alto = aperta;
	float largo = 1.0;
	if (festa != 0.0) {
		float t = desde(MODEL_MATRIX[3].xyz);
		if (festa > 0.0) {
			alto = t < 0.0 ? 0.0 : NASCE[int(min(t, 8.0))];
			largo = t < 0.0 ? 0.0 : (t < 1.0 ? 0.6 : 1.0);
		} else {
			alto = t < 0.0 ? 1.0 : (t > 3.0 ? 0.0 : SOME[int(t)]);
			largo = t > 3.0 ? 0.0 : 1.0;
		}
	}
	if (alto != 1.0) {
		VERTEX.y *= alto;
		VERTEX.xz *= largo * inversesqrt(max(alto, 0.4));
	}
	if (cede > 0.0) {
		vec2 d = MODEL_MATRIX[3].xz - quem;
		float tapa = (1.0 - smoothstep(1.1, 2.1, abs(d.x))) * smoothstep(0.1, 0.7, d.y) * (1.0 - smoothstep(2.6, 3.8, d.y));
		VERTEX *= vec3(1.0 - 0.16 * tapa, 1.0 - 0.68 * tapa, 1.0 - 0.16 * tapa);
	}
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
	vec3 cor = COLOR.rgb;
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
