// MDS v1 — compositions of the 'demos' module. Each module registers only its own compositions here.
import React from 'react';
import {DemoACompositions} from './A/register';

export const DemosCompositions: React.FC = () => <><DemoACompositions /></>;
