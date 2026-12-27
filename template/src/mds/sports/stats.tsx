// MDS v1 · sports — stats: PlayerCompare, StatBars, Standings (StatTable), PercentRing, PercentBar, RecordBadge, PerformanceRadar.
import React from 'react';
import {DUR, FONT} from '../core/tokens';
import {clamp01, drawOn, ramp, stagger} from '../core/motion';
import {Card, enterStyle, Footer, Lbl, Name, Num, SportsBase, Team, TeamMark, useSports} from './kit';
import {formatPercent, formatStat} from './format';

const cnt = (t: number, from: number, dur: number, v: number) => v * ramp(t, from, dur);

// ------------------------------------------------------------------ PlayerCompare
export type CompareRow = {label: string; a: number; b: number; decimals?: number; /** lower is better (turnovers, fouls) */ lowerIsBetter?: boolean};
export type PlayerCompareProps = SportsBase & {
  a: {name: string; meta?: string; number?: number | string};
  b: {name: string; meta?: string; number?: number | string};
  rows: CompareRow[];
  title?: string;
};

/** Two players, mirrored bars from the centre. The leader of each row is gold; the other is neutral white (never red/green). */
export const PlayerCompare: React.FC<PlayerCompareProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 860, DUR.std);
  const {a, b, rows, title} = p;
  const half = (width - 72 * u) / 2;
  const head = (pl: PlayerCompareProps['a'], right: boolean) => (
    <div style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: right ? 'flex-end' : 'flex-start', gap: 8 * u, opacity: ramp(t, 4, DUR.std), transform: `translateX(${(1 - ramp(t, 4, DUR.std)) * (right ? 30 : -30) * u}px)`}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 12 * u, flexDirection: right ? 'row-reverse' : 'row'}}>
        {pl.number !== undefined && <Num size={40 * u} color={pal.accent}>{pl.number}</Num>}
        <Name size={46 * u} color={pal.text}>{pl.name}</Name>
      </div>
      {pl.meta && <Lbl size={25 * u} color={pal.textSoft} weight={600}>{pl.meta}</Lbl>}
    </div>
  );
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        {title && <div style={{textAlign: 'center', marginBottom: 20 * u}}><Lbl size={30 * u} color={pal.accent}>{title}</Lbl></div>}
        <div style={{display: 'flex', marginBottom: 26 * u}}>{head(a, false)}{head(b, true)}</div>
        {rows.map((r, i) => {
          const st = 12 + stagger(i, rows.length, 4, 14);
          const k = ramp(t, st, DUR.slow);
          const max = Math.max(Math.abs(r.a), Math.abs(r.b), 1e-9);
          const aLead = r.a === r.b ? null : (r.a > r.b) !== !!r.lowerIsBetter;
          const colA = aLead === true ? pal.accent : 'rgba(255,255,255,0.55)';
          const colB = aLead === false ? pal.accent : 'rgba(255,255,255,0.55)';
          const d = r.decimals ?? 0;
          const barW = (v: number) => (Math.abs(v) / max) * (half - 110 * u) * k;
          return (
            <div key={i} style={{marginTop: i ? 20 * u : 0, opacity: ramp(t, st, DUR.quick)}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 8 * u}}>
                <Num size={52 * u} color={aLead === true ? pal.accent : pal.text}>{formatStat(cnt(t, st, DUR.slow, r.a), d)}</Num>
                <Lbl size={28 * u} color={pal.textSoft}>{r.label}</Lbl>
                <Num size={52 * u} color={aLead === false ? pal.accent : pal.text}>{formatStat(cnt(t, st, DUR.slow, r.b), d)}</Num>
              </div>
              <div style={{display: 'flex', height: 12 * u, gap: 8 * u}}>
                <div style={{flex: 1, display: 'flex', justifyContent: 'flex-end', background: 'rgba(255,255,255,0.06)', borderRadius: 6 * u}}>
                  <div style={{width: barW(r.a) + 110 * u * k, background: colA, borderRadius: 6 * u}} />
                </div>
                <div style={{flex: 1, display: 'flex', background: 'rgba(255,255,255,0.06)', borderRadius: 6 * u}}>
                  <div style={{width: barW(r.b) + 110 * u * k, background: colB, borderRadius: 6 * u}} />
                </div>
              </div>
            </div>
          );
        })}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ StatBars
