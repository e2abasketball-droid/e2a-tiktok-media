// E2A Sports Engine · the contract of a sport. Renderer, light, materials, cameras, post and branding are the same for all; a sport brings its court, its equipment,
// its rules of contact and its strokes. FUTURE_SPORTS_INTEGRATION.md lists the steps.
import type * as THREE from 'three';
import type {BallSpec, Collider} from '../physics/ball';
import type {TurfField} from '../materials/library';
export type SportModule = {
  id: 'padel' | 'basketball' | 'tennis' | 'football'; status: 'complete' | 'interface'; /** play metres: x across, y along, z up */ field: {width: number; length: number; center: [number, number]}; ball: BallSpec; colliders: Collider[]; markings: TurfField | null; players: number; surface: 'turf' | 'flooring' | 'grass' | 'clay';
  /** objects of the court for a place; missing while a sport is an interface */ build?: (...a: never[]) => {group: THREE.Group}; strokes?: string[]; todo?: string[];
};
