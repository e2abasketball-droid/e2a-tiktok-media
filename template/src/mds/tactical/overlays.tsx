// MDS tactical — the 14 tactical overlays. Every overlay:
//  - lives inside an <svg> drawn over the court (2D replay or an existing render with a projector), in a <TacticalStage>;
//  - reads player positions from the space at the current PLAY time (never hard-coded pixels), so it follows the players;
//  - takes its window as frames relative to its Sequence (inAt / outAt) and is invisible outside it (returns null);
//  - is minimal: thin lines, soft fills, gold = the advantage, white = information, red ONLY for a defensive error.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {C, DUR, FONT, Palette} from '../core/tokens';
import {clamp01, life, ramp} from '../core/motion';
import {
  Anchor, FILL, LABEL, Pt, RIM, STROKE, TacticalSpaceT, add, dist, hull, isDef, lerpPt, mul, norm, pathD, perp, placeLabel, resolve,
  samplePos, segDist, sub, useSpace,
} from './space';

export type Win = {inAt?: number; outAt?: number; palette?: Palette};
const useWin = (inAt = 0, outAt = 90, inDur: number = DUR.std) => {
  const f = useCurrentFrame();
  const L = life(f, inAt, outAt, inDur);
  return {f, k: L.k, inK: L.inK, visible: L.visible && L.k > 0.001};
};

/** white tracked label with a navy halo (legible on court and on a 3D render; no plate, no shadow offset) */
export const SvgLabel: React.FC<{at: Pt; text: string; color?: string; size?: number; opacity?: number; anchor?: 'middle' | 'start' | 'end'; weight?: number}> = ({at, text, color = C.white, size = LABEL.size, opacity = 1, anchor = 'middle', weight = 700}) => (
  <text x={at[0]} y={at[1] + size * 0.36} textAnchor={anchor} fontFamily={FONT.sub} fontWeight={weight} fontSize={size} letterSpacing={LABEL.track}
    fill={color} opacity={opacity} stroke={C.navyDeep} strokeOpacity={0.85} strokeWidth={size * 0.22} strokeLinejoin="round" style={{paintOrder: 'stroke', textTransform: 'uppercase'}}>
    {text.toUpperCase()}
  </text>
);
const labelW = (text: string, size: number = LABEL.size) => text.length * size * 0.74 + 12;

const arrowHead = (tip: Pt, dir: Pt, size: number) => {
  const n = norm(dir), p = perp(n);
  const b = sub(tip, mul(n, size));
  return pathD([add(b, mul(p, size * 0.55)), tip, sub(b, mul(p, size * 0.55))]);
};

/** point list of a player's real path between two play times (screen px) */
const trackPx = (s: TacticalSpaceT, id: string, t0: number, t1: number, n = 24, br = s.br): Pt[] =>
  Array.from({length: n + 1}, (_, i) => s.project(samplePos(br, id, t0 + ((t1 - t0) * i) / n)));
const polyLen = (pts: Pt[]) => pts.slice(1).reduce((a, p, i) => a + dist(p, pts[i]), 0);

// =====================================================================================================================
// 1. NumbersAdvantage — 2v1 / 3v2 bubble around the attackers involved + count chip
export const NumbersAdvantage: React.FC<Win & {attackers?: string[]; defenders?: string[]; label?: string; pad?: number}> = ({inAt = 0, outAt = 90, attackers = ['O2', 'O4'], defenders = ['X4'], label, pad = 0.85, palette}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const pts = [...attackers, ...defenders].map((id) => s.pos(id));
  const ring: Pt[] = [];
  const r = pad * (0.75 + 0.25 * k);
  for (const p of pts) for (let i = 0; i < 20; i++) ring.push(s.project([p[0] + r * Math.cos((i / 20) * 2 * Math.PI), p[1] + r * Math.sin((i / 20) * 2 * Math.PI)]));
  const H = hull(ring);
  const top = H.reduce((a, p) => (p[1] < a[1] ? p : a), H[0]);
  const txt = label ?? `${attackers.length}v${defenders.length}`;
  const cw = 92, ch = 54;
  const c = placeLabel(s, [top[0], top[1]], cw, ch, [[0, -1], [1, -1], [-1, -1], [1, 0], [-1, 0]], 18);
  return (
    <g opacity={k}>
      <path d={pathD(H, true)} fill={acc} fillOpacity={FILL.soft} stroke={acc} strokeWidth={STROKE.thin} strokeLinejoin="round" />
      <g transform={`translate(${c[0]} ${c[1]}) scale(${0.85 + 0.15 * k})`}>
        <rect x={-cw / 2} y={-ch / 2} width={cw} height={ch} rx={ch / 2} fill={C.navyDeep} stroke={acc} strokeWidth={2.5} />
        <text x={0} y={14} textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize={40} fill={C.white} letterSpacing="0.02em">{txt}</text>
      </g>
    </g>
  );
};

