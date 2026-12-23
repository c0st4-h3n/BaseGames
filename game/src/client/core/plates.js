// Placas de nome/vida, marcadores de missão e sombras-blob: 1 draw call para TODAS as placas e 1 para todas as sombras.
// Os textos ficam num atlas; cada placa ocupa uma célula, redesenhada só quando nome/nível mudam. As barras de vida são
// desenhadas no shader a partir de atributos por instância (nada de texto novo quando a vida muda).
import * as THREE from 'three';

const ATLAS = 1024, CW = 256, CH = 64, COLS = 4, ROWS = 15, SLOTS = COLS * ROWS, MAX = 96, ST = 16;
const FONT = '"VC Barlow", "Trebuchet MS", "Segoe UI", Roboto, system-ui, sans-serif';
export const MARK = { ready: 0, available: 1, active: 2 };

export class Plates {
  constructor(renderer, overlay) {
    this.renderer = renderer;
    this.atlas = new THREE.DataTexture(new Uint8Array(ATLAS * ATLAS * 4), ATLAS, ATLAS, THREE.RGBAFormat);
    this.atlas.minFilter = this.atlas.magFilter = THREE.LinearFilter; this.atlas.generateMipmaps = false; this.atlas.needsUpdate = true;
    this.cv = document.createElement('canvas'); this.cv.width = CW; this.cv.height = CH; this.g = this.cv.getContext('2d', { willReadFrequently: false });
    this.src = new THREE.CanvasTexture(this.cv); this.src.flipY = false;
    this.owner = new Array(SLOTS).fill(null); // view dona da célula
    this.dst = new THREE.Vector2();
    this.data = new Float32Array(MAX * ST);
    this.buf = new THREE.InstancedInterleavedBuffer(this.data, ST, 1); this.buf.setUsage(THREE.DynamicDrawUsage);
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('iPos', new THREE.InterleavedBufferAttribute(this.buf, 3, 0)); g.setAttribute('iSize', new THREE.InterleavedBufferAttribute(this.buf, 2, 3));
    g.setAttribute('iUv', new THREE.InterleavedBufferAttribute(this.buf, 4, 5)); g.setAttribute('iPar', new THREE.InterleavedBufferAttribute(this.buf, 4, 9)); g.setAttribute('iCol', new THREE.InterleavedBufferAttribute(this.buf, 3, 13));
    g.instanceCount = 0; this.geo = g;
    this.uView = { value: new THREE.Vector2(1, 1) };
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: { uAtlas: { value: this.atlas }, uView: this.uView }, transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
      vertexShader: `attribute vec3 iPos; attribute vec2 iSize; attribute vec4 iUv; attribute vec4 iPar; attribute vec3 iCol; uniform vec2 uView;
        varying vec2 vUv; varying vec2 vQ; varying vec4 vPar; varying vec3 vCol; varying vec2 vSize;
        void main(){ vQ = vec2( position.x + 0.5, 1.0 - position.y ); vUv = iUv.xy + iUv.zw * vQ; vPar = iPar; vCol = iCol; vSize = iSize;
          vec4 c = projectionMatrix * viewMatrix * vec4( iPos, 1.0 );
          vec2 s = ( c.xy / c.w * 0.5 + 0.5 ) * uView; s = floor( s ) + position.xy * iSize; // encaixa no pixel: texto não treme
          c.xy = ( s / uView * 2.0 - 1.0 ) * c.w; gl_Position = c; }`,
      // iPar: x alpha, y vida (-1 = sem barra), z vida "atrasada" (rastro claro do dano), w destaque
      fragmentShader: `uniform sampler2D uAtlas; varying vec2 vUv; varying vec2 vQ; varying vec4 vPar; varying vec3 vCol; varying vec2 vSize;
        void main(){ vec4 t = texture2D( uAtlas, vUv );
          if ( vPar.y >= 0.0 ) {
            vec2 p = vQ * vec2( 256.0, 64.0 ); vec2 hs = vec2( 78.0, 6.0 ); vec2 q = abs( p - vec2( 128.0, 54.0 ) ) - hs + 3.0;
            float d = length( max( q, 0.0 ) ) + min( max( q.x, q.y ), 0.0 ) - 3.0; float aa = 256.0 / vSize.x;
            float outer = 1.0 - smoothstep( 1.6, 1.6 + aa, d ), inner = 1.0 - smoothstep( -1.0, -1.0 + aa, d );
            float x = ( p.x - 51.0 ) / 154.0;
            vec3 bar = vec3( 0.07, 0.07, 0.1 );
            bar = mix( bar, vec3( 1.0, 0.86, 0.66 ), step( x, vPar.z ) );
            vec3 fill = vCol * ( 1.12 - 0.5 * smoothstep( 48.0, 60.0, p.y ) ); fill += 0.16 * ( 1.0 - smoothstep( 49.0, 52.0, p.y ) );
            bar = mix( bar, fill, step( x, vPar.y ) * step( 0.0001, vPar.y ) );
            vec3 edge = mix( vec3( 0.02, 0.02, 0.035 ), vec3( 0.95, 0.85, 0.6 ), vPar.w );
            t = mix( t, vec4( mix( edge, bar, inner ), 1.0 ), outer );
          }
          t.a *= vPar.x; if ( t.a < 0.01 ) discard; gl_FragColor = vec4( t.rgb, t.a ); }`,
    }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; overlay.add(this.mesh);
    this.n = 0; this.markersDone = false;
    document.fonts?.load?.(`700 25px ${FONT}`).then(() => this.reset()).catch(() => {}); // a fonte da UI chegou: redesenha os textos
    renderer.domElement.addEventListener('webglcontextrestored', () => { this.reset(); this.markersDone = false; });
  }
  reset() { this.owner.fill(null); }
  _upload(x, y) { this.dst.set(x, y); this.renderer.copyTextureToTexture(this.src, this.atlas, null, this.dst); }
  _markers() {
    this.markersDone = true; const g = this.g;
    const kinds = [['?', '#fff3b8', '#f0a81c', '#5a2c00'], ['!', '#fff3b8', '#f0a81c', '#5a2c00'], ['?', '#d8dbe4', '#8b909e', '#22242c']];
    g.clearRect(0, 0, CW, CH); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 54px Georgia, "Times New Roman", serif`; g.lineJoin = 'round';
    kinds.forEach(([ch, a, b, o], i) => {
      const x = 32 + i * 64, gr = g.createLinearGradient(0, 8, 0, 56); gr.addColorStop(0, a); gr.addColorStop(1, b);
      g.shadowColor = i === 2 ? 'rgba(0,0,0,.6)' : 'rgba(255,170,40,.75)'; g.shadowBlur = 7; g.lineWidth = 8; g.strokeStyle = o; g.strokeText(ch, x, 34); g.shadowBlur = 0; g.fillStyle = gr; g.fillText(ch, x, 34);
    });
    this._upload(0, ROWS * CH);
  }
  /** Garante a célula do texto da view (label: {key, name, level, title, color, tag}). Devolve o índice, ou -1. */
  ensure(v, label) {
    let s = v.slot; if (s >= 0 && this.owner[s] === v && v.slotKey === label.key) return s;
    if (!(s >= 0 && this.owner[s] === v)) {
      s = this.owner.indexOf(null);
      if (s < 0) { let far = -1; for (let i = 0; i < SLOTS; i++) { const o = this.owner[i]; if (!o.plateOn && o.dist > far) { far = o.dist; s = i; } } if (s < 0) return -1; this.owner[s].slot = -1; }
      this.owner[s] = v; v.slot = s;
    }
    v.slotKey = label.key; this._draw(label); this._upload((s % COLS) * CW, Math.floor(s / COLS) * CH);
    return s;
  }
  release(v) { if (v.slot >= 0 && this.owner[v.slot] === v) this.owner[v.slot] = null; v.slot = -1; }
  _draw(l) {
    const g = this.g; g.clearRect(0, 0, CW, CH); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round'; g.shadowBlur = 0;
    const lvl = l.level ? `${l.level}` : '', big = l.tag ? 30 : 28; let fs = big, wl = 0, wn = 0, gap = lvl ? 8 : 0; const icon = l.tag ? 20 : 0;
    for (; fs > 13; fs--) { g.font = `700 ${fs - 3}px ${FONT}`; wl = lvl ? g.measureText(lvl).width : 0; g.font = `700 ${fs}px ${FONT}`; wn = g.measureText(l.name).width; if (wn + wl + gap + icon <= 246) break; }
    const y = l.title ? 25 : 38; let x = (CW - (wn + wl + gap + icon)) / 2;
    const text = (s, px, py, c, lw) => { g.lineWidth = lw; g.strokeStyle = 'rgba(5,6,10,.88)'; g.strokeText(s, px, py); g.fillStyle = c; g.fillText(s, px, py); };
    if (l.tag) { // losango (elite) ou coroa de chifres (chefe)
      const cx = x + 7, cy = y - 9; g.beginPath();
      if (l.tag === 'boss') { g.moveTo(cx - 9, cy - 8); g.lineTo(cx - 4, cy - 1); g.lineTo(cx, cy - 10); g.lineTo(cx + 4, cy - 1); g.lineTo(cx + 9, cy - 8); g.lineTo(cx + 6, cy + 8); g.lineTo(cx - 6, cy + 8); } else { g.moveTo(cx, cy - 9); g.lineTo(cx + 7, cy); g.lineTo(cx, cy + 9); g.lineTo(cx - 7, cy); }
      g.closePath(); g.lineWidth = 5; g.strokeStyle = 'rgba(5,6,10,.88)'; g.stroke(); g.fillStyle = l.tag === 'boss' ? '#ffb23e' : '#d9a6ff'; g.fill(); x += icon;
    }
    if (lvl) { g.font = `700 ${fs - 3}px ${FONT}`; text(lvl, x, y, '#ffd98a', 5); x += wl + gap; }
    g.font = `700 ${fs}px ${FONT}`; text(l.name, x, y, l.color, 5.5);
    if (l.title) { g.font = `600 19px ${FONT}`; g.textAlign = 'center'; text(l.title, CW / 2, 46, '#d9c9a0', 4.5); }
  }
  begin(size) { this.n = 0; this.uView.value.copy(size); if (!this.markersDone) this._markers(); }
  plate(v, x, y, z, w, alpha, hp, lag, col, focus) {
    if (this.n >= MAX) return; const d = this.data, o = this.n++ * ST, s = v.slot;
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = w; d[o + 4] = w / 4; d[o + 5] = (s % COLS) / COLS; d[o + 6] = Math.floor(s / COLS) * CH / ATLAS; d[o + 7] = 1 / COLS; d[o + 8] = CH / ATLAS;
    d[o + 9] = alpha; d[o + 10] = hp; d[o + 11] = lag; d[o + 12] = focus; d[o + 13] = col[0]; d[o + 14] = col[1]; d[o + 15] = col[2];
  }
  marker(kind, x, y, z, w, alpha) {
    if (this.n >= MAX) return; const d = this.data, o = this.n++ * ST;
    d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = w; d[o + 4] = w; d[o + 5] = kind * 64 / ATLAS; d[o + 6] = ROWS * CH / ATLAS; d[o + 7] = 64 / ATLAS; d[o + 8] = 64 / ATLAS; d[o + 9] = alpha; d[o + 10] = -1; d[o + 11] = d[o + 12] = d[o + 13] = d[o + 14] = d[o + 15] = 0;
  }
  end() { this.geo.instanceCount = this.n; this.mesh.visible = this.n > 0; this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, this.n * ST); this.buf.needsUpdate = true; }
}

const SMAX = 128, SS = 8;
/** Sombras-blob inclinadas pelo terreno. */
export class Shadows {
  constructor(scene) {
    this.data = new Float32Array(SMAX * SS); this.buf = new THREE.InstancedInterleavedBuffer(this.data, SS, 1); this.buf.setUsage(THREE.DynamicDrawUsage);
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, -1, -1, 0, 1, 1, 0, 1, 1, 0, -1]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('iPos', new THREE.InterleavedBufferAttribute(this.buf, 3, 0)); g.setAttribute('iPar', new THREE.InterleavedBufferAttribute(this.buf, 4, 3)); g.instanceCount = 0; this.geo = g;
    this.mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, toneMapped: false,
      vertexShader: `attribute vec3 iPos; attribute vec4 iPar; varying vec2 vP; varying float vA; void main(){ vP = position.xz; vA = iPar.y; vec2 o = position.xz * iPar.x; gl_Position = projectionMatrix * viewMatrix * vec4( iPos.x + o.x, iPos.y + dot( o, iPar.zw ) + 0.045, iPos.z + o.y, 1.0 ); }`,
      fragmentShader: `varying vec2 vP; varying float vA; void main(){ float r = length( vP ); float a = ( 1.0 - smoothstep( 0.15, 1.0, r ) ) * vA; if ( a < 0.004 ) discard; gl_FragColor = vec4( 0.004, 0.005, 0.012, a ); }`,
    }));
    this.mesh.name = 'blobs'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; scene.add(this.mesh); this.n = 0;
  }
  begin() { this.n = 0; }
  add(x, y, z, r, a, sx, sz) { if (this.n >= SMAX) return; const d = this.data, o = this.n++ * SS; d[o] = x; d[o + 1] = y; d[o + 2] = z; d[o + 3] = r; d[o + 4] = a; d[o + 5] = sx; d[o + 6] = sz; }
  end() { this.geo.instanceCount = this.n; this.mesh.visible = this.n > 0; this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, this.n * SS); this.buf.needsUpdate = true; }
}
