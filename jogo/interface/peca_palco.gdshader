// O palco so desenha a faixa que aparece; dali para a direita, embaixo do painel, a ultima coluna se repete.
shader_type canvas_item;

uniform float ate = 1.0;                        // que pedaco da largura foi desenhado

void fragment() {
	COLOR = texture(TEXTURE, vec2(min(UV.x / ate, 1.0 - TEXTURE_PIXEL_SIZE.x * 0.5), UV.y));
}