// =====================================================================================================================
// 2. OpenSpace — soft highlight of the free space around a player: radius = distance to the nearest defender, clipped to court
export const OpenSpace: React.FC<Win & {player?: string; radius?: number | 'nearest'; max?: number; label?: string}> = ({inAt = 0, outAt = 90, player = 'O4', radius = 'nearest', max = 3.6, label = 'SPACE', palette}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt, DUR.slow);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const p = s.pos(player);
  const near = Math.min(...['X1', 'X2', 'X3', 'X4', 'X5'].map((x) => dist(s.pos(x), p)));
  const r = Math.min(max, radius === 'nearest' ? near : radius) * k;
  const c = s.project(p), R = r * s.scale(p);
  const b = s.bounds, tl = s.project([b.x0, b.y0]), br = s.project([b.x1, b.y1]);
  const id = `os-${player}-${inAt}`;
  return (
    <g>
      <defs>
        <radialGradient id={`${id}g`}>
          <stop offset="0" stopColor={acc} stopOpacity={FILL.mid * k} />
          <stop offset="0.75" stopColor={acc} stopOpacity={FILL.soft * 0.7 * k} />
          <stop offset="1" stopColor={acc} stopOpacity={0} />
        </radialGradient>
        <clipPath id={`${id}c`}><rect x={Math.min(tl[0], br[0])} y={Math.min(tl[1], br[1])} width={Math.abs(br[0] - tl[0])} height={Math.abs(br[1] - tl[1])} /></clipPath>
      </defs>
      <g clipPath={`url(#${id}c)`}>
        <circle cx={c[0]} cy={c[1]} r={R} fill={`url(#${id}g)`} />
        <circle cx={c[0]} cy={c[1]} r={R} fill="none" stroke={acc} strokeOpacity={0.7 * k} strokeWidth={STROKE.thin} strokeDasharray="2 9" strokeLinecap="round" />
      </g>
      {label && <SvgLabel at={placeLabel(s, c, labelW(label) + 70, 34, [[-1, 0.6], [-1, -0.4], [0, 1], [0, -1]], 44)} text={`${label} ${near.toFixed(1)} M`} opacity={k} />}
    </g>
  );
};

// =====================================================================================================================
// 3. ScreenAdvantage — the shadow a screen casts on a defender's straight line to his man (before: line free; after: blocked)
export const ScreenAdvantage: React.FC<Win & {screener?: string; defender?: string; target?: string; width?: number; label?: string; beforeT?: number; showLine?: boolean}> = ({inAt = 0, outAt = 90, screener = 'O5', defender = 'X4', target = 'O4', width = 1.05, label = 'SECOND SCREEN', beforeT, showLine = true, palette}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const D = s.pos(defender), S = s.pos(screener), Tg = s.pos(target);
  const dir = norm(sub(S, D)), pp = perp(dir);
  const W0 = sub(S, mul(dir, 0.5));                 // the wall sits on the defender's side of the screener's body
  const L = Math.max(dist(D, Tg), dist(D, S) + 1.0) + 0.5;
  // shadow cone: from the wall, away from the defender, to just past his man (the zone he cannot reach in a straight line)
  const e1 = add(W0, mul(pp, width / 2)), e2 = sub(W0, mul(pp, width / 2));
  const far = (e: Pt) => lerpPt(e, add(D, mul(norm(sub(e, D)), L)), k);
  const cone = [s.project(e1), s.project(far(e1)), s.project(far(e2)), s.project(e2)];
  const blocked = segDist(S, D, Tg).d < width / 2 + 0.35;
  const wall = [s.project(add(W0, mul(pp, width / 2 + 0.1))), s.project(sub(W0, mul(pp, width / 2 + 0.1)))];
  const dPx = s.project(D), tPx = s.project(Tg);
  const lineK = clamp01(k * 1.2);
  return (
    <g opacity={k}>
      {beforeT !== undefined && (
        <path d={pathD([s.project(s.pos(defender, beforeT)), s.project(s.pos(target, beforeT))])} stroke={C.white} strokeOpacity={0.3} strokeWidth={STROKE.thin} strokeDasharray="3 8" strokeLinecap="round" />
      )}
      <path d={pathD(cone, true)} fill={acc} fillOpacity={FILL.soft} stroke="none" />
      <path d={pathD([cone[0], cone[1]])} stroke={acc} strokeOpacity={0.55} strokeWidth={1.6} />
      <path d={pathD([cone[3], cone[2]])} stroke={acc} strokeOpacity={0.55} strokeWidth={1.6} />
      {showLine && <path d={pathD([dPx, lerpPt(dPx, tPx, lineK)])} stroke={C.white} strokeOpacity={0.85} strokeWidth={STROKE.thin} strokeDasharray="10 9" strokeLinecap="round" />}
      <path d={pathD(wall)} stroke={acc} strokeWidth={STROKE.bold + 1} strokeLinecap="round" />
      {blocked && label && <SvgLabel at={placeLabel(s, s.project(S), labelW(label), 34, [[-1, -0.25], [-1, 0.25], [0, -1], [1, 0]], 34, undefined, [...cone, ...wall, ...[0, 0.2, 0.4, 0.6, 0.8, 1].map((u) => lerpPt(dPx, tPx, u))])} text={label} opacity={k} />}
    </g>
  );
};

