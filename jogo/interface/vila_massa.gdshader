// Marca de dedo nas telas: a mesma textura da massinha, bem de leve, em cima da cor do painel.
shader_type canvas_item;

uniform sampler2D relevo : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float forca = 0.16;
uniform float tamanho = 460.0;                  // pontos da tela por volta da textura

varying vec2 lugar;

void vertex() {
	lugar = VERTEX;
}

void fragment() {
	vec2 n = texture(relevo, lugar / tamanho).rg - vec2(0.5);
	COLOR.rgb *= 1.0 + dot(n, vec2(0.5, 0.9)) * forca * 2.0;
}