export type StatBarsProps = SportsBase & {
  rows: {label: string; value: number}[];
  title?: string;
  unit?: string;
  decimals?: number;
  /** index of the highlighted row (accent); others neutral */
  highlight?: number;
  /** scale max (defaults to the largest value) */
  max?: number;
};

/** Horizontal bar chart, rows stagger in, bars grow from zero, values count up; one highlighted row. */
export const StatBars: React.FC<StatBarsProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {rows, title, unit = '', decimals = 0, highlight} = p;
  const max = p.max ?? Math.max(...rows.map((r) => r.value), 1e-9);
  const labelW = 230 * u, valW = 130 * u;
  const barMax = width - 72 * u - labelW - valW - 24 * u;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        {title && <div style={{marginBottom: 24 * u}}><Name size={46 * u} color={pal.text}>{title}</Name></div>}
        {rows.map((r, i) => {
          const st = 8 + stagger(i, rows.length, 3, 14);
          const k = ramp(t, st, DUR.slow);
          const hl = i === highlight;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: 64 * u, opacity: ramp(t, st, DUR.quick)}}>
              <div style={{width: labelW, flex: 'none'}}><Lbl size={26 * u} color={hl ? pal.text : pal.textSoft} track="0.06em">{r.label}</Lbl></div>
              <div style={{width: barMax, height: 30 * u, display: 'flex', alignItems: 'center'}}>
                <div style={{width: Math.max(4 * u, (r.value / max) * barMax * k), height: '100%', background: hl ? pal.accent : 'rgba(255,255,255,0.32)', borderRadius: 4 * u}} />
              </div>
              <div style={{width: valW, flex: 'none', textAlign: 'right'}}><Num size={44 * u} color={hl ? pal.accent : pal.text}>{formatStat(cnt(t, st, DUR.slow, r.value), decimals)}{unit}</Num></div>
            </div>
          );
        })}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ Standings / StatTable
export type TableColumn = {key: string; label: string; width?: number; decimals?: number; align?: 'left' | 'right' | 'center'};
export type StandingsRow = {team: Team; [key: string]: number | string | Team};
export type StandingsProps = SportsBase & {
  title?: string;
  /** rows: `team` plus one value per column key */
  rows: StandingsRow[];
  columns?: TableColumn[];
  /** row index to highlight */
  highlight?: number;
  /** show rank numbers (1-based) */
  rank?: boolean;
};

