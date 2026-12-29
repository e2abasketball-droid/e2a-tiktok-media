// E2A Sports Engine · tactical: paint shared by all modules. Light is laid over the picture with a little more taken away than added, so orange stays orange on
// a blue court. Lines keep a least width in pixels: a phone shows every line. Everything reads the depth of the scene, so players hide what is behind them.
import * as THREE from 'three';
export const PX = {value: 1.4};
const LIB = /* glsl */ `varying vec2 vQ; uniform vec3 uC; uniform float uA, uK, uPx;
  float cov(float d) { float a = fwidth(d) + 1e-5; return clamp(0.5 - d / a, 0.0, 1.0); }
  float line(float d, float h) { float a = max(fwidth(d), 1e-5); h = max(h, uPx * a); return clamp((min(d + 0.5 * a, h) - max(d - 0.5 * a, -h)) / a, 0.0, 1.0); }
`;
export const paint = (body: string, u: Record<string, {value: unknown}> = {}, o: Partial<THREE.ShaderMaterialParameters> = {}, decl = '') => new THREE.ShaderMaterial({
  vertexShader: 'varying vec2 vQ; attribute vec2 q; void main(){ vQ = q; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `${LIB}${decl}\nvoid main() { vec3 c = uC; float a = 0.0; ${body}\n a *= uA; gl_FragColor = vec4(c * a, min(1.0, a * uK)); }`,
  uniforms: {uC: {value: new THREE.Color()}, uA: {value: 1}, uK: {value: 1}, uPx: PX, ...u}, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, ...o});
export const FLAT = {polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4};
/** quad on the turf, q = metres from its centre */
export const quad = (w: number, d: number) => { const g = new THREE.BufferGeometry(), x = w / 2, y = d / 2; g.setAttribute('position', new THREE.Float32BufferAttribute([-x, 0, y, x, 0, y, x, 0, -y, -x, 0, -y], 3)); g.setAttribute('q', new THREE.Float32BufferAttribute([-x, -y, x, -y, x, y, -x, y], 2)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
/** ribbon that faces the lens, width in pixels; q = (metres along, -1..1 across) */
export class Ribbon {
  o: THREE.Mesh; private P: Float32Array; private Q: Float32Array;
  constructor(private max: number, m: THREE.Material, order: number) { const g = new THREE.BufferGeometry(), I: number[] = []; this.P = new Float32Array(max * 6); this.Q = new Float32Array(max * 4); for (let i = 0; i < max - 1; i++) I.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); g.setAttribute('position', new THREE.BufferAttribute(this.P, 3)); g.setAttribute('q', new THREE.BufferAttribute(this.Q, 2)); g.setIndex(I); this.o = new THREE.Mesh(g, m); this.o.frustumCulled = false; this.o.renderOrder = order; }
  set(p: THREE.Vector3[], along: number[], half: (i: number) => number, cam: THREE.PerspectiveCamera, H: number) {
    const n = Math.min(this.max, p.length), k = (2 * Math.tan((cam.fov * Math.PI) / 360)) / H, eye = new THREE.Vector3().setFromMatrixPosition(cam.matrixWorld), E = new THREE.Vector3(), V = new THREE.Vector3();
    for (let i = 0; i < n; i++) { const A = p[i]; E.copy(p[Math.min(n - 1, i + 1)]).sub(p[Math.max(0, i - 1)]); E.cross(V.copy(eye).sub(A)).normalize().multiplyScalar(half(i) * k * A.distanceTo(eye)); this.P.set([A.x + E.x, A.y + E.y, A.z + E.z, A.x - E.x, A.y - E.y, A.z - E.z], i * 6); this.Q.set([along[i], 1, along[i], -1], i * 4); }
    const g = this.o.geometry; g.setDrawRange(0, Math.max(0, n - 1) * 6); g.attributes.position.needsUpdate = g.attributes.q.needsUpdate = true;
  }
}
export const v3 = (p: readonly number[], z = p[2]) => new THREE.Vector3(p[0], z, -p[1]);
