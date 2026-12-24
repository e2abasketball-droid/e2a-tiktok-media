// E2A Lab P10: own Remotion entry (Root.tsx untouched). Render with: npx remotion still|render src/lab/brandv2/entry.tsx <id> ...
import React from 'react';
import {registerRoot} from 'remotion';
import {LabBrandShowcaseCompositions} from './compositions';

registerRoot(() => <LabBrandShowcaseCompositions />);
