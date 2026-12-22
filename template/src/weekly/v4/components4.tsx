// E2A Weekly V4 — reusable data-driven motion components (EP001 V004, 22 Dec 2026).
// Every component takes its numbers, names, colours and cue times as props: nothing episode-specific is hard-coded.
// Names follow the owner's brief §22 (TeamLogoReveal, MoneyCounter, FineAnnouncement, DraftPickRemoval, HistoricScoringRank,
// SportsScoreboard, WinStreakTracker, StatCounter, RecordProgressBar, ScheduleReveal, ChampionshipReveal, LeagueTransition,
// WeeklyHook pieces, E2AWeeklyOutro). Times `t`, `at`, `a` are LOCAL seconds of the scene that hosts them.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {BODY, DISPLAY, Asset, p01, lerp, easeOut, easeInOut, clamp01, Kicker as K0, Disp} from '../v3/kit3';

const Kicker: React.FC<React.ComponentProps<typeof K0>> = (p) => <K0 {...p} style={{whiteSpace: 'nowrap', ...p.style}} />;
const abs = (s: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', ...s});
const fmt = (n: number, money = false) => (money ? '$' : '') + Math.round(n).toLocaleString('en-US');

// ------------------------------------------------------------------ TeamLogoReveal
/** Official logo, never redrawn or deformed: scale/blur-in with a light sweep. size = height in px (aspect kept). */
export const TeamLogoReveal: React.FC<{logo: Asset; t: number; at: number; x: number; y: number; size: number; dur?: number;
  opacity?: number; glow?: string; out?: number}> = ({logo, t, at, x, y, size, dur = 0.45, opacity = 1, glow, out}) => {
  const p = p01(t, at, at + dur);
  const o = out === undefined ? 1 : 1 - p01(t, out - 0.2, out, easeInOut);
  const w = (size * logo.w) / logo.h;
  const sweep = p01(t, at + 0.1, at + dur + 0.5, easeInOut);
  return (
    <div style={abs({left: x - w / 2, top: y - size / 2, width: w, height: size, opacity: p * opacity * o,
      transform: `scale(${lerp(0.82, 1, p)})`, filter: `blur(${(1 - p) * 8}px)${glow ? ` drop-shadow(0 0 40px ${glow})` : ''}`})}>
      <Img src={staticFile(logo.src)} style={{width: '100%', height: '100%'}} />
      <div style={abs({inset: 0, WebkitMaskImage: `url(${staticFile(logo.src)})`, maskImage: `url(${staticFile(logo.src)})`,
        WebkitMaskSize: '100% 100%', maskSize: '100% 100%',
        background: `linear-gradient(110deg, transparent ${lerp(-40, 110, sweep)}%, rgba(255,255,255,0.55) ${lerp(-30, 120, sweep)}%, transparent ${lerp(-20, 130, sweep)}%)`})} />
    </div>
  );
};

// ------------------------------------------------------------------ MoneyMotionSystem
/** Fast editorial counter ($0 → target) with a mechanical digit feel; ends exactly on the confirmed amount. */
export const MoneyCounter: React.FC<{t: number; at: number; value: number; dur?: number; size: number; color: string;
  money?: boolean; style?: React.CSSProperties; compactAt?: number}> = ({t, at, value, dur = 0.9, size, color, money = true, style, compactAt}) => {
  const p = p01(t, at, at + dur, (x) => 1 - Math.pow(1 - x, 3));
  const v = value * p;
  const land = p01(t, at + dur, at + dur + 0.18);
  const compact = compactAt !== undefined ? p01(t, compactAt, compactAt + 0.3, easeInOut) : 0;
  const txt = compact > 0.5 ? `$${value / 1e6}M` : fmt(v, money);
  return (
    <div style={{fontFamily: DISPLAY, fontSize: size, lineHeight: 0.9, color, letterSpacing: 1, whiteSpace: 'nowrap',
      transform: `scale(${1 + 0.06 * Math.sin(Math.PI * land)})`, transformOrigin: '0 60%', fontVariantNumeric: 'tabular-nums', ...style}}>{txt}</div>
  );
};

/** Original stylised banknote (E2A design, no real currency artwork). */
const Note: React.FC<{w: number; c1: string; c2: string}> = ({w, c1, c2}) => (
  <div style={{width: w, height: w * 0.46, borderRadius: w * 0.03, background: `linear-gradient(135deg, ${c1}, ${c2})`,
    boxShadow: '0 18px 30px rgba(0,0,0,0.35)', position: 'relative', overflow: 'hidden'}}>
    <div style={abs({inset: w * 0.04, border: `${Math.max(2, w * 0.008)}px solid rgba(255,255,255,0.35)`, borderRadius: w * 0.02})} />
    <div style={abs({left: '50%', top: '50%', width: w * 0.22, height: w * 0.22, marginLeft: -w * 0.11, marginTop: -w * 0.11, borderRadius: '50%',
      border: `${Math.max(2, w * 0.01)}px solid rgba(255,255,255,0.45)`})} />
    <div style={abs({left: w * 0.08, top: w * 0.07, fontFamily: DISPLAY, fontSize: w * 0.1, color: 'rgba(255,255,255,0.6)'})}>$</div>
    <div style={abs({right: w * 0.08, bottom: w * 0.05, fontFamily: DISPLAY, fontSize: w * 0.1, color: 'rgba(255,255,255,0.6)'})}>$</div>
  </div>
);

/** Layers of stylised notes drifting in perspective BEHIND the counter (never over text). Deterministic layout. */
export const MoneyField: React.FC<{t: number; at: number; until?: number; c1?: string; c2?: string; count?: number; y?: number}> =
  ({t, at, until, c1 = '#2E6B3F', c2 = '#123A22', count = 9, y = 760}) => {
    const p = p01(t, at, at + 0.5);
    const o = until === undefined ? 1 : 1 - p01(t, until - 0.3, until, easeInOut);
    const lt = Math.max(0, t - at);
    return (
      <AbsoluteFill style={{perspective: 1400, opacity: p * o, pointerEvents: 'none'}}>
        {Array.from({length: count}).map((_, i) => {
          const depth = (i % 3) / 2;                         // 0 near … 1 far
          const w = lerp(420, 220, depth);
          const x0 = ((i * 263) % 1180) - 120;
          const yy = y + ((i * 151) % 640) - 320;
          const speed = lerp(150, 60, depth);
          const x = ((x0 + lt * speed) % 1300) - 160;
          const rot = ((i * 37) % 40) - 20;
          return (
            <div key={i} style={abs({left: x, top: yy, transform: `rotateX(52deg) rotateZ(${rot + lt * (i % 2 ? 6 : -6)}deg)`,
              opacity: lerp(0.75, 0.35, depth), filter: `blur(${depth * 2.5}px)`})}>
              <Note w={w} c1={c1} c2={c2} />
            </div>
          );
        })}
      </AbsoluteFill>
    );
  };

/** FineAnnouncement: label + amount + reason; the amount is a MoneyCounter, the background shifts team colour → red. */
export const FineAnnouncement: React.FC<{t: number; at: number; amount: number; label: string; reason?: string; colorA: string; colorB: string;
  ink: string; accent: string; y: number; compactAt?: number}> = ({t, at, amount, label, reason, colorA, colorB, ink, accent, y, compactAt}) => {
  const land = p01(t, at + 0.9, at + 1.1);
  return (
    <>
      <AbsoluteFill style={{background: `radial-gradient(120% 80% at 50% 45%, ${colorB} 0%, #0B0203 100%)`, opacity: land * 0.9}} />
      <div style={abs({left: 64, top: y - 70, opacity: p01(t, at - 0.1, at + 0.15)})}>
        <Kicker color={accent} size={34} ls={9}>{label}</Kicker>
      </div>
      <div style={abs({left: 52, top: y})}><MoneyCounter t={t} at={at} value={amount} size={210} color={ink} compactAt={compactAt} /></div>
      {reason && <div style={abs({left: 64, top: y + 210, opacity: land})}><Kicker color={ink} size={28} ls={5}>{reason}</Kicker></div>}
      <div style={abs({left: 64, top: y + 200, width: 952 * land, height: 6, background: accent, opacity: reason ? 0 : 1})} />
    </>
  );
};

// ------------------------------------------------------------------ DraftPickRemoval
export const DraftPickRemoval: React.FC<{t: number; at: number; strikeAt: number; outAt: number; picks: {year: string; label: string}[];
  logo?: Asset; y: number; ink: string; card: string; red?: string}> = ({t, at, strikeAt, outAt, picks, logo, y, ink, card, red = '#E0303A'}) => (
  <div style={abs({left: 64, right: 64, top: y, display: 'flex', gap: 28})}>
    {picks.map((pk, i) => {
      const a = p01(t, at + i * 0.12, at + i * 0.12 + 0.3);
      const s = p01(t, strikeAt + i * 0.15, strikeAt + i * 0.15 + 0.25);
      const o = p01(t, outAt + i * 0.1, outAt + i * 0.1 + 0.35, easeInOut);
      return (
        <div key={pk.year} style={{flex: 1, height: 300, borderRadius: 14, background: card, position: 'relative', overflow: 'hidden',
          opacity: a * lerp(1, 0.35, s) * (1 - o), transform: `translateY(${(1 - a) * 60 + o * 260}px) rotate(${o * (i ? 6 : -6)}deg)`,
          boxShadow: '0 24px 50px rgba(0,0,0,0.35)'}}>
          {logo && <Img src={staticFile(logo.src)} style={{position: 'absolute', right: 18, top: 18, height: 86, width: (86 * logo.w) / logo.h}} />}
          <div style={abs({left: 26, top: 26})}><Kicker color={ink} size={22} ls={4}>{pk.label}</Kicker></div>
          <div style={abs({left: 22, bottom: 18})}><Disp size={150} color={ink}>{pk.year}</Disp></div>
          <div style={abs({left: -20, top: 150, width: 520 * s, height: 12, background: red, transform: 'rotate(-18deg)', transformOrigin: '0 50%',
            boxShadow: '0 0 18px rgba(224,48,58,0.6)'})} />
        </div>
      );
    })}
  </div>
);

// ------------------------------------------------------------------ HistoricScoringRank
export type RankRow = {key: string; name: string; pts?: string; color?: string; hero?: boolean};
/** Rows keep their identity; `order(t)` = list of keys top→bottom at time t, interpolated by `moves`. */
export const HistoricScoringRank: React.FC<{t: number; firstRank: number; rows: RankRow[]; start: string[];
  moves: {at: number; hero: string; passes: string}[]; x: number; y: number; w: number; rh?: number; ink: string; heroBg: string;
  heroInk: string; heroAccent: string; showHeroPtsAt?: number; heroPts?: string; muted?: string}> =
  ({t, firstRank, rows, start, moves, x, y, w, rh = 108, ink, heroBg, heroInk, heroAccent, showHeroPtsAt, heroPts, muted = 'rgba(14,30,63,0.35)'}) => {
    // compute fractional slot per key
    const slot: Record<string, number> = {}; start.forEach((k, i) => (slot[k] = i));
    let glow = 0;
    for (const m of moves) {
      const p = p01(t, m.at - 0.05, m.at + 0.42, easeInOut);
      const a = slot[m.hero], b = slot[m.passes];
      const ia = Math.round(a), ib = Math.round(b);
      slot[m.hero] = lerp(ia, ib, p); slot[m.passes] = lerp(ib, ia, p);
      glow = Math.max(glow, Math.sin(Math.PI * clamp01((t - m.at + 0.05) / 0.6)));
    }
    return (
      <div style={abs({left: x, top: y, width: w, height: rh * start.length})}>
        {start.map((_, i) => (
          <div key={i} style={abs({left: 0, top: i * rh + 18})}><Disp size={60} color={muted}>{firstRank + i}</Disp></div>
        ))}
        {rows.map((r) => {
          const s = slot[r.key];
          const hero = !!r.hero;
          return (
            <div key={r.key} style={abs({left: 92, top: s * rh, width: w - 92, height: rh - 14, borderRadius: 8,
              background: hero ? heroBg : 'transparent', boxShadow: hero ? `0 0 ${20 + glow * 40}px rgba(255,199,44,${0.25 + glow * 0.45})` : undefined,
              zIndex: hero ? 2 : 1})}>
              <div style={abs({left: hero ? 18 : 0, top: 10})}><Disp size={62} color={hero ? heroInk : ink}>{r.name}</Disp></div>
              <div style={abs({right: 18, top: 30, fontFamily: BODY, fontWeight: 800, fontSize: 26, letterSpacing: 1,
                color: hero ? heroAccent : muted, opacity: hero ? (showHeroPtsAt !== undefined ? p01(t, showHeroPtsAt, showHeroPtsAt + 0.3) : 1) : 1})}>
                {hero ? heroPts : r.pts}</div>
            </div>
          );
        })}
      </div>
    );
  };

// ------------------------------------------------------------------ StatCounter
export const StatCounter: React.FC<{t: number; at: number; value: number; label: string; size: number; color: string; labelColor: string;
  dur?: number; sub?: string; align?: 'left' | 'center'}> = ({t, at, value, label, size, color, labelColor, dur = 0.5, sub, align = 'left'}) => {
  const p = p01(t, at, at + dur, (x) => 1 - Math.pow(1 - x, 3));
  const show = p01(t, at - 0.02, at + 0.12);
  return (
    <div style={{opacity: show, transform: `translateY(${(1 - show) * 30}px)`, textAlign: align}}>
      <Disp size={size} color={color} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(value * p)}</Disp>
      <Kicker color={labelColor} size={Math.max(22, size * 0.17)} ls={6} style={{marginTop: 6}}>{label}</Kicker>
      {sub && <Kicker color={labelColor} size={20} ls={3} style={{marginTop: 8, opacity: 0.75}}>{sub}</Kicker>}
    </div>
  );
};

