// O céu do pesadelo: sol negro em eclipse com coroa e auréola partida, lua de sangue que escorre, e o Olho — que se
// abre devagar entre as nuvens e acompanha o jogador. Um domo, um shader. Abaixo do horizonte é o abismo.
// Panorama olhando para o norte (+Z): o Olho à esquerda (+X), o sol negro no centro, a lua à direita (-X).
import * as THREE from 'three';
import { U, pick } from './uniforms.js';
import { cur } from './moods.js';

const dirOf = (az, el) => { const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180; return new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); };
const EYE = dirOf(62, 14.5), MOON = dirOf(-54, 13);

export function createSky() {
  const u = { ...pick('uTime', 'uTile', 'uSunAt'), uTop: { value: cur.top }, uMid: { value: cur.mid }, uHor: { value: cur.hor }, uFogC: { value: cur.fog }, uCloud: { value: cur.cloud }, uGold: { value: cur.gold }, uBlood: { value: cur.blood },
    uMoonAt: { value: MOON }, uEyeAt: { value: EYE }, uSunR: { value: 0.16 }, uHalo: { value: 0 }, uEye: { value: new THREE.Vector4(0, 0, 0, 1) }, uUnison: { value: 1 } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false,
    vertexShader: /* glsl */`varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4( mat3( viewMatrix ) * position, 1.0 ); gl_Position = p.xyww; }`,
    fragmentShader: /* glsl */`varying vec3 vD; uniform vec3 uSunAt, uMoonAt, uEyeAt, uTop, uMid, uHor, uFogC, uCloud, uGold, uBlood; uniform vec4 uEye; uniform float uTime, uSunR, uHalo, uUnison; uniform sampler2D uTile;
      #define TAU 6.2831853
      float h21( vec2 p ){ p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
      vec2 local( vec3 d, vec3 at, float size ){ vec3 x = normalize( cross( vec3( 0.0, 1.0, 0.0 ), at ) ), y = cross( at, x ); return vec2( dot( d, x ), dot( d, y ) ) / size; }
      void main(){
        vec3 d = normalize( vD ); float y = d.y; vec3 bone = vec3( 0.86, 0.76, 0.62 );
        // abismo e abóbada
        vec3 c = mix( uHor, uMid, smoothstep( 0.0, 0.2, y ) ); c = mix( c, uTop, smoothstep( 0.2, 0.75, y ) );
        float ds = dot( d, uSunAt ); c *= 0.55 + 0.75 * smoothstep( -0.6, 1.0, ds );

        // ---- nuvens: camadas arrastadas que espiralam em volta do sol negro
        vec2 sp = local( d, uSunAt, uSunR ); float r = acos( clamp( ds, -1.0, 1.0 ) ) / uSunR; float an = atan( sp.x, sp.y ) / TAU; float lr = log2( max( r, 0.3 ) );
        vec2 q = d.xz / ( abs( y ) + 0.2 );
        float n1 = texture2D( uTile, q * 0.05 + vec2( uTime * 0.0016, uTime * 0.0006 ) ).g, n2 = texture2D( uTile, q * 0.14 + n1 * 0.22 - vec2( uTime * 0.0026, 0.0 ) ).g;
        float cloud = n1 * 0.6 + n2 * 0.4;
        float sw = texture2D( uTile, vec2( an * 2.0 + lr * 0.32 - uTime * 0.0022, lr * 0.24 + uTime * 0.004 ) ).g * 0.62 + texture2D( uTile, vec2( an * 5.0 + lr * 0.8 - uTime * 0.004, lr * 0.55 ) ).g * 0.38;
        float vortex = smoothstep( 9.0, 1.4, r ); cloud = mix( cloud, sw, vortex * 0.85 );
        float cl = smoothstep( 0.42, 0.7, cloud );

        // ---- estrelas de osso (às vezes piscam em uníssono)
        if ( y > 0.06 ) { vec2 s = vec2( atan( d.x, d.z ) * 30.0, asin( y ) * 36.0 ), id = floor( s ), f = fract( s ) - 0.5; float k = h21( id ); vec2 o = vec2( h21( id + 7.0 ), h21( id + 3.0 ) ) - 0.5;
          c += bone * smoothstep( 0.075, 0.0, length( f - o * 0.7 ) ) * step( 0.8, k ) * ( 0.25 + k * 0.6 ) * smoothstep( 0.06, 0.3, y ) * ( 1.0 - cl ) * uUnison; }

        // ---- lua de sangue, escorrendo
        vec2 mp = local( d, uMoonAt, 0.088 ); float md = dot( d, uMoonAt );
        if ( md > 0.7 ) { float mr = length( mp ); float cr = texture2D( uTile, mp * 0.085 + 0.4 ).g; float lim = sqrt( max( 0.0, 1.0 - mr * mr ) );
          vec3 mc = mix( vec3( 0.16, 0.005, 0.006 ), vec3( 0.95, 0.1, 0.055 ), ( 0.25 + 0.9 * smoothstep( 0.28, 0.68, cr ) ) * ( 0.35 + 0.65 * lim ) );
          c += vec3( 0.5, 0.03, 0.02 ) * ( pow( max( md, 0.0 ), 40.0 ) * 0.34 + exp( -abs( mr - 1.0 ) * 7.0 ) * 0.25 );
          float dr = texture2D( uTile, vec2( mp.x * 0.42 + 0.11, 0.3 ) ).g; float len = 0.4 + 5.0 * smoothstep( 0.5, 0.85, dr ); float under = -mp.y; // fios de sangue
          float drip = smoothstep( 0.44, 0.62, dr ) * step( abs( mp.x ), 0.93 ) * step( sqrt( max( 0.0, 1.0 - mp.x * mp.x ) ) - 0.06, under ) * smoothstep( len, 0.0, under - 0.6 );
          c = mix( c, vec3( 0.42, 0.012, 0.01 ), drip * 0.8 ); c = mix( c, mc, smoothstep( 1.0, 0.965, mr ) ); }

        // ---- corpo das nuvens: negras, com fio de ouro voltado para a coroa
        vec3 cc = uCloud * ( 0.25 + 1.0 * cloud ) + uGold * smoothstep( 0.62, 0.42, cloud ) * vortex * 0.22;
        c = mix( c, cc, cl * ( 0.5 + 0.25 * smoothstep( 0.0, 0.3, y ) ) * smoothstep( -0.02, 0.1, y ) * ( md > 0.7 ? smoothstep( 0.8, 1.6, length( mp ) ) * 0.6 + 0.4 : 1.0 ) );

        // ---- o sol negro
        if ( r < 14.0 ) {
          float ray = texture2D( uTile, vec2( an * 3.0 + 0.21, 0.13 + uTime * 0.0012 ) ).g * 0.55 + texture2D( uTile, vec2( an * 9.0 - uTime * 0.0016, 0.7 ) ).g * 0.45; float x = max( r - 1.0, 0.0 );
          float cor = exp( -x * 4.2 ) * 0.7 + exp( -x * mix( 1.9, 0.62, smoothstep( 0.36, 0.72, ray ) ) ) * 0.5 * smoothstep( 0.2, 0.75, ray );
          vec3 cg = mix( uGold, vec3( 1.0, 0.95, 0.8 ), exp( -x * 7.0 ) ); cg = mix( cg, mix( uGold, uBlood, 0.72 ), smoothstep( 0.3, 3.2, x ) );
          c += cg * cor * ( 1.0 - cl * 0.35 ); c += uBlood * exp( -x * 0.42 ) * 0.2;
          // auréola partida: aro fino, entalhes e lâminas girando devagar
          float ha = an - uTime * 0.0016, seg = fract( ha * 3.0 ); float broken = smoothstep( 0.02, 0.05, seg ) * smoothstep( 0.86, 0.82, seg ); float fw = fwidth( r ) * 1.2;
          float ringA = smoothstep( 0.012 + fw, 0.004, abs( r - 1.62 ) ) * broken; float ringB = smoothstep( 0.03 + fw, 0.012, abs( r - 1.72 ) ) * broken;
          float bl = abs( fract( ha * 24.0 ) - 0.5 ) * 2.0; float big = step( 0.5, fract( ha * 12.0 ) ); float L = 0.2 + 0.36 * big; float blade = step( 1.76, r ) * smoothstep( 0.0, 0.1, ( 1.0 - ( r - 1.76 ) / L ) * 0.42 - ( 1.0 - bl ) + 0.02 ) * step( r, 1.76 + L ) * broken;
          c += mix( uGold, vec3( 1.0, 0.92, 0.74 ), 0.35 ) * ( ringA * 0.5 + ringB * 0.85 + blade * 0.62 ) * ( 0.8 + 0.6 * uHalo );
          // disco e anel de diamante
          c = mix( c, vec3( 0.004, 0.002, 0.003 ), smoothstep( 1.0 + fw, 1.0 - fw, r ) ); c += vec3( 1.0, 0.9, 0.66 ) * exp( -abs( r - 1.0 ) * 38.0 ) * ( 0.7 + 0.4 * ray );
          float dia = length( sp - vec2( 0.707, 0.707 ) ); c += vec3( 1.0, 0.94, 0.8 ) * ( exp( -dia * 13.0 ) * 1.2 + exp( -dia * 4.0 ) * 0.14 );
        }

        // ---- o Olho
        float ed = dot( d, uEyeAt );
        if ( ed > 0.8 && uEye.w > 0.01 ) {
          vec2 e = local( d, uEyeAt, 0.33 ); float op = uEye.z; float w = max( 1.0 - e.x * e.x, 0.0 ); float up = ( 0.05 + op * 0.47 ) * pow( w, 0.72 ), lo = -( 0.03 + op * 0.31 ) * pow( w, 1.05 ); float yy = e.y - 0.06 * e.x;
          float in_ = min( up - yy, yy - lo ); float inside = smoothstep( 0.0, 0.028, in_ ) * step( abs( e.x ), 1.0 ); float veil = uEye.w * ( 1.0 - 0.28 * smoothstep( 0.5, 0.72, n2 ) );
          // órbita: dobras de nuvem em volta das pálpebras
          float o = length( vec2( e.x * 0.82, yy * 1.35 ) ); float fold = sin( o * 21.0 - n2 * 5.0 ) * 0.5 + 0.5; float orb = smoothstep( 1.45, 0.55, o );
          c = mix( c, mix( uTop * 0.7, uCloud * 1.5 + uGold * 0.05, fold * 0.6 ), orb * 0.72 * veil );
          // globo
          vec2 g = uEye.xy; vec2 ip = ( e - g - vec2( 0.0, 0.05 ) ) / 0.31; float ir = length( ip ), ia = atan( ip.x, ip.y ) / TAU;
          float vein = texture2D( uTile, e * vec2( 0.55, 0.8 ) + 0.2 ).a * smoothstep( 0.25, 0.95, abs( e.x ) + 0.15 );
          vec3 ec = mix( vec3( 0.3, 0.215, 0.15 ), vec3( 0.075, 0.012, 0.012 ), smoothstep( 0.2, 0.85, length( e * vec2( 1.0, 1.5 ) ) ) ); ec = mix( ec, vec3( 0.36, 0.008, 0.008 ), vein * 0.7 );
          float fib = texture2D( uTile, vec2( ia * 7.0, ir * 0.09 + 0.2 ) ).g * 0.6 + texture2D( uTile, vec2( ia * 17.0, ir * 0.05 ) ).g * 0.4;
          vec3 irc = mix( vec3( 0.34, 0.1, 0.015 ), uGold * 1.15, smoothstep( 0.3, 0.7, fib ) * smoothstep( 1.05, 0.45, ir ) ); irc += vec3( 1.0, 0.86, 0.55 ) * exp( -abs( ir - 0.46 ) * 11.0 ) * 0.7; irc *= smoothstep( 1.02, 0.82, ir ) * 0.92 + 0.08;
          ec = mix( ec, irc, smoothstep( 1.0, 0.95, ir ) ); float pu = length( ip * vec2( 1.9, 0.92 ) ); ec = mix( ec, vec3( 0.004, 0.001, 0.002 ), smoothstep( 0.44, 0.4, pu ) );
          ec += vec3( 1.0, 0.92, 0.75 ) * smoothstep( 0.11, 0.05, length( ip - vec2( 0.34, 0.36 ) ) ) * 0.8;
          ec *= 0.38 + 0.75 * smoothstep( 0.0, 0.22, up - yy ); // sombra da pálpebra
          c = mix( c, ec, inside * veil );
          float rimL = exp( -abs( in_ ) * 60.0 ) * step( abs( e.x ), 1.02 ); c += uGold * rimL * 0.6 * veil * ( 0.35 + 0.65 * op );
          // cílios: lâminas de luz
          float la = abs( fract( e.x * 9.0 + ( yy - up ) * e.x * 2.2 ) - 0.5 ) * 2.0; float lh = yy - up; float lash = smoothstep( 0.0, 0.16, ( 1.0 - lh / ( 0.24 * w + 0.02 ) ) * 0.34 - ( 1.0 - la ) ) * step( 0.0, lh ) * step( abs( e.x ), 0.97 ); c += uGold * lash * 0.4 * veil * op;
          // lágrima
          float tr = abs( e.x - g.x - 0.06 ) - 0.016; float ty = lo - yy; c = mix( c, vec3( 0.6, 0.02, 0.012 ), smoothstep( 0.012, -0.004, tr ) * step( 0.0, ty ) * smoothstep( 0.85, 0.1, ty ) * op * veil );
        }
        // horizonte dissolve no abismo
        c = mix( uFogC, c, smoothstep( -0.05, 0.1, y ) ); c *= mix( 0.42, 1.0, smoothstep( -0.55, -0.02, y ) );
        gl_FragColor = vec4( c, 1.0 );
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  const mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(10, 3), mat); mesh.name = 'ceu'; mesh.frustumCulled = false; mesh.renderOrder = 5; mesh.matrixAutoUpdate = false;
  // comportamento do Olho
  const ex = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), EYE).normalize(); let open = 0, gx = 0, gy = 0, t0 = 0, blink = 0, nextBlink = 9, uni = 1;
  return { mesh, u,
    /** px,pz: posição do jogador normalizada pela zona (-1..1) */
    update(dt, px, pz) {
      t0 += dt; u.uSunR.value = cur.sunR; u.uHalo.value = cur.halo;
      const cyc = t0 % 64, want = cyc < 3 ? 0 : cyc < 54 ? 1 : 0; open += (want - open) * (1 - Math.exp(-dt * (want ? 0.28 : 0.6)));
      if (t0 > nextBlink) { blink = 1; nextBlink = t0 + 6 + (Math.sin(t0 * 7.1) * 0.5 + 0.5) * 11; } blink = Math.max(0, blink - dt * 3.2);
      const tx = Math.max(-0.42, Math.min(0.42, (px * ex.x + pz * ex.z) * 0.62)) + Math.sin(t0 * 0.23) * 0.03, ty = -0.075 + Math.sin(t0 * 0.17) * 0.015, k = 1 - Math.exp(-dt * 1.6); gx += (tx - gx) * k; gy += (ty - gy) * k;
      u.uEye.value.set(gx, gy, open * (1 - Math.sin(blink * Math.PI) * 0.94), cur.eye);
      uni = t0 % 23 > 22.4 ? 0.05 : Math.min(1, uni + dt * 1.2); u.uUnison.value = uni;
    },
    /** dev: força a abertura do Olho */ force(o) { open = o; t0 = 20; gx = 0; } };
}
