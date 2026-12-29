// O quarto por dentro: a parede toma o papel e a cor escolhidos, o chao toma o piso, e o vidro da janela mostra la fora.
// Uma malha e um material so. Quem e parede vem de UV2.x; chao e vidro se acham pelo lugar.
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_schlick_ggx, cull_back;

global uniform float pose;
uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 parede : source_color = vec3(0.96, 0.88, 0.74);
uniform vec3 desenho : source_color = vec3(0.91, 0.38, 0.29);    // a cor do que esta pintado no papel
uniform int papel = 0;                          // 0 liso, 1 listra, 2 bolinha, 3 florzinha, 4 xadrez, 5 coracao
uniform int piso = 0;                           // 0 tabua, 1 tabua clara, 2 ladrilho, 3 vermelhao, 4 taco, 5 pedra
uniform vec2 janela = vec2(-2.0, 1.22);
// la fora
uniform vec3 ceu_alto : source_color = vec3(0.42, 0.72, 0.93);
uniform vec3 ceu_baixo : source_color = vec3(0.85, 0.94, 0.98);
uniform vec3 morro : source_color = vec3(0.45, 0.68, 0.36);
uniform vec3 copa : source_color = vec3(0.36, 0.67, 0.38);
uniform float noite = 0.0;
uniform float sol = 0.5;                        // 0 a 1: onde o sol esta no caminho dele
uniform int cai = 0;                            // 0 nada, 1 petala, 2 folha, 3 garoa

varying vec3 lugar;
varying vec3 olha;

void vertex() {
	lugar = VERTEX;
	olha = NORMAL;
}

#include "res://visual/movel_estampas.gdshaderinc"

// A paisagem na janela. `p` vai de -1 a 1 nos dois lados.
vec3 la_fora(vec2 p) {
	vec3 cor = mix(ceu_baixo, ceu_alto, smoothstep(-0.2, 1.0, p.y));
	// sol de dia, lua de noite
	vec2 s = vec2(mix(-0.75, 0.75, sol), 0.05 + 0.62 * sin(sol * 3.14159));
	vec2 e = vec2(1.6, 1.0);
	cor = mix(cor, vec3(1.0, 0.86, 0.42), bola((p - s) * e, 0.17, 0.02) * (1.0 - noite));
	vec2 l = (p - vec2(0.42, 0.55)) * e;
	cor = mix(cor, vec3(0.98, 0.95, 0.80), bola(l, 0.17, 0.02) * (1.0 - bola(l - vec2(0.09, 0.05), 0.15, 0.02)) * noite);
	for (int i = 0; i < 9; i++) {               // estrelas
		vec2 q = vec2(sorte(vec2(float(i), 2.0)), sorte(vec2(float(i), 5.0))) * vec2(1.9, 0.95) - vec2(0.95, -0.02);
		float pisca = 0.55 + 0.45 * step(0.35, fract(floor(pose / 5.0) * 0.37 + float(i) * 0.21));
		cor += vec3(0.9, 0.9, 0.7) * bola((p - q) * e, 0.022, 0.012) * noite * pisca;
	}
	// uma nuvem gorda que passa devagar, em poses
	float n = mod(floor(pose / 3.0) * 0.022, 3.4) - 1.7;
	vec2 c = (p - vec2(n, 0.56)) * e;
	float nuvem = max(max(bola(c, 0.15, 0.02), bola(c - vec2(0.18, -0.03), 0.11, 0.02)), bola(c + vec2(0.18, 0.04), 0.10, 0.02));
	cor = mix(cor, mix(vec3(1.0), vec3(0.20, 0.25, 0.42), noite), nuvem * 0.92);
	float h1 = -0.12 + 0.13 * sin(p.x * 2.3 + 0.6);
	cor = mix(cor, mix(morro, ceu_baixo, 0.35), smoothstep(0.02, -0.02, p.y - h1));
	float h2 = -0.42 + 0.10 * sin(p.x * 3.1 + 2.4);
	cor = mix(cor, morro, smoothstep(0.02, -0.02, p.y - h2));
	// arvore redonda
	vec2 a = (p - vec2(-0.52, -0.05)) * e;
	cor = mix(cor, mix(vec3(0.36, 0.19, 0.10), vec3(0.06, 0.07, 0.13), noite * 0.8), step(abs(a.x), 0.045) * step(abs(p.y + 0.38), 0.25));
	cor = mix(cor, copa, max(max(bola(a, 0.25, 0.015), bola(a - vec2(0.19, -0.05), 0.17, 0.015)), bola(a + vec2(0.18, 0.06), 0.17, 0.015)));
	cor = mix(cor, copa * 1.25 + 0.02, bola(a - vec2(-0.05, 0.08), 0.10, 0.03) * 0.6);
	if (cai > 0) {                              // o que cai do ceu nesta estacao
		float passo = floor(pose);
		for (int i = 0; i < 12; i++) {
			float k = float(i);
			float v = cai == 3 ? 0.21 : 0.045 + 0.02 * sorte(vec2(k, 9.0));
			float y = 1.1 - mod(passo * v + sorte(vec2(k, 1.0)) * 2.2, 2.2);
			float x = sorte(vec2(k, 3.0)) * 2.2 - 1.1 + (cai == 3 ? y * 0.10 : 0.12 * sin(passo * 0.35 + k));
			vec2 d = (p - vec2(x, y)) * e;
			if (cai == 3) { cor = mix(cor, vec3(0.82, 0.90, 1.0), step(abs(d.x), 0.012) * step(abs(d.y), 0.07) * 0.75); }
			else { cor = mix(cor, cai == 1 ? vec3(1.0, 0.62, 0.74) : vec3(0.85, 0.38, 0.12), bola(d * vec2(1.0, 1.7), 0.045, 0.012)); }
		}
	}
	return cor;
}