// ------------------------------------------------------------------ WinStreakTracker
export const WinStreakTracker: React.FC<{t: number; at: number; n: number; step?: number; x: number; y: number; w: number; on: string;
  off: string; ink: string; label: string}> = ({t, at, n, step = 0.09, x, y, w, on, off, ink, label}) => {
  const gap = 12, bw = (w - gap * (n - 1)) / n;
  const lit = Array.from({length: n}, (_, i) => p01(t, at + i * step, at + i * step + 0.12));
  const count = lit.filter((v) => v > 0.5).length;
  const done = p01(t, at + n * step, at + n * step + 0.3);
  return (
    <div style={abs({left: x, top: y, width: w})}>
      <div style={{display: 'flex', gap}}>
        {lit.map((v, i) => (
          <div key={i} style={{width: bw, height: bw * 1.25, borderRadius: 8, background: v > 0 ? on : off, display: 'flex', alignItems: 'center',
            justifyContent: 'center', transform: `translateY(${(1 - v) * 14}px) scale(${1 + 0.12 * Math.sin(Math.PI * v)})`,
            boxShadow: v > 0.5 ? `0 0 24px ${on}66` : 'none'}}>
            <span style={{fontFamily: DISPLAY, fontSize: bw * 0.62, color: v > 0 ? '#0B1C3D' : 'rgba(255,255,255,0.35)'}}>W</span>
          </div>
        ))}
      </div>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 18, marginTop: 22}}>
        <Disp size={150} color={ink} style={{fontVariantNumeric: 'tabular-nums', opacity: count ? 1 : 0}}>{count}</Disp>
        <Kicker color={ink} size={40} ls={6} style={{opacity: done}}>STRAIGHT WINS</Kicker>
      </div>
      <div style={{display: 'none'}}>{label}</div>
    </div>
  );
};

