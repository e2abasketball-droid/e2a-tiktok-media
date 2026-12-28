// diagnosis: print the V3.3 arm-mode timeline + dribbles of one player (compiled script -> buildClip)
import fs from 'node:fs';
import {compilePlay33} from '../src/t3d/realism-v3-3/compile33.ts';
import {buildClip} from '../src/t3d/realism-v3-3/library33.ts';
const [f, id, a = '0', b = '99'] = process.argv.slice(2);
const play = JSON.parse(fs.readFileSync(f, 'utf8'));
const c = (compilePlay33(play) as any)[id];
const clip = buildClip(play, id, c.script, {seed: 1}, id) as any;
const r = (v: number) => Math.round(v * 1000) / 1000;
for (const k of clip.arms) if (k.t >= +a && k.t <= +b) console.log('arm', r(k.t), k.m, k.b);
for (const d of clip.dribbles) console.log('dribble', r(d.t0), r(d.t1), 'floors', d.floors.length, d.floors.slice(0, 4));
console.log('windows', JSON.stringify(clip.windows));
