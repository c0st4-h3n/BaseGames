// O chao, vivo ou seco: a mesma massinha, com a cor da grama vinda de fora. Trocar a estacao e trocar um numero, sem refazer malha.
// A cor do vertice no chao vivo e so claro e escuro: manchas da grama e a sombra de contato pintada.
// E aqui que a terra revive: a grama e um rolo de massa que avanca em gomos por cima do chao rachado, uma pose de cada vez.
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;

global uniform float pose;
uniform vec3 grama : source_color = vec3(0.549, 0.769, 0.396);
uniform vec3 broto : source_color = vec3(0.78, 0.90, 0.42);                 // a grama que acabou de sair
uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D fendas : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float forca_relevo : hint_range(0.0, 2.0) = 0.8;
uniform float seca : hint_range(0.0, 1.0) = 0.0;
uniform vec3 cor_fenda : source_color = vec3(0.27, 0.19, 0.15);
uniform vec3 molhada : source_color = vec3(0.47, 0.31, 0.21);              // a massa seca que amoleceu
// os mesmos de massa.gdshader
instance uniform float festa = 0.0;
instance uniform vec4 bordas = vec4(-10000.0, 10000.0, -10000.0, 10000.0);
instance uniform float passo = 1.5;

varying float novo;                                                         // grama: 1 no broto. Seca: quanto ja amoleceu

// Gomos: a frente nao e uma linha, e massa apertada com o dedo.
float gomo(vec2 p) {
	return sin(p.x * 1.55 + 1.3 * sin(p.y * 0.9)) * sin(p.y * 1.7 + 0.9 * sin(p.x * 1.1 + 2.0));
}

float desde(vec2 p) {
	float longe = min(min(p.x - bordas.x, bordas.y - p.x), min(p.y - bordas.z, bordas.w - p.y));
	return mod(pose - festa + 1024.0, 1024.0) - max(0.0, longe + 0.7 * gomo(p)) * passo;
}

// Altura da grama que chega: embaixo da seca, estoura para cima, assenta.
float alto_da_grama(vec2 p) {
	float t = desde(p);
	float g = 0.6 + 0.4 * gomo(p * 2.3 + 1.0);
	return mix(-0.30, 0.0, smoothstep(-0.4, 0.8, t)) + 0.26 * g * smoothstep(0.0, 1.6, t) * (1.0 - smoothstep(1.6, 6.5, t));
}

// A seca estufa e racha antes de a grama chegar, e afunda debaixo dela.
float alto_da_seca(vec2 p) {
	float t = desde(p);
	return 0.07 * (0.5 + 0.5 * gomo(p * 2.6)) * smoothstep(-6.0, -1.0, t) - 0.25 * smoothstep(0.5, 2.5, t);
}

void vertex() {
	novo = 0.0;
	if (festa > 0.0) {
		vec2 p = VERTEX.xz;
		float t = desde(p);
		float a = seca > 0.5 ? alto_da_seca(p) : alto_da_grama(p);
		float ax = seca > 0.5 ? alto_da_seca(p + vec2(0.12, 0.0)) : alto_da_grama(p + vec2(0.12, 0.0));
		float az = seca > 0.5 ? alto_da_seca(p + vec2(0.0, 0.12)) : alto_da_grama(p + vec2(0.0, 0.12));
		VERTEX.y += a;
		NORMAL = normalize(NORMAL + vec3((a - ax) / 0.12, 0.0, (a - az) / 0.12) * 0.8);
		novo = seca > 0.5 ? smoothstep(-7.0, -1.0, t) : 1.0 - smoothstep(2.0, 10.0, t);
	}
}

void fragment() {
	vec3 cor = COLOR.rgb;
	if (seca > 0.5) {
		float racha = 1.0 - texture(fendas, UV).r;
		cor = mix(cor, cor_fenda * (0.4 + cor), clamp(racha * (1.0 + 1.5 * novo), 0.0, 1.0));
		cor = mix(cor, molhada, 0.75 * novo);
	} else {
		cor *= mix(grama, broto, novo);
	}
	ALBEDO = cor;
	NORMAL_MAP = texture(relevo, UV).rgb;
	NORMAL_MAP_DEPTH = forca_relevo;
	ROUGHNESS = mix(0.62, 0.92, seca) - 0.35 * novo * seca;
	SPECULAR = 0.35;
}