// ------------------------------------------------------------------ SportsScoreboard
export const SportsScoreboard: React.FC<{t: number; at: number; home: {name: string; score: number; color: string};
  away: {name: string; score: number; color: string}; x: number; y: number; w: number; dur?: number; ink?: string; bg?: string; tag?: string; tagAt?: number}> =
  ({t, at, home, away, x, y, w, dur = 0.6, ink = '#fff', bg = 'rgba(0,0,0,0.6)', tag, tagAt}) => {
    const a = p01(t, at - 0.15, at + 0.15);
    const p = p01(t, at, at + dur, (x) => 1 - Math.pow(1 - x, 3));
    const row = (tm: typeof home, i: number, lead: boolean) => (
      <div key={tm.name} style={{display: 'flex', alignItems: 'center', height: 132, borderTop: i ? '1px solid rgba(255,255,255,0.14)' : 'none'}}>
        <div style={{width: 14, alignSelf: 'stretch', background: tm.color}} />
        <div style={{flex: 1, paddingLeft: 28}}><Disp size={64} color={lead ? ink : 'rgba(255,255,255,0.6)'}>{tm.name}</Disp></div>
        <div style={{width: 260, textAlign: 'right', paddingRight: 30}}>
          <Disp size={120} color={lead ? ink : 'rgba(255,255,255,0.6)'} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(tm.score * p)}</Disp>
        </div>
      </div>
    );
    return (
      <div style={abs({left: x, top: y, width: w, opacity: a, transform: `translateY(${(1 - a) * 40}px)`})}>
        <div style={{background: bg, borderRadius: 12, overflow: 'hidden', backdropFilter: 'blur(6px)'}}>
          {row(home, 0, home.score >= away.score)}{row(away, 1, away.score > home.score)}
        </div>
        {tag && (
          <div style={{marginTop: 18, display: 'inline-block', padding: '10px 22px 6px', background: home.color, borderRadius: 6,
            opacity: tagAt !== undefined ? p01(t, tagAt, tagAt + 0.25) : 1, transform: `scale(${tagAt !== undefined ? lerp(0.8, 1, p01(t, tagAt, tagAt + 0.25)) : 1})`,
            transformOrigin: '0 50%'}}>
            <Disp size={64} color="#fff">{tag}</Disp>
          </div>
        )}
      </div>
    );
  };

