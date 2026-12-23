// E2A MG library: TACTICAL EXPLAINERS. Screen-space overlays (px) for any video / 3D plate / 2D board.
// Positions come from props (e.g. a projected player position); nothing is hand-guessed inside the component.
// Owner rules: max 2 tactical overlays at a time, one idea at a time, red only for DEFENSIVE errors.
import React from 'react';
import {AbsoluteFill, Freeze, useCurrentFrame, useVideoConfig} from 'remotion';
import {MG, SAFE, SHADOW, clamp01, durationOf, inOut, lerp, prog, useT} from './core';

export type Pt = [number, number];

// ---------------------------------------------------------------------------------------------- 8 freeze-frame wrapper
export type FreezeWrapProps = {freezeAt: number; hold?: number; focus?: Pt; radius?: number; dim?: number; label?: string; corners?: boolean; children?: React.ReactNode; duration?: number;
  /** MG2 opt-in extras (defaults keep the original look byte-identical): slow push into `focus` during the hold (capped 1.08),
   *  a white flash on the freeze frame, desaturation 0..1 outside the spotlight. */
  push?: number; flash?: boolean; desaturate?: number};
export const FREEZE_MAX_PUSH = 1.08;
/** <FreezeWrap freezeAt={1.2} hold={1.4} focus={[620,980]}><MyPlate/></FreezeWrap> : plays the children, HOLDS them at `freezeAt` for `hold` s
 *  (time-remapped with <Freeze>, then continues where it stopped), dims everything but a soft spotlight on `focus`, gold corner brackets. */
export const FreezeWrap: React.FC<FreezeWrapProps> = ({freezeAt, hold = 1.4, focus, radius = 260, dim = 0.55, label = 'FREEZE', corners = true, children, push, flash = false, desaturate = 0}) => {
  const f = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const fz = Math.round(freezeAt * fps), h = Math.round(hold * fps);
  const src = f < fz ? f : f < fz + h ? fz : f - h;
  const age = (f - fz) / fps;
  const k = f >= fz && f < fz + h ? inOut(age, hold, 0.18, 0.2) : 0;
  const L = 70;
  const corner = (s: React.CSSProperties) => <div style={{position: 'absolute', width: L, height: L, borderColor: MG.gold, borderStyle: 'solid', borderWidth: 0, opacity: k, ...s}} />;
  const top = SAFE.top + 20, bot = height - SAFE.bottom + 20;
  return (
    <AbsoluteFill>
      {push || desaturate ? (() => {
        const inHold = f >= fz && f < fz + h;
        const pk = inHold ? Math.min(1, age / hold) : 0;
        const s = 1 + (Math.min(FREEZE_MAX_PUSH, Math.max(1, push ?? 1)) - 1) * (pk * pk * (3 - 2 * pk)) * (inHold ? 1 : 0);
        const o = focus ?? [540, 960];
        return (
          <AbsoluteFill style={{transformOrigin: `${o[0]}px ${o[1]}px`, transform: s !== 1 ? `scale(${s})` : undefined}}>
            <AbsoluteFill style={{filter: desaturate ? `grayscale(${desaturate * k})` : undefined}}><Freeze frame={src}>{children}</Freeze></AbsoluteFill>
            {desaturate && focus && k > 0 ? <AbsoluteFill style={{clipPath: `circle(${radius * 0.62}px at ${focus[0]}px ${focus[1]}px)`}}><Freeze frame={src}>{children}</Freeze></AbsoluteFill> : null}
          </AbsoluteFill>
        );
      })() : <Freeze frame={src}>{children}</Freeze>}
      {flash && f >= fz && f < fz + 4 ? <AbsoluteFill style={{background: MG.white, opacity: 0.55 * (1 - (f - fz) / 4)}} /> : null}
      <AbsoluteFill style={{opacity: k, background: focus
        ? `radial-gradient(circle ${radius}px at ${focus[0]}px ${focus[1]}px, rgba(6,15,34,0) 55%, rgba(6,15,34,${dim}) 100%)`
        : `rgba(6,15,34,${dim})`}} />
      {corners ? (
        <>
          {corner({left: 40, top, borderLeftWidth: 5, borderTopWidth: 5})}
          {corner({right: 40, top, borderRightWidth: 5, borderTopWidth: 5})}
          {corner({left: 40, bottom: bot, borderLeftWidth: 5, borderBottomWidth: 5})}
          {corner({right: 40, bottom: bot, borderRightWidth: 5, borderBottomWidth: 5})}
        </>
      ) : null}
      {label ? <div style={{position: 'absolute', left: 70, top: top + 18, fontFamily: MG.body, fontWeight: 900, fontSize: 26, letterSpacing: 5, color: MG.navy,
        background: MG.gold, padding: '4px 12px', borderRadius: 6, opacity: k}}>❚❚ {label}</div> : null}
    </AbsoluteFill>
  );
};
/** total length = source length + hold */
export const freezeWrapDuration = (p: {sourceSeconds: number; hold?: number}, fps = 30) => Math.round((p.sourceSeconds + (p.hold ?? 1.4)) * fps);

