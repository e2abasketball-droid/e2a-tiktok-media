// E2A Weekly MG Library v1 — STATS components (11). All frame-based; read the look from ThemeProvider.
import React from 'react';
import {useClock, fmtNum, clamp01, lerp, C} from './theme';
import {Base, Pos, Panel, Label, Display, Rule} from './base';

const easeCount = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);

/**
 * CountUp — a number that counts from `from` to `value` (clamped, never overshoots).
 * @param value target number · @param from start (0) · @param decimals (0) · @param prefix/suffix e.g. '$', 'M', '%'
 * @param dur seconds of counting (1.1, scaled by look speed) · @param size font px (160) · @param color (look ink)
 * @example <CountUp value={15} prefix="$" suffix="M" y={700}/>
 */
export type CountUpProps = Base & {value: number; from?: number; decimals?: number; prefix?: string; suffix?: string; dur?: number; size?: number; color?: string; label?: string};
export const CountUp: React.FC<CountUpProps> = ({value, from = 0, decimals = 0, prefix = '', suffix = '', dur = 1.1, size = 160, color, label, at = 0, x, y = 720, scale, style}) => {
  const {t, s, look, P} = useClock(at);
  const k = easeCount((t - at) / (dur / s));
  const n = lerp(from, value, k);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{textAlign: 'center', opacity: P(0, 0.2)}}>
        <Display size={size} color={color ?? look.ink} style={{fontVariantNumeric: 'tabular-nums'}}>{prefix}{fmtNum(n, decimals)}{suffix}</Display>
        {label && <Label size={28} style={{marginTop: 14}}>{label}</Label>}
      </div>
    </Pos>
  );
};

/**
 * GiantNumber — full-width hero figure with mask reveal, unit and caption.
 * @param value text or number ('61', '$15M') · @param unit small word next to it ('PTS') · @param caption line under it
 * @param highlight gold (true) or white · @example <GiantNumber value="61" unit="PTS" caption="Career high"/>
 */
export type GiantNumberProps = Base & {value: string | number; unit?: string; caption?: string; highlight?: boolean; size?: number};
export const GiantNumber: React.FC<GiantNumberProps> = ({value, unit, caption, highlight = true, size = 380, at = 0, x, y = 560, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.45);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{overflow: 'hidden', display: 'flex', alignItems: 'flex-end', gap: 18, padding: '0 20px'}}>
          <div style={{transform: `translateY(${(1 - p) * 100}%)`}}>
            <Display size={size} color={highlight ? look.accent : look.ink} style={{lineHeight: 0.9}}>{value}</Display>
          </div>
          {unit && <div style={{opacity: P(0.25, 0.3), paddingBottom: size * 0.1}}><Display size={size * 0.22}>{unit}</Display></div>}
        </div>
        <Rule w={520} p={P(0.2, 0.5)} style={{marginTop: 18}} />
        {caption && <Label size={34} color={look.ink} style={{marginTop: 18, opacity: P(0.35, 0.3), textAlign: 'center', maxWidth: 880}}>{caption}</Label>}
      </div>
    </Pos>
  );
};

/**
 * NumberCompare — two values side by side with a VS split; the larger gets the accent.
 * @param a {label, value} · @param b {label, value} · @param suffix ('') · @example <NumberCompare a={{label:'2024', value:38}} b={{label:'2026', value:61}}/>
 */
export type NumberCompareProps = Base & {a: {label: string; value: number}; b: {label: string; value: number}; suffix?: string; decimals?: number; title?: string};
export const NumberCompare: React.FC<NumberCompareProps> = ({a, b, suffix = '', decimals = 0, title, at = 0, x, y = 620, scale, style}) => {
  const {look, P} = useClock(at);
  const k = easeCount(P(0.1, 1.0, (z) => z));
  const cell = (v: {label: string; value: number}, win: boolean, d: number) => (
    <div style={{width: 400, textAlign: 'center', opacity: P(d, 0.3), transform: `translateY(${(1 - P(d, 0.4)) * 30}px)`}}>
      <Display size={190} color={win ? look.accent : look.ink}>{fmtNum(v.value * k, decimals)}{suffix}</Display>
      <Label size={30} style={{marginTop: 10}}>{v.label}</Label>
    </div>
  );
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {title && <Label size={28} color={look.accent} style={{marginBottom: 26}}>{title}</Label>}
        <div style={{display: 'flex', alignItems: 'center', gap: 20}}>
          {cell(a, a.value > b.value, 0)}
          <div style={{width: look.ruleW + 1, height: 220 * P(0.05, 0.4), background: look.rule}} />
          {cell(b, b.value > a.value, 0.12)}
        </div>
      </div>
    </Pos>
  );
};

