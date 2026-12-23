// E2A Graphics Engine V2, tactical effects: what World.ts needs to know. Importing this file registers the floor painters and the effects in the air.
import * as THREE from 'three';
import type {Anim, RigDesc} from '../anim';
import type {Palette} from '../floorLayer';
import './air';
import type {CalmItem} from './calm';
import {Calm} from './calm';
import type {LabelItem} from './labels';
import {Labels} from './labels';
import './painters';

export type VfxSpec = {/** what does not matter steps back (Freeze & Explain, spotlight) */ calm?: CalmItem[]; /** short words in the scene */ labels?: LabelItem[]};
export type VfxEnv = {spec: VfxSpec; anim: Anim; models: Record<string, {rig: RigDesc}>; pal: Palette; ink: number; arena: THREE.Object3D; ball: THREE.Object3D; athletes: Record<string, {obj: THREE.Object3D}>; W: number; H: number;
  cam: (clip: number) => THREE.PerspectiveCamera; time: (clip: number) => number; dur: number};
export class VfxLayer {
  group = new THREE.Group();
  calm: Calm;
  labels: Labels;
  constructor(e: VfxEnv) {
    this.calm = new Calm(e.spec.calm ?? [], e.anim, e, e.ink);
    this.labels = new Labels((e.spec.labels ?? []).map((l) => ({...l})), {...e, rigs: Object.fromEntries(Object.entries(e.models).map(([k, m]) => [k, m.rig]))});
    this.group.add(this.labels.group);
  }
  update(t: number, clip: number, cam: THREE.PerspectiveCamera) {
    this.calm.update(t, clip);
    this.labels.update(t, clip, cam);
  }
}
