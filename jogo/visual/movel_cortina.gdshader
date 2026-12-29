// O corte entre fora e dentro: um buraco na massa que fecha e abre em poses, em volta de quem anda.
shader_type canvas_item;

uniform vec2 centro = vec2(0.5);                // de 0 a 1
uniform float raio = 1.0;                       // em alturas da tela
uniform float torto = 0.0;                      // muda a cada pose
uniform vec2 tela = vec2(1600.0, 720.0);
uniform vec4 cor : source_color = vec4(0.36, 0.22, 0.15, 1.0);

void fragment() {
	vec2 d = (UV - centro) * tela / tela.y;
	float a = atan(d.y, d.x);
	float r = raio * (1.0 + 0.035 * sin(a * 5.0 + torto * 2.1) + 0.025 * sin(a * 8.0 - torto * 1.3));
	float l = length(d) - r;
	float f = fwidth(l);
	// a beirada tem um cordao mais claro, como massa cortada com linha
	vec3 c = mix(cor.rgb * 1.45, cor.rgb, smoothstep(0.0, 0.035, l));
	COLOR = vec4(c, smoothstep(-f, f, l));
}
