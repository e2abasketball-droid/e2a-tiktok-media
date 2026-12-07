// E2A — THE EUROPEAN WAY (documentary format v1, 2026-12-07): "THE NBA'S EUROPEAN SECRET".
// A typography + map + original-3D mini-documentary, 1080x1920, 30 fps. Everything on screen is original E2A design:
// no player photos, no broadcast footage, no league/club/federation logos (names and facts only), no AI likenesses.
// Data: public-domain Natural Earth map (europeanWayMap.json, built by documentary/european-way/make_map.py);
// facts: /mnt/project-files/E2A_THE_EUROPEAN_WAY_NBA_DOCUMENTARY/00_RESEARCH/SOURCE_SHEET.md.
// Every visual is anchored to a phrase of the real narration (props.words, ElevenLabs Nathaniel take).
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY} from '../theme';
import {loadFont} from '@remotion/fonts';
import {PremiumSubtitles} from '../t3d/screen3d';
import {LOGO} from '../brand';
import MAP from './europeanWayMap.json';

// Anton's repo subset has no Latin Extended-A (Č, Ć, š...): the OFL Google Fonts latin-ext subset fills those glyphs only
loadFont({family: 'AntonExt', url: staticFile('european-way/anton-latin-ext.woff2'), weight: '400'});
export const DISPLAY = 'Anton, AntonExt, Impact, sans-serif';

export type EWWord = {text: string; start: number; end: number};
export type EuropeanWayProps = {
  words: EWWord[];
  audio: string; // final mix (voice + music + sfx), or the raw take for the animatic
  clip3d?: string; // the 3D fundamentals insert (Tactical3D render), placed at clip3dAt
  clip3dAt: number;
  tail: number;
  trial?: boolean; // trial variant: same take, 3 % zoom + light grade (owner rule 3)
  cover?: boolean; // cover still: no subtitles, cover title at the bottom
};

export const NAVY = '#0B1C3D';
export const NAVY2 = '#12294D';
export const GOLD = '#C9A24D';
export const GOLD_DEEP = '#A9842F';
export const WHITE = '#FFFFFF';
export const GREY = '#8A94A8';

export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const eio = (x: number) => {
  const u = clamp(x);
  return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
};
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
/** fade in at a, out at b */
export const win = (t: number, a: number, b: number, fi = 0.25, fo = 0.25) => Math.min(eo((t - a) / fi), eo((b - t) / fo));
export const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');

export const ewDuration = (p: EuropeanWayProps) => p.words[p.words.length - 1].end + p.tail;

/** start time of the n-th occurrence of a phrase in the narration */
export const makeCue = (words: EWWord[]) => (phrase: string, nth = 0) => {
  const ph = phrase.split(/\s+/).map(norm);
  let k = 0;
  for (let i = 0; i + ph.length <= words.length; i++) {
    if (ph.every((p, j) => norm(words[i + j].text) === p)) {
      if (k === nth) return words[i].start;
      k++;
    }
  }
  throw new Error(`cue not found: ${phrase}`);
};

// ------------------------------------------------------------------------------------------------ map
export type Cam = {t: number; x: number; y: number; z: number};
export const P = MAP.points as unknown as Record<string, [number, number]>;
export const mid = (a: [number, number], b: [number, number], f = 0.5): [number, number] => [lerp(a[0], b[0], f), lerp(a[1], b[1], f)];

export const camAt = (keys: Cam[], t: number): Cam => {
  if (t <= keys[0].t) return keys[0];
  for (let i = 0; i + 1 < keys.length; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t <= b.t) {
      const u = eio((t - a.t) / Math.max(1e-6, b.t - a.t));
      // zoom in log space, position follows the zoom so the move reads as one camera
      const z = Math.exp(lerp(Math.log(a.z), Math.log(b.z), u));
      return {t, x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), z};
    }
  }
  return keys[keys.length - 1];
};

export const arcPath = (a: [number, number], b: [number, number], lift = 0.28) => {
  const m = mid(a, b);
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const L = Math.hypot(dx, dy);
  const c: [number, number] = [m[0] + (dy / L) * L * lift, m[1] - Math.abs((dx / L) * L * lift)];
  return `M${a[0]},${a[1]} Q${c[0]},${c[1]} ${b[0]},${b[1]}`;
};

