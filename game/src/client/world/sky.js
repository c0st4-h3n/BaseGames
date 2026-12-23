// Céu: domo único em shader (gradiente, lua, estrelas, nuvens finas e silhuetas de serra/mata no horizonte).
import * as THREE from 'three';
import { U, pick } from './uniforms.js';
import { cur } from './moods.js';

export function createSky() {
  const u = { ...pick('uTime', 'uTile'), uMoonAt: { value: new THREE.Vector3(0, 0.4, 1).normalize() }, uTop: { value: cur.top }, uMid: { value: cur.mid }, uHor: { value: cur.hor }, uFogC: { value: cur.fog }, uCloud: { value: cur.cloud }, uMoonC: { value: cur.moon }, uGlowC: { value: cur.moonGlow }, uSil: { value: cur.sil }, uAmt: { value: new THREE.Vector3() }, uDens: { value: 0.01 } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false,
    vertexShader: /* glsl */`varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4( mat3( viewMatrix ) * position, 1.0 ); gl_Position = p.xyww; }`,
    fragmentShader: /* glsl */`varying vec3 vD; uniform vec3 uMoonAt, uTop, uMid, uHor, uFogC, uCloud, uMoonC, uGlowC, uSil, uAmt; uniform float uTime, uDens; uniform sampler2D uTile;
      float h21( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
      void main(){
        vec3 d = normalize( vD ); float y = d.y;
        vec3 c = mix( uHor, uMid, smoothstep( 0.02, 0.3, y ) ); c = mix( c, uTop, smoothstep( 0.22, 0.85, y ) );
        float md = max( dot( d, uMoonAt ), 0.0 );
        c += uGlowC * ( pow( md, 7.0 ) * 0.20 + pow( md, 60.0 ) * 0.42 );
        // estrelas em malha esférica barata
        if ( uAmt.y > 0.01 && y > 0.05 ) {
          vec2 sp = vec2( atan( d.x, d.z ) * 34.0, asin( y ) * 42.0 ), id = floor( sp ), f = fract( sp ) - 0.5; float r = h21( id );
          vec2 o = vec2( h21( id + 7.0 ), h21( id + 3.0 ) ) - 0.5; float tw = 0.65 + 0.35 * sin( uTime * ( 1.0 + r * 3.0 ) + r * 40.0 );
          c += vec3( 0.8, 0.88, 1.0 ) * smoothstep( 0.085, 0.0, length( f - o * 0.7 ) ) * step( 0.72, r ) * tw * smoothstep( 0.05, 0.35, y ) * uAmt.y * ( 0.35 + r );
        }
        // lua
        vec3 mx = normalize( cross( vec3( 0.0, 1.0, 0.0 ), uMoonAt ) ), my = cross( uMoonAt, mx ); vec2 mp = vec2( dot( d, mx ), dot( d, my ) ) / 0.062;
        float disc = smoothstep( 1.0, 0.94, length( mp ) ) * step( 0.0, dot( d, uMoonAt ) );
        float cr = texture2D( uTile, mp * 0.09 + 0.4 ).g; float moonShade = 0.72 + 0.45 * smoothstep( 0.3, 0.65, cr );
        // nuvens projetadas num plano
        vec2 q = d.xz / ( abs( y ) + 0.16 );
        float n = texture2D( uTile, q * 0.045 + vec2( uTime * 0.0011, 0.0 ) ).g * 0.62 + texture2D( uTile, q * 0.13 - vec2( uTime * 0.0021, uTime * 0.0008 ) ).g * 0.38;
        float cl = smoothstep( 0.44, 0.72, n ) * smoothstep( 0.0, 0.18, y ) * uAmt.x;
        c = mix( c, uMoonC * moonShade * 1.25, disc * uAmt.z * ( 1.0 - cl * 0.65 ) );
        vec3 cc = uCloud * ( 0.45 + 0.8 * n ) + uGlowC * pow( md, 5.0 ) * 0.75;
        c = mix( c, cc, cl * 0.62 );
        // serras ao longe, em duas camadas, dissolvidas na névoa
        float a = atan( d.x, d.z ) / 6.2831853;
        float m1 = 0.035 + 0.13 * texture2D( uTile, vec2( a * 1.0 + 0.13, 0.27 ) ).g + 0.02 * texture2D( uTile, vec2( a * 6.0, 0.7 ) ).g;
        float m2 = -0.01 + 0.10 * texture2D( uTile, vec2( a * 2.0 + 0.55, 0.61 ) ).g + 0.03 * texture2D( uTile, vec2( a * 11.0, 0.13 ) ).g;
        c = mix( c, mix( uFogC, uSil, 0.45 + y * 2.0 ), smoothstep( 0.004, -0.004, y - m1 ) * 0.8 );
        c = mix( c, mix( uFogC, uSil, 0.7 ), smoothstep( 0.004, -0.004, y - m2 ) * 0.85 );
        c = mix( uFogC, c, smoothstep( -0.03, 0.15 + uDens * 3.0, y ) );
        gl_FragColor = vec4( c, 1.0 );
        #include <colorspace_fragment>
      }` });
  const mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(10, 3), mat); mesh.name = 'ceu'; mesh.frustumCulled = false; mesh.renderOrder = 5; mesh.matrixAutoUpdate = false;
  return { mesh, u, update() { u.uAmt.value.set(cur.cloudAmt, cur.stars, cur.moonAmt); u.uDens.value = cur.dens; } };
}
