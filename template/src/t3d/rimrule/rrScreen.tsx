// EuroLeague vs NBA rim rule (2026-12-04): local screen graphics for this video only (used by the local
// Tactical3DRR copy). Pure functions of age (seek-safe). Brand: navy #0B1C3D, gold #C9A24D, white; green / red only
// for the legal / illegal rulings. Display font Anton, body Inter.
import React from 'react';
import {Img, staticFile} from 'remotion';

const NAVY = '#0B1C3D', GOLD = '#C9A24D', WHITE = '#FFFFFF', GREEN = '#2FBF71', RED = '#E5483A';
const ANTON = 'Anton, Impact, sans-serif', INTER = 'Inter, sans-serif';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const fade = (age: number, dur: number, fin = 0.2, fout = 0.22) => Math.min(eo(age / fin), eo((dur - age) / fout));
const TONE: Record<string, string> = {green: GREEN, red: RED, gold: GOLD, white: WHITE};

export type RRLeague = 'el' | 'nba';
const LOGO: Record<RRLeague, {src: string; w: number; h: number; name: string}> = {
  el: {src: 'leagues/euroleague.png', w: 792, h: 192, name: 'EUROLEAGUE'},
  nba: {src: 'leagues/nba.png', w: 215, h: 478, name: 'NBA'},
};

/** official league logo on a clean white plate (the logos are shown as delivered: no recolour, no crop of the mark) */
export const LogoPlate: React.FC<{league: RRLeague; h: number; u?: number}> = ({league, h, u = 1}) => {
  const L = LOGO[league];
  const ih = h - 20;
  const iw = (L.w / L.h) * ih;
  return (
    <div style={{height: h, padding: '10px 16px', boxSizing: 'border-box', borderRadius: 14, background: '#FFFFFF', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 10px 28px rgba(0,0,0,0.45)', transform: `scale(${(0.9 + 0.1 * u).toFixed(4)})`}}>
      <Img src={staticFile(L.src)} style={{height: ih, width: iw, objectFit: 'contain'}} />
    </div>
  );
};

/** one ruling row: logo plate + word ("LEGAL?" / "ILLEGAL?" / "LEGAL" ...) in the ruling colour */
export const RRLeagueRow: React.FC<{league: RRLeague; text: string; tone: string; age: number; dur: number; y: number; delay?: number; size?: number; logoH?: number}> = ({league, text, tone, age, dur, y, delay = 0, size = 92, logoH = 104}) => {
  const a = age - delay;
  if (a < 0) return null;
  const u = eo(a / 0.28);
  const col = TONE[tone] ?? tone;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: fade(a, dur - delay)}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', gap: 26, padding: '14px 30px 14px 14px', borderRadius: 22, background: `rgba(11,28,61,0.86)`, border: `3px solid ${col}`, boxShadow: `0 0 26px ${col}55, 0 14px 36px rgba(0,0,0,0.5)`,
        transform: `translateX(${((1 - u) * (league === 'el' ? -60 : 60)).toFixed(1)}px)`}}>
        <LogoPlate league={league} h={logoH} u={u} />
        <span style={{font: `400 ${size}px ${ANTON}`, color: col, letterSpacing: 2, lineHeight: 1, paddingTop: 6, textShadow: '0 4px 18px rgba(0,0,0,0.5)'}}>{text}</span>
      </div>
    </div>
  );
};

/** a small header tag: logo + "EUROLEAGUE RULES" / "NBA RULES" */
export const RRRulesTag: React.FC<{league: RRLeague; age: number; dur: number; y: number; text?: string}> = ({league, age, dur, y, text}) => {
  const u = eo(age / 0.3);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: fade(age, dur)}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', gap: 20, padding: '10px 26px 10px 10px', borderRadius: 18, background: 'rgba(11,28,61,0.88)', border: `2px solid ${GOLD}`, boxShadow: '0 12px 30px rgba(0,0,0,0.45)', clipPath: `inset(0 ${((1 - u) * 100).toFixed(1)}% 0 0 round 18px)`}}>
        <LogoPlate league={league} h={84} />
        <span style={{font: `400 64px ${ANTON}`, color: WHITE, letterSpacing: 3, paddingTop: 4}}>{text ?? `${LOGO[league].name} RULES`}</span>
      </div>
    </div>
  );
};

/** ruling stamp: coloured badge with a check / cross and the word, optional sub line */
export const RRVerdict: React.FC<{text: string; tone: 'green' | 'red'; age: number; dur: number; y: number; size?: number; sub?: string; x?: number; w?: number}> = ({text, tone, age, dur, y, size = 96, sub, x, w}) => {
  const col = tone === 'red' ? RED : GREEN;
  const k = 0.82 + 0.18 * eo(age / 0.16) + 0.05 * Math.max(0, 1 - Math.abs(age - 0.2) / 0.1);
  return (
    <div style={{position: 'absolute', left: x ?? 0, width: w, right: x === undefined ? 0 : undefined, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: fade(age, dur, 0.1)}}>
      <div data-qc="stamp" style={{transform: `scale(${k.toFixed(3)})`, display: 'flex', alignItems: 'center', gap: 16, padding: '10px 28px 10px 12px', borderRadius: 16, background: col, boxShadow: `0 0 34px ${col}88, 0 10px 26px rgba(0,0,0,0.45)`}}>
        <svg width={size * 0.9} height={size * 0.9} viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="#FFFFFF" />
          {tone === 'red' ? <path d="M13 13 L27 27 M27 13 L13 27" stroke={col} strokeWidth="5" strokeLinecap="round" /> : <path d="M11 21 L17.5 27 L29 14" stroke={col} strokeWidth="5" fill="none" strokeLinecap="round" strokeLinejoin="round" />}
        </svg>
        <span style={{font: `400 ${size}px ${ANTON}`, color: '#FFFFFF', letterSpacing: 2, lineHeight: 1.05, paddingTop: 4}}>{text}</span>
      </div>
      {sub && <div style={{marginTop: 12, padding: '6px 18px', borderRadius: 10, background: 'rgba(11,28,61,0.86)', color: WHITE, font: `800 34px ${INTER}`, letterSpacing: 2, opacity: eo((age - 0.25) / 0.25)}}>{sub}</div>}
    </div>
  );
};

