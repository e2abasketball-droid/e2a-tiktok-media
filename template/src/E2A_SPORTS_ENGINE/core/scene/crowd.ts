// E2A Sports Engine · people of a stand: one low mesh, one draw call, colours per person. They sway with the play second, so any frame can be drawn alone.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {patch, rep} from '../../../gev2/shader';
import {many, rnd} from '../optimization/instancing';
const fan = () => {
  const part = (g: THREE.BufferGeometry, k: number) => { const q = g.index ? g.toNonIndexed() : g; q.deleteAttribute('uv'); q.setAttribute('aPart', new THREE.Float32BufferAttribute(new Array(q.attributes.position.count).fill(k), 1)); return q; };
  const to = (g: THREE.BufferGeometry, x: number, y: number, z: number, rx = 0, rz = 0, s: [number, number, number] = [1, 1, 1]) => { g.scale(...s); g.rotateX(rx); g.rotateZ(rz); g.translate(x, y, z); return g; };
  return mergeGeometries([
    part(to(new THREE.SphereGeometry(0.105, 9, 7), 0, 0.72, 0.02, 0, 0, [0.88, 1.14, 1]), 0), part(to(new THREE.SphereGeometry(0.112, 9, 5, 0, Math.PI * 2, 0, 1.45), 0, 0.738, 0, -0.25, 0, [0.92, 1.12, 1.02]), 3), part(to(new THREE.CylinderGeometry(0.045, 0.055, 0.10, 7), 0, 0.60, 0.0), 0),
    part(to(new THREE.CapsuleGeometry(0.15, 0.30, 3, 10), 0, 0.34, 0, 0.06, 0, [1.22, 1, 0.80]), 1),
    ...[-1, 1].flatMap((s) => [part(to(new THREE.CapsuleGeometry(0.052, 0.24, 2, 7), s * 0.215, 0.40, 0.04, -0.35, s * 0.16), 1), part(to(new THREE.CapsuleGeometry(0.043, 0.20, 2, 6), s * 0.165, 0.22, 0.17, -1.25, -s * 0.25), 0), part(to(new THREE.CapsuleGeometry(0.075, 0.34, 2, 7), s * 0.10, 0.06, 0.22, Math.PI / 2 - 0.05, 0), 2)]),
  ])!;
};
const SKIN = ['#E2B08E', '#C98F6B', '#A8714E', '#7A4E35', '#F0C6A6', '#D9A17B'], HAIR = ['#15100D', '#2B1C12', '#4A3220', '#7B5836', '#1C1A1A', '#8D8781'], LEG = ['#141B21', '#26323B', '#1D2A3D', '#39424A'];
export type Seat = {m: THREE.Matrix4; i: number};
export const crowd = (seats: Seat[], shirts: string[], time: {value: number}, light = 0.45) => {
  const n = seats.length, g = fan(), C = new THREE.Color(), col = (k: string, pick: (i: number) => string, dim: number) => { const a = new Float32Array(n * 3); seats.forEach((f, j) => { C.set(pick(f.i)).multiplyScalar(dim * (0.75 + 0.5 * rnd(f.i, 12))); C.toArray(a, j * 3); }); g.setAttribute(k, new THREE.InstancedBufferAttribute(a, 3)); }, of = (L: string[], k: number) => (i: number) => L[Math.floor(rnd(i, k) * L.length)];
  col('iSkin', of(SKIN, 5), light); col('iHair', of(HAIR, 6), light); col('iShirt', of(shirts, 7), light * 0.8); col('iLeg', of(LEG, 8), light);
  g.setAttribute('iPh', new THREE.InstancedBufferAttribute(new Float32Array(seats.map((f) => rnd(f.i, 9))), 1));
  const m = patch(new THREE.MeshStandardMaterial({color: '#fff', roughness: 0.92}), 'e2ase|crowd', (sh) => {
    sh.uniforms.uT = time;
    sh.vertexShader = rep('attribute float aPart; attribute vec3 iSkin; attribute vec3 iShirt; attribute vec3 iLeg; attribute vec3 iHair; attribute float iPh; uniform float uT; varying vec3 vC;\n' + sh.vertexShader, '#include <begin_vertex>', `#include <begin_vertex>
      vC = aPart < 0.5 ? iSkin : aPart < 1.5 ? iShirt : aPart < 2.5 ? iLeg : iHair;
      { float k = smoothstep(0.05, 0.75, position.y); transformed.x += k * (0.10 * (fract(iPh * 23.0) - 0.5) + 0.018 * sin(uT * (0.6 + 0.5 * fract(iPh * 7.0)) + iPh * 40.0)); transformed.z += k * (0.09 * fract(iPh * 13.0) + 0.012 * sin(uT * 0.8 + iPh * 90.0)); }`);
    sh.fragmentShader = rep('varying vec3 vC;\n' + sh.fragmentShader, '#include <map_fragment>', '#include <map_fragment>\n  diffuseColor.rgb = vC;');
  });
  return many(g, m, seats.map((s) => s.m), {receive: false, cull: false});
};
