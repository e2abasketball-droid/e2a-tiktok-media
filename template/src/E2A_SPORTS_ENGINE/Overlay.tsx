// E2A Sports Engine · overlay (from the padel studio V2, now in the clothes of any brand): what lies on the picture and not in the scene. One voice for the type: Barlow Condensed for what must be kept in mind, Inter for the rest;
// one thing at a time; a thin orange line as the only ornament. Titles keep inside the safe area and clear of players and ball (qc_text002 measures it).
// The logo is the file of the client in its own proportions, on white.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Title} from '../padel/v2/spec';
import type {EngineFilm as Film} from './core/scene/film';
import type {Brand} from './branding';
export type Projector = (v: number, p: [number, number, number]) => [number, number];

// colours, logo and words come from the brand file (setBrand, called once before the first frame)
let ORANGE = '#FE6A00', PETROL = '#00688F', DEEP = '#03465F', INK = '#0A1A24', LOGO = '', AR = 1, SIGN = 'E2A SPORTS', CREDIT = '', PLATE = '#FFF', NOTE: string | undefined;
export const setBrand = (b: Brand, logo: string, ar: number) => { ORANGE = b.colors.primary; PETROL = b.colors.secondary; DEEP = b.colors.deep; INK = b.colors.ink; LOGO = logo; AR = ar; CREDIT = b.signature; NOTE = b.note; PLATE = b.plateColor ?? '#FFF'; };
const COND = '"Barlow Condensed", Inter, sans-serif', BODY = 'Inter, sans-serif', OUT = Easing.bezier(0.16, 1, 0.3, 1);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = (t: number, a: number, d: number) => interpolate(t, [a, a + d], [0, 1], {...CL, easing: OUT});
const fade = (t: number, a: number, b: number, i = 0.12, o = 0.18) => Math.min(interpolate(t, [a, a + i], [0, 1], CL), interpolate(t, [b - o, b], [1, 0], CL));
const SHADE = '0 1px 3px rgba(2,18,26,.55), 0 4px 26px rgba(2,18,26,.55)';
/** a ">" in a key line is a sign of the brand, not a letter */
const rich = (s: string) => s.split(/(>)/).map((q, i) => (q === '>' ? <span key={i} style={{color: ORANGE, margin: '0 .04em'}}>&gt;</span> : <React.Fragment key={i}>{q}</React.Fragment>));

