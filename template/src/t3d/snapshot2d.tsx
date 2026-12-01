// E2A TACTICAL SNAPSHOT (2026-12-01, HORNS defensive reads). Opt-in screen item `snapshot`: a 1-2 s gold-on-navy
// half-court diagram that summarises the whole idea in one picture. It is NOT a framed board: a soft semi-transparent
// navy wash, thin gold court lines, attackers as gold numbered dots, defenders as white rings, then each element draws
// itself in order (`at` = seconds after the item starts). Coordinates are OWNER half-court metres (x -7.5..7.5 left to
// right seen from the top of the key, y metres from the baseline), the same frame as the canonical play files, so the
// edit generator can pass the validated spots straight from e2a_<id>.json.
import React from 'react';

type Pt = [number, number];
export type SnapshotItem = {
  type: 'snapshot';
  y?: number;
  width?: number;
  title?: string;
  dots?: {at?: number; p: Pt; team: 'O' | 'X'; label?: string; dim?: boolean}[];
  paths?: {at?: number; dur?: number; pts: Pt[]; kind: 'cut' | 'pass' | 'def' | 'screen'; color?: string; label?: string; dashed?: boolean}[];
  zones?: {at?: number; p: Pt; r: number; color?: string}[];
};

const GOLD = '#C9A24D';
const GOLD2 = '#F2C76A';
const RED = '#E5483A';
const NAVY = 'rgba(11,28,61,0.72)';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);

// court window: x -7.6..7.6, y 0..10.4 (metres) -> svg 760 x 520 units (50 units per metre)
const S = 50;
const X = (x: number) => (x + 7.6) * S;
const Y = (y: number) => y * S + 10;

const polyLen = (pts: Pt[]) => pts.slice(1).reduce((s, p, i) => s + Math.hypot(X(p[0]) - X(pts[i][0]), Y(p[1]) - Y(pts[i][1])), 0);
const smoothD = (pts: Pt[]) => {
  if (pts.length < 3) return pts.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join(' ');
  let d = `M${X(pts[0][0]).toFixed(1)} ${Y(pts[0][1]).toFixed(1)}`;
  for (let i = 1; i < pts.length - 1; i++) {
    const m: Pt = [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2];
    d += ` Q${X(pts[i][0]).toFixed(1)} ${Y(pts[i][1]).toFixed(1)} ${X(m[0]).toFixed(1)} ${Y(m[1]).toFixed(1)}`;
  }
  const l = pts[pts.length - 1];
  return d + ` L${X(l[0]).toFixed(1)} ${Y(l[1]).toFixed(1)}`;
};

