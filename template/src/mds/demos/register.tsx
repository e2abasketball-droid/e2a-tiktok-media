// MDS v1 — compositions of the 'demos' module. Each module registers only its own compositions here.
import React from 'react';
import {DemoECompositions} from './E/register';
import {DemoFCompositions} from './F/register';

export const DemosCompositions: React.FC = () => (
  <>
    <DemoECompositions />
    <DemoFCompositions />
  </>
);
