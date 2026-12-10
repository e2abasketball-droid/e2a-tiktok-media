// E2A FOOT CONTACT QC on the solved skeleton (2026-12-02, Defensive Masterclass V2).
// Usage: npx tsx scripts/qc-dm-feet.mts <play.json> [--players O1,X1] [--hz 120] [--json]
// For choreo plays the authored planted phases (choreo.ts footAt) are the ground truth. While a foot is planted the
// sole must be on the floor: sole = min(heel joint z, ball joint z - rest ball height) (rest heel z = 0, rest ball joint
// z = 0.0378 x scale on the V3.2 rig). Reports float (sole above 1.5 cm while planted), penetration (below -1 cm) and
// slide (horizontal drift of the heel / ball point while that point is on the floor, > 2 cm per contact) - the same 2 cm slide threshold as
// qc-realism-v33.mts, measured per authored contact instead of per low-joint run.
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import type {V3} from '../src/tactical/geometry.ts';
import {sample} from '../src/tactical/play.ts';
import type {PlayWithActions} from '../src/t3d/rig.ts';
import {qconj, qmul, qrot} from '../src/t3d/skelclip.ts';
import {fkHeads} from '../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../src/t3d/realism-v3-3/scene33.ts';
import {resetV33Caches} from '../src/t3d/realism-v3-3/motion33.ts';
import {footAt, type Choreo} from '../src/t3d/choreo.ts';
import {setAthleteFix} from '../src/t3d/athleteFix.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const play = JSON.parse(fs.readFileSync(args[0], 'utf8')) as PlayWithActions & {choreo?: Record<string, Choreo>};
const ids = opt('--players', 'O1,X1').split(',').filter((id) => play.choreo?.[id]);
const HZ = Number(opt('--hz', '120'));
if (args.includes('--fix')) setAthleteFix({hands: true, garment: true, feet: true, floor: true});
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const r3 = (x: number) => Math.round(x * 1000) / 1000;
const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
resetV33Caches?.();
const out: Record<string, unknown> = {play: play.id, hz: HZ, fix: args.includes('--fix'), players: {}};
for (const id of ids) {
  const rig = rigOf(id);
  const by = new Map(rig.bones.map((x) => [x.name, x] as const));
  const c = play.choreo![id];
  let floatMax = 0, floatAt = 0, penMin = 0, penAt = 0, floatFrames = 0, plantedFrames = 0, slideMax = 0;
  const slides: {foot: string; t0: number; slide: number}[] = [];
  const runs: Record<string, {t0: number; p0: V3; max: number; h0: V3 | null; b0: V3 | null} | null> = {L: null, R: null};
  const N = Math.round(play.duration * HZ);
  for (let f = 0; f <= N; f++) {
    const t = f / HZ;
    const b = sample(play, t).ball;
    const a = athleteV33(play, id, t, rig, {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos});
    const at = fkHeads(rig, a.fr.bones, a.fr.hips, a.sc);
    const pt = (bone: string, k: string): V3 => {
      const fb = by.get(bone)!;
      const D = qmul(a.fr.bones[bone], qconj(fb.R));
      return add(at(bone), qrot(D, mul(sub(rig.restJoints[k], fb.head), a.sc)));
    };
    for (const [i, s] of [[0, 'L'], [1, 'R']] as const) {
      const fs_ = footAt(c, i, t);
      const heel = pt(`foot.${s}`, `heel${s}`);
      const ball = pt(`foot.${s}`, `ball${s}`);
      const sole = Math.min(heel[2] - rig.restJoints[`heel${s}`][2] * a.sc, ball[2] - rig.restJoints[`ball${s}`][2] * a.sc);
      if (sole < penMin) [penMin, penAt] = [sole, t];
      // a planted foot that is rolling onto its toes (heel lift before a push) is still in contact through the ball
      if (fs_.planted) {
        plantedFrames++;
        if (sole > floatMax) [floatMax, floatAt] = [sole, t];
        if (sole > 0.015) floatFrames++;
        // slide = drift of each sole point while IT is on the floor (heel while the heel is down, ball while the ball
        // is down): a heel peeling off a planted toe is a roll, not a slide
        const r = runs[s] ?? (runs[s] = {t0: t, p0: heel, max: 0, h0: null, b0: null});
        if (heel[2] < 0.012) {
          r.h0 ??= heel;
          r.max = Math.max(r.max, Math.hypot(heel[0] - r.h0[0], heel[1] - r.h0[1]));
        }
        if (ball[2] < 0.012) {
          r.b0 ??= ball;
          r.max = Math.max(r.max, Math.hypot(ball[0] - r.b0[0], ball[1] - r.b0[1]));
        }
      } else if (runs[s]) {
        slides.push({foot: s, t0: r3(runs[s]!.t0), slide: r3(runs[s]!.max)});
        runs[s] = null;
      }
    }
  }
  for (const s of ['L', 'R']) if (runs[s]) slides.push({foot: s, t0: r3(runs[s]!.t0), slide: r3(runs[s]!.max)});
  for (const s of slides) slideMax = Math.max(slideMax, s.slide);
  (out.players as Record<string, unknown>)[id] = {plantedFrames, floatMax: r3(floatMax), floatAt: r3(floatAt), floatFramesOver15mm: floatFrames, penMin: r3(penMin), penAt: r3(penAt),
    slideMax: r3(slideMax), slidesOver2cm: slides.filter((s) => s.slide > 0.02)};
}
if (args.includes('--json')) console.log(JSON.stringify(out));
else for (const [id, p] of Object.entries(out.players as Record<string, Record<string, unknown>>)) console.log(play.id, id, JSON.stringify(p));
