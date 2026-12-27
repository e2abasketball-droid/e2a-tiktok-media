// MDS v1 — compositions of the 'demos' module. Each module registers only its own compositions here.
import React from 'react';
import {DemoCCompositions} from './C/register';
import {DemoDCompositions} from './D/register';

export const DemosCompositions: React.FC = () => (
  <>
    <DemoCCompositions />
    <DemoDCompositions />
  </>
);
