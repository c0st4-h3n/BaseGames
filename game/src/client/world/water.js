// Sangue parado do charco: espelho vermelho-escuro com a coroa do sol negro refletida, margem macia, ondulação lenta.
import * as THREE from 'three';
import { pick } from './uniforms.js';
import { GRID_UV } from './textures.js';
import { cur } from './moods.js';

export function createWater(list, hn, moonAt) {
  if (!list.length) return null;
  const group = new THREE.Group(); group.name = 'agua';
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...pick('uTime', 'uHalf', 'uTile', 'uHeight', 'uLight', 'uFlick', 'uMoonCol', 'uShadow'), uHN: { value: hn }, uMoonAt: moonAt, uHor: { value: cur.hor }, uTop: { value: cur.mid }, uMoonC: { value: cur.gold } },
    vertexShader: /* glsl */`varying vec3 vW; varying float vDeep;
      #include <fog_pars_vertex>
      uniform float uHalf; ${GRID_UV}
      void main(){ vec4 w = modelMatrix * vec4( position, 1.0 ); vW = w.xyz; vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */`varying vec3 vW; uniform float uTime, uHalf, uFlick; uniform sampler2D uTile, uLight, uShadow; uniform vec3 uMoonAt, uHor, uTop, uMoonC, uMoonCol; ${GRID_UV}
      #include <common>
      #include <fog_pars_fragment>
      void main(){
        float deep = vW.y - groundInfo( vW.xz ).x; if ( deep < 0.0 ) discard;
        vec2 a = vW.xz / 7.0; float t = uTime * 0.02;
        float n1 = texture2D( uTile, a + vec2( t, t * 0.6 ) ).g, n2 = texture2D( uTile, a * 1.7 - vec2( t * 0.8, t * 1.1 ) ).g;
        float n1x = texture2D( uTile, a + vec2( t + 0.012, t * 0.6 ) ).g, n2x = texture2D( uTile, a * 1.7 - vec2( t * 0.8 - 0.012, t * 1.1 ) ).g;
        vec3 N = normalize( vec3( ( n1 - n1x + n2 - n2x ) * 0.4, 1.0, ( n1 + n2 - 1.0 ) * 0.07 ) );
        vec3 V = normalize( cameraPosition - vW ), R = reflect( -V, N ); R.y = abs( R.y );
        float fr = 0.06 + 0.94 * pow( 1.0 - max( dot( V, N ), 0.0 ), 4.0 );
        vec3 sky = mix( uHor, uTop, smoothstep( 0.0, 0.5, R.y ) ) * 1.1;
        vec3 body = mix( vec3( 0.17, 0.008, 0.009 ), vec3( 0.045, 0.002, 0.004 ), smoothstep( 0.0, 0.5, deep ) );
        vec3 c = mix( body, sky, fr * 0.85 );
        vec3 Rs = normalize( vec3( R.x, R.y * 0.55 + uMoonAt.y * 0.45, R.z ) ); float sd = acos( clamp( dot( Rs, uMoonAt ), -1.0, 1.0 ) );
        c += uMoonC * ( exp( -abs( sd - 0.17 ) * 26.0 ) * 0.9 + exp( -sd * 5.0 ) * 0.22 ) * ( 0.3 + fr ); c *= mix( 0.25, 1.0, smoothstep( 0.1, 0.17, sd ) ); // o aro do eclipse no espelho
        vec2 luv = ( vW.xz + N.xz * 1.4 - V.xz * 1.6 ) / ( 2.0 * uHalf ) + 0.5; c += texture2D( uLight, luv ).rgb * uFlick * ( 0.05 + 0.4 * fr );
        // espuma vermelha na margem e pétalas à deriva
        float shore = smoothstep( 0.16, 0.0, deep + ( n1 - 0.5 ) * 0.12 ); c = mix( c, vec3( 0.3, 0.035, 0.03 ), shore * 0.6 );
        float scum = smoothstep( 0.6, 0.72, texture2D( uTile, vW.xz / 17.0 + t * 0.1 ).g ) * smoothstep( 0.45, 0.6, texture2D( uTile, vW.xz / 3.1 ).b ); c = mix( c, vec3( 0.5, 0.02, 0.02 ), scum * 0.55 );
        gl_FragColor = vec4( c, smoothstep( 0.0, 0.1, deep ) * 0.93 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  for (const w of list) { const m = new THREE.Mesh(new THREE.CircleGeometry(w.r + 14, 40).rotateX(-Math.PI / 2), mat); m.position.set(w.x, w.y, w.z); m.updateMatrix(); m.matrixAutoUpdate = false; m.renderOrder = 6; group.add(m); }
  return { group, dispose() { group.children.forEach((m) => m.geometry.dispose()); mat.dispose(); } };
}