/** Standings / stat table: header, rows stagger in from the left, one highlighted row (accent tint + gold rank). */
export const Standings: React.FC<StandingsProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {title, rows, highlight, rank = true} = p;
  const columns = p.columns ?? [{key: 'w', label: 'W'}, {key: 'l', label: 'L'}];
  const rowH = 70 * u;
  const colW = (c: TableColumn) => (c.width ?? 96) * u;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width} pad={30}>
        {title && <div style={{marginBottom: 18 * u, paddingLeft: 8 * u}}><Name size={44 * u} color={pal.text}>{title}</Name></div>}
        <div style={{display: 'flex', alignItems: 'center', height: 40 * u, padding: `0 ${12 * u}px`, borderBottom: `1px solid ${pal.line}`}}>
          <div style={{flex: 1}}><Lbl size={25 * u} color={pal.textSoft}>{rank ? '#  ' : ''}TEAM</Lbl></div>
          {columns.map((c) => <div key={c.key} style={{width: colW(c), textAlign: c.align ?? 'right'}}><Lbl size={25 * u} color={pal.textSoft}>{c.label}</Lbl></div>)}
        </div>
        {rows.map((r, i) => {
          const k = ramp(t, 8 + stagger(i, rows.length, 2, 14), DUR.std);
          const hl = i === highlight;
          const hk = hl ? ramp(t, 24, DUR.std) : 0;
          return (
            <div key={i} style={{position: 'relative', display: 'flex', alignItems: 'center', height: rowH, padding: `0 ${12 * u}px`, borderBottom: i < rows.length - 1 ? `1px solid ${pal.line}` : 'none', opacity: k, transform: `translateX(${(1 - k) * -36 * u}px)`}}>
              {hl && <div style={{position: 'absolute', inset: 0, background: pal.accent, opacity: 0.14 * hk, borderRadius: 8 * u}} />}
              {hl && <div style={{position: 'absolute', inset: 0, borderRadius: 8 * u, border: `${1.5 * u}px solid ${pal.accent}`, opacity: 0.7 * hk}} />}
              <div style={{flex: 1, display: 'flex', alignItems: 'center', gap: 18 * u, minWidth: 0, position: 'relative'}}>
                {rank && <Num size={34 * u} color={hl ? pal.accent : pal.textSoft} style={{width: 42 * u}}>{i + 1}</Num>}
                <TeamMark team={r.team} size={42 * u} pal={pal} />
                <Name size={34 * u} color={pal.text} weight={hl ? 800 : 700} style={{whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{r.team.name}</Name>
              </div>
              {columns.map((c) => {
                const v = r[c.key];
                if (typeof v === 'object') return null;
                return <div key={c.key} style={{width: colW(c), textAlign: c.align ?? 'right', position: 'relative'}}><Num size={36 * u} color={hl ? pal.text : pal.textSoft}>{typeof v === 'number' ? formatStat(v, c.decimals ?? 0) : v}</Num></div>;
              })}
            </div>
          );
        })}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};
/** alias: same component for any ranked stat table */
export const StatTable = Standings;

// ------------------------------------------------------------------ PercentRing
export type PercentProps = SportsBase & {
  /** 0..100 */
  value: number;
  label?: string;
  decimals?: number;
  /** optional reference (league average…) shown as a tick — only when given and real */
  reference?: {value: number; label: string};
  /** made / attempts line under the number, e.g. "38/80" */
  detail?: string;
};

/** Ring fills to a percentage, number counts up in the centre. */
export const PercentRing: React.FC<PercentProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 360, DUR.std);
  const {value, label, decimals = 1, reference, detail} = p;
  const k = ramp(t, 6, DUR.dramatic, 'enter');
  const R = 150, SW = 20, circ = 2 * Math.PI * R;
  const refA = reference ? (reference.value / 100) * Math.PI * 2 - Math.PI / 2 : 0;
  return (
    <div style={{width, display: 'flex', flexDirection: 'column', alignItems: 'center', ...enterStyle(L, u, 30), ...p.style}}>
      <div style={{position: 'relative', width, height: width}}>
        <svg viewBox="-180 -180 360 360" width={width} height={width}>
          <circle r={R} fill="none" stroke="rgba(255,255,255,0.10)" strokeWidth={SW} />
          <circle r={R} fill="none" stroke={pal.accent} strokeWidth={SW} strokeLinecap="round" transform="rotate(-90)" style={{strokeDasharray: `${circ * clamp01(value / 100) * k} ${circ}`}} />
          {reference && <line x1={Math.cos(refA) * (R - 22)} y1={Math.sin(refA) * (R - 22)} x2={Math.cos(refA) * (R + 22)} y2={Math.sin(refA) * (R + 22)} stroke={pal.text} strokeWidth={5} opacity={ramp(t, 20, DUR.std)} />}
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <Num size={96 * u} color={pal.text}>{formatPercent(value * k, decimals)}</Num>
          {detail && <Lbl size={28 * u} color={pal.textSoft} style={{marginTop: 8 * u}}>{detail}</Lbl>}
        </div>
      </div>
      {label && <div style={{marginTop: 14 * u}}><Lbl size={28 * u} color={pal.text}>{label}</Lbl></div>}
      {reference && <div style={{marginTop: 8 * u, opacity: ramp(t, 20, DUR.std)}}><Lbl size={25 * u} color={pal.textSoft} weight={600}>{`| ${reference.label} ${formatPercent(reference.value, decimals)}`}</Lbl></div>}
      <Footer u={u} pal={pal} source={p.source} sample={p.sample} style={{width}} />
    </div>
  );
};