// =====================================================================================================================
// 4. RotationArrows — defensive rotations along the REAL path, drawn in step with play time; label at the head
export type Move = {id: string; t0: number; t1: number; label?: string};
export const RotationArrows: React.FC<Win & {moves?: Move[]; tone?: 'neutral' | 'error'}> = ({inAt = 0, outAt = 90, moves = [{id: 'X4', t0: 1.99, t1: 2.896, label: 'HELP'}], tone = 'neutral'}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt, DUR.quick);
  if (!visible) return null;
  const col = tone === 'error' ? C.error : C.white;
  return (
    <g opacity={k}>
      {moves.map((m, i) => {
        const prog = clamp01((s.t - m.t0) / (m.t1 - m.t0));
        if (prog <= 0) return null;
        const pts = trackPx(s, m.id, m.t0, m.t0 + (m.t1 - m.t0) * prog, 28);
        const L = polyLen(pts);
        if (L < 8) return null;
        const tip = pts[pts.length - 1], dir = sub(tip, pts[Math.max(0, pts.length - 4)]);
        const done = prog >= 1;
        return (
          <g key={i}>
            <path d={pathD(pts)} fill="none" stroke={col} strokeOpacity={0.9} strokeWidth={STROKE.mid} strokeLinecap="round" strokeLinejoin="round" />
            <path d={arrowHead(add(tip, mul(norm(dir), 26)), dir, 16)} fill="none" stroke={col} strokeWidth={STROKE.mid} strokeLinecap="round" strokeLinejoin="round" />
            {m.label && done && (
              <SvgLabel at={placeLabel(s, pts[Math.floor(pts.length / 2)], labelW(m.label) + 60, 32, [perp(norm(dir)), mul(perp(norm(dir)), -1)], 26)} text={`${m.label} ${(m.t1 - m.t0).toFixed(1)}s`} size={24} opacity={ramp(s.t, m.t1, 0.25)} />
            )}
          </g>
        );
      })}
    </g>
  );
};

