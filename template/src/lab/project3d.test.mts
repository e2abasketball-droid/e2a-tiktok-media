// Tests for src/lab/project3d.ts. Run from template/: node --experimental-strip-types src/lab/project3d.test.mts
// Reference = a real three.js PerspectiveCamera built exactly like scripts/lab-camera-parity.mts (and Scene.tsx CameraSync,
// which adds W3 + rotateZ(roll)). The first case IS tools/tests/test_lab_smart_camera.py::test_projection_matches_engine_three_camera.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import * as THREE from 'three';
import {camera3At} from '../t3d/camera3d.ts';
import type {Cam3} from '../t3d/camera3d.ts';
const W3 = (p: V3): V3 => [p[0], p[2], -p[1]]; // = t3d/Athlete.tsx W3 (tsx not loadable in node)
import {clampFloorLabel, makeProjector, playerScreen, playerScreenAt, shotViewAt, SAFE_9x16} from './project3d.ts';
import type {EpisodeLike, V2, V3} from './project3d.ts';
import {sample} from '../tactical/play.ts';

let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log('ok', name); };
const play = JSON.parse(fs.readFileSync('tactical/plays/horns-rp-a-help.json', 'utf8'));
const A916 = 1080 / 1920;

/** three.js reference, engine style (W3 + lookAt + rotateZ(roll)), returns NDC */
const threeNdc = (c: Cam3, aspect: number, pts: V3[]) => {
  const cam = new THREE.PerspectiveCamera(c.fov, aspect, 0.1, 120);
  cam.position.set(...W3(c.pos));
  cam.up.set(...W3(c.up));
  cam.lookAt(...W3(c.target));
  if (c.roll) cam.rotateZ((c.roll * Math.PI) / 180);
  cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return pts.map((p) => { const v = new THREE.Vector3(...W3(p)).project(cam); return [v.x, v.y]; });
};

const keys = [{at: 0, rig: {type: 'orbit', target: [0.4, 5.1, 0.6], dist: 18.0, pitch: 50, yaw: 12, fov: 42}},
  {at: 2, rig: {type: 'orbit', target: [2.0, 4.0, 0.6], dist: 22.0, pitch: 50, yaw: 12, fov: 42}, ease: 'inOut'}];
const pts: V3[] = [[0, 1.575, 3.05], [4, 7, 0], [-3, 8, 1.9], [6.5, 1.5, 0]];