// ------------------------------------------------------------------ RecordProgressBar
export const RecordProgressBar: React.FC<{t: number; at: number; value: number; record: number; x: number; y: number; w: number;
  fill: string; ink: string; label: string; labelAt: number; unit: string}> = ({t, at, value, record, x, y, w, fill, ink, label, labelAt, unit}) => {
  const p = p01(t, at, at + 0.9, (x) => 1 - Math.pow(1 - x, 3));
  const cur = value * p;
  const ticks = Array.from({length: record + 1}, (_, i) => i).filter((i) => i % 5 === 0 || i === record);
  const lab = p01(t, labelAt, labelAt + 0.3);
  const gapX = (w * value) / record;
  return (
    <div style={abs({left: x, top: y, width: w})}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 18}}>
        <Disp size={260} color={ink} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(cur)}</Disp>
        <Kicker color={ink} size={40} ls={6}>{unit}</Kicker>
      </div>
      <div style={{position: 'relative', height: 64, marginTop: 20, borderRadius: 10, background: 'rgba(255,255,255,0.16)'}}>
        <div style={abs({left: 0, top: 0, bottom: 0, width: (w * cur) / record, background: fill, borderRadius: '10px 0 0 10px'})} />
        {/* the missing slot to the record */}
        <div style={abs({left: gapX + 4, top: -6, bottom: -6, width: w - gapX - 4, border: `3px dashed ${ink}`, borderRadius: 8, opacity: lab,
          boxShadow: lab > 0.5 ? '0 0 22px rgba(255,255,255,0.45)' : 'none'})} />
        {ticks.map((i) => (
          <div key={i} style={abs({left: (w * i) / record - 1, top: 74, width: 2, height: 12, background: ink, opacity: 0.6})}>
            <div style={abs({left: -20, top: 16, width: 40, textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: 18, color: ink, opacity: 0.8})}>{i}</div>
          </div>
        ))}
      </div>
      <div style={{marginTop: 64, opacity: lab, transform: `translateY(${(1 - lab) * 16}px)`}}>
        <Kicker color={ink} size={38} ls={5}>{label}</Kicker>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ ScheduleReveal
