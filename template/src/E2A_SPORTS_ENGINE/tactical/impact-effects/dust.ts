// Sand and rubber that a bounce throws up: ballistic grains, a function of the play second (slow motion shows them slowly). A physical detail, not a graphic.
import * as THREE from 'three';
import {surface} from '../../core/shaders/surface';
import {rnd} from '../../core/optimization/instancing';
type V3 = [number, number, number];
export class Dust {
  o: THREE.InstancedMesh; private M = new THREE.Matrix4(); private Q = new THREE.Quaternion(); private E = new THREE.Euler();
  constructor(private hits: {t: number; p: V3; v: V3}[], private n = 70) { this.o = new THREE.InstancedMesh(new THREE.TetrahedronGeometry(1, 0), surface({key: 'grain', bump: 0, base: {color: '#CFC5AC', roughness: 0.95, metalness: 0}, paint: ''}), n); this.o.frustumCulled = false; this.o.castShadow = false; this.o.layers.enable(1); this.o.visible = false; }
  update(t: number) {
    const k = this.hits.findIndex((h) => t >= h.t && t < h.t + 0.55); this.o.visible = k >= 0; if (k < 0) return;
    const h = this.hits[k], u = t - h.t, sp = Math.hypot(...h.v);
    for (let i = 0; i < this.n; i++) {
      const s = k * 1000 + i, a = rnd(s, 1) * 6.283, r = 0.006 + 0.022 * Math.sqrt(rnd(s, 2)), vr = (0.10 + 0.55 * rnd(s, 3) ** 2) * sp * 0.12, vz = (0.25 + 1.0 * rnd(s, 4)) * Math.abs(h.v[2]) * 0.16, drag = 3.2, e = (1 - Math.exp(-drag * u)) / drag;
      const x = h.p[0] + Math.cos(a) * (r + vr * e) + h.v[0] * 0.045 * e, y = h.p[1] + Math.sin(a) * (r + vr * e) + h.v[1] * 0.045 * e, z = Math.max(0.004, 0.006 + vz * e - 4.905 * u * u * 0.9), size = (0.0005 + 0.0011 * rnd(s, 5) ** 2) * (1 - Math.max(0, (u - 0.4) / 0.15));
      this.E.set(u * 30 * (rnd(s, 6) - 0.5), u * 30 * (rnd(s, 7) - 0.5), a); this.M.compose(new THREE.Vector3(x, z, -y), this.Q.setFromEuler(this.E), new THREE.Vector3(size, size, size)); this.o.setMatrixAt(i, this.M);
    }
    this.o.instanceMatrix.needsUpdate = true;
  }
}