// ---------------------------------------------------------------------------------------------- 9 path reveal
export type PathKind = 'cut' | 'pass' | 'screen' | 'dribble';
export type PathRevealProps = {points: Pt[]; kind?: PathKind; at?: number; draw?: number; color?: string; width?: number; label?: string; duration?: number};

/** Catmull-Rom spline through the points, sampled as a polyline with cumulative length */
export const splinePoints = (pts: Pt[], seg = 24): {p: Pt[]; len: number[]} => {
  const out: Pt[] = [];
  if (pts.length < 2) return {p: pts.slice(), len: pts.map(() => 0)};
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let s = 0; s < seg; s++) {
      const u = s / seg, u2 = u * u, u3 = u2 * u;
      const c = (a: number, b: number, cc: number, d: number) => 0.5 * (2 * b + (-a + cc) * u + (2 * a - 5 * b + 4 * cc - d) * u2 + (-a + 3 * b - 3 * cc + d) * u3);
      out.push([c(p0[0], p1[0], p2[0], p3[0]), c(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  out.push(pts[pts.length - 1]);
  const len = [0];
  for (let i = 1; i < out.length; i++) len.push(len[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]));
  return {p: out, len};
};

/** <PathReveal points={[[300,1200],[420,900],[700,820]]} kind="cut"/> : progressive route with an arrowhead (cut = gold solid, pass = white dashed,
 *  screen = gold with a T end, dribble = gold zig-zag). The tip leads; the line never runs ahead of the explanation. */
export const PathReveal: React.FC<PathRevealProps> = ({points, kind = 'cut', at = 0, draw = 0.9, color, width = 12, label, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t, duration, 0.08, 0.25);
  const col = color ?? (kind === 'pass' ? MG.white : MG.gold);
  const {p, len} = React.useMemo(() => splinePoints(points), [points]);
  const total = len[len.length - 1];
  const k = prog(t, at, at + draw);
  const cut = total * k;
  let vis: Pt[] = [];
  for (let i = 0; i < p.length; i++) {
    if (len[i] <= cut) vis.push(p[i]);
    else {
      const j = i - 1, r = (cut - len[j]) / Math.max(1e-6, len[i] - len[j]);
      vis.push([lerp(p[j][0], p[i][0], r), lerp(p[j][1], p[i][1], r)]);
      break;
    }
  }
  if (kind === 'dribble') {
    vis = vis.map((q, i) => {
      if (i === 0 || i === vis.length - 1) return q;
      const pr = vis[i - 1], dx = q[0] - pr[0], dy = q[1] - pr[1], n = Math.hypot(dx, dy) || 1;
      const amp = 12 * Math.sin(len[i] / 22);
      return [q[0] - (dy / n) * amp, q[1] + (dx / n) * amp];
    });
  }
  if (vis.length < 2) return null;
  const d = vis.map((q, i) => `${i ? 'L' : 'M'}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(' ');
  const tip = vis[vis.length - 1], pre = vis[Math.max(0, vis.length - 3)];
  const ang = Math.atan2(tip[1] - pre[1], tip[0] - pre[0]);
  const head = (sz: number) => {
    if (kind === 'screen') {
      const nx = -Math.sin(ang), ny = Math.cos(ang);
      return <line x1={tip[0] + nx * sz} y1={tip[1] + ny * sz} x2={tip[0] - nx * sz} y2={tip[1] - ny * sz} stroke={col} strokeWidth={width} strokeLinecap="round" />;
    }
    const pa = (o: number) => `${tip[0] + Math.cos(ang + o) * sz * 1.6},${tip[1] + Math.sin(ang + o) * sz * 1.6}`;
    return <polygon points={`${tip[0] + Math.cos(ang) * sz * 0.6},${tip[1] + Math.sin(ang) * sz * 0.6} ${pa(Math.PI * 0.8)} ${pa(-Math.PI * 0.8)}`} fill={col} />;
  };
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <path d={d} fill="none" stroke="rgba(6,15,34,0.75)" strokeWidth={width + 8} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={kind === 'pass' ? '26 20' : undefined} />
        <path d={d} fill="none" stroke={col} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={kind === 'pass' ? '26 20' : undefined} />
        {head(width * 1.6)}
      </svg>
      {label ? <div style={{position: 'absolute', left: tip[0] - 200, width: 400, top: tip[1] - 90, textAlign: 'center', fontFamily: MG.display, fontSize: 52,
        color: col, textShadow: SHADOW, opacity: prog(t, at + draw * 0.8, at + draw + 0.2)}}>{label}</div> : null}
    </AbsoluteFill>
  );
};
export const pathRevealDuration = (p: Partial<PathRevealProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 10 decision comparison
export type DecisionOption = {label: string; why?: string; good: boolean};
export type DecisionComparisonProps = {prompt?: string; options: DecisionOption[]; at?: number; verdictAt?: number; y?: number; duration?: number};
/** <DecisionComparison prompt="X4 helps. Now?" options={[{label:'DRIVE',good:false},{label:'SKIP TO CORNER',good:true,why:'4.9 m free'}]}/> :
 *  2-3 decision cards appear neutral, then the verdict marks the good read gold ✓ and the others white ✕ (a bad OFFENSIVE read is not red). */
export const DecisionComparison: React.FC<DecisionComparisonProps> = ({prompt = 'WHAT IS THE READ?', options, at = 0.1, verdictAt = 1.2, y = 300, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.1, 0.25);
  const v = prog(t, verdictAt, verdictAt + 0.3);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center', fontFamily: MG.display, fontSize: 70, color: MG.white, textShadow: SHADOW,
        opacity: prog(t, 0, 0.3)}}>{prompt}</div>
      <div style={{position: 'absolute', top: y + 120, left: 90, right: 150 - 60, display: 'flex', flexDirection: 'column', gap: 20}}>
        {options.map((o, i) => {
          const p = prog(t, at + i * 0.15, at + i * 0.15 + 0.3);
          const col = o.good ? MG.gold : MG.white;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 26, padding: '20px 28px', borderRadius: 16, opacity: p * (o.good ? 1 : 1 - 0.4 * v),
              background: o.good ? `rgba(201,162,77,${0.22 * v})` : 'rgba(11,28,61,0.7)', border: `4px solid ${v > 0 ? col : 'rgba(255,255,255,0.3)'}`,
              transform: `translateX(${(1 - p) * -40}px) scale(${o.good ? 1 + 0.03 * v : 1})`}}>
              <div style={{width: 70, fontFamily: MG.body, fontWeight: 900, fontSize: 56, color: col, opacity: v, textAlign: 'center'}}>{o.good ? '✓' : '✕'}</div>
              <div>
                <div style={{fontFamily: MG.display, fontSize: 64, color: MG.white, lineHeight: 1.05}}>{o.label}</div>
                {o.why ? <div style={{fontFamily: MG.body, fontWeight: 600, fontSize: 32, color: MG.muted, opacity: v}}>{o.why}</div> : null}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
export const decisionComparisonDuration = (p: Partial<DecisionComparisonProps>, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 11 before / after wipe
export type BeforeAfterProps = {before: React.ReactNode; after: React.ReactNode; at?: number; wipe?: number; labels?: [string, string]; angle?: number; duration?: number};
/** <BeforeAfterWipe before={<Wrong/>} after={<Right/>} at={0.9}/> : the AFTER plate is revealed by a gold wipe line moving right-to-left
 *  (slightly angled), with BEFORE / AFTER labels that hand over at the line. */
export const BeforeAfterWipe: React.FC<BeforeAfterProps> = ({before, after, at = 0.9, wipe = 0.7, labels = ['BEFORE', 'AFTER'], angle = 8}) => {
  const t = useT();
  const {width, height} = useVideoConfig();
  const k = prog(t, at, at + wipe, (x) => x * x * (3 - 2 * x));
  const off = Math.tan((angle * Math.PI) / 180) * height;
  const x = lerp(width + off, -off, k);
  const poly = `polygon(${x + off / 2}px 0, ${width + off}px 0, ${width + off}px ${height}px, ${x - off / 2}px ${height}px)`;
  const tag = (txt: string, o: number, col: string) => (
    <div style={{position: 'absolute', left: 70, top: SAFE.top + 30, fontFamily: MG.body, fontWeight: 900, fontSize: 34, letterSpacing: 6, color: MG.navy,
      background: col, padding: '6px 16px', borderRadius: 6, opacity: o}}>{txt}</div>
  );
  return (
    <AbsoluteFill>
      <AbsoluteFill>{before}</AbsoluteFill>
      <AbsoluteFill style={{clipPath: poly}}>{after}</AbsoluteFill>
      {k > 0 && k < 1 ? (
        <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
          <line x1={x + off / 2} y1={0} x2={x - off / 2} y2={height} stroke={MG.gold} strokeWidth={10} />
        </svg>
      ) : null}
      {tag(labels[0], 1 - clamp01(k * 2), MG.white)}
      {tag(labels[1], clamp01(k * 2 - 1), MG.gold)}
    </AbsoluteFill>
  );
};
export const beforeAfterDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 12 defensive error stamp
export type DefErrorProps = {at: Pt; text?: string; sub?: string; delay?: number; duration?: number};
/** <DefensiveErrorStamp at={[640,1010]} text="LATE CLOSEOUT"/> : red ring on the defender + a stamped red label. RED IS RESERVED FOR THIS
 *  (defensive errors only, owner rule 4). Keep the label short (2-3 words). */
export const DefensiveErrorStamp: React.FC<DefErrorProps> = ({at: P, text = 'LATE CLOSEOUT', sub, delay = 0, duration = 2.5}) => {
  const t = useT() - delay;
  if (t < 0) return null;
  const a = inOut(t, duration - delay, 0.06, 0.25);
  const r = prog(t, 0, 0.3);
  const s = prog(t, 0.2, 0.36);
  const lx = Math.min(Math.max(P[0], 280), SAFE.right - 230);
  const ly = P[1] - 230 < SAFE.top + 60 ? P[1] + 140 : P[1] - 230;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <ellipse cx={P[0]} cy={P[1]} rx={lerp(30, 95, r)} ry={lerp(12, 38, r)} fill="rgba(228,87,46,0.18)" stroke={MG.red} strokeWidth={8} />
        {t < 0.7 ? <ellipse cx={P[0]} cy={P[1]} rx={95 + 120 * prog(t, 0.2, 0.7)} ry={38 + 48 * prog(t, 0.2, 0.7)} fill="none" stroke={MG.red} strokeWidth={4} opacity={1 - prog(t, 0.2, 0.7)} /> : null}
      </svg>
      <div style={{position: 'absolute', left: lx - 230, width: 460, top: ly, textAlign: 'center', opacity: s, transform: `rotate(-5deg) scale(${lerp(1.5, 1, s)})`}}>
        <span style={{display: 'inline-block', border: `6px solid ${MG.red}`, color: MG.red, background: 'rgba(6,15,34,0.78)', padding: '6px 20px', borderRadius: 8,
          fontFamily: MG.display, fontSize: 64, letterSpacing: 2}}>{text}</span>
        {sub ? <div style={{marginTop: 8, fontFamily: MG.body, fontWeight: 700, fontSize: 30, color: MG.white, textShadow: SHADOW}}>{sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};
export const defensiveErrorDuration = (p: Partial<DefErrorProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 13 offensive advantage badge
export type AdvantageBadgeProps = {at: Pt; value?: string; label?: string; delay?: number; lift?: number; duration?: number};
/** <AdvantageBadge at={[520,980]} value="4 v 3" label="ADVANTAGE"/> : a gold badge on a thin stem above the spot where the offence gains the edge. */
export const AdvantageBadge: React.FC<AdvantageBadgeProps> = ({at: P, value = '4 v 3', label = 'ADVANTAGE', delay = 0, lift = 260, duration = 2.5}) => {
  const t = useT() - delay;
  if (t < 0) return null;
  const a = inOut(t, duration - delay, 0.1, 0.25);
  const st = prog(t, 0, 0.3);
  const b = prog(t, 0.2, 0.5);
  const top = Math.max(SAFE.top + 20, P[1] - lift);
  const bx = Math.min(Math.max(P[0], 200), SAFE.right - 170);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <circle cx={P[0]} cy={P[1]} r={14} fill={MG.gold} />
        <line x1={P[0]} y1={P[1]} x2={lerp(P[0], bx, st)} y2={lerp(P[1], top + 150, st)} stroke={MG.gold} strokeWidth={5} />
      </svg>
      <div style={{position: 'absolute', left: bx - 170, width: 340, top, textAlign: 'center', opacity: b, transform: `translateY(${(1 - b) * 20}px) scale(${lerp(0.85, 1, b)})`}}>
        <div style={{background: MG.gold, borderRadius: 14, padding: '6px 0 10px', boxShadow: '0 8px 30px rgba(0,0,0,0.35)'}}>
          <div style={{fontFamily: MG.body, fontWeight: 900, fontSize: 26, letterSpacing: 6, color: MG.navy}}>{label}</div>
          <div style={{fontFamily: MG.display, fontSize: 92, lineHeight: 1, color: MG.navy}}>{value}</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
export const advantageBadgeDuration = (p: Partial<AdvantageBadgeProps>, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 14 open-player detection
export type OpenPlayerProps = {at: Pt; nearest?: Pt; metres?: number; label?: string; delay?: number; duration?: number};
/** <OpenPlayerCallout at={[860,900]} nearest={[600,980]} metres={4.9}/> : radar ping on the open player, measured gap line to the nearest
 *  defender and a counted distance (pass a MEASURED value, e.g. spaceOf() from LabTechniques). */
export const OpenPlayerCallout: React.FC<OpenPlayerProps> = ({at: P, nearest, metres, label = 'OPEN', delay = 0, duration = 2.5}) => {
  const t = useT() - delay;
  if (t < 0) return null;
  const a = inOut(t, duration - delay, 0.1, 0.25);
  const ring = prog(t, 0, 0.35);
  const ping = (t % 0.9) / 0.9;
  const ln = prog(t, 0.4, 0.8);
  const lx = Math.min(Math.max(P[0], 180), SAFE.right - 150);
  const mid: Pt | null = nearest ? [(P[0] + nearest[0]) / 2, (P[1] + nearest[1]) / 2] : null;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <ellipse cx={P[0]} cy={P[1]} rx={80 * ring} ry={32 * ring} fill="rgba(201,162,77,0.22)" stroke={MG.gold} strokeWidth={7} />
        <ellipse cx={P[0]} cy={P[1]} rx={80 + 110 * ping} ry={32 + 44 * ping} fill="none" stroke={MG.gold} strokeWidth={3} opacity={(1 - ping) * ring} />
        {nearest ? (
          <line x1={P[0]} y1={P[1]} x2={lerp(P[0], nearest[0], ln)} y2={lerp(P[1], nearest[1], ln)} stroke={MG.white} strokeWidth={4} strokeDasharray="12 10" />
        ) : null}
      </svg>
      <div style={{position: 'absolute', left: lx - 150, width: 300, top: P[1] - 170 < SAFE.top ? P[1] + 50 : P[1] - 170, textAlign: 'center', opacity: ring}}>
        <span style={{fontFamily: MG.display, fontSize: 74, color: MG.gold, textShadow: SHADOW}}>{label}</span>
      </div>
      {mid && metres !== undefined ? (
        <div style={{position: 'absolute', left: mid[0] - 110, width: 220, top: mid[1] + 18, textAlign: 'center', opacity: ln}}>
          <span style={{fontFamily: MG.body, fontWeight: 900, fontSize: 44, color: MG.white, background: 'rgba(6,15,34,0.72)', padding: '2px 14px', borderRadius: 8}}>
            {(metres * ln).toFixed(1)} m
          </span>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
export const openPlayerDuration = (p: Partial<OpenPlayerProps>, fps = 30) => durationOf(p, 2.5, fps);