/** split-screen heads: one per half (left EuroLeague, right NBA), logo plate + ruling */
export const RRSplitHead: React.FC<{age: number; dur: number; y: number; verdictAt: number; left: {league: RRLeague; text: string; tone: 'green' | 'red'}; right: {league: RRLeague; text: string; tone: 'green' | 'red'}}> = ({age, dur, y, verdictAt, left, right}) => {
  const a = fade(age, dur, 0.25);
  const half = (s: {league: RRLeague; text: string; tone: 'green' | 'red'}, i: number) => {
    const col = s.tone === 'red' ? RED : GREEN;
    const v = age - verdictAt;
    const k = v < 0 ? 0 : 0.85 + 0.15 * eo(v / 0.16);
    return (
      <div key={i} style={{width: 540, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, opacity: a}}>
        <LogoPlate league={s.league} h={s.league === 'nba' ? 122 : 96} u={eo((age - 0.1 * i) / 0.3)} />
        <div data-qc="stamp" style={{opacity: v < 0 ? 0 : eo(v / 0.12), transform: `scale(${k.toFixed(3)})`, padding: '8px 22px', borderRadius: 14, background: col, boxShadow: `0 0 30px ${col}88`, font: `400 ${s.text.length > 8 ? 58 : 72}px ${ANTON}`, color: WHITE, letterSpacing: 2, paddingTop: 12}}>{s.text}</div>
      </div>
    );
  };
  return <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex'}}>{[half(left, 0), half(right, 1)]}</div>;
};

/** small top-centre kicker (e.g. "RIM CONTACT") with a gold underline */
export const RRKicker: React.FC<{text: string; age: number; dur: number; y: number; tone?: string; size?: number}> = ({text, age, dur, y, tone = 'gold', size = 64}) => {
  const col = TONE[tone] ?? tone;
  const u = eo(age / 0.3);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: fade(age, dur)}}>
      <div data-qc="stamp" style={{padding: '8px 26px 6px', borderRadius: 12, background: 'rgba(11,28,61,0.86)', boxShadow: '0 10px 26px rgba(0,0,0,0.4)'}}>
        <div style={{font: `400 ${size}px ${ANTON}`, color: WHITE, letterSpacing: 4, paddingTop: 4}}>{text}</div>
        <div style={{height: 5, marginTop: 4, borderRadius: 3, background: col, width: `${(u * 100).toFixed(1)}%`}} />
      </div>
    </div>
  );
};

type W = {text: string; start: number; end: number};
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9']/g, '');
/** word-synchronised subtitles: the whole sense unit is visible in white, the word being spoken turns gold and goes
 *  back to white when it ends (no word jumping, no layout shift: only the colour changes). Groups given by `sizes`. */
export const RRSubtitles: React.FC<{words: W[]; t: number; y: number; size?: number; sizes: number[]; hide?: [number, number][]}> = ({words, t, y, size = 58, sizes, hide = []}) => {
  const groups = React.useMemo(() => {
    let k = 0;
    return sizes.map((n) => words.slice(k, (k += n)));
  }, [words, sizes]);
  if (hide.some(([a, b]) => t >= a && t < b)) return null;
  const g = groups.find((c, i) => t >= c[0].start - 0.08 && t < Math.min(c[c.length - 1].end + 0.3, (groups[i + 1]?.[0].start ?? 1e9) - 0.08));
  if (!g) return null;
  const a = Math.min(eo((t - (g[0].start - 0.08)) / 0.12), eo((g[g.length - 1].end + 0.3 - t) / 0.15));
  return (
    <div style={{position: 'absolute', left: 80, right: 80, top: y, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `2px ${size * 0.28}px`, opacity: a}}>
      {g.map((w, i) => {
        const next = g[i + 1];
        const active = t >= w.start - 0.03 && t < (next ? Math.min(w.end + 0.06, next.start - 0.03) : w.end + 0.12);
        return (
          <span key={i} data-qc="subtitle" style={{fontFamily: INTER, fontWeight: 900, fontSize: size, lineHeight: 1.18, letterSpacing: 0.5, textTransform: 'uppercase', color: active ? GOLD : WHITE,
            textShadow: '0 3px 0 rgba(0,0,0,0.55), 0 6px 20px rgba(0,0,0,0.7)', transition: 'none'}}>
            {norm(w.text) ? w.text.replace(/[,;]$/, '').replace(/\.\.\.$/, '...') : w.text}
          </span>
        );
      })}
    </div>
  );
};