test('parity case of test_lab_smart_camera (same keys, lt 1.3, pt 3.0) matches three.js < 1e-9', () => {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const c = camera3At(play, keys as any, 1.3, 3.0);
  const ref = threeNdc(c, A916, pts);
  const pr = makeProjector(c, 1080, 1920);
  pts.forEach((p, i) => { const s = pr.project(p); assert.ok(Math.abs(s.nx - ref[i][0]) < 1e-9 && Math.abs(s.ny - ref[i][1]) < 1e-9, `${s.nx},${s.ny} vs ${ref[i]}`); });
  // and the parity script's own convention (no W3) gives the same NDC: W3 is a rotation
  const cam = new THREE.PerspectiveCamera(c.fov, A916, 0.1, 120);
  cam.position.set(...c.pos); cam.up.set(...c.up); cam.lookAt(...c.target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  pts.forEach((p, i) => { const v = new THREE.Vector3(...p).project(cam); assert.ok(Math.abs(v.x - ref[i][0]) < 1e-9 && Math.abs(v.y - ref[i][1]) < 1e-9); });
});

test('roll, 16:9 aspect and several yaws/pitches match three.js', () => {
  for (const yaw of [-140, -35, 0, 20, 95]) for (const pitch of [12, 48, 80]) for (const roll of [0, -4, 7]) {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const c = {...camera3At(play, [{at: 0, rig: {type: 'orbit', target: [0, 6, 0.8], dist: 15, pitch, yaw, fov: 38}}] as any, 0, 2), roll};
    for (const [W, H] of [[1080, 1920], [1920, 1080]]) {
      const ref = threeNdc(c, W / H, pts);
      const pr = makeProjector(c, W, H);
      pts.forEach((p, i) => { const s = pr.project(p); if (s.depth > 0.1) assert.ok(Math.abs(s.nx - ref[i][0]) < 1e-9 && Math.abs(s.ny - ref[i][1]) < 1e-9, `yaw ${yaw} pitch ${pitch} roll ${roll}`); });
    }
  }
});

test('unproject is the inverse of project on the floor plane', () => {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const c = camera3At(play, keys as any, 0.7, 2.0);
  const pr = makeProjector(c, 1080, 1920);
  for (const q of [[0, 3], [5, 8], [-6, 1.2], [2, 10]] as V2[]) {
    for (const z of [0, 0.02]) {
      const s = pr.project([q[0], q[1], z]);
      const b = pr.unproject(s.x, s.y, z)!;
      assert.ok(Math.hypot(b[0] - q[0], b[1] - q[1]) < 1e-9);
    }
  }
});

const ep: EpisodeLike = {
  words: [{text: 'one', start: 0, end: 1}, {text: 'two', start: 1.5, end: 2}, {text: 'three', start: 3, end: 3.5}],
  tail: 1, plays: {h: play},
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  shots: [{id: 's0', at: 0, play: 'h', remap: [[0, 1], [2, 3]], camera: keys as any},
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    {id: 's1', at: 'three', play: 'h', remap: [[0, 6]], camera: [{at: 0, rig: {type: 'orbit', target: [0, 6, 0.8], dist: 15, pitch: 45, yaw: -20, fov: 40}}] as any}],
};

test('shotViewAt follows the Tactical3D timing (shot by anchor, local time, remap)', () => {
  const v = shotViewAt(ep, 1.0);
  assert.equal(v.shotId, 's0'); assert.ok(Math.abs(v.lt - 1.0) < 1e-12); assert.ok(Math.abs(v.pt - 2.0) < 1e-9);
  const w = shotViewAt(ep, 3.2);
  assert.equal(w.shotId, 's1'); assert.ok(Math.abs(w.lt - 0.2) < 1e-9); assert.ok(Math.abs(w.pt - 6) < 1e-9);
  assert.equal(shotViewAt(ep, 99).shotId, 's1');
});

test('playerScreen anchors to the sampled player and matches three.js', () => {
  const s = playerScreen(ep, 1.0, 'O4', {z: 0})!;
  const v = shotViewAt(ep, 1.0);
  const p = sample(play, v.pt).players.O4.pos;
  const ref = threeNdc(v.cam, A916, [[p[0], p[1], 0]])[0];
  assert.ok(Math.abs(s.x - ((ref[0] + 1) / 2) * 1080) < 1e-6 && Math.abs(s.y - ((1 - ref[1]) / 2) * 1920) < 1e-6);
  assert.deepEqual(playerScreenAt(play, v.pt, v.cam, 'NOPE'), null);
});

test('clampFloorLabel moves an off-frame floor label inside the safe area and leaves a safe one alone', () => {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const c = camera3At(play, [{at: 0, rig: {type: 'orbit', target: [0, 5, 0.8], dist: 14, pitch: 50, yaw: 0, fov: 40}}] as any, 0, 2);
  const pr = makeProjector(c, 1080, 1920);
  const right: V2 = [1, 0], up: V2 = [0, 1];
  const inside: V2 = [0, 5];
  assert.deepEqual(clampFloorLabel(pr, inside, right, up, 0.6, 0.25, 0.02, SAFE_9x16), inside);
  // a label centred on the right sideline: its right half is outside the frame
  const edge = pr.unproject(1075, 960, 0.02)!;
  const cc = clampFloorLabel(pr, edge, right, up, 0.8, 0.3, 0.02, SAFE_9x16);
  const xs = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => pr.project([cc[0] + a * 0.8, cc[1] + b * 0.3, 0.02]).x);
  assert.ok(Math.max(...xs) <= SAFE_9x16.right + 1 && Math.min(...xs) >= SAFE_9x16.left - 1, `${xs}`);
  assert.ok(pr.project([cc[0], cc[1], 0.02]).x < 1075 - 50);
});

console.log(`${n} tests passed`);
