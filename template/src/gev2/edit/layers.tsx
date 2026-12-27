// E2A Graphics Engine V2 · editing layer: registry of everything that can lie over the picture. Add one: write a component
// ({a: args, c: LayerCtx}) => JSX in titles / graphics / identity (or your own file) and name it here or with registerLayer().
import type React from 'react';
import {GRAPHICS} from './graphics';
import {IDENTITY} from './identity';
import {PRESSBREAK} from './pressbreak';
import {REEL} from './reel';
import type {LayerProps} from './titles';
import {TITLES} from './titles';
import {TRAINING} from './training';
import {TRANSITION} from './transition';

export type {LayerProps} from './titles';
export const LAYERS: Record<string, React.FC<LayerProps>> = {...TITLES, ...GRAPHICS, ...IDENTITY, ...REEL, ...PRESSBREAK, ...TRANSITION, ...TRAINING};
export const registerLayer = (name: string, f: React.FC<LayerProps>) => { LAYERS[name] = f; };
