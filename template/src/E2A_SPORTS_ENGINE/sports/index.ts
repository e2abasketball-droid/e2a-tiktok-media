import type {SportModule} from '../core/scene/SportModule';
import {padel} from './padel';
import {basketball} from './basketball';
import {tennis} from './tennis';
import {football} from './football';
export const SPORTS: Record<SportModule['id'], SportModule> = {padel, basketball, tennis, football};
/** a film for a sport that is only an interface stops here with a clear sentence */
export const sportOf = (id: SportModule['id']) => { const s = SPORTS[id]; if (s.status !== 'complete') throw new Error(`E2A Sports Engine: ${id} is prepared as an interface, not built yet. Missing: ${s.todo?.join(', ')}`); return s; };
