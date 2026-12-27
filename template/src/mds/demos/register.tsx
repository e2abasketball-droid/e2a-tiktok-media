// MDS v1 — compositions of the 'demos' module. Each module registers only its own compositions here.
// Demo B (tactical before/after) lives in the tactical module: MdsDemoBTactical.
import React from 'react';
import {DemoACompositions} from './A/register';
import {DemoCCompositions} from './C/register';
import {DemoDCompositions} from './D/register';
import {DemoECompositions} from './E/register';
import {DemoFCompositions} from './F/register';

export const DemosCompositions: React.FC = () => (
  <>
    <DemoACompositions />
    <DemoCCompositions />
    <DemoDCompositions />
    <DemoECompositions />
    <DemoFCompositions />
  </>
);
