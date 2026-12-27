// E2A MOTION DESIGN SYSTEM v1 — every MDS composition (galleries, demos, labs) is registered from here.
// Root.tsx mounts <MdsCompositions/> once; each module owns its own register.tsx (no merge conflicts).
import React from 'react';
import './core/fonts';
import {TransitionsCompositions} from './transitions/register';
import {TypeCompositions} from './type/register';
import {SportsCompositions} from './sports/register';
import {PhotoCompositions} from './photo/register';
import {ThreeCompositions} from './three/register';
import {SubsCompositions} from './subs/register';
import {TacticalCompositions} from './tactical/register';
import {AudioCompositions} from './audio/register';
import {DemosCompositions} from './demos/register';
import {LabCompositions} from './lab/register';

export const MdsCompositions: React.FC = () => (
  <>
    <TransitionsCompositions />
    <TypeCompositions />
    <SportsCompositions />
    <PhotoCompositions />
    <ThreeCompositions />
    <SubsCompositions />
    <TacticalCompositions />
    <AudioCompositions />
    <DemosCompositions />
    <LabCompositions />
  </>
);
