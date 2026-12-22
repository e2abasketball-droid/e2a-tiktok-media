// E2A Weekly MG Library v1 — RESULTS components (6).
import React from 'react';
import {useClock, C, comp, CompetitionId} from './theme';
import {Base, Pos, Panel, Label, Display} from './base';

const roll = (v: number, k: number) => Math.round(v * Math.min(1, Math.max(0, k)));

/**
 * Scoreboard — animated final score: team names, rolling scores, status line (FINAL / FINAL · OT), winner in accent.
 * @param home {name, score, sub?} · @param away {name, score, sub?} · @param status ('FINAL') · @param competition theme id
 * @example <Scoreboard home={{name:'HOME', score:112}} away={{name:'AWAY', score:108}} status="FINAL · OT" competition="EUROLEAGUE"/>
 */
export type Team = {name: string; score: number; sub?: string};
export type ScoreboardProps = Base & {home: Team; away: Team; status?: string; competition?: CompetitionId; width?: number};
export const Scoreboard: React.FC<ScoreboardProps> = ({home, away, status = 'FINAL', competition, width = 920, at = 0, x, y = 640, scale, style}) => {
  const {look, P} = useClock(at);
  const cm = comp(competition);
  const k = P(0.25, 1.0, (z) => 1 - Math.pow(1 - z, 3));
  const p = P(0, 0.35);
  const hw = home.score > away.score;
  const side = (t: Team, win: boolean, d: number) => (
    <div style={{flex: 1, textAlign: 'center', opacity: P(d, 0.3)}}>
      <Display size={58} color={win ? C.white : look.muted}>{t.name}</Display>
      {t.sub && <Label size={20}>{t.sub}</Label>}
      <Display size={190} color={win ? look.accent : 'rgba(255,255,255,0.7)'} style={{marginTop: 6, fontVariantNumeric: 'tabular-nums'}} noSkew>{roll(t.score, k)}</Display>
    </div>
  );
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width, opacity: p, transform: `scale(${0.94 + 0.06 * p})`}}>
        <Panel pad="26px 20px 30px" accentEdge={look.id === 'premium' ? look.accent : undefined}>
          <div style={{display: 'flex', justifyContent: 'center', gap: 14, marginBottom: 10}}>
            <Label size={22} color={cm.accent}>{cm.label}</Label>
            <Label size={22} color={look.id === 'fastbreak' ? C.white : look.accent}>{status}</Label>
          </div>
          <div style={{display: 'flex', alignItems: 'center'}}>
            {side(home, hw, 0.1)}
            <div style={{width: 2, height: 200, background: look.id === 'fastbreak' ? 'rgba(255,255,255,0.3)' : look.rule, opacity: 0.7}} />
            {side(away, !hw, 0.18)}
          </div>
        </Panel>
      </div>
    </Pos>
  );
};

/**
 * WinLossBadge — W / L stamp with optional record text ("W · 12-3"). Loss uses white/grey (not red: red = defence errors only).
 * @param result 'W' | 'L' · @param record e.g. '12-3' · @param size px (220) · @example <WinLossBadge result="W" record="12-3"/>
 */
