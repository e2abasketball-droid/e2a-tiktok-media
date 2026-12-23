// v33guard tests (S2 w4): (1) motion33 hand-off crash guard, (2) crash-only parity on compiled hand-off plays (golden sha256 of the
// V3.3 solve recorded with the ORIGINAL motion33.ts at f44ffc75), (3) assets readiness race swap in the Lab comps (static).
//   cd template && npx tsx src/lab/v33guard/v33guard.test.mts
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import '../../t3d/rig.ts';
import '../../t3d/players/index.ts';
import {posAt} from '../../tactical/play.ts';
import type {Play} from '../../tactical/play.ts';
import {PLAYER3D_V33, athleteV33, ballV33, resetV33Caches} from '../../t3d/realism-v3-3/index.ts';
import {motionV33} from '../../t3d/realism-v3-3/motion33.ts';

const here = path.dirname(fileURLToPath(import.meta.url));
const SRC = path.join(here, '..', '..');
const TPL = path.join(SRC, '..');
const load = (id: string) => JSON.parse(fs.readFileSync(path.join(TPL, 'tactical', 'plays', `${id}.json`), 'utf8')) as Play;
let n = 0;
const test = (name: string, f: () => void) => { f(); n++; console.log(`ok ${n} - ${name}`); };
const rigOf = (play: Play, id: string) => PLAYER3D_V33[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
type Ev = {type: string; style?: string; t0: number; t1: number; from: string; to: string};

test('lab-s2-zoom-tb (not compiled, passer legacy-fallback): the hand-off solves; ball finite, at hip height, between passer and receiver', () => {
  const play = load('lab-s2-zoom-tb');
  resetV33Caches();
  const ev = (play.ball as unknown as Ev[]).find((e) => e.type === 'pass' && e.style === 'handoff')!;
  assert.ok(ev, 'fixture has a hand-off');
  for (let t = ev.t0 - 0.5; t <= ev.t1 + 0.2; t += 1 / 120) {
    const b = ballV33(play, t);
    assert.ok(b.every(Number.isFinite), `ball finite at ${t}`);
    for (const p of play.players) motionV33(play, p.id, t, rigOf(play, p.id));
    if (t >= ev.t0 && t <= ev.t1) {
      assert.ok(b[2] > 0.9 && b[2] < 1.4, `hip-height exchange z=${b[2].toFixed(3)} at ${t.toFixed(3)}`);
      const a = posAt(play.tracks[ev.from], t), z = posAt(play.tracks[ev.to], t);
      const d = Math.hypot(a[0] - z[0], a[1] - z[1]);
      assert.ok(Math.hypot(b[0] - a[0], b[1] - a[1]) <= d + 0.05 && Math.hypot(b[0] - z[0], b[1] - z[1]) <= d + 0.05, 'ball between the two players');
    }
  }
  const bc = {holder: null, pos: [0, 0, 0] as [number, number, number], lag: [0, 0, 0] as [number, number, number]};
  for (const p of play.players) assert.equal(athleteV33(play, p.id, ev.t0, rigOf(play, p.id), bc as never).source, 'legacy-fallback');
});

test('every hand-off play in tactical/plays solves (ballV33 + motionV33 over each hand-off window, 120 Hz)', () => {
  const dir = path.join(TPL, 'tactical', 'plays');
  let k = 0;
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.json'))) {
    let play: Play;
    try { play = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')); } catch { continue; }
    if (!play || !Array.isArray(play.ball) || !play.tracks) continue;
    const hos = (play.ball as unknown as Ev[]).filter((e) => e.type === 'pass' && e.style === 'handoff');
    if (!hos.length) continue;
    resetV33Caches();
    for (const ev of hos) for (let t = Math.max(0, ev.t0 - 0.6); t <= Math.min(play.duration, ev.t1 + 0.3); t += 1 / 120) {
      assert.ok(ballV33(play, t).every(Number.isFinite), `${play.id} ball at ${t}`);
      for (const id of [ev.from, ev.to]) motionV33(play, id, t, rigOf(play, id));
    }
    k++;
  }
  assert.ok(k >= 21, `scanned ${k} hand-off plays`);
});

test('parity: compiled hand-off plays hash byte-identical to the ORIGINAL motion33 (golden sha256, ball+motion 30 Hz + 120 Hz windows + athletes 10 Hz)', () => {
  const GOLD: Record<string, string> = {
    'realism-v3-3-5v5': '14bfa4f71415f3b29059745e6dc8c22c9339b622bbc1a40f6f4ebab2335872f8',
    bhbs: '78158c9c738b53a494c1e453cac8f9f29a6630e03d214690772604072d1c01a9',
  };
  // one fresh process per play: the engine has cross-play caches with size-based clears (rig.ts trunkCache > 50000,
  // motion33 bmemo/fmemo), so a hash taken after other plays depends on what ran before (pre-existing, see the report)
  for (const [id, sha] of Object.entries(GOLD)) {
    const out = path.join(os.tmpdir(), `v33guard-parity-${process.pid}-${id}.json`);
    execFileSync('npx', ['tsx', 'scripts/lab-v33guard-dump.mts', '--out', out, '--ids', id], {cwd: TPL, stdio: 'pipe'});
    const r = JSON.parse(fs.readFileSync(out, 'utf8')) as Record<string, {sha?: string; err?: string}>;
    fs.rmSync(out);
    assert.equal(r[id].sha, sha, `${id} ${r[id].err ?? ''}`);
  }
});

test('race swap: Lab comps use useAssetsCommitted; only the race probe still imports Probe.useAssets', () => {
  const swapped = ['lab/exp11/EXP11.tsx', 'lab/exp11/chrono33.tsx', 'lab/real3d/Real3D.tsx', 'lab/shotarc/ShotArcStill.tsx',
    'lab/vi/VILab3D.tsx', 'lab/vis3/VIS3Lab.tsx', 'course3d/Course3D.tsx', 't3d/AnimLab.tsx', 't3d/ChoreoLab.tsx'];
  for (const f of swapped) {
    const s = fs.readFileSync(path.join(SRC, f), 'utf8');
    assert.match(s, /import \{useAssetsCommitted as useAssets\} from '[./]+(lab\/)?stable\/useAssetsCommitted'/, f);
    assert.doesNotMatch(s, /from '[./]+(t3d\/)?Probe'/, f);
  }
  const walk = (d: string): string[] => fs.readdirSync(d, {withFileTypes: true}).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]));
  const users = walk(path.join(SRC, 'lab')).filter((f) => /\.tsx?$/.test(f) && /import \{useAssets\} from '[./]+t3d\/Probe'/.test(fs.readFileSync(f, 'utf8')));
  assert.deepEqual(users.map((f) => path.relative(SRC, f)), ['lab/vis3/raceProbe.tsx']);
});

test('production Tactical3D useLogo is untouched: the probe copy is verbatim (if this fails, Tactical3D changed: re-sync the probe)', () => {
  const body = (s: string, head: RegExp) => { const i = s.search(head); const j = s.indexOf('\n};', i); return s.slice(s.indexOf('\n', i + 1), j); };
  const t3 = fs.readFileSync(path.join(SRC, 't3d', 'Tactical3D.tsx'), 'utf8');
  const pr = fs.readFileSync(path.join(here, 'useLogoRace.tsx'), 'utf8');
  assert.equal(body(pr, /export const useLogoCurrent = /), body(t3, /\nconst useLogo = /));
  assert.match(body(t3, /\nconst useLogo = /), /setLogo\(img\);\s*continueRender\(h\);/, 'still the same-tick pattern (proposal not applied)');
  const prop = body(pr, /export const useLogoProposed = /);
  assert.doesNotMatch(prop, /setLogo\(img\);\s*continueRender/);
  assert.match(prop, /React\.useEffect\(\(\) => \{\s*if \(logo\) continueRender\(h\);\s*\}, \[logo, h\]\);/);
});

console.log(`# ${n} tests passed`);
