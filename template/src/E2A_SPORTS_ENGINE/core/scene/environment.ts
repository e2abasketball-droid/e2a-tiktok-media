// E2A Sports Engine · core/scene: what a place is for the engine. A sport brings a court, an environment brings everything round it; the play knows neither.
import * as THREE from 'three';
import type {EnvGLSL, MaterialParams} from '../materials/library';
import type {RigName} from '../lighting/presets';
import type {Brand} from '../../branding';
export type Overrides = {[K in keyof MaterialParams]?: Partial<MaterialParams[K]>};
export type EnvironmentDef = {
  id: string; label: string; rig: RigName; /** the place as a mirror sees it */ mirror: EnvGLSL; /** materials of the court in this place */ materials: (b: Brand) => Overrides;
  build: (c: EnvironmentContext) => EnvironmentScene;
};
export type EnvironmentContext = {brand: Brand; logo: THREE.Texture; density: number; /** GLSL distance (m) from vec2 P to the court */ courtDistance: string};
export type EnvironmentScene = {group: THREE.Group; /** called once per frame: play second, camera, parts a shot leaves out */ update: (t: number, cam: [number, number, number], hide: string[]) => void};