/**
 * RecordBar — current value bar racing a record marker.
 * @param value current · @param record record value · @param max scale max (record × 1.15) · @param label · @param recordLabel ('RECORD')
 * @param broken if value ≥ record the bar turns accent and shows NEW RECORD · @example <RecordBar label="3PM in a game" value={14} record={14}/>
 */
export type RecordBarProps = Base & {value: number; record: number; max?: number; label?: string; recordLabel?: string; unit?: string; width?: number};
export const RecordBar: React.FC<RecordBarProps> = ({value, record, max, label, recordLabel = 'RECORD', unit = '', width = 900, at = 0, x, y = 760, scale, style}) => {
  const {look, P} = useClock(at);
  const M = max ?? Math.max(value, record) * 1.15;
  const k = P(0.2, 1.2);
  const cur = value * k;
  const broken = value >= record && k > 0.98;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        {label && <Label size={28} color={look.ink} style={{marginBottom: 18}}>{label}</Label>}
        <div style={{position: 'relative', height: 70, background: C.faint, borderRadius: look.radius}}>
          <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${(cur / M) * 100}%`, background: broken ? look.accent : look.ink,
            borderRadius: look.radius, transform: look.skew ? 'skewX(-12deg)' : undefined, transformOrigin: 'left'}} />
          <div style={{position: 'absolute', left: `${(record / M) * 100}%`, top: -22, bottom: -22, width: 4, background: look.accent, opacity: P(0, 0.3)}} />
          <div style={{position: 'absolute', left: `${(record / M) * 100}%`, top: 96, transform: 'translateX(-50%)', opacity: P(0, 0.3), whiteSpace: 'nowrap'}}>
            <Label size={22} color={look.accent}>{recordLabel} {fmtNum(record)}{unit}</Label>
          </div>
        </div>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginTop: 54}}>
          <Display size={120}>{fmtNum(cur)}{unit}</Display>
          <div style={{opacity: broken ? P(1.4, 0.25) : 0}}><Display size={56} color={look.accent}>NEW RECORD</Display></div>
        </div>
      </div>
    </Pos>
  );
};

/**
 * RankingTable — up to 8 rows that slide in; one row can be highlighted (and climbs from `fromRank`).
 * @param rows [{name, value, sub?}] in final order · @param highlight index of the featured row · @param title
 * @example <RankingTable title="MVP LADDER" rows={[{name:'Player A', value:'31.2'}, …]} highlight={2}/>
 */
export type RankingRow = {name: string; value: string | number; sub?: string};
export type RankingTableProps = Base & {rows: RankingRow[]; highlight?: number; title?: string; width?: number};
export const RankingTable: React.FC<RankingTableProps> = ({rows, highlight = -1, title, width = 900, at = 0, x, y = 470, scale, style}) => {
  const {look, P} = useClock(at);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        {title && <div style={{marginBottom: 20, opacity: P(0, 0.3)}}><Display size={64}>{title}</Display></div>}
        {rows.slice(0, 8).map((r, i) => {
          const p = P(0.12 + i * 0.08, 0.35);
          const hl = i === highlight;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: 92, marginBottom: 8, padding: '0 24px', opacity: p,
              transform: `translateX(${(1 - p) * -60}px)`, background: hl ? (look.id === 'fastbreak' ? look.accent : 'rgba(201,162,77,0.16)') : 'rgba(255,255,255,0.05)',
              borderLeft: `${Math.max(3, look.ruleW)}px solid ${hl ? look.accent : 'transparent'}`,
              borderBottom: look.id === 'global' ? `1px solid ${look.rule}` : undefined}}>
              <div style={{width: 80}}><Display size={52} color={hl ? (look.id === 'fastbreak' ? C.navy : look.accent) : look.muted} noSkew>{i + 1}</Display></div>
              <div style={{flex: 1, minWidth: 0}}>
                <div style={{fontFamily: look.body, fontWeight: 800, fontSize: 36, color: hl && look.id === 'fastbreak' ? C.navy : look.ink, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{r.name}</div>
                {r.sub && <Label size={20} color={hl && look.id === 'fastbreak' ? C.navy : undefined}>{r.sub}</Label>}
              </div>
              <Display size={52} color={hl ? (look.id === 'fastbreak' ? C.navy : look.accent) : look.ink} noSkew>{r.value}</Display>
            </div>
          );
        })}
      </div>
    </Pos>
  );
};

/**
 * TimelineEvolution — line chart / sparkline that draws left→right with point labels; last point emphasised.
 * @param points numbers · @param labels x labels (same length, optional) · @param title · @param unit · @param height (420)
 * @example <TimelineEvolution title="PPG BY SEASON" points={[12.1, 18.4, 24.9, 31.2]} labels={['22','23','24','25']}/>
 */
export type TimelineEvolutionProps = Base & {points: number[]; labels?: string[]; title?: string; unit?: string; width?: number; height?: number; min?: number; max?: number};
export const TimelineEvolution: React.FC<TimelineEvolutionProps> = ({points, labels, title, unit = '', width = 900, height = 420, min, max, at = 0, x, y = 560, scale, style}) => {
  const {look, P} = useClock(at);
  const lo = min ?? Math.min(...points) * 0.85, hi = max ?? Math.max(...points) * 1.08;
  const pad = 40;
  const px = (i: number) => pad + (i / Math.max(1, points.length - 1)) * (width - 2 * pad);
  const py = (v: number) => height - pad - ((v - lo) / Math.max(1e-6, hi - lo)) * (height - 2 * pad);
  const d = points.map((v, i) => `${i ? 'L' : 'M'} ${px(i)} ${py(v)}`).join(' ');
  const k = P(0.15, 1.3, (z) => z);
  const len = points.reduce((acc, v, i) => (i ? acc + Math.hypot(px(i) - px(i - 1), py(v) - py(points[i - 1])) : 0), 0);
  const last = points.length - 1;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        {title && <Label size={28} color={look.ink} style={{marginBottom: 14, opacity: P(0, 0.3)}}>{title}</Label>}
        <svg width={width} height={height + 50} style={{overflow: 'visible'}}>
          {[0, 0.5, 1].map((g) => <line key={g} x1={pad} x2={width - pad} y1={pad + g * (height - 2 * pad)} y2={pad + g * (height - 2 * pad)}
            stroke="rgba(255,255,255,0.18)" strokeWidth={1} strokeDasharray={look.id === 'global' ? '4 6' : undefined} />)}
          {look.id !== 'global' && <path d={`${d} L ${px(last)} ${height - pad} L ${px(0)} ${height - pad} Z`} fill={look.accent} opacity={0.12 * k} />}
          <path d={d} fill="none" stroke={look.accent} strokeWidth={look.id === 'global' ? 3 : 7} strokeLinejoin="round" strokeLinecap="round"
            strokeDasharray={len} strokeDashoffset={len * (1 - k)} />
          {points.map((v, i) => {
            const show = k >= i / Math.max(1, last) - 1e-3;
            return (
              <g key={i} opacity={show ? 1 : 0}>
                <circle cx={px(i)} cy={py(v)} r={i === last ? 14 : 7} fill={i === last ? look.accent : look.ink} />
                <text x={px(i)} y={py(v) - 26} textAnchor="middle" fill={i === last ? look.accent : look.ink} fontFamily={look.display} fontSize={i === last ? 50 : 32}>{fmtNum(v, v % 1 ? 1 : 0)}{unit}</text>
                {labels?.[i] && <text x={px(i)} y={height + 20} textAnchor="middle" fill={look.muted} fontFamily={look.body} fontWeight={700} fontSize={24}>{labels[i]}</text>}
              </g>
            );
          })}
        </svg>
      </div>
    </Pos>
  );
};

/**
 * PercentRing — ring that fills to a percentage with the number in the centre.
 * @param value 0–100 · @param label caption · @param size diameter px (420) · @example <PercentRing value={47.6} label="3PT %"/>
 */
export type PercentRingProps = Base & {value: number; label?: string; size?: number; decimals?: number};
export const PercentRing: React.FC<PercentRingProps> = ({value, label, size = 420, decimals = 1, at = 0, x, y = 600, scale, style}) => {
  const {look, P} = useClock(at);
  const k = easeCount(P(0.1, 1.1, (z) => z));
  const r = size / 2 - 24, c = 2 * Math.PI * r;
  const sw = look.id === 'global' ? 6 : look.id === 'fastbreak' ? 34 : 22;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{position: 'relative', width: size, height: size}}>
          <svg width={size} height={size} style={{transform: 'rotate(-90deg)'}}>
            <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={C.faint} strokeWidth={sw} />
            <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={look.accent} strokeWidth={sw} strokeLinecap={look.id === 'fastbreak' ? 'butt' : 'round'}
              strokeDasharray={c} strokeDashoffset={c * (1 - (value / 100) * k)} />
          </svg>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <Display size={size * 0.27}>{fmtNum(value * k, decimals)}%</Display>
          </div>
        </div>
        {label && <Label size={32} color={look.ink} style={{marginTop: 24, opacity: P(0.3, 0.3)}}>{label}</Label>}
      </div>
    </Pos>
  );
};

/**
 * StreakLights — N lights turning on one by one (win streak, made shots…); `lit` of `total`.
 * @param total lights · @param lit how many turn on · @param label · @param perLight seconds between lights (0.12)
 * @example <StreakLights total={10} lit={10} label="STRAIGHT WINS"/>
 */
export type StreakLightsProps = Base & {total: number; lit?: number; label?: string; perLight?: number; big?: string};
export const StreakLights: React.FC<StreakLightsProps> = ({total, lit, label, perLight = 0.12, big, at = 0, x, y = 700, scale, style}) => {
  const {look, P} = useClock(at);
  const n = lit ?? total;
  const cols = Math.min(total, 10);
  const sz = Math.min(80, Math.floor(860 / cols) - 12);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {big && <div style={{opacity: P(0, 0.3)}}><Display size={220} color={look.accent}>{big}</Display></div>}
        <div style={{display: 'flex', flexWrap: 'wrap', gap: 12, width: cols * (sz + 12), justifyContent: 'center', marginTop: 20}}>
          {Array.from({length: total}).map((_, i) => {
            const on = i < n ? P(0.2 + i * perLight, 0.15) : 0;
            return <div key={i} style={{width: sz, height: sz, borderRadius: look.id === 'fastbreak' ? 0 : sz / 2,
              transform: look.skew ? `skewX(${look.skew}deg)` : undefined,
              background: on > 0.5 ? look.accent : 'rgba(255,255,255,0.12)', border: `2px solid ${on > 0.5 ? look.accent : 'rgba(255,255,255,0.25)'}`,
              boxShadow: on > 0.5 && look.id !== 'global' ? `0 0 ${24 * on}px ${look.accent}` : undefined}} />;
          })}
        </div>
        {label && <Label size={32} color={look.ink} style={{marginTop: 28, opacity: P(0.3, 0.3)}}>{label}</Label>}
      </div>
    </Pos>
  );
};

/**
 * TriStat — three stats in a row (e.g. PTS / REB / AST) with staggered count-up.
 * @param stats [{value, label, suffix?}] ×3 · @example <TriStat stats={[{value:34,label:'PTS'},{value:12,label:'REB'},{value:9,label:'AST'}]}/>
 */
export type TriStatProps = Base & {stats: {value: number; label: string; suffix?: string; decimals?: number}[]; width?: number};
export const TriStat: React.FC<TriStatProps> = ({stats, width = 920, at = 0, x, y = 720, scale, style}) => {
  const {look, P} = useClock(at);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', width, justifyContent: 'space-between'}}>
        {stats.slice(0, 3).map((s, i) => {
          const k = easeCount(P(0.1 + i * 0.12, 0.9, (z) => z));
          return (
            <div key={i} style={{flex: 1, textAlign: 'center', opacity: P(i * 0.12, 0.25),
              borderLeft: i && look.id !== 'fastbreak' ? `${look.id === 'global' ? 1 : 2}px solid ${look.rule}` : undefined}}>
              <Display size={150} color={i === 0 ? look.accent : look.ink}>{fmtNum(s.value * k, s.decimals ?? 0)}{s.suffix ?? ''}</Display>
              <Label size={30} style={{marginTop: 8}}>{s.label}</Label>
            </div>
          );
        })}
      </div>
    </Pos>
  );
};

/**
 * PlayerStatLine — box-score line for one player: name strip + 4–6 stat cells.
 * @param name · @param team short code · @param stats [{k:'PTS', v:34}] · @example <PlayerStatLine name="PLAYER NAME" team="TEAM" stats={[{k:'PTS',v:34},{k:'REB',v:12}]}/>
 */
export type PlayerStatLineProps = Base & {name: string; team?: string; stats: {k: string; v: string | number}[]; width?: number};
export const PlayerStatLine: React.FC<PlayerStatLineProps> = ({name, team, stats, width = 940, at = 0, x, y = 1080, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.35);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width, opacity: p, transform: `translateY(${(1 - p) * 40}px)`}}>
        <Panel pad="18px 26px">
          <div style={{display: 'flex', alignItems: 'baseline', gap: 16, marginBottom: 12}}>
            <Display size={54} color={look.id === 'fastbreak' ? C.white : look.ink}>{name}</Display>
            {team && <Label size={24} color={look.accent}>{team}</Label>}
          </div>
          <div style={{display: 'flex'}}>
            {stats.slice(0, 6).map((s, i) => (
              <div key={i} style={{flex: 1, textAlign: 'center', opacity: P(0.15 + i * 0.06, 0.25),
                borderLeft: i ? `1px solid ${look.id === 'fastbreak' ? 'rgba(255,255,255,0.3)' : look.rule}` : undefined}}>
                <Display size={64} color={i === 0 ? look.accent : C.white} noSkew>{s.v}</Display>
                <Label size={20}>{s.k}</Label>
              </div>
            ))}
          </div>
        </Panel>
      </div>
    </Pos>
  );
};

/**
 * TeamStatCompare — mirrored bars for two teams over several categories (the leader per row gets the accent).
 * @param a / b team names · @param rows [{label, a, b, suffix?}] · @example <TeamStatCompare a="HOME" b="AWAY" rows={[{label:'REB', a:52, b:38}]}/>
 */
export type TeamStatCompareProps = Base & {a: string; b: string; rows: {label: string; a: number; b: number; suffix?: string}[]; width?: number};
export const TeamStatCompare: React.FC<TeamStatCompareProps> = ({a, b, rows, width = 920, at = 0, x, y = 560, scale, style}) => {
  const {look, P} = useClock(at);
  const half = width / 2 - 70;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{width}}>
        <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: 26, opacity: P(0, 0.3)}}>
          <Display size={60}>{a}</Display><Display size={60}>{b}</Display>
        </div>
        {rows.slice(0, 6).map((r, i) => {
          const k = P(0.15 + i * 0.1, 0.7);
          const m = Math.max(r.a, r.b, 1e-6);
          const bar = (v: number, win: boolean, right: boolean) => (
            <div style={{width: half, display: 'flex', justifyContent: right ? 'flex-start' : 'flex-end', alignItems: 'center', gap: 12}}>
              {!right && <Display size={44} color={win ? look.accent : look.ink} noSkew>{fmtNum(v * k, v % 1 ? 1 : 0)}{r.suffix ?? ''}</Display>}
              <div style={{width: (v / m) * (half - 120) * k, height: look.id === 'global' ? 10 : 30, background: win ? look.accent : 'rgba(255,255,255,0.45)'}} />
              {right && <Display size={44} color={win ? look.accent : look.ink} noSkew>{fmtNum(v * k, v % 1 ? 1 : 0)}{r.suffix ?? ''}</Display>}
            </div>
          );
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: 90, opacity: P(0.1 + i * 0.1, 0.25)}}>
              {bar(r.a, r.a > r.b, false)}
              <div style={{width: 140, textAlign: 'center'}}><Label size={22} color={look.ink}>{r.label}</Label></div>
              {bar(r.b, r.b > r.a, true)}
            </div>
          );
        })}
      </div>
    </Pos>
  );
};
