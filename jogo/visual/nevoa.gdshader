// A nevoa das manhas de inverno: algodao desfiado rente ao chao. Muda de lugar a cada tres poses, como algodao trocado com a mao.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

global uniform float pose;
uniform vec3 cor : source_color = vec3(0.95, 0.96, 1.0);
instance uniform float forca : hint_range(0.0, 1.0) = 1.0;
varying vec2 chao;

void vertex() {
	chao = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float t = floor(pose / 3.0) * 0.045;
	vec2 p = chao * vec2(0.34, 0.62) + vec2(t, 0.0);
	float a = sin(p.x + 1.7 * sin(p.y * 0.7 + t * 0.5)) * sin(p.y * 1.3 + 1.1 * sin(p.x * 0.6));
	float b = sin(p.x * 2.7 + 2.0 * sin(p.y * 1.9 - t)) * sin(p.y * 3.1 + 1.6 * sin(p.x * 1.4));
	float fio = sin(p.x * 7.0 + 3.0 * b) * sin(p.y * 9.0 + 2.0 * a);
	float tufo = smoothstep(-0.25, 0.75, a + 0.45 * b + 0.12 * fio);
	ALBEDO = cor;
	ALPHA = tufo * 0.52 * forca;
}
