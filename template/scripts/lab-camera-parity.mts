// Parity probe for the smart camera: projects points with the ENGINE camera (src/t3d/camera3d.ts camera3At/toCam) and a
// real three.js PerspectiveCamera (lookAt + vertical fov, as Scene.tsx CameraSync does). Reads JSON on stdin:
// {"keys": [...], "lt": 1.2, "pt": 3.4, "play": "horns-rp-a-help", "aspect": 0.5625, "points": [[x,y,z], ...]} -> NDC list
// Run from template/: node --experimental-strip-types scripts/lab-camera-parity.mts < in.json
import fs from 'node:fs';
import * as THREE from 'three';
import {camera3At} from '../src/t3d/camera3d.ts';

const inp = JSON.parse(fs.readFileSync(0, 'utf8'));
const play = JSON.parse(fs.readFileSync(`tactical/plays/${inp.play}.json`, 'utf8'));
const c = camera3At(play, inp.keys, inp.lt, inp.pt);
const cam = new THREE.PerspectiveCamera(c.fov, inp.aspect, 0.1, 120);
cam.position.set(...c.pos);
cam.up.set(...c.up);
cam.lookAt(...c.target);
cam.updateMatrixWorld(); cam.updateProjectionMatrix();
const out = inp.points.map((p: number[]) => { const v = new THREE.Vector3(p[0], p[1], p[2]).project(cam); return [v.x, v.y]; });
process.stdout.write(JSON.stringify({ndc: out, pos: c.pos}));
