// E2A Padel Studio V2: the racket belongs to the right hand. Its matrix IS the matrix of the bone `hand.R` times one constant that was solved together with
// the closed fingers (rig file, `grip.paddle`): there is no other way to move it, so it cannot float, slide or change hands. The safety cord runs from the
// end of the handle to a loop round the wrist and follows both.
import * as THREE from 'three';
import type {RigDesc} from '../../gev2/anim';
import {P3} from '../../gev2/anim';
import {patch} from '../../gev2/shader';
import type {PalaLook} from '../pala';
import {makePala} from '../pala';

type Grip = {paddle: {bone: string; C: number[]; A: number[]; N: number[]}};
const BUTT = -0.069;
const v3 = (a: number[]) => new THREE.Vector3(...P3(a));
export class Racket {
  group: THREE.Group;
  cord: THREE.Mesh;
  private rest = new THREE.Matrix4();
  private hand: THREE.Bone;
  private arm: THREE.Bone;
  private inv: THREE.Matrix4;
  private loop: {p: THREE.Vector3; n: THREE.Vector3; r: number; inv: THREE.Matrix4};
  constructor(look: PalaLook, body: THREE.SkinnedMesh, rig: RigDesc, sc: number) {
    this.group = makePala(look);
    this.group.matrixAutoUpdate = false;
    const g = (rig as unknown as {grip: Grip}).grip.paddle, sk = body.skeleton, find = (n: string) => sk.bones.findIndex((b) => b.name === n || b.name === THREE.PropertyBinding.sanitizeNodeName(n));
    const A = v3(g.A).normalize(), N = v3(g.N);
    N.addScaledVector(A, -N.dot(A)).normalize();
    this.rest.makeBasis(new THREE.Vector3().crossVectors(A, N), A, N).scale(new THREE.Vector3(1 / sc, 1 / sc, 1 / sc)).setPosition(v3(g.C));      // bind space of the athlete; the racket has its real size
    const i = find(g.bone), j = find('forearm.R');
    this.hand = sk.bones[i];
    this.arm = sk.bones[j];
    this.inv = sk.boneInverses[i];
    const h = Object.fromEntries(rig.bones.map((b) => [b.name, b.head])), w = v3(h['hand.R']), e = v3(h['forearm.R']), n = e.clone().sub(w).normalize();
    this.loop = {p: w.clone().addScaledVector(n, 0.030), n, r: 0.0335, inv: sk.boneInverses[j]};
    const m = patch(new THREE.MeshStandardMaterial({color: '#12171B', roughness: 0.85}), 'other|cord');
    this.cord = new THREE.Mesh(new THREE.BufferGeometry(), m);
    this.cord.castShadow = this.cord.receiveShadow = true;
    this.cord.frustumCulled = false;
    this.cord.layers.enable(1);
    this.group.traverse((o) => { o.layers.enable(1); o.frustumCulled = false; const f = (o as THREE.Mesh).material as THREE.MeshPhysicalMaterial | undefined; if (f?.clearcoat) { f.clearcoat = 0.16; f.clearcoatRoughness = 0.55; f.roughness = 0.62; f.specularIntensity = 0.55; } });      // satin paint: a lamp may lighten the face, never bleach it
  }
  /** after the athlete has been posed */
  pose() {
    this.group.matrix.copy(this.hand.matrixWorld).multiply(this.inv).multiply(this.rest);
    this.group.matrixWorldNeedsUpdate = true;
    this.group.updateMatrixWorld(true);
    // cord: loop round the wrist (glued to the forearm) and two strands to the end of the handle
    const F = this.arm.matrixWorld.clone().multiply(this.loop.inv), c = this.loop.p.clone().applyMatrix4(F), n = this.loop.n.clone().transformDirection(F), butt = new THREE.Vector3(0, BUTT, 0).applyMatrix4(this.group.matrixWorld);
    const s = F.getMaxScaleOnAxis(), r = this.loop.r * s, d = butt.clone().sub(c), x = d.clone().addScaledVector(n, -d.dot(n)).normalize(), y = new THREE.Vector3().crossVectors(n, x);
    const pts: THREE.Vector3[] = [], down = new THREE.Vector3(0, -1, 0), K = 40;
    for (let i = 0; i <= K; i++) { const a = 0.32 + (i / K) * (Math.PI * 2 - 0.64); pts.push(c.clone().addScaledVector(x, Math.cos(a) * r).addScaledVector(y, Math.sin(a) * r).addScaledVector(n, 0.004 * Math.sin(a * 2))); }
    const strand = (a: THREE.Vector3, side: number) => { const L = a.distanceTo(butt), q: THREE.Vector3[] = []; for (let i = 1; i < 9; i++) { const u = i / 9; q.push(a.clone().lerp(butt, u).addScaledVector(down, 0.30 * L * 4 * u * (1 - u) * 0.5).addScaledVector(y, side * 0.006 * Math.sin(Math.PI * u)).addScaledVector(x, 0.010 * Math.sin(Math.PI * u))); } return q; };
    const all = [butt.clone(), ...strand(pts[0], 1).reverse(), ...pts, ...strand(pts[K], -1), butt.clone()];
    this.cord.geometry.dispose();
    this.cord.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(all, false, 'centripetal'), 120, 0.0019, 7, false);
  }
}