export const ScheduleReveal: React.FC<{t: number; at: number; months: string[]; x: number; y: number; w: number; ink: string; on: string;
  marker?: {month: number; label: string; at: number}; subs?: string[]}> = ({t, at, months, x, y, w, ink, on, marker, subs}) => {
  const bw = (w - 10 * (months.length - 1)) / months.length;
  return (
    <div style={abs({left: x, top: y, width: w})}>
      <div style={{display: 'flex', gap: 10}}>
        {months.map((m, i) => {
          const v = p01(t, at + i * 0.09, at + i * 0.09 + 0.25);
          return (
            <div key={m} style={{width: bw, height: 120, borderRadius: 10, background: `rgba(255,255,255,${0.06 + 0.1 * v})`, overflow: 'hidden', position: 'relative',
              opacity: lerp(0.2, 1, v), transform: `translateY(${(1 - v) * 20}px)`}}>
              <div style={abs({left: 0, right: 0, top: 0, height: 10, background: on, transform: `scaleX(${v})`, transformOrigin: '0 50%'})} />
              <div style={abs({left: 0, right: 0, top: subs ? 24 : 38, textAlign: 'center'})}><Disp size={44} color={ink}>{m}</Disp></div>
              {subs && <div style={abs({left: 6, right: 6, top: 80, textAlign: 'center', fontFamily: BODY, fontWeight: 800, fontSize: 16, letterSpacing: 1.5, color: ink, opacity: 0.85})}>{subs[i]}</div>}
            </div>
          );
        })}
      </div>
      {marker && (
        <div style={abs({left: marker.month * (bw + 10), top: 136, opacity: p01(t, marker.at, marker.at + 0.3)})}>
          <div style={{width: 3, height: 24, background: on}} />
          <Kicker color={ink} size={20} ls={3} style={{marginTop: 6}}>{marker.label}</Kicker>
        </div>
      )}
    </div>
  );
};

