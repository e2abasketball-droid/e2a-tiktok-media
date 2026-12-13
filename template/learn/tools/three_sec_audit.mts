// E2A Learn: RESTRICTED-AREA (3 SECONDS) + PASS APEX audit (reusable; detects, never edits).
// 3 s: an attacker whose feet are inside the restricted area (FIBA lane |x| <= 2.45 m, y <= 5.8 m from the baseline)
//   while his team controls the ball (holder or pass between attackers). The count resets when he leaves the lane,
//   and stops while a shot is in the air / the ball is loose (rebound), as in the FIBA rule. A streak > 3.0 s fails.
//   A body margin is not added: the feet point is the player's floor position.
// APEX: highest ball point of every pass flight (m). --apex-max (default 3.4) fails higher flights.
//   npx tsx learn/tools/three_sec_audit.mts tactical/plays/x.json [...] [--json out.json] [--max 3.0] [--apex-max 3.4]
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const opt = (k: string, d?: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const out = opt('--json');
const MAX = +(opt('--max', '3.0')!), APEX = +(opt('--apex-max', '3.4')!);
const skip = new Set(['--json', '--max', '--apex-max'].map((k) => opt(k)).filter(Boolean) as string[]);
const files = args.filter((f) => f.endsWith('.json') && !skip.has(f));
if (files.some((f) => (JSON.parse(fs.readFileSync(f, 'utf8')).realism ?? 0) >= 2)) await import('../../src/t3d/rig.ts');
const DT = 1 / 30;
type Streak = {play: string; player: string; from: number; to: number; dur: number};
const streaks: Streak[] = [], flights: {play: string; event: string; t0: number; t1: number; apex: number; at: number}[] = [];
let bad = 0;
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  const offIds: string[] = p.players.filter((x: {team: string}) => x.team === 'O' || x.team === 'off' || x.id.startsWith('O')).map((x: {id: string}) => x.id);
  const isOff = (id?: string) => !!id && offIds.includes(id);
  const end = p.duration ?? Math.max(...p.ball.map((e: {t1?: number; to?: number}) => e.t1 ?? e.to ?? 0));
  // offence control: hold/dribble by an attacker, or a pass from one attacker to another
  const control = (t: number) => {
    for (const e of p.ball) {
      const a = e.t0 ?? e.from, b = e.t1 ?? e.to;
      if (typeof a !== 'number' || typeof b !== 'number' || t < a - 1e-6 || t > b + 1e-6) continue;
      if (e.type === 'pass') return isOff(e.from) && isOff(e.to);
      if (e.type === 'hold' || e.type === 'dribble') return isOff(e.player);
      return false;                                    // shot, miss, rebound, loose ball
    }
    return false;
  };
  const run: Record<string, number | null> = Object.fromEntries(offIds.map((id) => [id, null]));
  const close = (id: string, t: number) => {
    const s = run[id];
    if (s !== null) {
      const dur = +(t - s).toFixed(2);
      if (dur > 0.5) streaks.push({play: p.id, player: id, from: +s.toFixed(2), to: +t.toFixed(2), dur});
      if (dur > MAX) { bad++; console.log(`FAIL [${p.id}] ${id} in the restricted area ${dur} s (${s.toFixed(2)}-${t.toFixed(2)})`); }
    }
    run[id] = null;
  };
  for (let t = 0; t <= end + 1e-6; t += DT) {
    const fr = sample(p, t);
    const ctl = control(t);
    for (const id of offIds) {
      const q = fr.players[id].pos;
      const inside = Math.abs(q[0]) <= 2.45 && q[1] <= 5.8;
      if (inside && ctl) { if (run[id] === null) run[id] = t; } else close(id, t);
    }
  }
  for (const id of offIds) close(id, end);
  for (const e of p.ball) {
    if (e.type !== 'pass') continue;
    // SYS-2: the V3.3 renderer flies every pass as a pure ballistic arc (ev.arc ignored): apex = z_chord + g*T^2/8
    // (z_chord: overhead 2.25 m, chest/bounce 1.30 m). play.ts sample() honours ev.arc, so it is NOT what is rendered.
    const T = e.t1 - e.t0, apex = (e.style === 'overhead' ? 2.25 : 1.30) + 9.81 * T * T / 8, at = e.t0 + T / 2;
    flights.push({play: p.id, event: `pass ${e.from}→${e.to} (${e.style})`, t0: e.t0, t1: e.t1, apex: +apex.toFixed(2), at: +at.toFixed(2)});
    if (apex > APEX) { bad++; console.log(`FAIL [${p.id}] pass ${e.from}→${e.to} ${e.style} apex ${apex.toFixed(2)} m (${e.t0}-${e.t1}, flight ${(e.t1 - e.t0).toFixed(2)} s)`); }
  }
}
const longest = streaks.reduce((m, s) => Math.max(m, s.dur), 0);
console.log(`${files.length} plays: longest restricted-area streak ${longest} s (max ${MAX}), max pass apex ${Math.max(0, ...flights.map((f) => f.apex))} m (max ${APEX}); ${bad} fail(s)`);
if (out) fs.writeFileSync(out, JSON.stringify({max_dwell_s: MAX, apex_max_m: APEX, fails: bad, longest_streak_s: longest, streaks, flights}, null, 1));
process.exit(bad ? 1 : 0);
