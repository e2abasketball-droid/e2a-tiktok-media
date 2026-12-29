// E2A Sports Engine · core/optimization: instancing, disposal, numbers. Everything that repeats (wires, bolts, seats, people, trees, fibres) is one draw call.
import * as THREE from 'three';
export const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0, o: {ry?: number; rx?: number; rz?: number; cast?: boolean; receive?: boolean; order?: number} = {}) => {
  const q = new THREE.Mesh(g, m); q.position.set(x, z, -y); q.rotation.set(o.rx ?? 0, o.ry ?? 0, o.rz ?? 0); q.castShadow = !!o.cast; q.receiveShadow = o.receive !== false; q.renderOrder = o.order ?? 0; q.layers.enable(1); return q;
};
/** many copies of one shape: matrices in, one draw call out */
export const many = (g: THREE.BufferGeometry, m: THREE.Material, M: THREE.Matrix4[], o: {cast?: boolean; receive?: boolean; cull?: boolean} = {}) => {
  const q = new THREE.InstancedMesh(g, m, M.length); M.forEach((x, i) => q.setMatrixAt(i, x)); q.castShadow = !!o.cast; q.receiveShadow = o.receive !== false; q.layers.enable(1);
  if (o.cull === false) q.frustumCulled = false; else q.computeBoundingSphere();
  return q;
};
/** matrix from play metres (x across, y along, z up), sizes along x, z, y of the court */
export const at = (x: number, y: number, z: number, s: [number, number, number] = [1, 1, 1], r: [number, number, number] = [0, 0, 0]) => new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...s));
export const rnd = (i: number, k = 0) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
export const disposeTree = (o: THREE.Object3D) => o.traverse((x) => { const m = x as THREE.Mesh; if (!m.isMesh) return; m.geometry.dispose(); for (const k of Array.isArray(m.material) ? m.material : [m.material]) { for (const v of Object.values(k)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose(); k.dispose(); } });
export type FrameStats = {frame: number; ms: number; calls: number; triangles: number; programs: number; textures: number; geometries: number; heapMB?: number; renderer: string};
/** reads what WebGL really did for a frame; the renderer string says whether a GPU or a CPU rasteriser drew it */
export class Monitor {
  readonly renderer: string;
  constructor(private gl: THREE.WebGLRenderer) { const c = gl.getContext(), e = c.getExtension('WEBGL_debug_renderer_info'); this.renderer = String(e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : c.getParameter(c.RENDERER)); gl.info.autoReset = false; }
  begin() { this.gl.info.reset(); return performance.now(); }
  end(frame: number, t0: number): FrameStats {
    const c = this.gl.getContext(); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, new Uint8Array(4));      // waits for the GPU
    const i = this.gl.info, m = (performance as unknown as {memory?: {usedJSHeapSize: number}}).memory;
    return {frame, ms: performance.now() - t0, calls: i.render.calls, triangles: i.render.triangles, programs: i.programs?.length ?? 0, textures: i.memory.textures, geometries: i.memory.geometries, heapMB: m && m.usedJSHeapSize / 1e6, renderer: this.renderer};
  }
}
