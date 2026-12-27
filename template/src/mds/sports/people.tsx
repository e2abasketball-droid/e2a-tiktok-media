// MDS v1 · sports — identity cards: TeamIntro, PlayerCard, CompetitionCompare, Timeline.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {DUR, FONT, SAFE_16x9, SAFE_9x16} from '../core/tokens';
import {clamp01, ramp, stagger} from '../core/motion';
import {Card, enterStyle, Footer, markText, Lbl, Name, Num, SampleTag, SportsBase, Team, textOn, useSports} from './kit';
import {formatStat} from './format';

// ------------------------------------------------------------------ TeamIntro (full frame)
export type TeamIntroProps = Omit<SportsBase, 'width'> & {
  team: Team;
  /** "BARCELONA · LIGA ENDESA" */
  subtitle?: string;
  /** one honest line under the name: "Founded 1926" — only real */
  line?: string;
};

/** Full-frame team intro: diagonal team-colour wipe, crest (authorised image) or monogram, name reveal, subtitle. */
export const TeamIntro: React.FC<TeamIntroProps> = (p) => {
  const {pal, L, t, W, H, portrait} = useSports({...p, width: 100}, 100, DUR.slow);
  const {team, subtitle, line} = p;
  const u = W / 1080 * (portrait ? 1 : 0.9);
  const col = team.color ?? pal.accentDeep;
  const ink = textOn(col);
  const wipe = ramp(t, 0, DUR.slow + 4, 'enter');
  const crestK = ramp(t, 10, DUR.slow, 'settle');
  const nameK = ramp(t, 16, DUR.slow, 'enter');
  const subK = ramp(t, 26, DUR.std, 'enter');
  const safe = portrait ? SAFE_9x16 : SAFE_16x9;
  const skew = 18; // % diagonal
  const edge = -skew + wipe * (100 + 2 * skew);
  const crest = 300 * u;
  return (
    <AbsoluteFill style={{opacity: 1 - L.outK, ...p.style}}>
      <AbsoluteFill style={{background: col, clipPath: `polygon(0 0, ${edge + skew}% 0, ${edge - skew}% 100%, 0 100%)`}}>
      </AbsoluteFill>
      <div style={{position: 'absolute', left: safe.left + 24 * u, right: safe.right + 24 * u, top: safe.top, bottom: safe.bottom, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'flex-start', gap: 34 * u}}>
        <div style={{width: crest, height: crest, borderRadius: '50%', background: team.crest ? 'transparent' : pal.bg, border: team.crest ? 'none' : `${4 * u}px solid ${ink === pal.text ? 'rgba(255,255,255,0.35)' : 'rgba(11,28,61,0.35)'}`,
          display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.5 + 0.5 * crestK})`, opacity: clamp01(crestK * 2), transformOrigin: 'left center'}}>
          {team.crest ? <Img src={staticFile(team.crest)} style={{width: '100%', height: '100%', objectFit: 'contain'}} /> : <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: crest * 0.4, color: pal.accent, letterSpacing: '0.02em'}}>{markText(team)}</span>}
        </div>
        <div style={{clipPath: `inset(0 0 ${(1 - nameK) * 100}% 0)`}}>
          <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 132 * u, lineHeight: 0.92, color: ink, textTransform: 'uppercase', letterSpacing: '-0.005em', transform: `translateY(${(1 - nameK) * 60 * u}px)`}}>{team.name}</div>
        </div>
        {subtitle && <div style={{opacity: subK, transform: `translateY(${(1 - subK) * 20 * u}px)`}}><Lbl size={34 * u} color={ink}>{subtitle}</Lbl></div>}
        {line && <div style={{opacity: ramp(t, 32, DUR.std), fontFamily: FONT.body, fontWeight: 500, fontSize: 30 * u, color: ink}}>{line}</div>}
        {(p.source || p.sample) && <div style={{opacity: subK, width: '100%'}}><Footer u={u} pal={{...pal, textSoft: ink}} source={p.source} sample={p.sample} /></div>}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ PlayerCard
export type PlayerCardProps = SportsBase & {
  name: string;
  number?: number | string;
  position?: string;
  team?: Team;
  /** authorised photo (staticFile path). Without it a neutral photo slot is drawn. Never auto-zoomed. */
  photo?: string;
  stats: {label: string; value: number; decimals?: number}[];
  /** e.g. "2025–26 · LIGA ENDESA" */
  context?: string;
};

const Silhouette: React.FC<{color: string}> = ({color}) => (
  <svg viewBox="0 0 100 130" width="100%" height="100%" preserveAspectRatio="xMidYMax meet">
    <circle cx={50} cy={44} r={19} fill={color} />
    <path d="M 12 130 C 12 92 28 74 50 74 C 72 74 88 92 88 130 Z" fill={color} />
  </svg>
);

/** Player card: photo slot revealed by a vertical mask (no zoom), number, name, position, 3–4 stats counting up. */
export const PlayerCard: React.FC<PlayerCardProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {name, number, position, team, photo, stats, context} = p;
  const photoK = ramp(t, 4, DUR.slow, 'enter');
  const pw = 300 * u, ph = 390 * u;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        <div style={{display: 'flex', gap: 32 * u}}>
          <div style={{width: pw, height: ph, flex: 'none', borderRadius: 10 * u, overflow: 'hidden', background: team?.color ?? pal.bg, position: 'relative', clipPath: `inset(${(1 - photoK) * 100}% 0 0 0)`}}>
            {photo ? <Img src={staticFile(photo)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : (
              <>
                <div style={{position: 'absolute', inset: `${40 * u}px ${20 * u}px 0`}}><Silhouette color="rgba(255,255,255,0.16)" /></div>
                <div style={{position: 'absolute', left: 0, right: 0, top: 18 * u, textAlign: 'center'}}><Lbl size={20 * u} color="rgba(255,255,255,0.55)">PHOTO SLOT</Lbl></div>
              </>
            )}
          </div>
          <div style={{flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'flex-end', minWidth: 0}}>
            {number !== undefined && <Num size={120 * u} color={pal.accent} weight={800} style={{opacity: ramp(t, 8, DUR.std)}}>{number}</Num>}
            <div style={{marginTop: 10 * u, opacity: ramp(t, 10, DUR.std), transform: `translateY(${(1 - ramp(t, 10, DUR.std)) * 20 * u}px)`}}>
              <Name size={64 * u} color={pal.text} style={{display: 'block', lineHeight: 0.95}}>{name}</Name>
            </div>
            <div style={{marginTop: 14 * u, display: 'flex', flexDirection: 'column', gap: 8 * u, opacity: ramp(t, 14, DUR.std)}}>
              {position && <Lbl size={28 * u} color={pal.text}>{position}</Lbl>}
              {team && <Lbl size={25 * u} color={pal.textSoft} weight={600}>{team.name}</Lbl>}
            </div>
          </div>
        </div>
        {context && <div style={{marginTop: 26 * u, opacity: ramp(t, 16, DUR.std)}}><Lbl size={25 * u} color={pal.textSoft} weight={600}>{context}</Lbl></div>}
        <div style={{display: 'flex', marginTop: 14 * u, borderTop: `1px solid ${pal.line}`}}>
          {stats.map((s, i) => {
            const st = 16 + stagger(i, stats.length, 4);
            const k = ramp(t, st, DUR.slow);
            return (
              <div key={i} style={{flex: 1, padding: `${20 * u}px 0 0`, borderLeft: i ? `1px solid ${pal.line}` : 'none', textAlign: 'center', opacity: ramp(t, st, DUR.quick)}}>
                <Num size={64 * u} color={pal.text}>{formatStat(k >= 1 ? s.value : s.value * k, s.decimals ?? 1)}</Num>
                <div style={{marginTop: 8 * u}}><Lbl size={25 * u} color={pal.textSoft}>{s.label}</Lbl></div>
              </div>
            );
          })}
        </div>
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ CompetitionCompare
export type RuleRow = {label: string; a: string; b: string; aSub?: string; bSub?: string; /** value not verified: shows SAMPLE on the row */ sample?: boolean};
export type CompetitionCompareProps = SportsBase & {
  a: string;
  b: string;
  rows: RuleRow[];
  title?: string;
};

/** Two competitions side by side (text labels only, no league logos). Differences get a gold label; equal rows say SAME. */
export const CompetitionCompare: React.FC<CompetitionCompareProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 860, DUR.std);
  const {a, b, rows, title} = p;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        {title && <div style={{textAlign: 'center', marginBottom: 18 * u}}><Name size={44 * u} color={pal.text}>{title}</Name></div>}
        <div style={{display: 'flex', justifyContent: 'space-between', padding: `0 ${8 * u}px ${16 * u}px`, borderBottom: `${2 * u}px solid ${pal.accent}`}}>
          <Name size={52 * u} color={pal.text} weight={800}>{a}</Name>
          <Name size={52 * u} color={pal.text} weight={800}>{b}</Name>
        </div>
        {rows.map((r, i) => {
          const st = 8 + stagger(i, rows.length, 4, 15);
          const k = ramp(t, st, DUR.std);
          const same = r.a === r.b;
          const val = (v: string, sub: string | undefined, right: boolean) => (
            <div style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: right ? 'flex-end' : 'flex-start', gap: 4 * u}}>
              <Num size={54 * u} color={same ? pal.textSoft : pal.text}>{v}</Num>
              {sub && <span style={{fontFamily: FONT.body, fontWeight: 500, fontSize: 24 * u, color: pal.textSoft}}>{sub}</span>}
            </div>
          );
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', padding: `${18 * u}px ${8 * u}px`, borderBottom: i < rows.length - 1 ? `1px solid ${pal.line}` : 'none', opacity: k, transform: `translateY(${(1 - k) * 16 * u}px)`}}>
              {val(r.a, r.aSub, false)}
              <div style={{width: 260 * u, flex: 'none', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 * u, textAlign: 'center'}}>
                <Lbl size={26 * u} color={same ? pal.textSoft : pal.accent} track="0.08em">{r.label}</Lbl>
                {same && <Lbl size={20 * u} color={pal.textSoft} weight={600}>SAME</Lbl>}
                {r.sample && <SampleTag u={u * 0.85} pal={pal} />}
              </div>
              {val(r.b, r.bSub, true)}
            </div>
          );
        })}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ Timeline
export type Milestone = {date: string; title: string; text?: string};
export type TimelineProps = SportsBase & {
  items: Milestone[];
  title?: string;
  highlight?: number;
  /** auto: vertical in 9:16, horizontal in 16:9 */
  orientation?: 'auto' | 'vertical' | 'horizontal';
  /** frames for the line to reach the last milestone */
  drawDur?: number;
};

/** Milestones: the line draws, each dot lands when the line reaches it, its text follows. One highlighted milestone. */
export const Timeline: React.FC<TimelineProps> = (p) => {
  const {pal, width, u, L, t, portrait} = useSports(p, 820, DUR.std);
  const {items, title, highlight, drawDur = 40} = p;
  const vertical = p.orientation === 'vertical' || (p.orientation !== 'horizontal' && portrait);
  const n = items.length;
  const lk = ramp(t, 6, drawDur, 'move');
  const reach = (i: number) => (n > 1 ? i / (n - 1) : 0);
  // each milestone lands as the line reaches it (move ease is symmetric, so frame timing is close enough)
  const itemK = (i: number) => ramp(t, 4 + reach(i) * drawDur, DUR.std, 'enter');
  if (vertical) {
    const gapY = 150 * u;
    const H = gapY * (n - 1);
    return (
      <div style={{width, ...enterStyle(L, u, 24), ...p.style}}>
        {title && <div style={{marginBottom: 36 * u}}><Name size={52 * u} color={pal.text}>{title}</Name></div>}
        <div style={{position: 'relative', height: H + 90 * u}}>
          <div style={{position: 'absolute', left: 18 * u, top: 14 * u, width: 3 * u, height: H, background: pal.line}} />
          <div style={{position: 'absolute', left: 18 * u, top: 14 * u, width: 3 * u, height: H * lk, background: pal.accent}} />
          {items.map((m, i) => {
            const k = itemK(i);
            const hl = i === highlight;
            return (
              <div key={i} style={{position: 'absolute', left: 0, top: i * gapY, display: 'flex', gap: 34 * u, alignItems: 'flex-start'}}>
                <div style={{width: 39 * u, height: 39 * u, flex: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <div style={{width: (hl ? 30 : 22) * u, height: (hl ? 30 : 22) * u, borderRadius: '50%', background: hl ? pal.accent : pal.bg, border: `${4 * u}px solid ${pal.accent}`, transform: `scale(${k})`, boxSizing: 'border-box'}} />
                </div>
                <div style={{opacity: k, transform: `translateX(${(1 - k) * 24 * u}px)`}}>
                  <Num size={40 * u} color={hl ? pal.accent : pal.textSoft}>{m.date}</Num>
                  <div style={{marginTop: 6 * u}}><Name size={42 * u} color={pal.text}>{m.title}</Name></div>
                  {m.text && <div style={{marginTop: 6 * u, fontFamily: FONT.body, fontWeight: 500, fontSize: 29 * u, color: pal.textSoft, maxWidth: width - 100 * u}}>{m.text}</div>}
                </div>
              </div>
            );
          })}
        </div>
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </div>
    );
  }
  const colW = width / n;
  return (
    <div style={{width, ...enterStyle(L, u, 24), ...p.style}}>
      {title && <div style={{marginBottom: 40 * u}}><Name size={52 * u} color={pal.text}>{title}</Name></div>}
      <div style={{position: 'relative', height: 260 * u}}>
        <div style={{position: 'absolute', left: colW / 2, top: 18 * u, height: 3 * u, width: colW * (n - 1), background: pal.line}} />
        <div style={{position: 'absolute', left: colW / 2, top: 18 * u, height: 3 * u, width: colW * (n - 1) * lk, background: pal.accent}} />
        {items.map((m, i) => {
          const k = itemK(i);
          const hl = i === highlight;
          return (
            <div key={i} style={{position: 'absolute', left: i * colW, top: 0, width: colW, display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center'}}>
              <div style={{height: 39 * u, display: 'flex', alignItems: 'center'}}>
                <div style={{width: (hl ? 30 : 22) * u, height: (hl ? 30 : 22) * u, borderRadius: '50%', background: hl ? pal.accent : pal.bg, border: `${4 * u}px solid ${pal.accent}`, transform: `scale(${k})`, boxSizing: 'border-box'}} />
              </div>
              <div style={{marginTop: 18 * u, opacity: k, transform: `translateY(${(1 - k) * 16 * u}px)`, padding: `0 ${10 * u}px`}}>
                <Num size={40 * u} color={hl ? pal.accent : pal.textSoft}>{m.date}</Num>
                <div style={{marginTop: 8 * u}}><Name size={34 * u} color={pal.text}>{m.title}</Name></div>
                {m.text && <div style={{marginTop: 6 * u, fontFamily: FONT.body, fontWeight: 500, fontSize: 24 * u, color: pal.textSoft}}>{m.text}</div>}
              </div>
            </div>
          );
        })}
      </div>
      <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
    </div>
  );
};
