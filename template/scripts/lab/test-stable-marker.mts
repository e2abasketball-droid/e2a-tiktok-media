// Unit tests of the Overlay Stability Engine pure logic (no rendering).
//   node --experimental-strip-types scripts/lab/test-stable-marker.mts
import assert from 'node:assert/strict';
import {enterScale, layerOrder, presence, visFromIntervals} from '../../src/lab/stable/stableMarker.ts';
import {stableOverlayKeys} from '../../src/lab/stable/stableOverlayKey.ts';

// presence: off before, enter ramp, steady 1, exit ramp, off
const v = visFromIntervals([[1, 3]]);
assert.equal(presence(v, 0.5), 0);
assert.ok(presence(v, 1.1) > 0 && presence(v, 1.1) < 1);
assert.equal(presence(v, 2.0), 1);
assert.ok(presence(v, 3.1) > 0 && presence(v, 3.1) < 1);
assert.equal(presence(v, 3.5), 0);
// continuity across a cut: per-shot intervals [1,2.5] + [2.5,4] -> ONE marker, presence stays 1 at the cut (no dip/regrow)
const c = visFromIntervals([[1, 2.5], [2.5, 4]]);
assert.deepEqual(c, [[1, 1], [4, 0]]);
for (let t = 2.3; t <= 2.7; t += 1 / 30) {
  assert.equal(presence(c, t), 1, `dip at ${t}`);
  assert.equal(enterScale(c, t), 1);
}
// a real gap (> bridge) is two markers
assert.equal(visFromIntervals([[1, 2], [2.5, 3]]).length, 4);
// draw order is explicit and priority-separated
const a = layerOrder(1), b = layerOrder(2);
assert.ok(a.edge < a.fill && a.fill < a.ring && a.ring < b.edge);
// stable keys: inserting an overlay in front must NOT change the keys of the others (the LAST MAN bug was index keys)
const r1 = {type: 'route', player: 'O2', from: 2.75, to: 8.25, color: '#FFFFFF', t0: 2.5, t1: 2.5};
const ring = {type: 'ring', player: 'O3', from: 3.3, to: 8.25, color: '#FFFFFF', size: 0.8};
const before = stableOverlayKeys([r1]);
const after = stableOverlayKeys([ring, r1]);
assert.equal(after[1], before[0]);
assert.notEqual(after[0], after[1]);
// per-frame fields do not change the key; duplicates get distinct keys
assert.deepEqual(stableOverlayKeys([{...ring, age: 0.1, dur: 4}]), stableOverlayKeys([{...ring, age: 2.2, dur: 4}]));
const d = stableOverlayKeys([ring, ring]);
assert.notEqual(d[0], d[1]);
console.log('test-stable-marker: all assertions passed');
