// Um pedaco do papel de parede ou do piso, para escolher olhando.
shader_type canvas_item;

uniform int papel = -1;
uniform int piso = -1;
uniform vec3 parede : source_color = vec3(0.96, 0.88, 0.74);
uniform vec3 desenho : source_color = vec3(0.91, 0.38, 0.29);
uniform float metros = 1.1;                     // quanto cabe de lado a lado

#include "res://visual/movel_estampas.gdshaderinc"

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	// canto redondo, como tudo que e de massa
	vec2 d = abs(q) - vec2(0.62);
	float fora = length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - 0.36;
	vec2 p = UV * metros;
	vec3 cor;
	if (piso >= 0) {
		float r = floor(p.y / 0.25);
		vec3 tabua = mix(vec3(0.62, 0.40, 0.24), vec3(0.70, 0.47, 0.29), fract(sin(r * 12.9) * 437.5));
		vec4 x = no_piso(piso, p + vec2(0.13, 0.07), tabua);
		float fresta = piso < 2 ? smoothstep(0.02, 0.06, abs(fract(p.y / 0.25) - 0.5) * -1.0 + 0.5) : x.a;
		cor = x.rgb * mix(0.55, 1.0, fresta);
		// no quarto a cor passa pela luz; aqui clareia igual
		cor = pow(cor, vec3(piso > 1 ? 0.72 : 1.0));
	} else {
		cor = mix(parede, desenho, no_papel(papel, vec2(p.x, metros - p.y) + vec2(0.05, 0.02), 0.012));
	}
	float f = fwidth(fora);
	COLOR = vec4(cor * mix(0.86, 1.0, smoothstep(0.0, -0.10, fora)), COLOR.a * smoothstep(f, -f, fora));
}