export type WinLossBadgeProps = Base & {result: 'W' | 'L'; record?: string; size?: number};
export const WinLossBadge: React.FC<WinLossBadgeProps> = ({result, record, size = 220, at = 0, x, y = 760, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.3);
  const win = result === 'W';
  const bg = win ? look.accent : 'rgba(255,255,255,0.14)';
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', alignItems: 'center', gap: 30, opacity: Math.min(1, p * 1.5), transform: `scale(${1.4 - 0.4 * p}) rotate(${look.id === 'fastbreak' ? -6 : 0}deg)`}}>
        <div style={{width: size, height: size, borderRadius: look.id === 'premium' ? size / 2 : look.radius, background: bg,
          border: win ? undefined : `4px solid ${C.white}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          clipPath: look.id === 'fastbreak' ? 'polygon(14% 0, 100% 0, 86% 100%, 0 100%)' : undefined}}>
          <Display size={size * 0.68} color={win ? C.navy : C.white} noSkew>{result}</Display>
        </div>
        {record && <div style={{opacity: P(0.25, 0.3)}}><Label size={28}>RECORD</Label><Display size={110}>{record}</Display></div>}
      </div>
    </Pos>
  );
};

/**
 * OvertimeTag — small pulsing tag: OT, 2OT, 3OT… (attach next to a score).
 * @param periods number of overtimes (1) · @example <OvertimeTag periods={2}/>
 */
export type OvertimeTagProps = Base & {periods?: number; label?: string};
export const OvertimeTag: React.FC<OvertimeTagProps> = ({periods = 1, label, at = 0, x, y = 820, scale, style}) => {
  const {look, P, t} = useClock(at);
  const p = P(0, 0.25);
  const pulse = 1 + 0.04 * Math.sin((t - at) * 6) * p;
  const txt = label ?? (periods > 1 ? `${periods}OT` : 'OT');
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{opacity: p, transform: `scale(${pulse * (0.8 + 0.2 * p)})`, display: 'flex', alignItems: 'center', gap: 16}}>
        <div style={{padding: '10px 28px', background: look.id === 'global' ? 'transparent' : look.accent, border: `2px solid ${look.accent}`,
          borderRadius: look.id === 'premium' ? 40 : 0, transform: look.skew ? `skewX(${look.skew}deg)` : undefined}}>
          <Display size={84} color={look.id === 'global' ? look.accent : C.navy} noSkew>{txt}</Display>
        </div>
        <Label size={26} color={look.ink}>{periods > 1 ? `${periods} OVERTIMES` : 'OVERTIME'}</Label>
      </div>
    </Pos>
  );
};

/**
 * HistoricResult — "first time since 1998"-style card: big year/number, kicker, statement.
 * @param kicker ('FIRST TIME SINCE') · @param big ('1998') · @param text statement · @example <HistoricResult kicker="FIRST TIME SINCE" big="1998" text="Club reaches the final"/>
 */
export type HistoricResultProps = Base & {kicker?: string; big: string; text?: string};
export const HistoricResult: React.FC<HistoricResultProps> = ({kicker = 'FIRST TIME SINCE', big, text, at = 0, x, y = 560, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0.15, 0.5);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', width: 920}}>
        <Label size={34} color={look.accent} style={{opacity: P(0, 0.3), letterSpacing: look.labelTrack + 4}}>{kicker}</Label>
        <div style={{overflow: 'hidden', marginTop: 8}}>
          <div style={{transform: `translateY(${(1 - p) * 100}%)`}}><Display size={300}>{big}</Display></div>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, marginTop: 8, opacity: P(0.4, 0.3)}}>
          <div style={{width: 80, height: look.ruleW, background: look.accent}} />
          <div style={{fontFamily: look.body, fontWeight: 800, fontSize: 40, color: look.ink, textAlign: 'center', maxWidth: 700}}>{text}</div>
          <div style={{width: 80, height: look.ruleW, background: look.accent}} />
        </div>
      </div>
    </Pos>
  );
};

/**
 * ResultsCompare — list of several results (e.g. a night of games), each row a mini scoreboard.
 * @param games [{a, as, b, bs, note?}] (max 6) · @param title · @example <ResultsCompare title="TONIGHT" games={[{a:'AAA', as:101, b:'BBB', bs:99}]}/>
 */
export type Game = {a: string; as: number; b: string; bs: number; note?: string};
export type ResultsCompareProps = Base & {games: Game[]; title?: string; width?: number};
export const ResultsCompare: React.FC<ResultsCompareProps> = ({games, title, width = 920, at = 0, x, y = 480, scale, style}) => {
  const {look, P} = useClock(at);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        {title && <div style={{opacity: P(0, 0.3), marginBottom: 18}}><Display size={64}>{title}</Display></div>}
        {games.slice(0, 6).map((g, i) => {
          const p = P(0.1 + i * 0.09, 0.3);
          const aw = g.as > g.bs;
          const cell = (n: string, s: number, win: boolean, right: boolean) => (
            <div style={{flex: 1, display: 'flex', alignItems: 'center', justifyContent: right ? 'flex-start' : 'flex-end', gap: 18, flexDirection: right ? 'row-reverse' : 'row'}}>
              <span style={{fontFamily: look.body, fontWeight: 800, fontSize: 34, color: win ? C.white : look.muted, letterSpacing: 1}}>{n}</span>
              <Display size={64} color={win ? look.accent : look.muted} noSkew>{s}</Display>
            </div>
          );
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: 104, marginBottom: 10, opacity: p, transform: `translateY(${(1 - p) * 24}px)`,
              background: look.id === 'global' ? 'transparent' : 'rgba(255,255,255,0.06)', borderBottom: look.id === 'global' ? `1px solid ${look.rule}` : undefined,
              borderLeft: look.id === 'fastbreak' ? `8px solid ${look.accent}` : undefined}}>
              {cell(g.a, g.as, aw, false)}
              <div style={{width: 120, textAlign: 'center'}}><Label size={20}>{g.note ?? 'FINAL'}</Label></div>
              {cell(g.b, g.bs, !aw, true)}
            </div>
          );
        })}
      </div>
    </Pos>
  );
};

/**
 * BracketProgress — playoff path: rounds as columns, the featured team's path lights up round by round.
 * @param rounds labels ['QF','SF','FINAL'] · @param reached how many rounds the team has won (0..rounds) · @param team name
 * @example <BracketProgress team="CLUB" rounds={['R16','QF','SF','FINAL']} reached={3}/>
 */
export type BracketProgressProps = Base & {rounds: string[]; reached: number; team?: string; width?: number};
export const BracketProgress: React.FC<BracketProgressProps> = ({rounds, reached, team, width = 920, at = 0, x, y = 640, scale, style}) => {
  const {look, P} = useClock(at);
  const n = rounds.length;
  const step = (width - 120) / Math.max(1, n - 1);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width, position: 'relative', height: 420}}>
        {team && <div style={{opacity: P(0, 0.3)}}><Display size={64}>{team}</Display><Label size={24} color={look.accent}>ROAD TO THE TITLE</Label></div>}
        <svg width={width} height={300} style={{position: 'absolute', left: 0, top: 150, overflow: 'visible'}}>
          {rounds.map((r, i) => {
            const cx = 60 + i * step;
            const on = i < reached ? P(0.3 + i * 0.25, 0.25) : 0;
            const cur = i === reached;
            return (
              <g key={i}>
                {i < n - 1 && <line x1={cx} y1={100} x2={cx + step} y2={100} stroke="rgba(255,255,255,0.22)" strokeWidth={look.id === 'global' ? 2 : 8} />}
                {i < n - 1 && <line x1={cx} y1={100} x2={cx + step * (i < reached ? P(0.4 + i * 0.25, 0.25) : 0)} y2={100} stroke={look.accent} strokeWidth={look.id === 'global' ? 3 : 8} />}
                <circle cx={cx} cy={100} r={cur ? 36 : 28} fill={on > 0.5 ? look.accent : look.bgDeep} stroke={cur || on > 0.5 ? look.accent : 'rgba(255,255,255,0.4)'} strokeWidth={4} />
                {on > 0.5 && <path d={`M ${cx - 12} ${100} L ${cx - 3} ${110} L ${cx + 14} ${90}`} stroke={C.navy} strokeWidth={6} fill="none" />}
                <text x={cx} y={180} textAnchor="middle" fill={cur ? look.accent : look.ink} fontFamily={look.display} fontSize={40}>{r}</text>
                {cur && <text x={cx} y={30} textAnchor="middle" fill={look.accent} fontFamily={look.body} fontWeight={800} fontSize={22} letterSpacing={3} opacity={P(0.3 + reached * 0.25, 0.3)}>NEXT</text>}
              </g>
            );
          })}
        </svg>
      </div>
    </Pos>
  );
};