void fragment() {
	vec3 cor = COLOR.rgb;
	float relevo_forte = 0.8;
	float aspero = 0.62;
	vec3 luz = vec3(0.0);
	float m = clamp(fwidth(lugar.x) * 3.0, 0.004, 0.2);
	if (UV2.x > 0.5) {
		// na parede do lado, o papel corre no outro eixo
		float ao_longo = abs(olha.x) > 0.7 ? lugar.z : lugar.x;
		vec3 tinta = mix(parede, desenho, no_papel(papel, vec2(ao_longo, lugar.y), m) * step(lugar.y, 1.99));
		// de cima, a parede e madeira crua: o papel so cobre a face
		cor *= tinta;
		aspero = 0.8;
		luz = cor * vec3(0.24, 0.20, 0.12) * (1.0 - noite); // o claro da janela que volta do chao
	} else if (COLOR.a < 0.25 && abs(lugar.x - janela.x) < 0.9 && lugar.z < -2.6) {
		vec2 p = (lugar.xy - janela) / vec2(0.60, 0.37);
		vec3 v = la_fora(p);
		cor = v * 0.12;
		luz = v * mix(0.92, 0.62, noite);
		relevo_forte = 0.0;
		aspero = 0.2;
	} else if (lugar.y < 0.0195 && lugar.z > -2.95 && lugar.z < 3.0 && abs(lugar.x) < 3.95 && !(abs(lugar.x - 2.5) < 0.42 && lugar.z < -2.44)) {
		vec4 x = no_piso(piso, lugar.xz, cor);
		// a sombra pintada na malha continua valendo no piso novo
		float sombra = clamp(cor.g / 0.30, 0.25, 1.05);
		cor = piso == 0 ? cor : x.rgb * mix(0.42, 1.0, x.a) * mix(1.0, sombra, 0.75);
		aspero = piso == 3 || piso == 2 ? 0.34 : 0.6;
		if (piso > 1) { NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); relevo_forte = 0.55; }
	}
	ALBEDO = cor;
	EMISSION = luz;
	NORMAL_MAP = texture(relevo, UV).rgb;
	NORMAL_MAP_DEPTH = relevo_forte;
	ROUGHNESS = aspero;
	SPECULAR = 0.35;
}