// =====================================================================================================================
// 5. PassingLane — corridor passer -> receiver; OPEN if no defender (except `ignore`) is within `clear` m of the line
export const laneState = (s: TacticalSpaceT, from: Anchor, to: Anchor, clear = 0.9, ignore: string[] = []) => {
  const a = resolve(s, from), b = resolve(s, to);
  let worst = {d: Infinity, id: '', k: 0};
  for (const x of ['X1', 'X2', 'X3', 'X4', 'X5'].filter((x) => !ignore.includes(x))) {
    const r = segDist(s.pos(x), a, b);
    if (r.k > 0.08 && r.k < 0.95 && r.d < worst.d) worst = {d: r.d, id: x, k: r.k};
  }
  return {a, b, open: worst.d > clear, blocker: worst};
};
export const PassingLane: React.FC<Win & {from?: Anchor; to?: Anchor; clear?: number; ignore?: string[]; showLabel?: boolean}> = ({inAt = 0, outAt = 90, from = 'O1', to = 'O4', clear = 0.9, ignore = ['X1'], showLabel = true, palette}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const st = laneState(s, from, to, clear, ignore);
  const dir = norm(sub(st.b, st.a)), pp = perp(dir);
  const a0 = add(st.a, mul(dir, 0.5)), b0 = sub(st.b, mul(dir, 0.5 + (1 - k) * dist(st.a, st.b) * 0.8));
  const w0 = 0.25, w1 = clear;
  const poly = [add(a0, mul(pp, w0)), add(b0, mul(pp, w1)), sub(b0, mul(pp, w1)), sub(a0, mul(pp, w0))].map(s.project);
  const col = st.open ? acc : C.white;
  const mid = s.project(lerpPt(a0, b0, 0.55));
  const bl = st.open ? null : s.project(lerpPt(st.a, st.b, st.blocker.k));
  return (
    <g opacity={k}>
      <path d={pathD(poly, true)} fill={col} fillOpacity={st.open ? FILL.mid : 0.07} stroke={col} strokeOpacity={st.open ? 0.8 : 0.4} strokeWidth={STROKE.thin} strokeDasharray={st.open ? undefined : '6 8'} strokeLinejoin="round" />
      {bl && <path d={pathD([add(bl, mul(perp(norm(sub(s.project(st.b), s.project(st.a)))), 26)), sub(bl, mul(perp(norm(sub(s.project(st.b), s.project(st.a)))), 26))])} stroke={C.white} strokeWidth={STROKE.bold} strokeLinecap="round" />}
      {showLabel && <SvgLabel at={placeLabel(s, mid, 110, 32, [perp(dir), mul(perp(dir), -1)], 30)} text={st.open ? 'OPEN' : 'CLOSED'} color={st.open ? C.white : C.mist} opacity={k} size={26} />}
    </g>
  );
};

// =====================================================================================================================
// 6. DistanceRuler — live metres between two players (ticked line, number at the middle, never on a disc)
export const DistanceRuler: React.FC<Win & {a?: string; b?: string; decimals?: number}> = ({inAt = 0, outAt = 90, a = 'O4', b = 'X4', decimals = 1, palette}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt, DUR.quick);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const A = s.pos(a), B = s.pos(b);
  const d = dist(A, B);
  const dir = norm(sub(B, A)), pp = perp(dir);
  const off = 0.45; // metres beside the players, so the line never crosses the discs
  const A1 = add(add(A, mul(dir, 0.42)), mul(pp, 0)), B1 = sub(B, mul(dir, 0.42));
  const pa = s.project(A1), pb = s.project(lerpPt(A1, B1, k));
  const tick = (p: Pt) => pathD([add(p, mul(perp(norm(sub(s.project(B1), s.project(A1)))), 12)), sub(p, mul(perp(norm(sub(s.project(B1), s.project(A1)))), 12))]);
  const txt = `${d.toFixed(decimals)} m`;
  const mid = s.project(lerpPt(A1, B1, 0.5));
  const c = placeLabel(s, mid, labelW(txt, 40), 46, [mul(pp, 1), mul(pp, -1), [0, -1], [0, 1]], 22 + off);
  return (
    <g opacity={k}>
      {d > 0.9 && <path d={pathD([pa, pb])} stroke={C.white} strokeOpacity={0.9} strokeWidth={STROKE.thin} strokeLinecap="round" strokeDasharray="1 7" />}
      {d > 0.9 && <path d={tick(pa)} stroke={C.white} strokeWidth={STROKE.thin} strokeLinecap="round" />}
      {d > 0.9 && <path d={tick(pb)} stroke={C.white} strokeWidth={STROKE.thin} strokeLinecap="round" />}
      <text x={c[0]} y={c[1] + 14} textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize={44} fill={acc} stroke={C.navyDeep} strokeOpacity={0.85} strokeWidth={9} strokeLinejoin="round" style={{paintOrder: 'stroke'}}>
        {d.toFixed(decimals)}<tspan fontSize={30} fill={C.white} dx={4}>M</tspan>
      </text>
    </g>
  );
};

