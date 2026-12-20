// Self-test for the pure helpers of the MG library (no rendering). Run:
//   cd template && npx esbuild src/lab/mg/selftest.ts --bundle --platform=node --outfile=/tmp/lab/mg/selftest.cjs --log-level=error \
//     --loader:.png=empty && node /tmp/lab/mg/selftest.cjs
import {splinePoints} from './tactical';
import {matchOffset, rampSpeed, slowMoRampDuration} from './transitions';
import {MAX_PUSH} from './documentary';
import {MG_ITEMS, MG_ITEM_FRAMES} from './gallery';
import {inOut, prog, SAFE} from './core';

let fails = 0;
const ok = (name: string, cond: boolean, info = '') => { console.log(`${cond ? 'PASS' : 'FAIL'} ${name} ${info}`); if (!cond) fails++; };

const sp = splinePoints([[0, 0], [100, 0], [100, 100]]);
ok('spline starts/ends at the given points', sp.p[0][0] === 0 && sp.p[sp.p.length - 1][1] === 100);
ok('spline length >= chord sum (200)', sp.len[sp.len.length - 1] >= 199, sp.len[sp.len.length - 1].toFixed(1));
const P = {rampAt: 0.8, rate: 0.3, rampIn: 0.25, slowFor: 1, rampOut: 0.25};
ok('ramp speed 1x before / rate during / 1x after', rampSpeed(0.5, P) === 1 && Math.abs(rampSpeed(1.5, P) - 0.3) < 1e-9 && rampSpeed(3, P) === 1);
const d = slowMoRampDuration({sourceSeconds: 2, ...P}, 30);
ok('slow-mo output longer than the source', d > 60 && d < 120, `${d} frames for 60 source frames`);
ok('match offset', matchOffset([540, 900], [600, 1000]).join() === '-60,-100');
ok('photo push capped at 6 %', MAX_PUSH <= 1.06);
ok('gallery has 15-30 items', MG_ITEMS.length >= 15 && MG_ITEMS.length <= 30, `${MG_ITEMS.length}`);
ok('gallery names unique', new Set(MG_ITEMS.map((i) => i.name)).size === MG_ITEMS.length);
ok('item length ~2.5 s', MG_ITEM_FRAMES >= 72 && MG_ITEM_FRAMES <= 84, `${MG_ITEM_FRAMES}`);
ok('prog/inOut bounds', prog(-1, 0, 1) === 0 && prog(5, 0, 1) === 1 && inOut(1, 2) === 1 && inOut(0, 2) === 0);
ok('safe zone (top 220, bottom 420)', SAFE.top === 220 && SAFE.bottom === 1500);
console.log(fails ? `${fails} FAILED` : 'ALL PASS');
process.exit(fails ? 1 : 0);
