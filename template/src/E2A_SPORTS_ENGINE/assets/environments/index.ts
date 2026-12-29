import type {EnvironmentDef} from '../../core/scene/environment';
import type {Brand} from '../../branding';
import {ENV_01} from './arena';
import {ENV_02} from './academy';
import {ENV_03, studioMirrorOf} from './studio';
export type EnvironmentName = 'ENV_01' | 'ENV_02' | 'ENV_03';
export const ENVIRONMENTS: Record<EnvironmentName, EnvironmentDef> = {ENV_01, ENV_02, ENV_03};
export const environmentOf = (n: EnvironmentName, b: Brand): EnvironmentDef => (n === 'ENV_03' ? {...ENV_03, mirror: studioMirrorOf(b)} : ENVIRONMENTS[n]);
