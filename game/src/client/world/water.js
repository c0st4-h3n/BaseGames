// Água escura do charco: margem macia pela altura do chão, ondulação, reflexo do céu/lua e das luzes falsas.
import * as THREE from 'three';
import { pick } from './uniforms.js';
import { GRID_UV } from './textures.js';
import { cur } from './moods.js';

export function createWater(list, hn, moonAt) {
  if (!list.length) return null;
  const group = new THREE.Group(); group.name = 'agua';
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: true,
    uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), ...pick('uTime', 'uHalf', 'uTile', 'uHeight', 'uLight', 'uFlick', 'uMoonCol', 'uShadow'), uHN: { value: hn }, uMoonAt: moonAt, uHor: { value: cur.hor }, uTop: { value: cur.mid }, uMoonC: { value: cur.moon } },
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
        vec3 N = normalize( vec3( ( n1 - n1x + n2 - n2x ) * 0.8, 1.0, ( n1 + n2 - 1.0 ) * 0.2 ) );
        vec3 V = normalize( cameraPosition - vW ), R = reflect( -V, N ); R.y = abs( R.y );
        float fr = 0.06 + 0.94 * pow( 1.0 - max( dot( V, N ), 0.0 ), 4.0 );
        vec3 sky = mix( uHor, uTop, smoothstep( 0.0, 0.5, R.y ) ) * 1.15;
        vec3 body = mix( vec3( 0.012, 0.05, 0.045 ), vec3( 0.003, 0.014, 0.018 ), smoothstep( 0.0, 0.5, deep ) );
        vec3 c = mix( body, sky, fr * 0.85 );
        float sp = pow( max( dot( R, uMoonAt ), 0.0 ), 260.0 ); c += uMoonC * sp * 0.55;
        vec2 luv = ( vW.xz + N.xz * 5.0 - V.xz * 1.6 ) / ( 2.0 * uHalf ) + 0.5; c += texture2D( uLight, luv ).rgb * uFlick * ( 0.16 + 0.5 * fr );
        // espuma/lodo na margem e anéis lentos
        float shore = smoothstep( 0.16, 0.0, deep + ( n1 - 0.5 ) * 0.12 ); c = mix( c, vec3( 0.06, 0.16, 0.11 ), shore * 0.55 );
        float scum = smoothstep( 0.6, 0.72, texture2D( uTile, vW.xz / 17.0 + t * 0.1 ).g ) * smoothstep( 0.45, 0.6, texture2D( uTile, vW.xz / 3.1 ).b ); c = mix( c, vec3( 0.045, 0.11, 0.05 ), scum * 0.7 );
        gl_FragColor = vec4( c, smoothstep( 0.0, 0.1, deep ) * 0.93 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  for (const w of list) { const m = new THREE.Mesh(new THREE.CircleGeometry(w.r + 14, 40).rotateX(-Math.PI / 2), mat); m.position.set(w.x, w.y, w.z); m.updateMatrix(); m.matrixAutoUpdate = false; m.renderOrder = 6; group.add(m); }
  return { group, dispose() { group.children.forEach((m) => m.geometry.dispose()); mat.dispose(); } };
}
