// Os quadrados do chao ao construir. A textura diz quais estao ocupados.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform sampler2D ocupado : filter_nearest;
uniform vec2 tamanho = vec2(32.0, 24.0);
uniform vec4 linha : source_color = vec4(1.0, 0.96, 0.88, 0.5);
uniform vec4 cheio : source_color = vec4(0.29, 0.2, 0.15, 0.32);

void fragment() {
	vec2 m = UV * tamanho;
	vec2 d = min(fract(m), 1.0 - fract(m));
	float borda = 1.0 - smoothstep(0.015, 0.045, min(d.x, d.y));
	float o = texture(ocupado, UV).r;
	vec4 c = mix(vec4(linha.rgb, 0.0), cheio, step(0.5, o));
	c = mix(c, linha, borda * (1.0 - 0.6 * step(0.5, o)));
	ALBEDO = c.rgb;
	ALPHA = c.a;
}