// ------------------------------------------------------------------ ChampionshipReveal: trophy silhouettes (original shapes)
export const Trophy: React.FC<{size: number; lit: number; gold: string}> = ({size, lit, gold}) => (
  <svg width={size} height={size * 1.2} viewBox="0 0 100 120" style={{filter: lit > 0.5 ? `drop-shadow(0 0 ${18 * lit}px ${gold})` : 'none'}}>
    <path d="M25 8 H75 V30 C75 52 62 64 50 66 C38 64 25 52 25 30 Z M25 14 H10 C10 34 18 42 28 44 M75 14 H90 C90 34 82 42 72 44"
      fill={lit > 0 ? gold : 'none'} fillOpacity={lit} stroke={gold} strokeWidth={3} strokeOpacity={0.5 + 0.5 * lit} />
    <rect x="44" y="66" width="12" height="22" fill={gold} fillOpacity={0.35 + 0.65 * lit} />
    <rect x="30" y="88" width="40" height="10" rx="2" fill={gold} fillOpacity={0.35 + 0.65 * lit} />
    <rect x="24" y="100" width="52" height="12" rx="2" fill={gold} fillOpacity={0.35 + 0.65 * lit} />
  </svg>
);

export const ChampionshipReveal: React.FC<{t: number; at: number; years: string[]; gold: string; ink: string; x: number; y: number; step?: number; size?: number}> =
  ({t, at, years, gold, ink, x, y, step = 0.35, size = 92}) => (
    <div style={abs({left: x, top: y, display: 'flex', gap: 34})}>
      {years.map((yr, i) => {
        const l = p01(t, at + i * step, at + i * step + 0.3);
        return (
          <div key={yr} style={{textAlign: 'center', opacity: lerp(0.35, 1, l)}}>
            <Trophy size={size} lit={l} gold={gold} />
            <Kicker color={l > 0.5 ? gold : ink} size={24} ls={3} style={{marginTop: 6}}>{yr}</Kicker>
          </div>
        );
      })}
    </div>
  );

// ------------------------------------------------------------------ LeagueTransition: diagonal colour wipe (full screen, no mixed fragments)
export const diagonalWipe = (p: number, color: string) => {
  const e = easeInOut(p);
  // band moves from left-bottom to right-top; returns clip for incoming + band element style
  const x = lerp(-60, 160, e);
  return {
    clip: `polygon(0 0, ${x - 30}% 0, ${x - 60}% 100%, 0 100%)`,
    band: `polygon(${x - 30}% 0, ${x}% 0, ${x - 30}% 100%, ${x - 60}% 100%)`,
    color,
  };
};

export {easeOut};
