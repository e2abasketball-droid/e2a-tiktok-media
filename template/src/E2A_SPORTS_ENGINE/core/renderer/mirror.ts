// E2A Sports Engine · core/renderer: planar mirror for a glass wall. The scene is drawn once more from behind the wall, at reduced size and only with what a viewer
// would miss (players, ball, rackets, net, turf = layer 3); lamps, LED and sky come from the analytic mirror of the place and need no extra pass.
import * as THREE from 'three';
export const MIRROR_LAYER = 3;
export type WallPlane = {axis: 'x' | 'z'; at: number};
export class PlanarMirror {
  private rt: THREE.WebGLRenderTarget; private cam = new THREE.PerspectiveCamera(); readonly matrix = new THREE.Matrix4();
  constructor(private gl: THREE.WebGLRenderer, w: number, h: number, scale: number) { this.rt = new THREE.WebGLRenderTarget(Math.max(8, Math.round(w * scale)), Math.max(8, Math.round(h * scale)), {type: THREE.HalfFloatType, samples: 2, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter}); this.cam.layers.set(MIRROR_LAYER); }
  get texture() { return this.rt.texture; }
  render(scene: THREE.Scene, c: THREE.PerspectiveCamera, w: WallPlane) {
    const m = this.cam, gl = this.gl, flip = (v: THREE.Vector3, k: number) => { v[w.axis] = 2 * k - v[w.axis]; return v; };
    m.fov = c.fov; m.aspect = c.aspect; m.near = c.near; m.far = 60; m.projectionMatrix.copy(c.projectionMatrix); m.projectionMatrixInverse.copy(c.projectionMatrixInverse);
    const p = new THREE.Vector3().setFromMatrixPosition(c.matrixWorld), f = new THREE.Vector3(0, 0, -1).transformDirection(c.matrixWorld), u = new THREE.Vector3(0, 1, 0).transformDirection(c.matrixWorld);
    m.position.copy(flip(p.clone(), w.at)); m.up.copy(flip(u, 0)); m.lookAt(m.position.clone().add(flip(f, 0))); m.updateMatrixWorld(true);
    this.matrix.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(m.projectionMatrix).multiply(m.matrixWorldInverse);
    const bg = scene.background, au = gl.shadowMap.autoUpdate, tm = gl.toneMapping, cs = gl.outputColorSpace; scene.background = null; gl.toneMapping = THREE.NoToneMapping; gl.outputColorSpace = THREE.LinearSRGBColorSpace; gl.shadowMap.autoUpdate = false; gl.shadowMap.needsUpdate = true;
    gl.setRenderTarget(this.rt); gl.setClearColor(0x000000, 0); gl.clear(); gl.render(scene, m); gl.setRenderTarget(null);
    scene.background = bg; gl.shadowMap.autoUpdate = au; gl.toneMapping = tm; gl.outputColorSpace = cs; gl.setClearColor(0x000000, 1);
  }
  dispose() { this.rt.dispose(); }
}
