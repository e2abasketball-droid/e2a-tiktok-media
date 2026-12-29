import type {SportModule} from '../../core/scene/SportModule';
import {PADEL_BALL} from '../../core/physics/ball';
import {PADEL_COLLIDERS, SHOTS} from './physics';
import {PADEL_TURF, PadelCourt} from './court';
export const padel: SportModule = {id: 'padel', status: 'complete', field: {width: 10, length: 20, center: [0, 10]}, ball: PADEL_BALL, colliders: PADEL_COLLIDERS, markings: PADEL_TURF, players: 4, surface: 'turf', build: ((...a: ConstructorParameters<typeof PadelCourt>) => new PadelCourt(...a)) as never, strokes: Object.keys(SHOTS)};
