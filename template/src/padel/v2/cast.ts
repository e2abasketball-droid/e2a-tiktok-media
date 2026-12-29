// E2A Padel Studio V2: who plays and what they wear. Everything a new client changes is in this file: colours, badge, rackets, characters.
import type {Character} from '../../gev2/cast';
import {CAST} from '../../gev2/cast';
import type {Kit} from '../../gev2/kits';
import type {PalaLook} from '../pala';
import type {PadelKit} from './wear';

export type Man = {/** body of tools/padel/athlete/players.json */ body: string; character: Character; /** socks, shoes, bands */ base: Kit; kit: PadelKit; pala: PalaLook};
const base = (accent: string, trim: string): Kit => ({jersey: '#FFFFFF', side: '#FFFFFF', trim, number: '#FFFFFF', outline: '#FFFFFF', shorts: '#FFFFFF', stripe: accent, sock: '#F2F3F3', shoe: '#F4F6F6', shoeAccent: accent, sole: '#E9ECEC'});
const badge = {w: 0.066, at: [0.088, 0.040] as [number, number], plate: '#FFFFFF', back: true};
const ORANGE: PadelKit = {shirt: '#F25C05', shirt2: '#0B2F3E', tone: '#C94700', collar: '#0B2F3E', shorts: '#0B2F3E', shorts2: '#08232F', stripe: '#F25C05', badge};
const PETROL: PadelKit = {shirt: '#006E98', shirt2: '#EDF2F3', tone: '#004F70', collar: '#EDF2F3', shorts: '#EEF1F2', shorts2: '#DDE3E5', stripe: '#006E98', badge};
export const PALAS2 = {
  orange: {face: '#15191D', accent: '#FE6A00', edge: '#FE6A00', grip: '#ECECE8'},
  petrol: {face: '#0A2A38', accent: '#F4F7F8', edge: '#0089B5', grip: '#171B1F'},
} satisfies Record<string, PalaLook>;
const who = (k: keyof typeof CAST, o: Partial<Character>): Character => ({...CAST[k], profile: undefined, wear: [], ...o}) as unknown as Character;
export const TEAMS = {A: {color: '#FE6A00', soft: '#FFB37A'}, B: {color: '#1FB6E6', soft: '#A6E4F7'}};
export const PLAYERS2: Record<string, Man & {team: 'A' | 'B'}> = {
  S1: {team: 'A', body: 'pivot', character: who('c7', {}), base: base('#FE6A00', '#FE6A00'), kit: ORANGE, pala: PALAS2.orange},
  S2: {team: 'A', body: 'alero', character: who('c3', {}), base: base('#FE6A00', '#FE6A00'), kit: ORANGE, pala: PALAS2.orange},
  R1: {team: 'B', body: 'escolta', character: who('c2', {wear: ['Headband']}), base: base('#0084B5', '#F2F5F6'), kit: PETROL, pala: PALAS2.petrol},
  R2: {team: 'B', body: 'base', character: who('c12', {hair: false, cut: 'fade'}), base: base('#0084B5', '#F2F5F6'), kit: PETROL, pala: PALAS2.petrol},
};
