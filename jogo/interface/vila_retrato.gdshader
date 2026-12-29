// O bicho dentro do botao redondo: embaixo segue o circulo, em cima a orelha pode sair para fora.
shader_type canvas_item;

uniform float raio = 0.47;                      // do circulo, em partes da figura
uniform vec2 meio = vec2(0.5, 0.5);

void fragment() {
	vec2 d = UV - meio;
	float fora = d.y > 0.0 ? length(d) : abs(d.x);
	COLOR.a *= 1.0 - smoothstep(raio - 0.008, raio + 0.008, fora);
}