// =====================================================================================================================
// 7. DriveLane — corridor from a player to the rim with chevrons travelling toward the rim (deterministic, frame-based)
export const DriveLane: React.FC<Win & {player?: string; target?: Pt; width?: number; label?: string}> = ({inAt = 0, outAt = 90, player = 'O2', target = RIM, width = 1.2, label = 'RIM OPEN', palette}) => {
  const s = useSpace();
  const {f, k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const P = s.pos(player);
  const dir = norm(sub(target, P)), pp = perp(dir);
  const L = Math.max(0, dist(P, target) - 0.6);
  if (L < 0.5) return null;
  const a = add(P, mul(dir, 0.5)), b = add(P, mul(dir, 0.5 + (L - 0.3) * k));
  const poly = [add(a, mul(pp, width * 0.35)), add(b, mul(pp, width / 2)), sub(b, mul(pp, width / 2)), sub(a, mul(pp, width * 0.35))].map(s.project);
  const chev = [] as React.ReactNode[];
  const n = Math.floor((L - 0.4) / 0.9);
  for (let i = 0; i < n; i++) {
    const u = ((i * 0.9 + ((f - inAt) * 0.045) % 0.9) + 0.4) / L;
    if (u > k || u > 0.97) continue;
    const c = add(P, mul(dir, 0.5 + (L - 0.3) * u));
    const w = width * 0.28;
    chev.push(<path key={i} d={pathD([s.project(add(sub(c, mul(dir, 0.22)), mul(pp, w))), s.project(c), s.project(sub(sub(c, mul(dir, 0.22)), mul(pp, w)))])} fill="none" stroke={acc} strokeOpacity={0.9 * Math.sin(Math.PI * u)} strokeWidth={STROKE.mid} strokeLinecap="round" strokeLinejoin="round" />);
  }
  return (
    <g opacity={k}>
      <path d={pathD(poly, true)} fill={acc} fillOpacity={FILL.soft} stroke={acc} strokeOpacity={0.55} strokeWidth={1.6} />
      {chev}
      {label && <SvgLabel at={placeLabel(s, s.project(lerpPt(a, b, 0.5)), labelW(label), 32, [perp(dir), mul(perp(dir), -1)], 40)} text={label} opacity={k} size={26} />}
    </g>
  );
};

// =====================================================================================================================
// 8. FinishOptions — 2-3 finish spots marked in sequence (A, B, C); `chosen` stays gold, the others fade to white
export type FinishOpt = {at: Pt; label: string; source?: string};
export const FinishOptions: React.FC<Win & {options?: FinishOpt[]; chosen?: number; step?: number; resolveAt?: number}> = ({inAt = 0, outAt = 90, options = [{at: [0, 1.0], label: 'RIM'}, {at: [5.05, 7.35], label: 'WING THREE'}], chosen, step = 9, resolveAt, palette}) => {
  const s = useSpace();
  const {f, k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const res = resolveAt ?? inAt + options.length * step + 18;
  const rk = chosen === undefined ? 0 : ramp(f, res, DUR.std);
  return (
    <g opacity={k}>
      {options.map((o, i) => {
        const ik = ramp(f, inAt + i * step, DUR.std);
        if (ik <= 0) return null;
        const c = s.project(o.at);
        const isC = i === chosen;
        const col = isC || rk === 0 ? acc : C.white;
        const op = isC ? 1 : 1 - 0.55 * rk;
        const r = 30 * (0.7 + 0.3 * ik) * (isC ? 1 + 0.12 * rk : 1);
        return (
          <g key={i} opacity={ik * op}>
            <circle cx={c[0]} cy={c[1]} r={r} fill={C.navyDeep} fillOpacity={0.55} stroke={col} strokeWidth={STROKE.mid} />
            <text x={c[0]} y={c[1] + 11} textAnchor="middle" fontFamily={FONT.display} fontWeight={800} fontSize={32} fill={C.white}>{String.fromCharCode(65 + i)}</text>
            <SvgLabel at={placeLabel(s, c, labelW(o.label, 26), 32, [[0, 1], [0, -1], [-1, 0], [1, 0]], 36)} text={o.label} size={26} opacity={ik} />
          </g>
        );
      })}
    </g>
  );
};

// =====================================================================================================================
// 9. DefensivePositions — ghost targets (dashed discs) + dashed link from the real defender; targets = a point, or the same
//    player in another branch at the same play time (data, not opinion)
export type DefTarget = {id: string; at?: Pt; branch?: 'B' | 'A'};
export const DefensivePositions: React.FC<Win & {targets?: DefTarget[]; label?: string; tone?: 'neutral' | 'error'}> = ({inAt = 0, outAt = 90, targets = [{id: 'X4', branch: 'B'}], label = 'STAY SPOT', tone = 'neutral'}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const R = 0.34 * s.scale([0, 5]);
  const col = tone === 'error' ? C.error : C.white;
  return (
    <g opacity={k}>
      {targets.map((tg, i) => {
        const at = tg.at ?? (tg.branch && s.alt ? samplePos(s.alt, tg.id, s.t) : s.pos(tg.id));
        const g = s.project(at), r = s.px(tg.id);
        const far = dist(g, r) > R * 2.2;
        return (
          <g key={i}>
            {far && <path d={pathD([lerpPt(r, g, R / dist(g, r) * 1.3), lerpPt(r, g, 1 - (R / dist(g, r)) * 1.3)])} stroke={col} strokeOpacity={0.6} strokeWidth={STROKE.thin} strokeDasharray="4 8" strokeLinecap="round" />}
            <circle cx={g[0]} cy={g[1]} r={R} fill="none" stroke={col} strokeOpacity={0.85} strokeWidth={STROKE.thin} strokeDasharray="7 6" />
            <circle cx={g[0]} cy={g[1]} r={4} fill={col} />
            {label && i === 0 && <SvgLabel at={placeLabel(s, g, labelW(label, 24), 30, [[0, 1], [1, 0.3], [-1, 0.3], [0, -1]], R + 18)} text={label} size={24} opacity={k} />}
          </g>
        );
      })}
    </g>
  );
};

// =====================================================================================================================
// 10. AdvantageWindow — small time bar (screen space): fills while the advantage exists, closes when it ends (play time)
export const AdvantageWindow: React.FC<Win & {openT?: number; closeT?: number; label?: string; x?: number; y?: number; w?: number}> = ({inAt = 0, outAt = 90, openT = 2.896, closeT = 4.988, label = 'O4 OPEN', x = 600, y = 1290, w = 480, palette}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt, DUR.quick);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const p = clamp01((s.t - openT) / (closeT - openT));
  const closed = s.t >= closeT;
  const h = 10;
  const secs = Math.max(0, Math.min(s.t, closeT) - openT);
  return (
    <g opacity={k} transform={`translate(${x - w / 2} ${y})`}>
      <SvgLabel at={[0, -26]} text={closed ? 'WINDOW CLOSED' : label} anchor="start" size={26} color={closed ? C.mist : C.white} />
      <text x={w} y={-16} textAnchor="end" fontFamily={FONT.display} fontWeight={700} fontSize={34} fill={closed ? C.mist : acc}>{secs.toFixed(1)}<tspan fontSize={24} fill={C.white}> S</tspan></text>
      <rect x={0} y={0} width={w} height={h} rx={h / 2} fill={C.white} fillOpacity={0.14} />
      <rect x={0} y={0} width={Math.max(h, w * p * k)} height={h} rx={h / 2} fill={closed ? C.mist : acc} />
    </g>
  );
};

// =====================================================================================================================
// 11. DecisionFork — the attacker's two branches drawn from him; after `resolveAt` the taken one stays gold, the other fades
export type Branch = {to: Anchor; label: string};
export const DecisionFork: React.FC<Win & {player?: string; branches?: Branch[]; taken?: number; resolveAt?: number}> = ({inAt = 0, outAt = 90, player = 'O1', branches = [{to: [0.59, 0.84], label: 'STAY'}, {to: [5.05, 7.35], label: 'HELP'}], taken, resolveAt, palette}) => {
  const s = useSpace();
  const {f, k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const o = s.pos(player);
  const rk = taken === undefined ? 0 : ramp(f, resolveAt ?? inAt + 30, DUR.std);
  return (
    <g opacity={k}>
      {branches.map((b, i) => {
        const tgt = resolve(s, b.to);
        const dk = ramp(f, inAt + i * 4, DUR.slow);
        const dir = norm(sub(tgt, o));
        const ctrl = add(lerpPt(o, tgt, 0.5), mul(perp(dir), (i === 0 ? 1 : -1) * 0.8));
        const pts: Pt[] = [];
        const n = 28, m = Math.max(1, Math.round(n * dk));
        for (let j = 0; j <= m; j++) {
          const u = 0.08 + (0.86 * j) / n;
          const q = add(add(mul(o, (1 - u) ** 2), mul(ctrl, 2 * u * (1 - u))), mul(tgt, u * u));
          pts.push(s.project(q));
        }
        const isT = i === taken;
        const col = rk > 0 && !isT ? C.white : acc;
        const op = rk > 0 && !isT ? 1 - 0.6 * rk : 1;
        const tip = pts[pts.length - 1], dirPx = sub(tip, pts[Math.max(0, pts.length - 3)]);
        return (
          <g key={i} opacity={op}>
            <path d={pathD(pts)} fill="none" stroke={col} strokeWidth={STROKE.mid} strokeLinecap="round" strokeDasharray={isT || rk === 0 ? undefined : '8 8'} />
            {dk > 0.6 && <path d={arrowHead(tip, dirPx, 16)} fill="none" stroke={col} strokeWidth={STROKE.mid} strokeLinecap="round" strokeLinejoin="round" />}
            {dk > 0.6 && <SvgLabel at={placeLabel(s, tip, labelW(`IF ${b.label}`, 26), 32, [[0, -1], [1, 0], [-1, 0], [0, 1]], 26)} text={`IF ${b.label}`} size={26} opacity={ramp(f, inAt + i * 4 + 10, DUR.quick)} />}
          </g>
        );
      })}
    </g>
  );
};

// =====================================================================================================================
// 12. ReactionPulse — calm attention ring on a defender; at `reactAt` (frames, relative) two rings expand = his reaction
export const ReactionPulse: React.FC<Win & {player?: string; reactAt?: number; label?: string; preLabel?: string; tone?: 'neutral' | 'error'}> = ({inAt = 0, outAt = 90, player = 'X4', reactAt = 30, label = 'HELPS', preLabel, tone = 'neutral', palette}) => {
  const s = useSpace();
  const {f, k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const col = tone === 'error' ? C.error : palette?.accent ?? C.gold;
  const c = s.px(player);
  const R = 0.34 * s.scale(s.pos(player));
  const rel = f - inAt - reactAt;
  const pulses = [0, 7].map((d) => {
    const u = clamp01((rel - d) / 16);
    return u > 0 && u < 1 ? <circle key={d} cx={c[0]} cy={c[1]} r={R * (1.5 + 2.2 * u)} fill="none" stroke={col} strokeOpacity={(1 - u) * 0.9} strokeWidth={STROKE.mid * (1 - u * 0.5)} /> : null;
  });
  const lk = ramp(f, inAt + reactAt + 4, DUR.quick);
  return (
    <g opacity={k}>
      <circle cx={c[0]} cy={c[1]} r={R * 1.55} fill="none" stroke={col} strokeWidth={STROKE.thin} strokeOpacity={0.95} />
      {pulses}
      {preLabel && rel < 0 && <SvgLabel at={placeLabel(s, c, labelW(preLabel, 24), 30, [[0, 1], [-1, 0.5], [1, 0.5]], R + 24)} text={preLabel} opacity={ramp(f, inAt + 6, DUR.quick) * (1 - ramp(f, inAt + reactAt - 5, 5, 'exit'))} size={24} />}
      {label && rel >= 0 && <SvgLabel at={placeLabel(s, c, labelW(label), 32, [[-1, -0.5], [1, -0.5], [0, -1], [0, 1]], R + 26)} text={label} opacity={lk} size={26} />}
    </g>
  );
};

// =====================================================================================================================
// 13. RightVsWrong — ONE view: ghost of the wrong choice (dashed + cross) vs the right one (solid gold). Red only when the
//     wrong choice is a DEFENSIVE error (errorSide 'defence'); an offensive wrong option stays a muted white ghost.
export type Choice = {from: Anchor; to: Anchor};
export const RightVsWrong: React.FC<Win & {wrong?: Choice; right?: Choice; errorSide?: 'offence' | 'defence'; labels?: [string, string]}> = ({inAt = 0, outAt = 90, wrong = {from: 'O1', to: 'O2'}, right = {from: 'O1', to: 'O4'}, errorSide = 'offence', labels = ['COVERED', 'OPEN'], palette}) => {
  const s = useSpace();
  const {f, k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const acc = palette?.accent ?? C.gold;
  const wcol = errorSide === 'defence' ? C.error : C.white;
  const seg = (c: Choice, dk: number) => {
    const a = resolve(s, c.from), b = resolve(s, c.to);
    const dir = norm(sub(b, a));
    const a1 = add(a, mul(dir, 0.55)), b1 = sub(b, mul(dir, 0.55));
    return {a: s.project(a1), b: s.project(lerpPt(a1, b1, dk)), full: s.project(b1), dir};
  };
  const wk = ramp(f, inAt, DUR.slow), rk = ramp(f, inAt + 12, DUR.slow);
  const W = seg(wrong, wk), R = seg(right, rk);
  const mid = lerpPt(W.a, W.full, 0.55);
  const x = 13;
  return (
    <g opacity={k}>
      <path d={pathD([W.a, W.b])} stroke={wcol} strokeOpacity={0.5} strokeWidth={STROKE.mid} strokeDasharray="9 9" strokeLinecap="round" />
      {wk > 0.6 && <path d={`M${mid[0] - x} ${mid[1] - x} L${mid[0] + x} ${mid[1] + x} M${mid[0] + x} ${mid[1] - x} L${mid[0] - x} ${mid[1] + x}`} stroke={wcol} strokeWidth={STROKE.bold} strokeLinecap="round" opacity={0.85} />}
      {wk > 0.6 && <SvgLabel at={placeLabel(s, mid, labelW(labels[0], 24), 30, [perp(W.dir), mul(perp(W.dir), -1)], 30)} text={labels[0]} size={24} color={C.mist} />}
      {rk > 0 && <path d={pathD([R.a, R.b])} stroke={acc} strokeWidth={STROKE.mid + 0.5} strokeLinecap="round" />}
      {rk > 0.85 && <path d={arrowHead(R.b, sub(R.b, R.a), 18)} fill="none" stroke={acc} strokeWidth={STROKE.mid + 0.5} strokeLinecap="round" strokeLinejoin="round" />}
      {rk > 0.6 && <SvgLabel at={placeLabel(s, lerpPt(R.a, R.full, 0.5), labelW(labels[1], 24), 30, [perp(R.dir), mul(perp(R.dir), -1)], 30)} text={labels[1]} size={24} />}
    </g>
  );
};

// =====================================================================================================================
// 14. BeforeAfterScreen — ghosts of positions at an earlier play time `t` (outlined discs) linked to where they are now
export const BeforeAfterScreen: React.FC<Win & {ids?: string[]; t?: number; label?: string}> = ({inAt = 0, outAt = 90, ids = ['O4', 'X4'], t = 1.99, label = 'BEFORE'}) => {
  const s = useSpace();
  const {k, visible} = useWin(inAt, outAt);
  if (!visible) return null;
  const R = 0.34 * s.scale([0, 5]);
  return (
    <g opacity={k}>
      {ids.map((id, i) => {
        const g = s.project(s.pos(id, t)), r = s.px(id);
        const d = dist(g, r);
        const def = isDef(id);
        const gk = clamp01((d - R * 1.2) / (R * 1.2));
        return (
          <g key={id} opacity={gk}>
            {d > R * 2.4 && (
              <>
                <path d={pathD([lerpPt(g, r, (R * 1.2) / d), lerpPt(g, r, 1 - (R * 1.5) / d)])} stroke={C.white} strokeOpacity={0.7} strokeWidth={STROKE.thin} strokeDasharray="3 7" strokeLinecap="round" />
                <path d={arrowHead(lerpPt(g, r, 1 - (R * 1.4) / d), sub(r, g), 12)} fill="none" stroke={C.white} strokeOpacity={0.8} strokeWidth={STROKE.thin} strokeLinecap="round" strokeLinejoin="round" />
              </>
            )}
            <circle cx={g[0]} cy={g[1]} r={R} fill={def ? C.navyDeep : C.white} fillOpacity={0.18} stroke={C.white} strokeOpacity={0.75} strokeWidth={2} strokeDasharray="5 5" />
            <text x={g[0]} y={g[1] + R * 0.36} textAnchor="middle" fontFamily={FONT.display} fontWeight={700} fontSize={R} fill={C.white} opacity={0.55}>{s.br.nums[id]}</text>
            {label && i === 0 && d > R * 2.4 && <SvgLabel at={placeLabel(s, g, labelW(label, 24), 30, [[0, -1], [-1, 0], [1, 0], [0, 1]], R + 14)} text={label} size={24} color={C.mist} opacity={clamp01((d - R * 2.4) / (R * 1.5))} />}
          </g>
        );
      })}
    </g>
  );
};

export const OVERLAYS = {
  NumbersAdvantage, OpenSpace, ScreenAdvantage, RotationArrows, PassingLane, DistanceRuler, DriveLane, FinishOptions,
  DefensivePositions, AdvantageWindow, DecisionFork, ReactionPulse, RightVsWrong, BeforeAfterScreen,
} as const;
export type OverlayName = keyof typeof OVERLAYS;