/** Horizontal percentage bar with label, value and optional reference tick. */
export const PercentBar: React.FC<PercentProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {value, label, decimals = 1, reference, detail} = p;
  const k = ramp(t, 6, DUR.dramatic, 'enter');
  return (
    <div style={{width, ...enterStyle(L, u, 30), ...p.style}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 12 * u}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 14 * u}}>
          {label && <Lbl size={28 * u} color={pal.text}>{label}</Lbl>}
          {detail && <Lbl size={28 * u} color={pal.textSoft} weight={600}>{detail}</Lbl>}
        </div>
        <Num size={64 * u} color={pal.accent}>{formatPercent(value * k, decimals)}</Num>
      </div>
      <div style={{position: 'relative', height: 22 * u, background: 'rgba(255,255,255,0.10)', borderRadius: 11 * u}}>
        <div style={{width: `${clamp01(value / 100) * k * 100}%`, height: '100%', background: pal.accent, borderRadius: 11 * u}} />
        {reference && (
          <div style={{position: 'absolute', left: `${reference.value}%`, top: -10 * u, bottom: -10 * u, width: 4 * u, marginLeft: -2 * u, background: pal.text, opacity: ramp(t, 20, DUR.std)}} />
        )}
      </div>
      {reference && <div style={{marginTop: 14 * u, marginLeft: `calc(${reference.value}% - ${10 * u}px)`, opacity: ramp(t, 20, DUR.std)}}><Lbl size={25 * u} color={pal.textSoft} weight={600}>{`${reference.label} ${formatPercent(reference.value, decimals)}`}</Lbl></div>}
      <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
    </div>
  );
};

// ------------------------------------------------------------------ RecordBadge
export type RecordBadgeProps = SportsBase & {
  value: number | string;
  /** what the record is: "3-POINTERS IN A GAME" */
  label: string;
  /** scope: "CLUB RECORD", "LEAGUE RECORD" */
  scope?: string;
  /** previous record line, only when known: "Previous: 11 (2019)" */
  previous?: string;
};

/** Seal: double ring draws on, the number lands with a controlled settle, scope + label below. */
export const RecordBadge: React.FC<RecordBadgeProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 560, DUR.std);
  const {value, label, scope = 'RECORD', previous} = p;
  const ring = ramp(t, 0, DUR.slow + 6, 'calm');
  const land = ramp(t, 12, DUR.std, 'settle');
  const R1 = 200, R2 = 184, c1 = 2 * Math.PI * R1, c2 = 2 * Math.PI * R2;
  const S = 440 * u;
  const ticks = 60;
  return (
    <div style={{width, display: 'flex', flexDirection: 'column', alignItems: 'center', ...enterStyle(L, u, 24), ...p.style}}>
      <div style={{position: 'relative', width: S, height: S}}>
        <svg viewBox="-220 -220 440 440" width={S} height={S}>
          <circle r={R2} fill={pal.surface} opacity={ring} />
          <circle r={R1} fill="none" stroke={pal.accent} strokeWidth={5} transform="rotate(-90)" style={drawOn(ring, c1)} />
          <circle r={R2} fill="none" stroke={pal.accentDeep} strokeWidth={2} transform="rotate(90)" style={drawOn(ring, c2)} />
          {Array.from({length: ticks}, (_, i) => {
            const a = (i / ticks) * Math.PI * 2;
            const on = ramp(t, 10 + (i / ticks) * 12, DUR.micro);
            return <line key={i} x1={Math.cos(a) * 166} y1={Math.sin(a) * 166} x2={Math.cos(a) * (i % 5 ? 160 : 154)} y2={Math.sin(a) * (i % 5 ? 160 : 154)} stroke={pal.accent} strokeWidth={2} opacity={on * 0.6} />;
          })}
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
          <Lbl size={30 * u} color={pal.accent} style={{opacity: ramp(t, 16, DUR.std)}}>{scope}</Lbl>
          <Num size={170 * u} color={pal.text} weight={800} style={{transform: `scale(${0.6 + 0.4 * land})`, opacity: clamp01(land * 2), margin: `${4 * u}px 0`}}>{value}</Num>
        </div>
      </div>
      <div style={{marginTop: 24 * u, textAlign: 'center', opacity: ramp(t, 20, DUR.std), transform: `translateY(${(1 - ramp(t, 20, DUR.std)) * 16 * u}px)`}}>
        <Name size={44 * u} color={pal.text}>{label}</Name>
        {previous && <div style={{marginTop: 10 * u, fontFamily: FONT.body, fontWeight: 500, fontSize: 29 * u, color: pal.textSoft}}>{previous}</div>}
      </div>
      <Footer u={u} pal={pal} source={p.source} sample={p.sample} style={{width}} />
    </div>
  );
};

