// E2A Learn -> Graphics Engine bridge (docs/graphics-engine-v2/LEARN_BRIDGE.md): registers the floor painter `learnOv3` (the 3D
// telestration of a Learn shot as floor light) and the edit layer `learn` (the 2D Learn graphics: intro, chapter, caption, point, badge,
// verdict, summary, outro, legend, progress, bug, name, table, diagram...). Opt-in: nothing else in the engine changes.
import React from 'react';
import {registerLayer} from '../edit/layers';
import {LearnLayer} from './LearnLayer';
import {LearnPins} from './pins';
import './ov3';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
registerLayer('learn', ({a}) => <LearnLayer items={a.items ?? []} plays={a.plays ?? {}} />);
registerLayer('learnPins', LearnPins);                                 // `pin` items of shot.screen (labels on players), one layer per shot
