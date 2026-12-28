// E2A Graphics Engine V2, tactical effects: what World.ts needs to know. Importing this file registers the floor painters and the effects in the air.
import * as THREE from 'three';
import type {Anim, RigDesc} from '../anim';
import type {Palette} from '../floorLayer';
import './air';
import type {CalmItem} from './calm';
import {Calm} from './calm';
import type {LabelItem} from './labels';
import {Labels} from './labels';
import type {ProfileName} from './lines';
import {NOW, profileOf, PROFILES} from './lines';
import './painters';
import './isc';
import './pressbreak';
import {defaultNum} from '../World';   // used when a world is built, long after both files are loaded

export type VfxSpec = {/** weight, light and amount of the graphics: social (one big idea) or tactical (thinner, two graphics, shirt numbers on long distances). Default: from the style */ look?: ProfileName; /** what does not matter steps back (Freeze & Explain, spotlight) */ calm?: CalmItem[]; /** short words in the scene */ labels?: LabelItem[]};
export type VfxEnv = {spec: VfxSpec; anim: Anim; models: Record<string, {rig: RigDesc}>; pal: Palette; ink: number; arena: THREE.Object3D; ball: THREE.Object3D; athletes: Record<string, {obj: THREE.Object3D}>; W: number; H: number;
  cam: (clip: number) => THREE.PerspectiveCamera; time: (clip: number) => number; dur: number};
export class VfxLayer {
  group = new THREE.Group();
  calm: Calm;
  labels: Labels;
  private name: ProfileName;
  private num: (id: string) => string;
  constructor(e: VfxEnv) {
    const s = e.spec as VfxSpec & {style?: unknown; players?: Record<string, {num?: string}>};
    this.name = profileOf(s);
    this.num = (id) => s.players?.[id]?.num ?? defaultNum(id);
    Object.assign(NOW, {name: this.name, p: PROFILES[this.name], num: this.num});
    this.calm = new Calm(e.spec.calm ?? [], e.anim, e, e.ink);
    this.labels = new Labels((e.spec.labels ?? []).map((l) => ({...l})), {...e, rigs: Object.fromEntries(Object.entries(e.models).map(([k, m]) => [k, m.rig]))});
    this.group.add(this.labels.group);
  }
  update(t: number, clip: number, cam: THREE.PerspectiveCamera) {
    Object.assign(NOW, {name: this.name, p: PROFILES[this.name], num: this.num});
    this.calm.update(t, clip);
    this.labels.update(t, clip, cam);
  }
}
