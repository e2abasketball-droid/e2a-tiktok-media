// MDS v1 · sports — scores: Scoreboard, ShotClock, ResultCard, ScoreTimeline.
import React from 'react';
import {C, DUR, FONT} from '../core/tokens';
import {clamp01, drawOn, ramp, stagger} from '../core/motion';
import {Card, enterStyle, Footer, Lbl, Name, Num, pointAt, polyLen, SportsBase, Team, TeamMark, toPath, useSports} from './kit';
import {formatClock, formatShotClock} from './format';

// ------------------------------------------------------------------ Scoreboard
export type ScoreboardProps = SportsBase & {
  home: Team & {score: number; from?: number};
  away: Team & {score: number; from?: number};
  /** "Q4", "OT", "FINAL", "HALF" */
  period?: string;
  /** game clock in seconds at inAt; omit for no clock */
  clock?: number;
  /** clock runs down in real time from `clock` once the board is in */
  clockRunning?: boolean;
  /** competition / context line above the board ("LIGA ENDESA · J14") */
  label?: string;
  /** final: winner score in accent, loser dimmed */
  final?: boolean;
  /** frames for the score count-up */
  countDur?: number;
};

/** Two-team scoreboard: centre-out reveal, scores count up, period + deterministic game clock. */
export const Scoreboard: React.FC<ScoreboardProps> = (p) => {
  const {pal, width, u, L, t, fps} = useSports(p, 860, DUR.slow);
  const {home, away, period = 'Q4', clock, clockRunning = false, label, final = false, countDur = 26} = p;
  const reveal = ramp(t, 0, DUR.slow, 'enter');
  const cnt = (s: {score: number; from?: number}) => {
    const k = ramp(t, 8, countDur, 'enter');
    const from = s.from ?? 0;
    return Math.round(from + (s.score - from) * k);
  };
  const hs = cnt(home), as = cnt(away);
  const homeWin = final && home.score > away.score;
  const awayWin = final && away.score > home.score;
  const scoreColor = (win: boolean, lose: boolean) => (win ? pal.accent : lose ? pal.textSoft : pal.text);
  const clk = clock !== undefined ? clock - (clockRunning ? Math.max(0, t - DUR.slow) / fps : 0) : undefined;
  const side = (tm: Team, score: number, win: boolean, lose: boolean, right: boolean) => (
    <div style={{flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexDirection: right ? 'row-reverse' : 'row', gap: 18 * u, padding: `0 ${30 * u}px`, minWidth: 0}}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10 * u}}>
        <TeamMark team={tm} size={82 * u} pal={pal} />
        <Lbl size={20 * u} color={pal.textSoft} style={{whiteSpace: 'nowrap'}}>{tm.name}</Lbl>
      </div>
      <Num size={112 * u} color={scoreColor(win, lose)}>{score}</Num>
    </div>
  );
  return (
    <div style={{width, ...enterStyle(L, u, 30), ...p.style}}>
      {label && (
        <div style={{display: 'flex', justifyContent: 'center', marginBottom: 16 * u, opacity: ramp(t, 6, DUR.std)}}>
          <Lbl size={30 * u} color={pal.accent}>{label}</Lbl>
        </div>
      )}
      <div style={{clipPath: `inset(0 ${(1 - reveal) * 50}% 0 ${(1 - reveal) * 50}% round ${14 * u}px)`}}>
        <Card u={u} pal={pal} width={width} pad={0} style={{display: 'flex', alignItems: 'stretch', height: 190 * u, overflow: 'hidden'}}>
          {side(home, hs, homeWin, awayWin, false)}
          <div style={{width: 150 * u, flex: 'none', background: pal.bg, borderLeft: `1px solid ${pal.line}`, borderRight: `1px solid ${pal.line}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 10 * u}}>
            <Name size={34 * u} color={final ? pal.accent : pal.text}>{final ? 'FINAL' : period}</Name>
            {clk !== undefined && !final && <Num size={40 * u} color={pal.textSoft} weight={600}>{formatClock(clk, {tenthsUnderMinute: true})}</Num>}
          </div>
          {side(away, as, awayWin, homeWin, true)}
        </Card>
      </div>
      <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
    </div>
  );
};

// ------------------------------------------------------------------ ShotClock
export type ShotClockProps = SportsBase & {
  /** seconds on the clock at inAt (24 full reset, 14 offensive-rebound reset) */
  start?: number;
  /** the clock stops here (e.g. the shot leaves the hand at 3.2) */
  stopAt?: number;
  /** clock seconds per real second (1 = real time; 4 = compressed for a quick visual) */
  speed?: number;
  /** full ring length in seconds */
  full?: number;
  /** delay before the countdown starts (frames after inAt) */
  holdFrames?: number;
  caption?: string;
};

/** 24 s ring + digits. Whole seconds from 5 s up, tenths below 5 s (like real shot clocks). Deterministic countdown. */
export const ShotClock: React.FC<ShotClockProps> = (p) => {
  const {pal, width, u, L, t, fps} = useSports(p, 420, DUR.std);
  const {start = 24, stopAt = 0, speed = 1, full = 24, holdFrames = 10, caption} = p;
  const elapsed = Math.max(0, t - holdFrames) / fps * speed;
  const remaining = Math.max(stopAt, start - elapsed);
  const stopped = remaining <= stopAt + 1e-6 && t > holdFrames;
  const R = 170, SW = 22, circ = 2 * Math.PI * R;
  const frac = clamp01(remaining / full);
  const low = remaining < 5;
  const ringColor = low ? C.goldLight : pal.accent;
  // one tick pulse every whole second under 5 s (deterministic, from the clock value)
  const pulse = low && !stopped ? 1 + 0.035 * Math.max(0, 1 - ((remaining * 10) % 10) / 3) : 1;
  return (
    <div style={{width, display: 'flex', flexDirection: 'column', alignItems: 'center', ...enterStyle(L, u, 30), ...p.style}}>
      <div style={{position: 'relative', width: width, height: width, transform: `scale(${(0.86 + 0.14 * L.inK) * pulse})`}}>
        <svg viewBox="-210 -210 420 420" width={width} height={width}>
          <circle r={R} fill={pal.surface} stroke={pal.line} strokeWidth={SW} />
          <circle r={R} fill="none" stroke={ringColor} strokeWidth={SW} strokeLinecap="round" transform="rotate(-90)"
            style={{strokeDasharray: `${circ * frac} ${circ}`}} />
          {Array.from({length: full}, (_, i) => {
            const a = (i / full) * Math.PI * 2 - Math.PI / 2;
            return <line key={i} x1={Math.cos(a) * (R - 26)} y1={Math.sin(a) * (R - 26)} x2={Math.cos(a) * (R - 34)} y2={Math.sin(a) * (R - 34)} stroke={pal.line} strokeWidth={3} />;
          })}
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <Num size={(low ? 150 : 170) * u} color={stopped ? pal.accent : pal.text}>{formatShotClock(remaining)}</Num>
          <Lbl size={28 * u} color={pal.textSoft} style={{marginTop: 6 * u}}>SHOT CLOCK</Lbl>
        </div>
      </div>
      {caption && <div style={{marginTop: 22 * u, opacity: ramp(t, 8, DUR.std)}}><Lbl size={28 * u} color={pal.text}>{caption}</Lbl></div>}
      <Footer u={u} pal={pal} source={p.source} sample={p.sample} style={{width}} />
    </div>
  );
};

// ------------------------------------------------------------------ ResultCard
export type ResultCardProps = SportsBase & {
  home: Team & {score: number};
  away: Team & {score: number};
  /** status line: "FINAL", "FINAL · OT" */
  status?: string;
  /** competition / round / date line */
  context?: string;
  /** optional standout line, e.g. top scorer — only real data */
  note?: string;
};

/** Final result: two rows, winner row in accent, rows stagger in, scores land with a small settle. */
export const ResultCard: React.FC<ResultCardProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {home, away, status = 'FINAL', context, note} = p;
  const winner = home.score === away.score ? null : home.score > away.score ? 'home' : 'away';
  const row = (tm: Team & {score: number}, i: number, win: boolean) => {
    const k = ramp(t, 6 + stagger(i, 2, 5), DUR.std);
    const sk = ramp(t, 14 + stagger(i, 2, 5), DUR.std, 'settle');
    return (
      <div style={{display: 'flex', alignItems: 'center', gap: 24 * u, padding: `${18 * u}px 0`, borderTop: i ? `1px solid ${pal.line}` : 'none', opacity: k, transform: `translateX(${(1 - k) * -28 * u}px)`}}>
        <TeamMark team={tm} size={70 * u} pal={pal} />
        <Name size={50 * u} color={win ? pal.text : pal.textSoft} style={{flex: 1}}>{tm.name}</Name>
        <Num size={92 * u} color={win ? pal.accent : pal.textSoft} style={{display: 'inline-block', transform: `scale(${0.7 + 0.3 * sk})`, transformOrigin: 'right center'}}>{tm.score}</Num>
      </div>
    );
  };
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 10 * u}}>
          <Lbl size={26 * u} color={pal.accent}>{status}</Lbl>
          {context && <Lbl size={28 * u} color={pal.textSoft} weight={600}>{context}</Lbl>}
        </div>
        {row(home, 0, winner === 'home')}
        {row(away, 1, winner === 'away')}
        {note && <div style={{marginTop: 14 * u, paddingTop: 18 * u, borderTop: `1px solid ${pal.line}`, fontFamily: FONT.body, fontWeight: 500, fontSize: 28 * u, color: pal.text, opacity: ramp(t, 22, DUR.std)}}>{note}</div>}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ ScoreTimeline
export type ScorePoint = [minute: number, score: number];
export type ScoreTimelineProps = SportsBase & {
  home: Team & {points: ScorePoint[]};
  away: Team & {points: ScorePoint[]};
  /** game length in minutes (FIBA 40, NBA 48) and number of periods for the guide lines */
  minutes?: number;
  periods?: number;
  title?: string;
  height?: number;
  /** frames to draw the lines */
  drawDur?: number;
};

/** Score progression line chart: both lines draw on together with heads; final values land at the end. */
export const ScoreTimeline: React.FC<ScoreTimelineProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 860, DUR.std);
  const {home, away, minutes = 40, periods = 4, title, drawDur = 48} = p;
  const pad = {l: 24 * u, r: 120 * u, t: 20 * u, b: 52 * u};
  const height = (p.height ?? 440) * u;
  const cw = width - pad.l - pad.r - 72 * u, ch = height - pad.t - pad.b;
  const maxS = Math.max(...home.points.map((q) => q[1]), ...away.points.map((q) => q[1]), 1);
  const yMax = Math.ceil(maxS / 20) * 20;
  const X = (m: number) => pad.l + (m / minutes) * cw;
  const Y = (s: number) => pad.t + ch - (s / yMax) * ch;
  const k = ramp(t, 8, drawDur, 'move');
  const line = (pts: ScorePoint[]) => pts.map((q) => [X(q[0]), Y(q[1])] as [number, number]);
  const hp = line(home.points), ap = line(away.points);
  const ac = pal.text;
  const series = [
    {pts: hp, color: pal.accent, team: home, last: home.points[home.points.length - 1]},
    {pts: ap, color: ac, team: away, last: away.points[away.points.length - 1]},
  ];
  const endK = ramp(t, 8 + drawDur - 4, DUR.std);
  // keep end labels apart
  const ly = series.map((s) => Y(s.last[1]));
  if (Math.abs(ly[0] - ly[1]) < 44 * u) {
    const mid = (ly[0] + ly[1]) / 2, dir = ly[0] <= ly[1] ? -1 : 1;
    ly[0] = mid + dir * 22 * u; ly[1] = mid - dir * 22 * u;
  }
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        {title && <div style={{marginBottom: 18 * u}}><Name size={46 * u} color={pal.text}>{title}</Name></div>}
        <div style={{display: 'flex', gap: 28 * u, marginBottom: 14 * u}}>
          {series.map((s, i) => (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 10 * u}}>
              <div style={{width: 28 * u, height: 6 * u, borderRadius: 3 * u, background: s.color}} />
              <Lbl size={28 * u} color={pal.textSoft}>{s.team.short ?? s.team.name}</Lbl>
            </div>
          ))}
        </div>
        <svg width={width - 72 * u} height={height} style={{overflow: 'visible', display: 'block'}}>
          {Array.from({length: periods + 1}, (_, i) => (
            <g key={i}>
              <line x1={X((i * minutes) / periods)} x2={X((i * minutes) / periods)} y1={pad.t} y2={pad.t + ch} stroke={pal.line} strokeWidth={1.5 * u} />
              {i < periods && <text x={X(((i + 0.5) * minutes) / periods)} y={pad.t + ch + 38 * u} fill={pal.textSoft} fontFamily={FONT.sub} fontWeight={700} fontSize={22 * u} textAnchor="middle" letterSpacing="0.12em">Q{i + 1}</text>}
            </g>
          ))}
          <line x1={pad.l} x2={pad.l + cw} y1={pad.t + ch} y2={pad.t + ch} stroke={pal.textSoft} strokeWidth={1.5 * u} opacity={0.6} />
          {series.map((s, i) => {
            const len = polyLen(s.pts);
            const head = pointAt(s.pts, k);
            return (
              <g key={i}>
                <path d={toPath(s.pts)} fill="none" stroke={s.color} strokeWidth={(i ? 4 : 6) * u} strokeLinejoin="round" strokeLinecap="round" opacity={i ? 0.75 : 1} style={drawOn(k, len)} />
                {k > 0 && <circle cx={head[0]} cy={head[1]} r={(i ? 7 : 9) * u} fill={s.color} stroke={pal.surface} strokeWidth={3 * u} />}
                <g opacity={endK}>
                  <text x={pad.l + cw + 22 * u} y={ly[i] + 16 * u} fill={s.color} fontFamily={FONT.display} fontWeight={700} fontSize={46 * u} style={{fontVariantNumeric: 'tabular-nums'}}>{s.last[1]}</text>
                </g>
              </g>
            );
          })}
        </svg>
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};
