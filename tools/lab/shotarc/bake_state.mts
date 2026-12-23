// Lab shotarc: engine state of a MISSED shot at the ring contact (for the offline rebound bake).
// Prints JSON {t1, hit, vIn, until, shotIndex}: hit = play.ts ring contact point (missHitOf), vIn = the flight's velocity
// arriving there (one-sided finite difference of sample() over the last 1 ms, i.e. legacy OR gravity arc as the play says),
// until = the next ball event's start (or the play's end): the bake must stop there.
//   cd template && node --experimental-strip-types ../tools/lab/shotarc/bake_state.mts <play.json>
import fs from 'node:fs';
import {sample, missHitOf} from '../../../template/src/tactical/play.ts';
import type {Play} from '../../../template/src/tactical/play.ts';

const play: Play = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const i = play.ball.findIndex((e) => e.type === 'shot' && (e as {make?: boolean}).make === false);
if (i < 0) { console.error('no missed jump shot (type shot, make false) in this play'); process.exit(2); }
const e = play.ball[i] as Extract<Play['ball'][number], {type: 'shot'}>;
const hit = missHitOf(play, e);
const d = 1e-3;
const a = sample(play, e.t1 - d).ball.pos, b = sample(play, e.t1 - 1e-7).ball.pos;
const vIn = [0, 1, 2].map((k) => (b[k] - a[k]) / (d - 1e-7));
const nxt = play.ball.slice(i + 1).map((x) => (x.type === 'hold' ? x.from : x.t0)).filter((t) => t >= e.t1 - 1e-9);
console.log(JSON.stringify({shotIndex: i, t1: e.t1, hit, end: b, vIn, until: nxt.length ? Math.min(...nxt) : play.duration, hasReb: play.ball.some((x) => x.type === 'reb')}));
