import type {Play} from '../../tactical/play.ts';
import type {Intel} from '../intel';
import type {Items} from './catalogue.ts';
import {none} from './catalogue.ts';
export type Beat = {id: string; clip: [number, number]; t: [number, number]; kind: string; players: string[]; text: string};
export type DirectOpt = {lesson?: string; max?: number; from?: number; to?: number; freeze?: boolean};
export const direct = (play: Play, intel: Intel, o: DirectOpt = {}): Items & {time: [number, number][]; duration: number; beats: Beat[]} => { void intel; void o; return {...none(), time: [[0, 0]], duration: play.duration, beats: []}; };