// ------------------------------------------------------------------ PerformanceRadar
export type RadarAxis = {label: string; value: number; /** axis max (default 100) */ max?: number; display?: string};
export type PerformanceRadarProps = SportsBase & {
  axes: RadarAxis[];
  /** optional comparison profile (league average, other player) — same axes order */
  compare?: {label: string; values: number[]};
  name?: string;
};

/** 5–6 axis radar: grid rings, polygon grows from the centre, axis values; optional dashed comparison. */
export const PerformanceRadar: React.FC<PerformanceRadarProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {axes, compare, name} = p;
  const n = axes.length;
  const S = 560 * u, R = 200;
  const k = ramp(t, 8, DUR.slow + 8, 'enter');
  const ck = ramp(t, 20, DUR.slow, 'enter');
  const pt = (i: number, r: number): [number, number] => {
    const a = (i / n) * Math.PI * 2 - Math.PI / 2;
    return [Math.cos(a) * r, Math.sin(a) * r];
  };
  const poly = (vals: number[], kk: number) => vals.map((v, i) => pt(i, R * clamp01(v / (axes[i].max ?? 100)) * kk).join(',')).join(' ');
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        {name && <div style={{marginBottom: 6 * u}}><Name size={46 * u} color={pal.text}>{name}</Name></div>}
        <div style={{display: 'flex', gap: 24 * u, marginBottom: 4 * u}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10 * u}}><div style={{width: 26 * u, height: 6 * u, borderRadius: 3 * u, background: pal.accent}} /><Lbl size={25 * u} color={pal.textSoft}>{name ?? 'PLAYER'}</Lbl></div>
          {compare && <div style={{display: 'flex', alignItems: 'center', gap: 10 * u, opacity: ck}}><div style={{width: 26 * u, height: 0, borderTop: `${4 * u}px dashed ${pal.text}`}} /><Lbl size={25 * u} color={pal.textSoft}>{compare.label}</Lbl></div>}
        </div>
        <div style={{display: 'flex', justifyContent: 'center'}}>
          <svg viewBox="-300 -275 600 560" width={S * 1.05} height={S * 0.98} style={{overflow: 'visible'}}>
            {[0.25, 0.5, 0.75, 1].map((f) => (
              <polygon key={f} points={axes.map((_, i) => pt(i, R * f).join(',')).join(' ')} fill="none" stroke={pal.line} strokeWidth={1.5} />
            ))}
            {axes.map((_, i) => { const e = pt(i, R); return <line key={i} x1={0} y1={0} x2={e[0]} y2={e[1]} stroke={pal.line} strokeWidth={1.5} />; })}
            {compare && <polygon points={poly(compare.values, ck)} fill="none" stroke={pal.text} strokeWidth={2.5} strokeDasharray="8 7" opacity={0.7 * ck} />}
            <polygon points={poly(axes.map((a) => a.value), k)} fill={pal.accent} fillOpacity={0.22} stroke={pal.accent} strokeWidth={4} strokeLinejoin="round" />
            {axes.map((a, i) => {
              const v = pt(i, R * clamp01(a.value / (a.max ?? 100)) * k);
              return <circle key={i} cx={v[0]} cy={v[1]} r={6} fill={pal.accent} stroke={pal.surface} strokeWidth={2} />;
            })}
            {axes.map((a, i) => {
              const e = pt(i, R + 44);
              const anchor = Math.abs(e[0]) < 10 ? 'middle' : e[0] > 0 ? 'start' : 'end';
              const lk = ramp(t, 12 + stagger(i, n, 2), DUR.std);
              return (
                <g key={i} opacity={lk}>
                  <text x={e[0]} y={e[1] - 4} textAnchor={anchor} fill={pal.textSoft} fontFamily={FONT.sub} fontWeight={700} fontSize={24} letterSpacing="0.08em">{a.label.toUpperCase()}</text>
                  <text x={e[0]} y={e[1] + 32} textAnchor={anchor} fill={pal.text} fontFamily={FONT.display} fontWeight={700} fontSize={36} style={{fontVariantNumeric: 'tabular-nums'}}>{a.display ?? Math.round(a.value * k)}</text>
                </g>
              );
            })}
          </svg>
        </div>
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