export const MapLayer: React.FC<{cam: Cam; focusY: number; hi: Record<string, number>; dim: number; children?: React.ReactNode}> = ({cam, focusY, hi, dim, children}) => {
  const tx = 540 - cam.x * cam.z;
  const ty = focusY - cam.y * cam.z;
  return (
    <AbsoluteFill style={{opacity: dim}}>
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <defs>
          <radialGradient id="ewOcean" cx="50%" cy="45%" r="75%">
            <stop offset="0%" stopColor="#13284F" />
            <stop offset="100%" stopColor={NAVY} />
          </radialGradient>
        </defs>
        <rect width={1080} height={1920} fill="url(#ewOcean)" />
        <g transform={`translate(${tx},${ty}) scale(${cam.z})`}>
          {/* graticule every 10 degrees (faint) */}
          {Array.from({length: 26}, (_, i) => (
            <line key={`v${i}`} x1={(-150 + i * 10 - 10) * MAP.k} x2={(-150 + i * 10 - 10) * MAP.k} y1={-2400} y2={1600} stroke="rgba(255,255,255,0.035)" strokeWidth={1 / cam.z} />
          ))}
          {MAP.countries.map((c) => {
            const h = hi[c.iso] ?? 0;
            return (
              <path
                key={c.iso + c.name}
                d={c.d}
                fill={h > 0 ? `rgba(201,162,77,${0.22 + 0.58 * h})` : '#1D3766'}
                stroke={h > 0 ? `rgba(226,196,120,${0.6 + 0.4 * h})` : 'rgba(170,195,235,0.34)'}
                strokeWidth={(h > 0 ? 2.2 : 0.9) / cam.z}
                strokeLinejoin="round"
              />
            );
          })}
          {children}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** pin in map units (drawn inside the map group, constant screen size) */
export const Pin: React.FC<{p: [number, number]; z: number; a: number; label?: string; pulse?: number; size?: number}> = ({p, z, a, label, pulse = 0, size = 1}) => {
  if (a <= 0) return null;
  const s = size / z;
  return (
    <g opacity={a}>
      <circle cx={p[0]} cy={p[1]} r={(26 + 30 * pulse) * s} fill="none" stroke={GOLD} strokeWidth={3 * s} opacity={0.6 * (1 - pulse)} />
      <circle cx={p[0]} cy={p[1]} r={11 * s} fill={GOLD} stroke={WHITE} strokeWidth={3 * s} />
      {label && (
        <text x={p[0] + 22 * s} y={p[1] - 18 * s} fill={WHITE} fontFamily={BODY} fontWeight={800} fontSize={30 * s} letterSpacing={2 * s}>
          {label}
        </text>
      )}
    </g>
  );
};

// ------------------------------------------------------------------------------------------------ type helpers
export const Txt: React.FC<{children: React.ReactNode; y: number; size: number; color?: string; font?: string; weight?: number; a?: number; rise?: number; ls?: number; x?: number; align?: 'center' | 'left'; shadow?: boolean}> = ({
  children, y, size, color = WHITE, font = DISPLAY, weight = 400, a = 1, rise = 0, ls = 1, x = 0, align = 'center', shadow = true,
}) =>
  a <= 0 ? null : (
    <div
      style={{
        position: 'absolute', left: align === 'center' ? 60 : x, right: 60, top: y, textAlign: align, fontFamily: font, fontWeight: weight,
        fontSize: size, lineHeight: 1.02, color, letterSpacing: ls, opacity: a, transform: `translateY(${rise}px)`,
        textShadow: shadow ? '0 4px 0 rgba(0,0,0,0.35), 0 10px 30px rgba(0,0,0,0.55)' : undefined, whiteSpace: 'pre-line',
      }}
    >
      {children}
    </div>
  );

// simplified national flags (geometry only; Serbia = civil tricolour without the coat of arms)
export const Flag: React.FC<{c: 'GRC' | 'SRB' | 'FRA' | 'DEU' | 'SVN'; w?: number}> = ({c, w = 84}) => {
  const h = (w * 2) / 3;
  const stripes = (cols: string[], vertical = false) =>
    cols.map((col, i) =>
      vertical ? <rect key={i} x={(i * w) / cols.length} y={0} width={w / cols.length + 0.5} height={h} fill={col} /> : <rect key={i} x={0} y={(i * h) / cols.length} width={w} height={h / cols.length + 0.5} fill={col} />,
    );
  let body: React.ReactNode;
  if (c === 'GRC') {
    const s = h / 9;
    body = (
      <>
        {Array.from({length: 9}, (_, i) => <rect key={i} x={0} y={i * s} width={w} height={s + 0.3} fill={i % 2 ? WHITE : '#0D5EAF'} />)}
        <rect x={0} y={0} width={s * 5} height={s * 5} fill="#0D5EAF" />
        <rect x={s * 2} y={0} width={s} height={s * 5} fill={WHITE} />
        <rect x={0} y={s * 2} width={s * 5} height={s} fill={WHITE} />
      </>
    );
  } else if (c === 'SRB') body = stripes(['#C6363C', '#0C4076', WHITE]);
  else if (c === 'FRA') body = stripes(['#0055A4', WHITE, '#EF4135'], true);
  else if (c === 'DEU') body = stripes(['#000000', '#DD0000', '#FFCE00']);
  else body = stripes([WHITE, '#0000FF', '#FF0000']);
  return (
    <svg width={w} height={h} style={{borderRadius: 4, boxShadow: '0 4px 14px rgba(0,0,0,0.45)', display: 'block'}}>
      {body}
    </svg>
  );
};

export const Trophy: React.FC<{size: number; color?: string}> = ({size, color = GOLD}) => (
  // generic cup icon (not a replica of any federation trophy)
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path d="M28 12h44v18c0 16-9 27-22 29-13-2-22-13-22-29z" fill={color} />
    <path d="M28 18H14c0 14 7 22 16 24M72 18h14c0 14-7 22-16 24" fill="none" stroke={color} strokeWidth={6} />
    <rect x={45} y={58} width={10} height={16} fill={color} />
    <rect x={32} y={74} width={36} height={8} rx={2} fill={color} />
    <rect x={26} y={82} width={48} height={8} rx={2} fill={GOLD_DEEP} />
  </svg>
);

// ------------------------------------------------------------------------------------------------ composition
export const EuropeanWay: React.FC<EuropeanWayProps> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const cue = React.useMemo(() => makeCue(props.words), [props.words]);
  const C = React.useMemo(
    () => ({
      stop: cue('STOP'), over: cue('overlooking'), euro: cue('European basketball'), bball: cue('basketball'),
      from: cue('From twenty nineteen'), to24: cue('to twenty twenty-four'), born: cue('European-born'), five: cue('five of six'), mvpAw: cue('NBA MVP awards'),
      giannis: cue('Giannis twice'), jokic: cue('Jokić three times'), seventy: cue('seventy'), rosters: cue('opening-night rosters'),
      where: cue('So where'), luka: cue('Luka joined'), thirteen: cue('thirteen'), first: cue('reached the first team'), sixteen: cue('sixteen'),
      before: cue('Before the NBA'), elmvp: cue('EuroLeague MVP'), jokic2: cue('Jokić developed'), serbia: cue('Serbia'), giannis2: cue('Giannis played'),
      wemby: cue('Wembanyama'), different: cue('Different journeys'), look: cue('But look at the skills'), read: cue('Read the game'),
      move: cue('Move without the ball'), make: cue('Make the right decision'), extra: cue('the extra pass'), germany: cue('Germany even won'),
      wc: cue('twenty twenty-three World Cup'), eb: cue('the twenty twenty-five EuroBasket'), stage: cue('The NBA is the biggest stage'),
      stars: cue('Europe helps build the stars'), learn: cue('Learn the European Way'),
    }),
    [cue],
  );
  const total = ewDuration(props);
  // subtitles show numbers as digits (2019, 70, 13...), timings untouched
  const subWords = React.useMemo(() => {
    const Y: Record<string, string> = {nineteen: '2019', twentythree: '2023', twentyfour: '2024', twentyfive: '2025'};
    const N: Record<string, string> = {seventy: '70', thirteen: '13', sixteen: '16'};
    const out: EWWord[] = [];
    const ws = props.words;
    for (let i = 0; i < ws.length; i++) {
      const w = ws[i], n = norm(w.text), nx = ws[i + 1] ? norm(ws[i + 1].text) : '';
      const punct = (x: string) => (x.match(/[.,?!:;]+$/) ?? [''])[0];
      if (n === 'twenty' && Y[nx]) {
        out.push({text: Y[nx] + punct(ws[i + 1].text), start: w.start, end: ws[i + 1].end});
        i++;
      } else if (N[n]) out.push({...w, text: N[n] + punct(w.text)});
      else if ((n === 'five' && nx === 'of') || (n === 'six' && i > 0 && norm(ws[i - 1].text) === 'of')) out.push({...w, text: n === 'five' ? '5' : '6'});
      else out.push(w);
    }
    return out;
  }, [props.words]);
  const clipEnd = C.germany - 0.02;

  // ---------------------------------------------------------------- map camera (map units, K = 20 / degree)
  const eu = P.europe;
  const keys: Cam[] = [
    {t: 0, x: eu[0], y: eu[1] - 40, z: 0.75},
    {t: C.from - 0.3, x: eu[0], y: eu[1] - 20, z: 0.9},
    {t: C.seventy - 0.4, x: eu[0] - 40, y: eu[1] + 20, z: 0.95},
    {t: C.where, x: eu[0] - 60, y: eu[1] + 40, z: 1.0},
    {t: C.luka - 0.1, x: P.madrid[0] + 30, y: P.madrid[1] - 10, z: 2.2},
    {t: C.jokic2 - 0.45, x: P.madrid[0] + 45, y: P.madrid[1] - 10, z: 2.3},
    {t: C.jokic2 + 0.15, x: P.belgrade[0], y: P.belgrade[1], z: 2.7},
    {t: C.giannis2 - 0.3, x: P.belgrade[0], y: P.belgrade[1] + 10, z: 2.7},
    {t: C.giannis2 + 0.25, x: P.athens[0], y: P.athens[1], z: 2.7},
    {t: C.wemby - 0.3, x: P.athens[0], y: P.athens[1] - 10, z: 2.7},
    {t: C.wemby + 0.3, x: P.nanterre[0] + 20, y: P.nanterre[1] + 40, z: 2.5},
    {t: C.different - 0.15, x: P.nanterre[0] + 20, y: P.nanterre[1] + 40, z: 2.45},
    {t: C.different + 0.55, x: eu[0] - 20, y: eu[1] + 70, z: 1.3},
    {t: C.look + 0.2, x: eu[0] - 10, y: eu[1] + 70, z: 1.36},
    {t: C.read, x: eu[0], y: eu[1] + 70, z: 3.2},
    {t: C.germany - 0.05, x: P.berlin[0] - 30, y: P.berlin[1] + 60, z: 2.2},
    {t: C.stage - 0.35, x: P.berlin[0] - 20, y: P.berlin[1] + 60, z: 2.1},
    {t: C.stage + 0.6, x: (P.nba[0] + eu[0]) / 2, y: (P.nba[1] + eu[1]) / 2 + 40, z: 0.36},
    {t: total, x: (P.nba[0] + eu[0]) / 2 + 20, y: (P.nba[1] + eu[1]) / 2 + 40, z: 0.38},
  ];
  const cam = camAt(keys, t);
  // map vertical anchor: lower in the data scenes (space for big type above), centred in the journeys
  const focusY = t < C.where ? 1180 : t < C.jokic2 - 0.3 ? 720 : t < C.different ? 880 : t < C.read ? 1000 : t < C.stage ? 1150 : 1000;

  // country highlight per scene
  const hi: Record<string, number> = {};
  const H = (iso: string, a: number) => (hi[iso] = Math.max(hi[iso] ?? 0, a));
  const s70 = win(t, C.seventy, C.where + 0.6, 0.6, 0.5);
  ['FRA', 'DEU', 'SRB', 'GRC', 'SVN'].forEach((c) => H(c, 0.55 * s70));
  H('ESP', win(t, C.luka - 0.3, C.jokic2 + 0.2, 0.5, 0.4));
  H('SRB', win(t, C.jokic2 - 0.1, C.giannis2 + 0.3, 0.3, 0.3));
  H('GRC', win(t, C.giannis2 - 0.1, C.wemby + 0.3, 0.3, 0.3));
  H('FRA', win(t, C.wemby - 0.1, C.different + 0.4, 0.3, 0.3));
  const jour = win(t, C.different, C.read, 0.4, 0.4);
  ['ESP', 'SRB', 'GRC', 'FRA'].forEach((c) => H(c, 0.6 * jour));
  H('DEU', win(t, C.germany - 0.1, C.stage + 0.3, 0.4, 0.4));
  H('USA', 0.8 * win(t, C.stage + 0.2, total + 1, 0.6, 0.3));

  // map visibility: under the hook it fades in (arena -> map), dimmed behind the MVP plates, off during the 3D insert
  const inHook = t < C.from - 0.25;
  const mapA = inHook ? eo((t - (C.bball - 0.2)) / 0.7) : t < C.seventy - 0.5 ? 0.35 : t < C.read ? 1 : t < clipEnd - 0.05 ? 0 : 1;

  // ---------------------------------------------------------------- scene A: hook over the 3D arena
  const hookA = 1 - eo((t - (C.from - 0.5)) / 0.45);
  const stopK = eo((t - C.stop + 0.02) / 0.16);
  const shake = t > C.stop && t < C.stop + 0.18 ? Math.sin(t * 120) * 6 * (1 - (t - C.stop) / 0.18) : 0;

  // ---------------------------------------------------------------- scene B: MVP plates
  const MVP: {y: string; who: string; full: string; c?: 'GRC' | 'SRB'; eu: boolean; note?: string}[] = [
    {y: '2019', who: 'GIANNIS', full: 'ANTETOKOUNMPO', c: 'GRC', eu: true},
    {y: '2020', who: 'GIANNIS', full: 'ANTETOKOUNMPO', c: 'GRC', eu: true},
    {y: '2021', who: 'JOKIĆ', full: 'NIKOLA', c: 'SRB', eu: true},
    {y: '2022', who: 'JOKIĆ', full: 'NIKOLA', c: 'SRB', eu: true},
    {y: '2023', who: 'EMBIID', full: 'BORN IN CAMEROON', eu: false},
    {y: '2024', who: 'JOKIĆ', full: 'NIKOLA', c: 'SRB', eu: true},
  ];
  const bOn = win(t, C.from - 0.15, C.seventy + 0.15, 0.3, 0.01);
  const collapse = eio((t - (C.seventy - 0.45)) / 0.5); // five gold plates converge into the 70

  // ---------------------------------------------------------------- render
  const zoomTrial = props.trial ? 1.03 : 1;
  return (
    <AbsoluteFill style={{backgroundColor: NAVY, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${zoomTrial})`, filter: props.trial ? 'saturate(1.08) contrast(1.05)' : undefined}}>
        {/* A. NBA-arena-inspired opening: our own 3D arena (payoff of the 3D insert), blurred and dark */}
        {props.clip3d && t < C.from + 0.2 && (
          <AbsoluteFill style={{opacity: hookA, transform: `scale(${1.18 - 0.08 * clamp(t / 3)})`, filter: 'blur(5px) brightness(0.42) saturate(0.85)'}}>
            <OffthreadVideo src={staticFile(props.clip3d)} startFrom={Math.round(4.6 * fps)} muted style={{width: 1080, height: 1920}} />
          </AbsoluteFill>
        )}

        {/* the map (one continuous camera for the whole film) */}
        {mapA > 0 && (
          <MapLayer cam={cam} focusY={focusY} hi={hi} dim={mapA}>
            {/* 70: dots on the countries named in the verified release coverage + arcs heading west to the NBA */}
            {s70 > 0 &&
              (['paris', 'berlin', 'belgrade', 'athens', 'ljubljana'] as const).map((k, i) => {
                const a = eo((t - (C.seventy + 0.25 + i * 0.12)) / 0.3) * s70;
                const prog = clamp((t - (C.seventy + 0.5 + i * 0.1)) / 1.6);
                const end = mid(P[k], P.newyork, 0.55);
                return (
                  <g key={k} opacity={a}>
                    <path d={arcPath(P[k], end, 0.22)} fill="none" stroke={GOLD} strokeWidth={3 / cam.z} strokeDasharray="1600" strokeDashoffset={1600 * (1 - prog)} opacity={0.75} />
                    <Pin p={P[k]} z={cam.z} a={1} pulse={(t * 0.8 + i * 0.2) % 1} size={0.9} />
                  </g>
                );
              })}
            {/* Luka: Madrid */}
            <Pin p={P.madrid} z={cam.z} a={win(t, C.luka - 0.2, C.read, 0.4, 0.3)} label={t < C.jokic2 ? 'MADRID' : 'SPAIN'} pulse={(t * 0.7) % 1} />
            {/* journeys: trail Madrid -> Belgrade -> Athens -> Nanterre */}
            {[
              ['madrid', 'belgrade', C.jokic2 - 0.4],
              ['belgrade', 'athens', C.giannis2 - 0.25],
              ['athens', 'nanterre', C.wemby - 0.25],
            ].map(([a, b, t0]) => {
              const prog = clamp((t - (t0 as number)) / 0.6);
              return prog > 0 && t < C.read ? (
                <path key={a as string} d={arcPath(P[a as string], P[b as string], 0.18)} fill="none" stroke={GOLD} strokeWidth={4 / cam.z} strokeDasharray={`${18 / cam.z} ${12 / cam.z}`} opacity={0.85 * prog} />
              ) : null;
            })}
            <Pin p={P.belgrade} z={cam.z} a={win(t, C.jokic2 - 0.1, C.read, 0.3, 0.3)} label={t > C.different ? 'SERBIA' : 'BELGRADE'} pulse={(t * 0.7 + 0.3) % 1} />
            <Pin p={P.athens} z={cam.z} a={win(t, C.giannis2 - 0.1, C.read, 0.3, 0.3)} label={t > C.different ? 'GREECE' : 'ATHENS'} pulse={(t * 0.7 + 0.6) % 1} />
            <Pin p={P.nanterre} z={cam.z} a={win(t, C.wemby - 0.1, C.read, 0.3, 0.3)} label={t > C.different ? 'FRANCE' : 'PARIS REGION'} pulse={(t * 0.7 + 0.1) % 1} />
            {/* Germany */}
            <Pin p={P.berlin} z={cam.z} a={win(t, C.germany, C.stage + 0.4, 0.3, 0.3)} pulse={(t * 0.7) % 1} />
            {/* final: Europe -> NBA pathway */}
            {t > C.stage - 0.2 &&
              (['madrid', 'paris', 'ljubljana', 'belgrade', 'athens', 'berlin'] as const).map((k, i) => {
                const st = i === 0 ? C.stage + 0.5 : C.stars + (i - 1) * 0.12;
                const prog = eio((t - st) / 1.2);
                return prog > 0 ? (
                  <g key={k}>
                    <path d={arcPath(P[k], P.nba, 0.2)} fill="none" stroke={GOLD} strokeWidth={(i === 0 ? 5 : 3.5) / cam.z} strokeDasharray="4000" strokeDashoffset={4000 * (1 - prog)} opacity={0.85} />
                    <Pin p={P[k]} z={cam.z} a={eo((t - st + 0.2) / 0.3)} size={0.75} pulse={(t + i * 0.15) % 1} />
                  </g>
                ) : null;
              })}
            <Pin p={P.nba} z={cam.z} a={win(t, C.stage + 0.3, total + 1, 0.4, 0.2)} label="NBA" size={1.4} pulse={(t * 0.6) % 1} />
          </MapLayer>
        )}

        {/* dark gradients for type legibility */}
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.85) 0%, rgba(11,28,61,0) 30%, rgba(11,28,61,0) 70%, rgba(11,28,61,0.8) 100%)', opacity: t >= C.read - 0.3 && t < clipEnd ? 0.55 : 1}} />

        {/* A. hook typography */}
        {t < C.from + 0.3 && (
          <AbsoluteFill style={{opacity: hookA, transform: `translateX(${shake}px)`}}>
            <Txt y={520} size={300} a={stopK} rise={(1 - stopK) * 40} ls={6}>
              STOP
            </Txt>
            <Txt y={850} size={104} a={eo((t - C.over + 0.02) / 0.18)} rise={(1 - eo((t - C.over) / 0.25)) * 24} ls={4}>
              OVERLOOKING
            </Txt>
            <Txt y={975} size={132} color={GOLD} a={eo((t - C.euro + 0.02) / 0.18)} rise={(1 - eo((t - C.euro) / 0.25)) * 24} ls={3}>
              EUROPEAN
            </Txt>
            <Txt y={1118} size={132} a={eo((t - C.bball + 0.02) / 0.18)} rise={(1 - eo((t - C.bball) / 0.25)) * 24} ls={3}>
              BASKETBALL
            </Txt>
            <div style={{position: 'absolute', left: 340, right: 340, top: 1275, height: 6, background: GOLD, transform: `scaleX(${eo((t - C.bball) / 0.5)})`}} />
          </AbsoluteFill>
        )}

        {/* B. five of six MVP awards */}
        {bOn > 0 && (
          <AbsoluteFill style={{opacity: bOn}}>
            <Txt y={200} size={42} font={BODY} weight={800} color={GOLD} ls={6} a={eo((t - C.from) / 0.3) * (1 - collapse)}>
              NBA MVP · 2019–2024
            </Txt>
            {/* 5/6 counter */}
            <div style={{position: 'absolute', left: 0, right: 0, top: 255, textAlign: 'center', opacity: eo((t - C.five) / 0.25) * (1 - collapse), transform: `scale(${1 + 0.18 * (1 - eo((t - C.five) / 0.35))})`}}>
              <span style={{fontFamily: DISPLAY, fontSize: 230, color: GOLD, letterSpacing: 4, textShadow: '0 8px 30px rgba(0,0,0,0.6)'}}>5</span>
              <span style={{fontFamily: DISPLAY, fontSize: 150, color: WHITE, opacity: 0.9, margin: '0 18px'}}>/</span>
              <span style={{fontFamily: DISPLAY, fontSize: 230, color: WHITE, letterSpacing: 4}}>6</span>
            </div>
            <Txt y={548} size={32} font={BODY} weight={800} ls={4} a={eo((t - C.mvpAw) / 0.3) * (1 - collapse)}>
              EUROPEAN-BORN NBA MVPs · 2019–2024
            </Txt>
            {MVP.map((m, i) => {
              const yIn = eo((t - (C.from + 0.1 + i * 0.22)) / 0.3);
              const nameIn = eo((t - (C.born + i * 0.14)) / 0.25);
              const gold = m.eu ? eo((t - (C.born + 0.9 + i * 0.1)) / 0.3) : 0;
              const giannisH = win(t, C.giannis, C.jokic, 0.15, 0.15);
              const jokicH = win(t, C.jokic, C.seventy - 0.5, 0.15, 0.2);
              const focus = m.who === 'GIANNIS' ? giannisH : m.who === 'JOKIĆ' ? jokicH : 0;
              const dimOthers = Math.max(giannisH, jokicH) * (1 - focus);
              const rowY = 630 + i * 138;
              // collapse: European plates fly to the centre (where the 70 appears), Embiid fades
              const cy = 700 - rowY;
              const ty = m.eu ? cy * collapse : 0;
              const sc = m.eu ? 1 - 0.85 * collapse : 1;
              return (
                <div
                  key={m.y}
                  style={{
                    position: 'absolute', left: 90, right: 90, top: rowY, height: 118, borderRadius: 14, display: 'flex', alignItems: 'center',
                    padding: '0 30px', gap: 26, opacity: yIn * (1 - 0.6 * dimOthers) * (m.eu ? 1 - collapse * 0.7 : 1 - collapse),
                    transform: `translate(${(1 - yIn) * -60}px, ${ty}px) scale(${sc * (1 + 0.04 * focus)})`,
                    background: m.eu ? `linear-gradient(90deg, rgba(201,162,77,${0.12 + 0.55 * gold + 0.2 * focus}), rgba(18,41,77,0.88))` : 'rgba(40,48,66,0.85)',
                    border: `3px solid ${m.eu ? `rgba(201,162,77,${0.25 + 0.75 * gold})` : 'rgba(138,148,168,0.45)'}`,
                    boxShadow: focus > 0 ? `0 0 ${40 * focus}px rgba(201,162,77,0.55)` : '0 8px 24px rgba(0,0,0,0.35)',
                  }}
                >
                  <div style={{fontFamily: DISPLAY, fontSize: 72, color: m.eu ? (gold > 0.5 ? NAVY : WHITE) : GREY, width: 170, letterSpacing: 2}}>{m.y}</div>
                  <div style={{flex: 1, opacity: nameIn, transform: `translateX(${(1 - nameIn) * 30}px)`}}>
                    <div style={{fontFamily: DISPLAY, fontSize: 64, color: m.eu ? WHITE : GREY, letterSpacing: 2, lineHeight: 1}}>{m.who}</div>
                    <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 22, color: m.eu ? 'rgba(255,255,255,0.78)' : GREY, letterSpacing: 3, marginTop: 4}}>{m.full}</div>
                  </div>
                  <div style={{opacity: nameIn}}>{m.c ? <Flag c={m.c} w={84} /> : <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 22, color: GREY, letterSpacing: 2}}>NOT EUROPEAN-BORN</div>}</div>
                </div>
              );
            })}
          </AbsoluteFill>
        )}

        {/* C. 70 European players */}
        {t > C.seventy - 0.5 && t < C.where + 0.5 && (
          <AbsoluteFill style={{opacity: win(t, C.seventy - 0.25, C.where + 0.1, 0.3, 0.35)}}>
            <div style={{position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center', fontFamily: DISPLAY, fontSize: 430, lineHeight: 1, color: GOLD, letterSpacing: 6, transform: `scale(${0.55 + 0.45 * eo((t - (C.seventy - 0.35)) / 0.5)})`, textShadow: '0 12px 40px rgba(0,0,0,0.55)'}}>70</div>
            <Txt y={650} size={88} ls={4} a={eo((t - (C.seventy + 0.4)) / 0.3)} rise={(1 - eo((t - (C.seventy + 0.4)) / 0.35)) * 20}>
              EUROPEAN PLAYERS
            </Txt>
            <Txt y={760} size={34} font={BODY} weight={800} color={GOLD} ls={4} a={eo((t - C.rosters + 0.4) / 0.3)}>
              {'NBA OPENING-NIGHT ROSTERS · 2026–27'}
            </Txt>
          </AbsoluteFill>
        )}

        {/* question bridge (editorial line replaces the subtitle) */}
        {t > C.where - 0.2 && t < C.luka + 0.3 && (
          <AbsoluteFill style={{opacity: win(t, C.where - 0.05, C.luka - 0.12, 0.2, 0.18)}}>
            <Txt y={300} size={110} ls={3} rise={(1 - eo((t - C.where) / 0.4)) * 20}>
              {'WHERE DID THEY'}
            </Txt>
            <Txt y={420} size={110} color={GOLD} ls={3} a={eo((t - (C.where + 0.5)) / 0.25)}>
              {'LEARN THE GAME?'}
            </Txt>
          </AbsoluteFill>
        )}

        {/* D. Luka timeline */}
        {t > C.luka - 0.3 && t < C.jokic2 + 0.2 && (
          <AbsoluteFill style={{opacity: win(t, C.luka - 0.04, C.jokic2 + 0.05, 0.25, 0.25)}}>
            <Txt y={190} size={36} font={BODY} weight={800} color={GOLD} ls={6}>
              {'FROM MADRID TO THE NBA'}
            </Txt>
            <Txt y={258} size={146} ls={3}>
              LUKA DONČIĆ
            </Txt>
            <Txt y={410} size={28} font={BODY} weight={700} color="rgba(255,255,255,0.8)" ls={4}>
              {'BORN IN LJUBLJANA, SLOVENIA · 1999'}
            </Txt>
            {(() => {
              const nodes = [
                {big: '13', l1: 'JOINS REAL MADRID', l2: '2012', at: C.thirteen, gold: false},
                {big: '16', l1: 'FIRST-TEAM DEBUT', l2: '2015', at: C.sixteen, gold: false},
                {big: 'MVP', l1: 'EUROLEAGUE MVP', l2: '2018', at: C.elmvp, gold: true},
                {big: 'NBA', l1: 'DRAFTED', l2: '2018', at: C.before + 0.15, gold: false},
              ];
              const X = [175, 405, 645, 890];
              const Y = 1310;
              const lineP = (k: number) => clamp((t - nodes[k].at + 0.25) / 0.4);
              return (
                <>
                  <div style={{position: 'absolute', left: X[0], width: X[3] - X[0], top: Y - 3, height: 6, background: 'rgba(255,255,255,0.22)', borderRadius: 3}} />
                  <div style={{position: 'absolute', left: X[0], width: (X[1] - X[0]) * lineP(1) + (X[2] - X[1]) * lineP(2) + (X[3] - X[2]) * clamp((t - C.elmvp - 0.4) / 0.5), top: Y - 3, height: 6, background: GOLD, borderRadius: 3}} />
                  {nodes.map((n, i) => {
                    const a = eo((t - n.at + 0.05) / 0.25);
                    const isNba = n.big === 'NBA';
                    const lit = isNba ? eo((t - C.elmvp - 0.7) / 0.3) : 1;
                    return (
                      <div key={i} style={{position: 'absolute', left: X[i] - 120, width: 240, top: Y - 150, textAlign: 'center', opacity: a, transform: `translateY(${(1 - a) * 20}px)`}}>
                        <div style={{fontFamily: DISPLAY, fontSize: n.big.length > 2 ? 86 : 112, color: n.gold ? GOLD : isNba ? (lit > 0.5 ? WHITE : GREY) : WHITE, lineHeight: 1, height: 118, textShadow: '0 6px 20px rgba(0,0,0,0.6)'}}>{n.big}</div>
                        <div style={{margin: '18px auto 0', width: 30, height: 30, borderRadius: 15, background: n.gold ? GOLD : isNba && lit < 0.5 ? NAVY2 : WHITE, border: `4px solid ${GOLD}`, boxShadow: n.gold ? '0 0 30px rgba(201,162,77,0.9)' : undefined}} />
                        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 24, color: n.gold ? GOLD : WHITE, letterSpacing: 1.5, marginTop: 16, lineHeight: 1.25}}>{n.l1}</div>
                        <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 24, color: 'rgba(255,255,255,0.7)', letterSpacing: 2}}>{n.l2}</div>
                      </div>
                    );
                  })}
                </>
              );
            })()}
          </AbsoluteFill>
        )}

        {/* E. three different journeys */}
        {(
          [
            {at: C.jokic2, end: C.giannis2, name: 'NIKOLA JOKIĆ', c: 'SRB' as const, country: 'SERBIA', club: 'MEGA BASKET · 2012–15'},
            {at: C.giannis2, end: C.wemby, name: 'GIANNIS ANTETOKOUNMPO', c: 'GRC' as const, country: 'GREECE', club: 'FILATHLITIKOS · 2012–13'},
            {at: C.wemby, end: C.different, name: 'VICTOR WEMBANYAMA', c: 'FRA' as const, country: 'FRANCE', club: 'NANTERRE · ASVEL · METROPOLITANS 92'},
          ]
        ).map((j) =>
          t > j.at - 0.25 && t < j.end + 0.25 ? (
            <AbsoluteFill key={j.name} style={{opacity: win(t, j.at - 0.12, j.end + 0.05, 0.18, 0.18)}}>
              <div style={{position: 'absolute', left: 0, right: 0, top: 200, display: 'flex', justifyContent: 'center', gap: 22, alignItems: 'center'}}>
                <Flag c={j.c} w={96} />
                <div style={{fontFamily: DISPLAY, fontSize: 92, color: GOLD, letterSpacing: 4}}>{j.country}</div>
              </div>
              <Txt y={350} size={j.name.length > 16 ? 92 : 118} ls={2} rise={(1 - eo((t - j.at) / 0.3)) * 18}>
                {j.name}
              </Txt>
              <Txt y={j.name.length > 16 ? 470 : 495} size={30} font={BODY} weight={800} ls={3} color="rgba(255,255,255,0.85)">
                {j.club}
              </Txt>
            </AbsoluteFill>
          ) : null,
        )}
        {t > C.different - 0.2 && t < C.read && (
          <AbsoluteFill style={{opacity: win(t, C.different, C.read - 0.1, 0.25, 0.3)}}>
            <Txt y={230} size={112} ls={3}>
              DIFFERENT
            </Txt>
            <Txt y={350} size={112} color={GOLD} ls={3}>
              JOURNEYS
            </Txt>
          </AbsoluteFill>
        )}

        {/* F. the 3D fundamentals (original E2A 3D, one validated 4v4 possession) */}
        {props.clip3d && (
          <Sequence from={Math.round(props.clip3dAt * fps)} durationInFrames={Math.max(1, Math.round((clipEnd - props.clip3dAt) * fps))}>
            <AbsoluteFill style={{opacity: eo((t - props.clip3dAt) / 0.3)}}>
              <OffthreadVideo src={staticFile(props.clip3d)} muted style={{width: 1080, height: 1920}} />
              <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.75) 0%, rgba(11,28,61,0) 22%, rgba(11,28,61,0) 70%, rgba(11,28,61,0.82) 92%)'}} />
            </AbsoluteFill>
          </Sequence>
        )}
        {[
          {at: C.read, end: C.move, n: '01', l: 'READ THE GAME'},
          {at: C.move, end: C.make, n: '02', l: 'MOVE WITHOUT THE BALL'},
          {at: C.make, end: clipEnd, n: '03', l: 'MAKE THE RIGHT DECISION'},
        ].map((s) =>
          t > s.at - 0.1 && t < s.end + 0.1 ? (
            <div key={s.n} style={{position: 'absolute', left: 0, right: 0, top: 215, display: 'flex', justifyContent: 'center', opacity: win(t, s.at - 0.05, s.end, 0.15, 0.12)}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 18, background: 'rgba(11,28,61,0.88)', border: `3px solid ${GOLD}`, borderRadius: 14, padding: '14px 30px', transform: `translateY(${(1 - eo((t - s.at) / 0.25)) * -16}px)`}}>
                <span style={{fontFamily: DISPLAY, fontSize: 56, color: GOLD}}>{s.n}</span>
                <span style={{fontFamily: DISPLAY, fontSize: 64, color: WHITE, letterSpacing: 2}}>{s.l}</span>
              </div>
            </div>
          ) : null,
        )}

        {/* G. Germany: two titles */}
        {t > C.germany - 0.1 && t < C.stage + 0.4 && (
          <AbsoluteFill style={{opacity: win(t, C.germany - 0.05, C.stage + 0.2, 0.2, 0.3)}}>
            <div style={{position: 'absolute', left: 0, right: 0, top: 200, display: 'flex', justifyContent: 'center', gap: 22, alignItems: 'center'}}>
              <Flag c="DEU" w={110} />
              <div style={{fontFamily: DISPLAY, fontSize: 120, color: WHITE, letterSpacing: 4}}>GERMANY</div>
            </div>
            {[
              {at: C.wc, y: 430, yr: '2023', ev: 'FIBA WORLD CUP'},
              {at: C.eb + 0.2, y: 800, yr: '2025', ev: 'EUROBASKET'},
            ].map((c) => {
              const a = eo((t - c.at) / 0.3);
              return (
                <div key={c.yr} style={{position: 'absolute', left: 120, right: 120, top: c.y, height: 320, borderRadius: 22, background: 'linear-gradient(160deg, rgba(18,41,77,0.95), rgba(11,28,61,0.95))', border: `3px solid ${GOLD}`, display: 'flex', alignItems: 'center', gap: 30, padding: '0 40px', opacity: a, transform: `scale(${0.9 + 0.1 * a})`, boxShadow: '0 20px 50px rgba(0,0,0,0.5)'}}>
                  <Trophy size={180} />
                  <div>
                    <div style={{fontFamily: DISPLAY, fontSize: 120, color: GOLD, lineHeight: 1}}>{c.yr}</div>
                    <div style={{fontFamily: DISPLAY, fontSize: 56, color: WHITE, letterSpacing: 2, lineHeight: 1.1}}>{c.ev}</div>
                    <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 28, color: 'rgba(255,255,255,0.8)', letterSpacing: 5, marginTop: 8}}>CHAMPIONS</div>
                  </div>
                </div>
              );
            })}
          </AbsoluteFill>
        )}

        {/* H. final statement */}
        {t > C.stage && (
          <AbsoluteFill>
            <Txt y={240} size={42} font={BODY} weight={800} color={GOLD} ls={6} a={win(t, C.stage + 0.3, C.learn - 0.1, 0.3, 0.3)}>
              {'EUROPE → NBA'}
            </Txt>
            <AbsoluteFill style={{opacity: eo((t - C.learn + 0.05) / 0.3)}}>
              <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(11,28,61,0.55), rgba(11,28,61,0.92))'}} />
              <Txt y={600} size={140} ls={4} rise={(1 - eo((t - C.learn) / 0.35)) * 20}>
                LEARN THE
              </Txt>
              <Txt y={750} size={150} color={GOLD} ls={2} a={eo((t - (C.learn + 0.25)) / 0.25)} rise={(1 - eo((t - C.learn - 0.25) / 0.35)) * 20}>
                EUROPEAN WAY
              </Txt>
              <div style={{position: 'absolute', left: 0, right: 0, top: 1000, display: 'flex', justifyContent: 'center', opacity: eo((t - (C.learn + 0.5)) / 0.3)}}>
                <Img src={staticFile(LOGO)} style={{width: 230}} />
              </div>
            </AbsoluteFill>
          </AbsoluteFill>
        )}

        {props.cover && (
          <>
            <Txt y={1480} size={120} ls={3}>
              {"EUROPE'S"}
            </Txt>
            <Txt y={1600} size={120} color={GOLD} ls={3}>
              NBA IMPACT
            </Txt>
          </>
        )}
        {!props.cover && <PremiumSubtitles
          words={subWords}
          t={t}
          keys={['STOP', '5', '6', '70', '13', '16', 'EuroLeague', 'Serbia', 'Greece', 'French', 'skills', 'Read the game', 'Move without the ball', 'right decision', 'extra pass', 'Germany', 'biggest stage', 'stars']}
          hideRanges={[
            [0, C.from - 0.05],
            [C.where - 0.05, C.luka - 0.03],
            [C.different - 0.05, C.look - 0.03],
            [C.learn - 0.05, total + 1],
          ]}
          y={1600}
          size={50}
          block
        />}
      </AbsoluteFill>
      <Audio src={staticFile(props.audio)} />
    </AbsoluteFill>
  );
};