export const Snapshot2D: React.FC<{s: SnapshotItem; age: number; dur: number}> = ({s, age, dur}) => {
  const a = Math.min(eo(age / 0.25), eo((dur - age) / 0.3));
  const w = s.width ?? 940;
  const k = (t0 = 0, d = 0.35) => eo((age - t0) / d);
  return (
    <div style={{position: 'absolute', left: (1080 - w) / 2, top: s.y ?? 520, width: w, opacity: a, transform: `scale(${(0.96 + 0.04 * eo(age / 0.4)).toFixed(4)})`}}>
      {s.title && (
        <div data-qc="title" data-qc-text="1" style={{font: '400 54px Anton, Impact, sans-serif', letterSpacing: 3, color: GOLD2, textAlign: 'center', marginBottom: 6, textShadow: '0 4px 20px rgba(0,0,0,0.8)'}}>{s.title}</div>
      )}
      <svg data-qc="stamp" viewBox="0 0 760 540" width={w} height={(w * 540) / 760} style={{display: 'block', overflow: 'visible'}}>
        <defs>
          <radialGradient id="snapWash" cx="50%" cy="40%" r="70%">
            <stop offset="0%" stopColor="rgba(11,28,61,0.80)" />
            <stop offset="100%" stopColor="rgba(11,28,61,0)" />
          </radialGradient>
          <marker id="snapHeadG" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill={GOLD2} /></marker>
          <marker id="snapHeadR" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill={RED} /></marker>
          <marker id="snapHeadW" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#FFFFFF" /></marker>
        </defs>
        <rect x={-40} y={-30} width={840} height={600} fill="url(#snapWash)" />
        <rect x={0} y={0} width={760} height={540} rx={26} fill={NAVY} opacity={0.55} />
        {/* court: baseline, sidelines, key, ft circle, arc, hoop */}
        <g stroke={GOLD} strokeWidth={3} fill="none" opacity={0.55 * k(0, 0.4)}>
          <line x1={X(-7.5)} y1={Y(0)} x2={X(7.5)} y2={Y(0)} />
          <rect x={X(-2.45)} y={Y(0)} width={4.9 * S} height={5.8 * S} />
          <circle cx={X(0)} cy={Y(5.8)} r={1.8 * S} />
          <path d={`M${X(-6.6)} ${Y(0)} L${X(-6.6)} ${Y(2.99)} A${6.75 * S} ${6.75 * S} 0 0 0 ${X(6.6)} ${Y(2.99)} L${X(6.6)} ${Y(0)}`} />
          <circle cx={X(0)} cy={Y(1.575)} r={0.23 * S} stroke={GOLD2} />
          <line x1={X(-0.9)} y1={Y(1.2)} x2={X(0.9)} y2={Y(1.2)} strokeWidth={5} />
        </g>
        {(s.zones ?? []).map((z, i) => (
          <circle key={`z${i}`} cx={X(z.p[0])} cy={Y(z.p[1])} r={z.r * S * k(z.at, 0.4)} fill={z.color ?? GOLD2} opacity={0.22} />
        ))}
        {(s.paths ?? []).map((p, i) => {
          const L = polyLen(p.pts);
          const u = k(p.at, p.dur ?? 0.45);
          if (u <= 0) return null;
          const col = p.color ?? (p.kind === 'def' ? RED : p.kind === 'pass' ? '#FFFFFF' : GOLD2);
          const head = p.kind === 'screen' ? undefined : col === RED ? 'url(#snapHeadR)' : col === '#FFFFFF' ? 'url(#snapHeadW)' : 'url(#snapHeadG)';
          const dash = p.dashed || p.kind === 'pass' ? '14 10' : undefined;
          const last = p.pts[p.pts.length - 1];
          return (
            <g key={`p${i}`}>
              {dash ? (
                <path d={smoothD(p.pts)} stroke={col} strokeWidth={p.kind === 'pass' ? 4 : 6} fill="none" strokeLinecap="round" strokeDasharray={dash} markerEnd={head} opacity={0.95 * u} />
              ) : (
                <path d={smoothD(p.pts)} stroke={col} strokeWidth={p.kind === 'screen' ? 12 : 6} fill="none" strokeLinecap="round" strokeDasharray={`${L} ${L}`} strokeDashoffset={L * (1 - u)} markerEnd={u > 0.95 ? head : undefined} opacity={0.95} />
              )}
              {p.label && u > 0.9 && (
                <text x={X(last[0])} y={Y(last[1]) + (last[1] < 2 ? 46 : -22)} textAnchor="middle" fill={col} style={{font: '700 26px Inter, sans-serif', letterSpacing: 2}} opacity={eo((u - 0.9) / 0.1)}>{p.label}</text>
              )}
            </g>
          );
        })}
        {(s.dots ?? []).map((d, i) => {
          const u = k(d.at, 0.25);
          if (u <= 0) return null;
          const r = (d.team === 'O' ? 19 : 16) * (0.6 + 0.4 * u);
          return (
            <g key={`d${i}`} opacity={(d.dim ? 0.45 : 1) * u}>
              {d.team === 'O' ? <circle cx={X(d.p[0])} cy={Y(d.p[1])} r={r} fill={GOLD} stroke="#0B1C3D" strokeWidth={3} /> : <circle cx={X(d.p[0])} cy={Y(d.p[1])} r={r} fill="rgba(11,28,61,0.6)" stroke="#FFFFFF" strokeWidth={4} />}
              {d.label && <text x={X(d.p[0])} y={Y(d.p[1]) + 8} textAnchor="middle" fill={d.team === 'O' ? '#0B1C3D' : '#FFFFFF'} style={{font: '400 24px Anton, Impact, sans-serif'}}>{d.label}</text>}
            </g>
          );
        })}
      </svg>
    </div>
  );
};