const Lines: React.FC<{t: number; t0: number; text: string; size: number; accent?: number[]; step?: number}> = ({t, t0, text, size, accent, step = 0.08}) => (
  <>{text.split('\n').map((l, i) => { const k = ease(t, t0 + i * step, 0.5); return (
    <div key={i} style={{overflow: 'hidden', height: size * 0.96, marginBottom: -size * 0.02, paddingRight: size * 0.1}}>
      <div style={{fontFamily: COND, fontWeight: 800, fontSize: size, lineHeight: `${size * 0.97}px`, letterSpacing: '-.004em', color: accent?.includes(i) ? ORANGE : '#FFF', transform: `translateY(${(1 - k) * 105}%)`, whiteSpace: 'nowrap', textShadow: SHADE}}>{rich(l)}</div>
    </div>); })}</>
);
const Rule: React.FC<{t: number; t0: number; w: number; k: number; top: number; bottom?: number}> = ({t, t0, w, k, top, bottom = 0}) => <div style={{height: 5 * k, width: w * k * ease(t, t0, 0.6), background: ORANGE, margin: `${top * k}px 0 ${bottom * k}px`}} />;
const Block: React.FC<{q: Title; t: number; film: Film; k: number; proj: Projector}> = ({q, t, film, k, proj}) => {
  const {safe, width: W, height: H} = film, tall = H > W, size = (q.size ?? 96) * k, a = fade(t, q.t0, q.t1, 0.05, 0.16), top = q.y ?? safe.top + (tall ? 84 : film.chapters ? 118 : 70) * k, base: React.CSSProperties = {position: 'absolute', left: safe.side, top, opacity: a, width: W - 2 * safe.side};
  if (q.kind === 'title') return (
    <div style={base}>
      <Lines t={t} t0={q.t0} text={q.text} size={size} />
      <Rule t={t} t0={q.t0 + 0.2} w={210} k={k} top={22} bottom={20} />
      <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 36 * k, color: '#FFF', opacity: ease(t, q.t0 + 0.3, 0.5), textShadow: SHADE, whiteSpace: 'pre-line', lineHeight: 1.28}}>{q.sub}</div>
    </div>);
  if (q.kind === 'list') {
    // the reasons stay one under the other; the present one is white with a full mark, the earlier ones step back
    const i = q.index ?? 1, u = ease(t, q.t0, 0.5), prev = film.titles.filter((r) => r.kind === 'list' && (r.index ?? 0) < i), later = film.titles.some((r) => r.kind === 'list' && (r.index ?? 0) > i && t >= r.t0), rows = (r: Title) => r.text.split('\n').length;
    const y = top + prev.reduce((n, r) => n + rows(r) * size * 1.0 + size * 0.46, 0), on = later ? 0.55 : 1;
    return (
      <div style={{...base, top: y, display: 'flex', gap: size * 0.34, opacity: a * u}}>
        <div style={{width: 5 * k, height: rows(q) * size * 1.0 * u, background: later ? 'rgba(255,255,255,.4)' : ORANGE, flex: 'none'}} />
        <div style={{fontFamily: COND, fontWeight: 700, fontSize: size, lineHeight: `${size}px`, color: '#FFF', opacity: on, transform: `translateX(${(1 - u) * -26 * k}px)`, whiteSpace: 'pre', textShadow: SHADE}}><span style={{color: ORANGE, display: 'inline-block', width: size * 0.62}}>{i}</span>{q.text.split('\n').join(`\n`).split('\n').map((l, j) => <React.Fragment key={j}>{j ? <><br /><span style={{display: 'inline-block', width: size * 0.62}} /></> : null}{l}</React.Fragment>)}</div>
      </div>);
  }
  if (q.kind === 'step' && q.p) {
    // number and name on a short leader line from the exact point of contact
    const p = proj(t, q.p), u = ease(t, q.t0, 0.45), dim = q.dim === undefined ? 0 : interpolate(t, [q.dim, q.dim + 0.4], [0, 1], CL), L = size * 1.25 * u, side = (q.x ?? 1) < 0 ? -1 : 1;
    return (
      <div style={{position: 'absolute', left: p[0], top: p[1], opacity: a * u * (1 - 0.45 * dim)}}>
        <div style={{position: 'absolute', left: -1.5 * k, top: -L, width: 3 * k, height: L, background: '#FFF', opacity: 0.85, ...(q.flat ? {left: side > 0 ? 0 : -L, top: -1.5 * k, width: L, height: 3 * k} : {})}} />
        <div style={{position: 'absolute', [side > 0 ? 'left' : 'right']: -1.5 * k, top: -L - size * 1.16, ...(q.flat ? {[side > 0 ? 'left' : 'right']: L, top: -size * 0.60} : {}), display: 'flex', alignItems: 'center', gap: size * 0.24, whiteSpace: 'nowrap', padding: `${size * 0.10}px ${size * 0.34}px ${size * 0.10}px ${size * 0.26}px`, background: 'rgba(3,30,42,.80)', borderLeft: `${4 * k}px solid ${ORANGE}`}}>
          <span style={{fontFamily: COND, fontWeight: 800, fontSize: size, lineHeight: 1, color: ORANGE}}>{q.index}</span><span style={{fontFamily: COND, fontWeight: 700, fontSize: size, lineHeight: 1, color: '#FFF'}}>{q.text}</span>
        </div>
      </div>);
  }
  const n = q.text.split('\n').length;
  return (
    <div style={base}>
      <Lines t={t} t0={q.t0} text={q.text} size={size} accent={q.kind === 'close' ? (n > 2 ? [2, 3] : [1]) : q.kind === 'hook' ? [1] : undefined} step={q.kind === 'hook' ? 0.14 : 0.08} />
      {q.kind === 'key' ? <Rule t={t} t0={q.t0 + 0.18} w={150} k={k} top={18} /> : null}
    </div>);
};
/** the client's logo on a white plate, always in the same corner; the studio as a quiet line in the other */
const Corner: React.FC<{film: Film; t: number; k: number}> = ({film, t, k}) => {
  const {safe} = film, h = (AR > 1.6 ? 46 : 96) * k, p = (AR > 1.6 ? 15 : 12) * k, ch = film.chapters ?? [], now = ch.reduce((n, c, i) => (t >= c.t0 ? i : n), -1), names = ch.filter((c) => c.text), show = now >= 0 && now < names.length;
  return (
    <>
      <div style={{position: 'absolute', right: safe.side, top: safe.top, background: PLATE, borderRadius: 14 * k, padding: p, width: h * AR, height: h, boxSizing: 'content-box', boxShadow: '0 4px 24px rgba(2,18,26,.28)'}}><Img src={staticFile(LOGO)} style={{width: h * AR, height: h, display: 'block'}} /></div>
      <div style={{position: 'absolute', left: safe.side, top: safe.top + 4 * k, opacity: 0.78, display: 'flex', alignItems: 'center', gap: 11 * k, fontFamily: BODY, fontWeight: 600, fontSize: 20 * k, letterSpacing: '.16em', color: '#FFF', textShadow: SHADE}}><span style={{width: 4 * k, height: 20 * k, background: ORANGE}} />{SIGN}</div>
      {show ? (
        <div style={{position: 'absolute', left: safe.side, top: safe.top + 48 * k, display: 'flex', alignItems: 'center', gap: 20 * k}}>
          <div style={{display: 'flex', gap: 6 * k}}>{names.map((c, i) => { const end = ch[i + 1]?.t0 ?? film.duration, u = i < now ? 1 : i > now ? 0 : interpolate(t, [c.t0, end], [0, 1], CL); return <div key={i} style={{width: 44 * k, height: 5 * k, background: 'rgba(255,255,255,.28)'}}><div style={{width: `${u * 100}%`, height: '100%', background: i === now ? ORANGE : '#FFF'}} /></div>; })}</div>
          <div style={{overflow: 'hidden'}}><div key={now} style={{fontFamily: COND, fontWeight: 700, fontSize: 32 * k, lineHeight: 1.1, letterSpacing: '.03em', color: '#FFF', textShadow: SHADE, transform: `translateY(${(1 - ease(t, names[now].t0 + 0.05, 0.5)) * 100}%)`}}><span style={{color: ORANGE}}>{now + 1}</span>&ensp;{names[now].text}</div></div>
        </div>) : null}
    </>);
};
const End: React.FC<{film: Film; t: number; k: number}> = ({film, t, k}) => {
  const e = film.end!, w = ease(t, e.card - 0.28, 0.6), l = ease(t, e.logo, 0.8), c = ease(t, e.credit, 0.7), h = Math.min(film.width, film.height) * (AR > 1.6 ? 0.70 / AR : 0.44), sk = film.height * 0.32;
  if (t < e.card - 0.3) return null;
  // an orange and a petrol sheet cross the picture and leave the white of the logo's own background
  const sheet = (lag: number) => { const u = ease(t, e.card - 0.28 + lag, 0.62), x = -sk + (film.width + 2 * sk) * u; return `polygon(0 0, ${x + sk * 0.5}px 0, ${x - sk * 0.5}px 100%, 0 100%)`; };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: ORANGE, clipPath: sheet(0)}} />
      <AbsoluteFill style={{background: PETROL, clipPath: sheet(0.07)}} />
      <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 44%, #FFFFFF 0%, #FFFFFF 46%, #E9EFF2 100%)', clipPath: sheet(0.15), opacity: w > 0 ? 1 : 0}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
        <Img src={staticFile(LOGO)} style={{height: h, width: h * AR, opacity: l, transform: `scale(${0.955 + 0.045 * l + 0.008 * Math.max(0, t - e.logo)})`}} />
        <div style={{height: 5 * k, width: 130 * k * c, background: ORANGE, margin: `${46 * k}px 0 ${32 * k}px`}} />
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 35 * k, color: DEEP, opacity: c}}>{CREDIT}</div>
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 24 * k, color: INK, opacity: 0.55 * c, marginTop: 18 * k}}>{NOTE ?? ''}</div>
      </AbsoluteFill>
    </AbsoluteFill>);
};
/** a soft dark veil only behind words, so that type is read on any picture without a box */
const Veil: React.FC<{film: Film; t: number}> = ({film, t}) => {
  const q = film.titles.filter((x) => x.kind !== 'step' && t >= x.t0 && t < x.t1), a = q.reduce((n, x) => Math.max(n, fade(t, x.t0, x.t1, 0.3, 0.3)), 0), tall = film.height > film.width,
    // the veil of the subtitles comes and goes in 0.4 s: switched on and off in one frame it reads as a flash on the floor
    sub = film.subs.reduce((n, s) => { const x = Math.min(1, Math.max(0, Math.min(t - (s.t0 - 0.6), s.t1 + 0.6 - t) / 0.4)); return Math.max(n, x * x * (3 - 2 * x)); }, 0);
  return (<>
    <AbsoluteFill style={{opacity: 0.35 + 0.65 * a, background: tall ? 'linear-gradient(180deg, rgba(2,20,30,.62) 0%, rgba(2,20,30,.40) 20%, rgba(2,20,30,0) 38%)' : 'linear-gradient(100deg, rgba(2,20,30,.62) 0%, rgba(2,20,30,.34) 26%, rgba(2,20,30,0) 46%)'}} />
    {sub > 0 ? <AbsoluteFill style={{opacity: sub, background: tall ? 'linear-gradient(0deg, rgba(2,20,30,.42) 8%, rgba(2,20,30,.34) 24%, rgba(2,20,30,0) 36%)' : 'linear-gradient(0deg, rgba(2,20,30,.52) 0%, rgba(2,20,30,0) 24%)'}} /> : null}
  </>);
};
/** *word* = the word the sentence is about, in the first colour of the brand */
const key = (s: string) => s.split(/(\*[^*]+\*)/).map((q, i) => (q.startsWith('*') ? <span key={i} style={{color: ORANGE}}>{q.slice(1, -1)}</span> : <React.Fragment key={i}>{q}</React.Fragment>));
export const Overlay: React.FC<{film: Film; proj: Projector}> = ({film, proj}) => {
  const frame = useCurrentFrame(), {fps} = useVideoConfig(), t = frame / fps, k = Math.min(film.width, film.height) / 1080, end = film.end ? film.end.card : Infinity, sub = film.subs.find((s) => t >= s.t0 && t < s.t1);
  return (
    <AbsoluteFill>
      {t < end ? (
        <>
          <Veil film={film} t={t} />
          <Corner film={film} t={t} k={k} />
          {film.titles.filter((q) => t >= q.t0 && t < q.t1).map((q) => <Block key={`${q.t0}${q.text}`} q={q} t={t} film={film} k={k} proj={proj} />)}
          {sub ? <div style={{position: 'absolute', left: film.safe.side, right: film.safe.side, bottom: film.safe.bottom, textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: (film.subSize ?? 52) * k, lineHeight: 1.18, letterSpacing: '-.01em', color: '#FFF', opacity: fade(t, sub.t0, sub.t1, 0.07, 0.07), textShadow: '0 1px 4px rgba(0,0,0,.7), 0 0 22px rgba(0,0,0,.5)', textWrap: 'balance' as never}}>{key(sub.text)}</div> : null}
        </>
      ) : null}
      {film.end ? <End film={film} t={t} k={k} /> : null}
    </AbsoluteFill>
  );
};
