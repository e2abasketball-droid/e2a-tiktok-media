// E2A MG2: DYNAMIC ON-COURT 2D GRAPHICS. Movement arrows, pass lines with a measured lane, ball trajectories, distance tape,
// advantage meter, numerical superiority, floor zones, matchup tethers. All inputs are screen px (project 3D with anchors3d.ts).
// Measured values (metres, counts, lane clear) are COMPUTED from the inputs, never typed as text.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MG, SHADOW, durationOf, inOut, lerp, prog, useT} from '../mg/core';
import {splinePoints} from '../mg/tactical';
import {advantageAt, arcPoints2D, dist, inPolygon, laneCheck, polyAt, polyUpTo, ptAt, roleColour} from './core2';
import type {Pt, Track} from './core2';

const pathD = (p: Pt[]) => p.map((q, i) => `${i ? 'L' : 'M'}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(' ');

// ---------------------------------------------------------------------------------------------- 7 movement arrow
export type MoveKind = 'cut' | 'drive' | 'relocate' | 'sprint';
export type MovementArrowProps = {points: Pt[]; kind?: MoveKind; at?: number; draw?: number; color?: string; width?: number; flow?: boolean; label?: string; duration?: number; labelShift?: [number, number]};
/** <MovementArrow points={[[300,1200],[420,900],[700,820]]} kind="drive"/> : broadcast-telestrator arrow: a TAPERED filled ribbon
 *  (thin at the start, full at the head) with chevrons that flow along it once drawn. Different from PathReveal (constant stroke,
 *  pass/screen/dribble notation): this one shows player movement energy. drive = gold, cut = gold, relocate = white, sprint = gold + speed ticks. */
export const MovementArrow: React.FC<MovementArrowProps> = ({points, kind = 'cut', at = 0, draw = 0.8, color, width = 34, flow = true, label, duration = 2.5, labelShift}) => {
  const t = useT();
  const a = inOut(t, duration, 0.08, 0.25);
  const col = color ?? (kind === 'relocate' ? MG.white : MG.gold);
  const sp = React.useMemo(() => splinePoints(points, 20).p, [points]);
  const k = prog(t, at, at + draw);
  const vis = polyUpTo(sp, k);
  if (vis.length < 2) return null;
  // ribbon outline: offset each point by a half width that grows along the path
  const n = vis.length;
  const L: Pt[] = [], R: Pt[] = [];
  for (let i = 0; i < n; i++) {
    const p = vis[i], q = vis[Math.min(n - 1, i + 1)], o = vis[Math.max(0, i - 1)];
    const dx = q[0] - o[0], dy = q[1] - o[1], m = Math.hypot(dx, dy) || 1;
    const hw = (width / 2) * (0.25 + 0.75 * (i / (n - 1))) * (i === n - 1 ? 0.7 : 1);
    L.push([p[0] - (dy / m) * hw, p[1] + (dx / m) * hw]);
    R.push([p[0] + (dy / m) * hw, p[1] - (dx / m) * hw]);
  }
  const tip = vis[n - 1], pre = vis[Math.max(0, n - 4)];
  const ang = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]);
  const H = width * 1.15;
  const head = [[tip[0] + Math.cos(ang) * H, tip[1] + Math.sin(ang) * H], [tip[0] + Math.cos(ang + 2.1) * H, tip[1] + Math.sin(ang + 2.1) * H],
    [tip[0] + Math.cos(ang - 2.1) * H, tip[1] + Math.sin(ang - 2.1) * H]].map((q) => q.map((v) => v.toFixed(1)).join(',')).join(' ');
  const ribbon = pathD([...L, ...R.reverse()]) + ' Z';
  const chevrons: React.ReactNode[] = [];
  if (flow && k >= 1) {
    const cnt = 4;
    for (let i = 0; i < cnt; i++) {
      const u = ((t - at - draw) * 0.55 + i / cnt) % 1;
      if (u < 0.12 || u > 0.9) continue;
      const c = polyAt(vis, u), c2 = polyAt(vis, Math.min(1, u + 0.01));
      const ag = (Math.atan2(c2[1] - c[1], c2[0] - c[0]) * 180) / Math.PI;
      const s = width * 0.22 * (0.4 + 0.6 * u);
      chevrons.push(<path key={i} d={`M${-s},${-s * 1.3} L${s},0 L${-s},${s * 1.3}`} transform={`translate(${c[0]} ${c[1]}) rotate(${ag})`}
        fill="none" stroke={MG.navy} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" opacity={0.75} />);
    }
  }
  const ticks = kind === 'sprint' ? [0.2, 0.35, 0.5].map((u, i) => {
    const c = polyAt(vis, u * k), c2 = polyAt(vis, Math.min(1, u * k + 0.02));
    const ag = Math.atan2(c2[1] - c[1], c2[0] - c[0]) + Math.PI / 2;
    const off = width * 1.1;
    return <line key={i} x1={c[0] + Math.cos(ag) * off} y1={c[1] + Math.sin(ag) * off} x2={c[0] + Math.cos(ag) * (off + 26) - (c2[0] - c[0]) * 2} y2={c[1] + Math.sin(ag) * (off + 26) - (c2[1] - c[1]) * 2}
      stroke={col} strokeWidth={5} strokeLinecap="round" opacity={0.7} />;
  }) : null;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <path d={ribbon} fill="rgba(6,15,34,0.55)" stroke="rgba(6,15,34,0.55)" strokeWidth={8} strokeLinejoin="round" />
        <polygon points={head} fill="rgba(6,15,34,0.55)" stroke="rgba(6,15,34,0.55)" strokeWidth={8} strokeLinejoin="round" />
        <path d={ribbon} fill={col} opacity={0.95} />
        <polygon points={head} fill={col} />
        {chevrons}
        {ticks}
      </svg>
      {label ? <div style={{position: 'absolute', left: tip[0] - 220 + (labelShift?.[0] ?? 0), width: 440, top: tip[1] - 110 + (labelShift?.[1] ?? 0), textAlign: 'center', fontFamily: MG.display, fontSize: 54, color: col,
        textShadow: SHADOW, opacity: prog(t, at + draw * 0.8, at + draw + 0.2)}}>{label}</div> : null}
    </AbsoluteFill>
  );
};
export const movementArrowDuration = (p: Partial<MovementArrowProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 8 pass line (measured lane)
export type PassKind = 'chest' | 'bounce' | 'lob';
export type PassLineProps = {from: Track; to: Track; at?: number; flight?: number; kind?: PassKind; defenders?: Track[]; laneHalf?: number; showLane?: boolean; label?: string; duration?: number; labelShift?: [number, number]};
/** <PassLine from={passer} to={receiver} defenders={[x2, x4]} at={0.4}/> : the lane corridor is measured at release (laneCheck):
 *  CLEAR = gold corridor + "LANE OPEN"; BLOCKED = white corridor, ✕ on the blocking defender (a good defensive play is not red).
 *  Then the ball travels (chest straight, bounce via a floor point, lob arced) and the receiver gets a catch pop. */
export const PassLine: React.FC<PassLineProps> = ({from, to, at = 0.4, flight = 0.55, kind = 'chest', defenders = [], laneHalf = 60, showLane = true, label, duration = 2.5, labelShift}) => {
  const t = useT();
  const a = inOut(t, duration, 0.1, 0.25);
  const rel = Math.min(t, at);
  const A = ptAt(from, rel), B = ptAt(to, at + flight);
  const D = defenders.map((d) => ptAt(d, rel));
  const lane = laneCheck(A, B, D, laneHalf);
  const col = lane.clear ? MG.gold : MG.white;
  const ln = prog(t, 0, at);
  const ang = Math.atan2(B[1] - A[1], B[0] - A[0]);
  const nx = -Math.sin(ang) * laneHalf, ny = Math.cos(ang) * laneHalf;
  const corridor = `${A[0] + nx},${A[1] + ny} ${A[0] + (B[0] - A[0]) * ln + nx},${A[1] + (B[1] - A[1]) * ln + ny} ${A[0] + (B[0] - A[0]) * ln - nx},${A[1] + (B[1] - A[1]) * ln - ny} ${A[0] - nx},${A[1] - ny}`;
  const path: Pt[] = kind === 'lob' ? arcPoints2D(A, B, 140) : kind === 'bounce'
    ? [A, [lerp(A[0], B[0], 0.62), lerp(A[1], B[1], 0.62) + 40], B] : [A, B];
  const fk = prog(t, at, at + flight, (x) => x);
  const ball = polyAt(path, fk);
  const caught = t >= at + flight;
  const pop = prog(t, at + flight, at + flight + 0.45);
  const lift = kind === 'lob' ? 1 + 0.35 * Math.sin(Math.PI * fk) : 1;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        {showLane ? <polygon points={corridor} fill="none" stroke="rgba(6,15,34,0.55)" strokeWidth={9} /> : null}
        {showLane ? <polygon points={corridor} fill={col} fillOpacity={0.28} stroke={col} strokeWidth={5} strokeDasharray="18 12" /> : null}
        <path d={pathD(polyUpTo(path, Math.max(ln * 0.999, fk)))} fill="none" stroke={MG.white} strokeWidth={7} strokeDasharray="22 16" strokeLinecap="round" opacity={0.9} />
        {!lane.clear && lane.blocker >= 0 ? (
          <g transform={`translate(${D[lane.blocker][0]} ${D[lane.blocker][1] - 70})`} opacity={ln}>
            <circle r={30} fill={MG.navy} stroke={MG.white} strokeWidth={4} />
            <path d="M-12,-12 L12,12 M12,-12 L-12,12" stroke={MG.white} strokeWidth={7} strokeLinecap="round" />
          </g>
        ) : null}
        {t >= at && !caught ? (
          <g><circle cx={ball[0]} cy={ball[1]} r={17 * lift} fill="#E06A2C" stroke={MG.navy} strokeWidth={3} /></g>
        ) : null}
        {caught ? <circle cx={B[0]} cy={B[1]} r={40 + 60 * pop} fill="none" stroke={col} strokeWidth={7} opacity={1 - pop} /> : null}
      </svg>
      <div style={{position: 'absolute', left: (A[0] + B[0]) / 2 - (ny < 0 ? -nx : nx) * 1.9 - 220 + (labelShift?.[0] ?? 0), width: 440, top: (A[1] + B[1]) / 2 - Math.abs(ny) * 1.9 - 30 + (labelShift?.[1] ?? 0), textAlign: 'center', opacity: prog(t, at * 0.6, at)}}>
        <span style={{fontFamily: MG.body, fontWeight: 900, fontSize: 32, letterSpacing: 3, color: MG.navy, background: col, padding: '6px 14px', borderRadius: 8}}>
          {label ?? (lane.clear ? 'LANE OPEN' : 'LANE CLOSED')}
        </span>
      </div>
    </AbsoluteFill>
  );
};
export const passLineDuration = (p: Partial<PassLineProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 9 ball trajectory
export type ShotResult = 'make' | 'miss' | 'none';
export type BallTrajectoryProps = {from: Pt; to: Pt; lift?: number; path?: Pt[]; floor?: Pt[]; at?: number; flight?: number; result?: ShotResult; label?: string; duration?: number};
/** <BallTrajectory from={shooterHands} to={rim} lift={360} result="make"/> : the ball flies along the arc leaving a dotted trace, its floor
 *  shadow slides underneath (depth cue), then MAKE = gold rim burst, MISS = white ✕. Over Tactical3D pass `path` (and `floor`)
 *  = arcPoints3D(...) projected with project3d (true 3D arc). */
export const BallTrajectory: React.FC<BallTrajectoryProps> = ({from, to, lift = 360, path, floor, at = 0.2, flight = 1.0, result = 'make', label, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.1, 0.25);
  const P = React.useMemo(() => path ?? arcPoints2D(from, to, lift, 48), [path, from, to, lift]);
  const F = React.useMemo(() => floor ?? P.map((_, i) => [lerp(from[0], to[0], i / (P.length - 1)), lerp(from[1], to[1], i / (P.length - 1)) + 40] as Pt), [floor, P, from, to]);
  const k = prog(t, at, at + flight, (x) => x);
  const ball = polyAt(P, k), sh = polyAt(F, k);
  const end = P[P.length - 1];
  const done = t >= at + flight;
  const r = prog(t, at + flight, at + flight + 0.5);
  const trace = polyUpTo(P, k);
  const h = Math.max(0, sh[1] - ball[1]);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        {trace.length > 1 ? <path d={pathD(trace)} fill="none" stroke={MG.white} strokeWidth={6} strokeDasharray="2 16" strokeLinecap="round" opacity={0.95} /> : null}
        {t >= at && !done ? (
          <>
            <ellipse cx={sh[0]} cy={sh[1]} rx={Math.max(8, 22 - h * 0.03)} ry={Math.max(3, 7 - h * 0.01)} fill="rgba(0,0,0,0.35)" />
            <circle cx={ball[0]} cy={ball[1]} r={22} fill="#E06A2C" stroke={MG.navy} strokeWidth={3} />
            <path d={`M${ball[0] - 22},${ball[1]} L${ball[0] + 22},${ball[1]} M${ball[0]},${ball[1] - 22} L${ball[0]},${ball[1] + 22}`} stroke={MG.navy} strokeWidth={2} />
          </>
        ) : null}
        {done && result === 'make' ? (
          <>
            <circle cx={end[0]} cy={end[1]} r={30 + 80 * r} fill="none" stroke={MG.gold} strokeWidth={8} opacity={1 - r} />
            {Array.from({length: 10}, (_, i) => {
              const g = (i / 10) * Math.PI * 2;
              return <line key={i} x1={end[0] + Math.cos(g) * (36 + 40 * r)} y1={end[1] + Math.sin(g) * (36 + 40 * r)} x2={end[0] + Math.cos(g) * (50 + 70 * r)} y2={end[1] + Math.sin(g) * (50 + 70 * r)}
                stroke={MG.gold} strokeWidth={6} strokeLinecap="round" opacity={1 - r} />;
            })}
          </>
        ) : null}
        {done && result === 'miss' ? (
          <g transform={`translate(${end[0]} ${end[1] - 70}) scale(${0.6 + 0.4 * prog(t, at + flight, at + flight + 0.2)})`}>
            <circle r={34} fill={MG.navy} stroke={MG.white} strokeWidth={4} />
            <path d="M-13,-13 L13,13 M13,-13 L-13,13" stroke={MG.white} strokeWidth={7} strokeLinecap="round" />
          </g>
        ) : null}
      </svg>
      {label ? <div style={{position: 'absolute', left: end[0] - 240, width: 480, top: end[1] - 190, textAlign: 'center', fontFamily: MG.display, fontSize: 58,
        color: result === 'make' ? MG.gold : MG.white, textShadow: SHADOW, opacity: r}}>{label}</div> : null}
    </AbsoluteFill>
  );
};
export const ballTrajectoryDuration = (p: Partial<BallTrajectoryProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 10 distance indicator
export type DistanceTone = 'space' | 'neutral' | 'error';
export type DistanceIndicatorProps = {a: Track; b: Track; pxPerMetre?: number; metres?: (t: number) => number; tone?: DistanceTone; label?: string; at?: number; decimals?: number; duration?: number; labelShift?: [number, number]};
/** <DistanceIndicator a={shooter} b={closestDefender} tone="space"/> : a measuring tape between two moving points with metre ticks and a
 *  LIVE value (px / pxPerMetre, or a `metres(t)` function from court coordinates, e.g. project3d court distance). space = gold
 *  (offensive room), neutral = white, error = red (defender too far: defensive error only). */
export const DistanceIndicator: React.FC<DistanceIndicatorProps> = ({a: TA, b: TB, pxPerMetre = 72, metres, tone = 'space', label, at = 0, decimals = 1, duration = 2.5, labelShift}) => {
  const t = useT();
  const al = inOut(t - at, duration - at, 0.15, 0.25);
  if (t < at || al <= 0) return null;
  const A = ptAt(TA, t), B = ptAt(TB, t);
  const k = prog(t, at, at + 0.45);
  const Bk: Pt = [lerp(A[0], B[0], k), lerp(A[1], B[1], k)];
  const m = metres ? metres(t) : dist(A, B) / pxPerMetre;
  const col = tone === 'error' ? MG.red : tone === 'neutral' ? MG.white : MG.gold;
  const ang = Math.atan2(B[1] - A[1], B[0] - A[0]);
  const nx = -Math.sin(ang), ny = Math.cos(ang);
  const total = dist(A, B);
  const ticks: React.ReactNode[] = [];
  const step = metres ? total / Math.max(1, m) : pxPerMetre;
  for (let d = step; d < total * k - 4; d += step) {
    const p: Pt = [A[0] + Math.cos(ang) * d, A[1] + Math.sin(ang) * d];
    ticks.push(<line key={d} x1={p[0] - nx * 12} y1={p[1] - ny * 12} x2={p[0] + nx * 12} y2={p[1] + ny * 12} stroke={col} strokeWidth={4} />);
  }
  const cap = (p: Pt, key: string) => <line key={key} x1={p[0] - nx * 26} y1={p[1] - ny * 26} x2={p[0] + nx * 26} y2={p[1] + ny * 26} stroke={col} strokeWidth={7} strokeLinecap="round" />;
  const mid: Pt = [(A[0] + Bk[0]) / 2, (A[1] + Bk[1]) / 2];
  const side = ny < 0 ? 1 : -1;
  return (
    <AbsoluteFill style={{opacity: al}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <line x1={A[0]} y1={A[1]} x2={Bk[0]} y2={Bk[1]} stroke="rgba(6,15,34,0.6)" strokeWidth={14} strokeLinecap="round" />
        <line x1={A[0]} y1={A[1]} x2={Bk[0]} y2={Bk[1]} stroke={col} strokeWidth={6} strokeLinecap="round" />
        {ticks}
        {cap(A, 'a')}
        {k >= 1 ? cap(B, 'b') : null}
      </svg>
      <div style={{position: 'absolute', left: mid[0] + nx * 70 * side - 160 + (labelShift?.[0] ?? 0), width: 320, top: mid[1] + ny * 70 * side - 46 + (labelShift?.[1] ?? 0), textAlign: 'center', opacity: prog(t, at + 0.3, at + 0.55)}}>
        <div style={{display: 'inline-block', background: 'rgba(11,28,61,0.9)', border: `3px solid ${col}`, borderRadius: 12, padding: '4px 16px'}}>
          <span style={{fontFamily: MG.display, fontSize: 54, color: col}}>{m.toFixed(decimals)} m</span>
          {label ? <div style={{fontFamily: MG.body, fontWeight: 800, fontSize: 24, letterSpacing: 3, color: MG.white, marginTop: -4}}>{label}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
export const distanceIndicatorDuration = (p: Partial<DistanceIndicatorProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 11 advantage meter
export type AdvantageMeterProps = {from?: number; to?: number; at?: number; move?: number; label?: string; offence?: string; defence?: string; y?: number; duration?: number};
/** <AdvantageMeter from={0} to={1.5} label="ADVANTAGE"/> : a tug-of-war bar (-2 defence .. +2 offence); the marker slides as the play
 *  creates the advantage, the offence side fills gold. Shows a CHANGE of advantage over time (AdvantageBadge shows a static count). */
export const AdvantageMeter: React.FC<AdvantageMeterProps> = ({from = 0, to = 1.5, at = 0.4, move = 1.0, label = 'ADVANTAGE', offence = 'OFFENCE', defence = 'DEFENCE', y = 300, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.2, 0.25);
  const v = advantageAt(t, from, to, at, move);
  const W = 760, x0 = 160, cx = x0 + W / 2;
  const mx = cx + (v / 2) * (W / 2);
  const seg = 8;
  const txt = Math.abs(v) < 0.25 ? 'EVEN' : v > 0 ? `+${v.toFixed(1)} ${offence}` : `${v.toFixed(1)} ${defence}`;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y - 70, left: x0, width: W, textAlign: 'center', fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: MG.gold, textShadow: SHADOW}}>{label}</div>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <rect x={x0 - 8} y={y - 8} width={W + 16} height={56} rx={14} fill="rgba(11,28,61,0.88)" />
        {Array.from({length: seg}, (_, i) => {
          const sx = x0 + (i * W) / seg + 3, c = x0 + ((i + 0.5) * W) / seg;
          const on = v > 0 ? c > cx && c < mx : c < cx && c > mx;
          return <rect key={i} x={sx} y={y} width={W / seg - 6} height={40} rx={6} fill={on ? (v > 0 ? MG.gold : MG.white) : 'rgba(255,255,255,0.12)'} />;
        })}
        <line x1={cx} y1={y - 16} x2={cx} y2={y + 56} stroke={MG.white} strokeWidth={4} opacity={0.6} />
        <polygon points={`${mx},${y + 46} ${mx - 20},${y + 80} ${mx + 20},${y + 80}`} fill={MG.white} stroke={MG.navy} strokeWidth={3} />
      </svg>
      <div style={{position: 'absolute', top: y + 92, left: x0, width: W, display: 'flex', justifyContent: 'space-between', fontFamily: MG.body, fontWeight: 800, fontSize: 26, letterSpacing: 3, color: MG.muted}}>
        <span>{defence}</span><span>{offence}</span>
      </div>
      <div style={{position: 'absolute', top: y + 140, left: 0, right: 0, textAlign: 'center', fontFamily: MG.display, fontSize: 72, color: v > 0.25 ? MG.gold : MG.white, textShadow: SHADOW}}>{txt}</div>
    </AbsoluteFill>
  );
};
export const advantageMeterDuration = (p: Partial<AdvantageMeterProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 12 numerical superiority
export type NumbersAdvantageProps = {zone: Pt[]; offence: Pt[]; defence: Pt[]; at?: number; label?: string; chipY?: number; duration?: number};
/** count players of each team inside the zone polygon */
export const countInZone = (zone: Pt[], offence: Pt[], defence: Pt[]) => ({o: offence.filter((p) => inPolygon(p, zone)).length, x: defence.filter((p) => inPolygon(p, zone)).length});
/** <NumbersAdvantage zone={weakSidePoly} offence={oPts} defence={xPts}/> : the zone lights up, each attacker then each defender INSIDE the zone
 *  gets a pop marker, and a chip shows the computed count ("3 v 2"). Gold when offence outnumbers, white otherwise. */
export const NumbersAdvantage: React.FC<NumbersAdvantageProps> = ({zone, offence, defence, at = 0.2, label, chipY = 300, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.15, 0.25);
  const c = countInZone(zone, offence, defence);
  const inO = offence.filter((p) => inPolygon(p, zone)), inX = defence.filter((p) => inPolygon(p, zone));
  const sup = c.o > c.x;
  const col = sup ? MG.gold : MG.white;
  const z = prog(t, at, at + 0.4);
  const step = 0.16;
  const tO = at + 0.45, tX = tO + inO.length * step + 0.1, tR = tX + inX.length * step + 0.1;
  const pop = (p: Pt, i: number, t0: number, team: 'O' | 'X') => {
    const k = prog(t, t0 + i * step, t0 + i * step + 0.25);
    if (k <= 0) return null;
    return <circle key={`${team}${i}`} cx={p[0]} cy={p[1]} r={44 * (0.6 + 0.4 * k)} fill="none" stroke={team === 'O' ? MG.gold : MG.white} strokeWidth={6} opacity={k} />;
  };
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <polygon points={zone.map((p) => p.join(',')).join(' ')} fill={col} opacity={0.18 * z} stroke={col} strokeWidth={5} strokeDasharray="20 12" strokeOpacity={z} />
        {inO.map((p, i) => pop(p, i, tO, 'O'))}
        {inX.map((p, i) => pop(p, i, tX, 'X'))}
      </svg>
      <div style={{position: 'absolute', top: chipY, left: 0, right: 0, textAlign: 'center', opacity: prog(t, tR, tR + 0.3), transform: `scale(${0.85 + 0.15 * prog(t, tR, tR + 0.3)})`}}>
        <div style={{display: 'inline-block', background: 'rgba(11,28,61,0.92)', border: `4px solid ${col}`, borderRadius: 16, padding: '8px 34px'}}>
          <div style={{fontFamily: MG.display, fontSize: 110, color: col, lineHeight: 1.05}}>{c.o} v {c.x}</div>
          <div style={{fontFamily: MG.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: MG.white}}>{label ?? (sup ? 'NUMBERS ADVANTAGE' : 'NO ADVANTAGE')}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
export const numbersAdvantageDuration = (p: Partial<NumbersAdvantageProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 13 court zone
export type ZoneShape = {kind: 'poly'; pts: Pt[]} | {kind: 'ellipse'; c: Pt; rx: number; ry: number};
export type CourtZoneProps = {shape: ZoneShape; style?: 'hatch' | 'fill' | 'grid'; color?: string; label?: string; at?: number; sweep?: number; duration?: number; labelShift?: [number, number]};
/** <CourtZone shape={{kind:'ellipse', c:[700,700], rx:200, ry:90}} style="hatch" label="GAP"/> : a floor area painted with a sweep
 *  reveal and a slowly moving hatch / grid texture (space you want the viewer to SEE). Gold by default. */
export const CourtZone: React.FC<CourtZoneProps> = ({shape, style = 'hatch', color = MG.gold, label, at = 0.1, sweep = 0.5, duration = 2.5, labelShift}) => {
  const t = useT();
  const a = inOut(t, duration, 0.1, 0.25);
  const k = prog(t, at, at + sweep);
  const id = React.useId().replace(/:/g, '');
  const box = shape.kind === 'poly'
    ? [Math.min(...shape.pts.map((p) => p[0])), Math.min(...shape.pts.map((p) => p[1])), Math.max(...shape.pts.map((p) => p[0])), Math.max(...shape.pts.map((p) => p[1]))]
    : [shape.c[0] - shape.rx, shape.c[1] - shape.ry, shape.c[0] + shape.rx, shape.c[1] + shape.ry];
  const el = (props: React.SVGProps<SVGElement>) => shape.kind === 'poly'
    ? <polygon points={shape.pts.map((p) => p.join(',')).join(' ')} {...(props as React.SVGProps<SVGPolygonElement>)} />
    : <ellipse cx={shape.c[0]} cy={shape.c[1]} rx={shape.rx} ry={shape.ry} {...(props as React.SVGProps<SVGEllipseElement>)} />;
  const off = (t * 24) % 28;
  const cx = (box[0] + box[2]) / 2;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <defs>
          <pattern id={`h${id}`} width={28} height={28} patternUnits="userSpaceOnUse" patternTransform={`rotate(45) translate(${off} 0)`}>
            {style === 'grid' ? <path d="M0,0 L28,0 M0,0 L0,28" stroke={color} strokeWidth={3} opacity={0.55} /> : <line x1={0} y1={0} x2={0} y2={28} stroke={color} strokeWidth={8} opacity={0.5} />}
          </pattern>
          <clipPath id={`c${id}`}><rect x={box[0] - 10} y={box[1] - 10} width={(box[2] - box[0] + 20) * k} height={box[3] - box[1] + 20} /></clipPath>
        </defs>
        <g clipPath={`url(#c${id})`}>
          {el({fill: style === 'fill' ? color : `url(#h${id})`, opacity: style === 'fill' ? 0.3 : 1} as React.SVGProps<SVGElement>)}
          {el({fill: 'none', stroke: color, strokeWidth: 6} as React.SVGProps<SVGElement>)}
        </g>
      </svg>
      {label ? <div style={{position: 'absolute', left: cx - 220 + (labelShift?.[0] ?? 0), width: 440, top: box[1] - 80 + (labelShift?.[1] ?? 0), textAlign: 'center', fontFamily: MG.display, fontSize: 56, color,
        textShadow: SHADOW, opacity: prog(t, at + sweep * 0.7, at + sweep + 0.2)}}>{label}</div> : null}
    </AbsoluteFill>
  );
};
export const courtZoneDuration = (p: Partial<CourtZoneProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 14 matchup links
export type MatchupPair = {o: Track; x: Track};
export type MatchupLinksProps = {pairs: MatchupPair[]; maxGapM?: number; pxPerMetre?: number; at?: number; duration?: number};
/** gap state of one pair at time t: metres and whether the defender is beyond maxGapM (a defensive error) */
export const matchupGap = (p: MatchupPair, t: number, maxGapM = 2.5, pxPerMetre = 72) => {
  const m = dist(ptAt(p.o, t), ptAt(p.x, t)) / pxPerMetre;
  return {m, loose: m > maxGapM};
};
/** <MatchupLinks pairs={[{o: o4, x: x4}, ...]} maxGapM={2.5}/> : tethers attacker -> defender. Tight = thin white line; when the gap
 *  grows past maxGapM the tether turns RED dashed with the live gap in metres (defensive error = the only use of red). */
export const MatchupLinks: React.FC<MatchupLinksProps> = ({pairs, maxGapM = 2.5, pxPerMetre = 72, at = 0.1, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t, duration, 0.15, 0.25);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        {pairs.map((p, i) => {
          const k = prog(t, at + i * 0.08, at + i * 0.08 + 0.35);
          const O = ptAt(p.o, t), X = ptAt(p.x, t);
          const g = matchupGap(p, t, maxGapM, pxPerMetre);
          const col = roleColour('X', g.loose);
          const E: Pt = [lerp(O[0], X[0], k), lerp(O[1], X[1], k)];
          const mid: Pt = [(O[0] + X[0]) / 2, (O[1] + X[1]) / 2];
          return (
            <g key={i}>
              <line x1={O[0]} y1={O[1]} x2={E[0]} y2={E[1]} stroke="rgba(6,15,34,0.5)" strokeWidth={g.loose ? 12 : 9} />
              <line x1={O[0]} y1={O[1]} x2={E[0]} y2={E[1]} stroke={col} strokeWidth={g.loose ? 6 : 4} strokeDasharray={g.loose ? '16 10' : undefined} />
              {g.loose && k >= 1 ? (
                <g transform={`translate(${mid[0]} ${mid[1]})`}>
                  <rect x={-78} y={-26} width={156} height={52} rx={10} fill={MG.red} />
                  <text x={0} y={13} textAnchor="middle" fontFamily={MG.body} fontWeight={900} fontSize={34} fill={MG.white}>{g.m.toFixed(1)} m</text>
                </g>
              ) : null}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
export const matchupLinksDuration = (p: Partial<MatchupLinksProps>, fps = 30) => durationOf(p, 2.5, fps);
