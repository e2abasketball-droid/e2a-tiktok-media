import type {SportModule} from '../../core/scene/SportModule';
import {PADEL_BALL} from '../../core/physics/ball';
export const tennis: SportModule = {id: 'tennis', status: 'interface', field: {width: 10.97, length: 23.77, center: [0, 11.885]}, ball: {...PADEL_BALL, radius: 0.0335}, colliders: [], markings: null, players: 4, surface: 'clay', todo: ['court lines and surfaces', 'net 0.914 / 1.07 m', 'strung racket', 'stroke library', 'player bodies with tennis motion']};
