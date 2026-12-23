// Uniforms compartilhados por todos os materiais do mundo (um único objeto por valor: atualizar aqui atualiza tudo).
import * as THREE from 'three';

const px = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); px.needsUpdate = true;
const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true;
export const BLACK_TEX = px, WHITE_TEX = white;

export const U = {
  uTime: { value: 0 },
  uFlick: { value: 1 },                         // tremor das luzes de fogo
  uHalf: { value: 100 },                        // meia-extensão da zona (coordenada das texturas de zona)
  uLight: { value: px },                        // mapa de luz falsa (RGB linear, half float)
  uShadow: { value: white },                    // R = sombra do luar projetada, G = oclusão de contato
  uHeight: { value: px },                       // R = altura, G = densidade de grama
  uSplat: { value: px },                        // pesos do chão
  uTile: { value: px },                         // padrões repetidos
  uPlayer: { value: new THREE.Vector3(0, -999, 0) },
  uMoonDir: { value: new THREE.Vector3(0, 1, 0) },
  uMoonCol: { value: new THREE.Color(1, 1, 1) }, // cor*intensidade/PI
  uSkyCol: { value: new THREE.Color(1, 1, 1) },
  uGndCol: { value: new THREE.Color(1, 1, 1) },
  uMist: { value: new THREE.Color(0, 0, 0) },   // cor da névoa rasteira
  uMistAmt: { value: 0 },
  uWind: { value: 1 },
  uCamRight: { value: new THREE.Vector3(1, 0, 0) },
  uPix: { value: 600 },                         // altura do alvo em px / (2*tan(fov/2)) para tamanho de pontos
  uGold: { value: new THREE.Color(1, 0.6, 0.2) }, // ouro da coroa do sol negro
  uHor: { value: new THREE.Color(0.1, 0, 0) },    // horizonte (reflexos)
  uSunAt: { value: new THREE.Vector3(0, 0.25, 0.97) }, // direção do sol negro no céu (norte)
};
export const pick = (...names) => Object.fromEntries(names.map((n) => [n, U[n]]));

/** GLSL: luz falsa vinda do mapa de luz, com direção estimada pelo gradiente (para vértices). */
export const LIGHT_GLSL = /* glsl */`
uniform sampler2D uLight; uniform float uHalf, uFlick;
vec3 worldGlow( vec3 wp, vec3 n, float baseY ) {
  vec2 uv = wp.xz / ( 2.0 * uHalf ) + 0.5;
  float e = 1.1 / ( 2.0 * uHalf );
  vec3 c = texture2D( uLight, uv ).rgb;
  const vec3 W = vec3( 0.4, 0.4, 0.2 );
  float gx = dot( texture2D( uLight, uv + vec2( e, 0.0 ) ).rgb - texture2D( uLight, uv - vec2( e, 0.0 ) ).rgb, W );
  float gz = dot( texture2D( uLight, uv + vec2( 0.0, e ) ).rgb - texture2D( uLight, uv - vec2( 0.0, e ) ).rgb, W );
  float m = dot( c, W ) + 0.02;
  vec3 l = normalize( vec3( gx / m, 0.16 + 0.3 * clamp( ( 3.0 - ( wp.y - baseY ) ) / 3.0, -0.4, 1.0 ), gz / m ) );
  float d = clamp( dot( n, l ) * 0.6 + 0.4, 0.0, 1.0 );
  float h = clamp( 1.0 - ( wp.y - baseY - 2.6 ) / 6.5, 0.0, 1.0 );
  return c * uFlick * ( 0.12 + 0.95 * d * d ) * h * h;
}`;
