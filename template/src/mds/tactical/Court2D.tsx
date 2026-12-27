// MDS tactical — overhead 2D replay base: court, players, ball, short trails. Overlays are drawn on top of it in the same
// projector, so a floor-anchored graphic stays glued to the players. Everything is a pure function of the play time.
import React from 'react';
import {C, FONT} from '../core/tokens';
import {IDS, Pt, RIM, TacticalSpaceT, isDef, pathD, sampleBall, useSpace} from './space';

/** court lines in metres (FIBA half court, basket up) -> screen paths through the projector (works for any projector) */
const courtPaths = (s: TacticalSpaceT, yMax: number) => {
  const P = (x: number, y: number) => s.project([x, y]);
  const line = (pts: Pt[]) => pathD(pts.map(([x, y]) => P(x, y)));
  const arc = (cx: number, cy: number, r: number, a0: number, a1: number, n = 48) =>
    line(Array.from({length: n + 1}, (_, i) => {
      const a = a0 + ((a1 - a0) * i) / n;
      return [cx + r * Math.cos(a), cy + r * Math.sin(a)] as Pt;
    }));
  const r3 = 6.75, c3 = 6.6, yC = RIM[1] + Math.sqrt(r3 * r3 - c3 * c3);
  const a0 = Math.atan2(yC - RIM[1], c3), a1 = Math.atan2(yC - RIM[1], -c3);
  return {
    outline: line([[-7.5, yMax], [-7.5, 0], [7.5, 0], [7.5, yMax]]),
    three: [line([[-c3, 0], [-c3, yC]]), line([[c3, 0], [c3, yC]]), arc(RIM[0], RIM[1], r3, a0, a1)],
    paint: line([[-2.45, 0], [-2.45, 5.8], [2.45, 5.8], [2.45, 0]]),
    ft: arc(0, 5.8, 1.8, 0, Math.PI),
    ftTop: arc(0, 5.8, 1.8, Math.PI, 2 * Math.PI, 24),
    restricted: arc(0, RIM[1], 1.25, 0, Math.PI, 24),
    board: line([[-0.9, 1.2], [0.9, 1.2]]),
  };
};

export const Court2D: React.FC<{yMax?: number; floor?: boolean}> = ({yMax = 11.5, floor = true}) => {
  const s = useSpace();
  const c = courtPaths(s, yMax);
  const rim = s.project(RIM);
  const k = s.scale(RIM);
  const g0 = s.project([0, 0]), g1 = s.project([0, yMax]);
  const corners = [s.project([-7.5, 0]), s.project([7.5, 0]), s.project([7.5, yMax]), s.project([-7.5, yMax])];
  const big = [s.project([-9, -1.5]), s.project([9, -1.5]), s.project([9, yMax]), s.project([-9, yMax])];
  return (
    <g>
      <defs>
        <linearGradient id="t2dFade" gradientUnits="userSpaceOnUse" x1={g0[0]} y1={g0[1]} x2={g1[0]} y2={g1[1]}>
          <stop offset="0" stopColor="#fff" stopOpacity={1} />
          <stop offset="0.8" stopColor="#fff" stopOpacity={1} />
          <stop offset="1" stopColor="#fff" stopOpacity={0} />
        </linearGradient>
        <mask id="t2dMask" maskUnits="userSpaceOnUse" x={0} y={0} width={4000} height={4000}>
          <path d={pathD(big, true)} fill="url(#t2dFade)" />
        </mask>
      </defs>
      <g mask="url(#t2dMask)">
        {floor && <path d={pathD(corners, true)} fill={C.navyLift} opacity={0.55} />}
        {floor && <path d={c.paint + ' Z'} fill={C.navyDeep} opacity={0.45} />}
        <g fill="none" stroke={C.white} strokeOpacity={0.3} strokeWidth={2.4} strokeLinecap="round">
          <path d={c.outline} />
          {c.three.map((d, i) => <path key={i} d={d} />)}
          <path d={c.paint} />
          <path d={c.ft} />
          <path d={c.ftTop} strokeDasharray="8 10" />
          <path d={c.restricted} />
        </g>
        <path d={c.board} stroke={C.white} strokeOpacity={0.75} strokeWidth={4} strokeLinecap="round" />
        <circle cx={rim[0]} cy={rim[1]} r={0.23 * k} fill="none" stroke={C.gold} strokeWidth={3} />
      </g>
    </g>
  );
};

/** players as discs (offence white, defence navy with white ring), short fading trails, the ball */
export const Players2D: React.FC<{trail?: number; dim?: string[]; hide?: string[]; ball?: boolean}> = ({trail = 1.0, dim = [], hide = [], ball = true}) => {
  const s = useSpace();
  const R = 0.34 * s.scale([0, 5]);
  const b = sampleBall(s.br, s.t);
  const bp = s.project(b.p);
  return (
    <g>
      {trail > 0 &&
        IDS.filter((id) => !hide.includes(id)).map((id) => {
          const pts: Pt[] = [];
          for (let i = 12; i >= 0; i--) pts.push(s.px(id, Math.max(0, s.t - (trail * i) / 12)));
          const moved = Math.hypot(pts[0][0] - pts[12][0], pts[0][1] - pts[12][1]);
          if (moved < 6) return null;
          return <path key={id} d={pathD(pts)} fill="none" stroke={C.white} strokeOpacity={isDef(id) ? 0.12 : 0.16} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />;
        })}
      {IDS.filter((id) => !hide.includes(id)).map((id) => {
        const [x, y] = s.px(id);
        const d = isDef(id);
        const o = dim.includes(id) ? 0.4 : 1;
        return (
          <g key={id} opacity={o}>
            <circle cx={x} cy={y + R * 0.12} r={R * 1.04} fill="#000" opacity={0.28} />
            <circle cx={x} cy={y} r={R} fill={d ? C.navyDeep : C.white} stroke={d ? C.white : 'none'} strokeWidth={d ? 2.6 : 0} />
            <text x={x} y={y + R * 0.36} textAnchor="middle" fontFamily={FONT.display} fontWeight={700} fontSize={R * 1.02} fill={d ? C.white : C.navy}>
              {s.br.nums[id]}
            </text>
          </g>
        );
      })}
      {ball && (
        <g>
          {b.lift > 0.02 && <circle cx={bp[0]} cy={bp[1] + 6 + b.lift * 22} r={7} fill="#000" opacity={0.25} />}
          <circle cx={bp[0]} cy={bp[1]} r={9 * (1 + b.lift * 0.45)} fill={C.gold} stroke={C.navyDeep} strokeWidth={2} />
        </g>
      )}
    </g>
  );
};
