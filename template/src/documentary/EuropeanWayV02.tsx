// E2A — THE EUROPEAN WAY V02 (2026-12-07): "THE NBA'S EUROPEAN SECRET", complete cinematic and visual-storytelling overhaul.
// Same narration take and words as V01 (no new ElevenLabs credits). V01 (EuropeanWay.tsx) is untouched.
// New in V02: red STOP hook (concept A or B), real player photographs (Wikimedia Commons, CC BY / CC BY-SA, credited on
// screen; see public/european-way-v2/photos/PROVENANCE.json), MVP portrait timeline, E2A Player Spotlight, Luka in four
// shots, distinct country transitions, NBA mark (owner-supplied file, unmodified, editorial use), 70-player data story with
// three verified seasons, 3-shot cinematic 3D insert, Germany with photo + correct titles, fast montage ending that loops.
import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY} from '../theme';
import {PremiumSubtitles} from '../t3d/screen3d';
import {LOGO} from '../brand';
import {DISPLAY, NAVY, NAVY2, GOLD, WHITE, GREY, clamp, eo, eio, lerp, win, norm, makeCue, P, mid, camAt, arcPath, MapLayer, Pin, Txt, type Cam, type EWWord} from './EuropeanWay';
import {StopHook, PlayerCut, PhotoCredit, PortraitCard, FlagSweep, LeagueMark, AwardIcon, GlobeTrophy, CupTrophy, PathTracker, SpotText, STOP_RED, FlagX as Flag, type FlagCode} from './ewKit';

export type EuropeanWayV02Props = {
  words: EWWord[];
  audio: string;
  clip3d: string; // V02 3-shot insert (public/european-way-v2/ew3d-v02.mp4)
  clip3dAt: number;
  tail: number;
  hook: 'A' | 'B';
  previewHookOnly?: boolean; // hook comparison renders
  trial?: boolean;
  cover?: boolean;
};

const D = 'european-way-v2/';
const CUT = (k: string) => `${D}cut/${k}.png`;
const PHOTO = (k: string) => `${D}photos/${k}.jpg`;
const NBA = `${D}logos/nba.png`;
const CREDIT: Record<string, string> = {
  giannis: 'Photo: Erik Drost, CC BY 2.0',
  jokic: 'Photo: Erik Drost, CC BY 2.0',
  embiid: 'Photo: All-Pro Reels, CC BY-SA 2.0',
  luka_rm: 'Photo: Sakhalinio, CC BY-SA 4.0',
  luka_rm2: 'Photo: Sakhalinio, CC BY-SA 4.0',
  luka_nba: 'Photo: Erik Drost, CC BY 2.0',
  wemby_fr: 'Photo: Thomas S, CC BY-SA 2.0',
  wemby_nba: 'Photo: Daiei Onoguchi, CC BY 4.0',
  germany: 'Photo: Sandro Halank, CC BY-SA 4.0',
};

export const ewV02Duration = (p: EuropeanWayV02Props) => p.words[p.words.length - 1].end + p.tail;

/** map inset in a circle (own static camera) */
const MapInset: React.FC<{cx: number; cy: number; r: number; cam: Cam; iso: string; pin: [number, number]; label: string; a: number; t: number}> = ({cx, cy, r, cam, iso, pin, label, a, t}) =>
  a <= 0 ? null : (
    <div style={{position: 'absolute', left: cx - r, top: cy - r, width: 2 * r, height: 2 * r, borderRadius: r, overflow: 'hidden', border: `5px solid ${GOLD}`, opacity: a, transform: `scale(${0.85 + 0.15 * a})`, boxShadow: '0 18px 40px rgba(0,0,0,0.5)'}}>
      <div style={{position: 'absolute', left: r - 540, top: r - 960, width: 1080, height: 1920}}>
        <MapLayer cam={cam} focusY={960} hi={{[iso]: 1}} dim={1}>
          <Pin p={pin} z={cam.z} a={1} label={label} pulse={(t * 0.8) % 1} size={1.25} />
        </MapLayer>
      </div>
    </div>
  );

export const EuropeanWayV02: React.FC<EuropeanWayV02Props> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const cue = React.useMemo(() => makeCue(props.words), [props.words]);
  const C = React.useMemo(
    () => ({
      stop: cue('STOP'), over: cue('overlooking'), euro: cue('European basketball'), bball: cue('basketball'),
      from: cue('From twenty nineteen'), born: cue('European-born'), five: cue('five of six'), mvpAw: cue('NBA MVP awards'),
      giannis: cue('Giannis twice'), jokic: cue('Jokić three times'), seventy: cue('seventy'), made: cue('made NBA'), nbaR: cue('NBA opening-night'), rosters: cue('opening-night rosters'), season: cue('this season'),
      where: cue('So where'), luka: cue('Luka joined'), real: cue('Real Madrid'), thirteen: cue('thirteen'), first: cue('reached the first team'), sixteen: cue('sixteen'),
      before: cue('Before the NBA'), nbaL: cue('NBA', 2), elmvp: cue('EuroLeague MVP'), jokic2: cue('Jokić developed'), serbia: cue('Serbia'), giannis2: cue('Giannis played'), greece: cue('Greece'),
      wemby: cue('Wembanyama'), french: cue('French basketball'), different: cue('Different journeys'), look: cue('But look at the skills'), skills: cue('skills'), read: cue('Read the game'),
      move: cue('Move without the ball'), make: cue('Make the right decision'), extra: cue('the extra pass'), germany: cue('Germany even won'),
      wc: cue('twenty twenty-three World Cup'), eb: cue('the twenty twenty-five EuroBasket'), stage: cue('The NBA is the biggest stage'), nbaS: cue('NBA is the biggest'),
      stars: cue('Europe helps build the stars'), learn: cue('Learn the European Way'),
    }),
    [cue],
  );
  const total = ewV02Duration(props);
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

  // ---------------------------------------------------------------- scene boundaries
  const S = {
    hookEnd: C.from - 0.08,
    mvpEnd: C.seventy - 0.12,
    q: C.where - 0.1,
    lukaA: C.luka - 0.05, lukaB: C.real - 0.1, lukaC: C.first - 0.25, lukaD: C.before - 0.1,
    jok: C.jokic2 - 0.12, gia: C.giannis2 - 0.12, wem: C.wemby - 0.12, diff: C.different - 0.1,
    ger: C.germany - 0.05, stage: C.stage - 0.1, mont: C.stars - 0.05, end: C.learn - 0.08,
  };

  // ---------------------------------------------------------------- map camera
  const eu = P.europe;
  const keys: Cam[] = [
    {t: 0, x: eu[0], y: eu[1], z: 0.8},
    {t: C.seventy - 0.4, x: eu[0] - 30, y: eu[1] + 40, z: 0.95},
    {t: C.where - 0.2, x: eu[0] - 20, y: eu[1] + 50, z: 1.05},
    {t: C.luka + 0.3, x: eu[0] - 30, y: eu[1] + 50, z: 0.8},
    {t: S.lukaB + 0.15, x: P.madrid[0] + 20, y: P.madrid[1] - 10, z: 2.6},
    {t: S.lukaC, x: P.madrid[0] + 10, y: P.madrid[1] - 10, z: 3.0},
    {t: S.ger - 0.3, x: P.berlin[0], y: P.berlin[1], z: 0.9},
    {t: S.ger + 0.7, x: P.berlin[0] - 10, y: P.berlin[1] + 20, z: 2.6},
    {t: S.stage, x: P.berlin[0] - 10, y: P.berlin[1] + 30, z: 2.8},
    {t: S.stage + 0.9, x: (P.nba[0] + eu[0]) / 2, y: (P.nba[1] + eu[1]) / 2 + 40, z: 0.36},
    {t: total, x: (P.nba[0] + eu[0]) / 2 + 20, y: (P.nba[1] + eu[1]) / 2 + 40, z: 0.38},
  ];
  const cam = camAt(keys, t);
  const focusY = t < S.lukaA ? 930 : t < S.lukaC ? 1000 : t < S.stage ? 760 : 1050;
  const hi: Record<string, number> = {};
  const H = (iso: string, a: number) => (hi[iso] = Math.max(hi[iso] ?? 0, a));
  const s70 = win(t, S.mvpEnd, S.q + 0.3, 0.4, 0.4);
  ['SVN', 'SRB', 'GRC', 'FRA'].forEach((c, i) => H(c, s70 * eo((t - C.seventy - 0.5 - i * 0.15) / 0.3)));
  ['DEU', 'ESP', 'LTU', 'TUR', 'HRV', 'ITA', 'GBR', 'LVA'].forEach((c, i) => H(c, 0.35 * s70 * eo((t - C.made - i * 0.08) / 0.3)));
  H('ESP', win(t, S.lukaB - 0.1, S.lukaC + 0.2, 0.3, 0.3));
  H('DEU', win(t, S.ger, S.stage + 0.3, 0.4, 0.4));
  H('USA', 0.8 * win(t, S.stage + 0.4, total + 1, 0.6, 0.3));
  const mapA = t < S.mvpEnd - 0.1 ? 0 : t < S.lukaA ? 1 : t < S.lukaB - 0.1 ? 0 : t < S.lukaC + 0.1 ? 1 : t < S.ger - 0.1 ? 0 : t < S.mont ? 1 : 0;

  // ---------------------------------------------------------------- hook background: our own 3D arena, speed-ramped, cropped, blurred
  // source time (clip seconds) ramps slow -> fast: the low arena shot of the insert (clip 5.2 -> 7.9)
  const hookSrc = 5.2 + 0.25 * Math.min(t, 0.8) + (t > 0.8 ? 1.15 * (t - 0.8) : 0) * (t < 2.4 ? 1 : 0) + (t >= 2.4 ? 1.15 * 1.6 + 0.4 * (t - 2.4) : 0);
  const hookBgA = t < S.hookEnd ? 1 : 1 - eo((t - S.hookEnd) / 0.25);
  // loop: the last 0.45 s fades the same arena back in under the logo, so the end frame matches frame 0
  const loopA = eo((t - (total - 0.5)) / 0.45);
  const shake = t > C.stop && t < C.stop + 0.22 ? Math.sin(t * 130) * 9 * (1 - (t - C.stop) / 0.22) : 0;
  const flash = t > C.stop - 0.02 && t < C.stop + 0.1 ? 1 - (t - C.stop + 0.02) / 0.12 : 0;

  // ---------------------------------------------------------------- MVP
  const MVP: {y: string; who: string; k: string; c?: FlagCode; eu: boolean}[] = [
    {y: '2019', who: 'GIANNIS', k: 'giannis', c: 'GRC', eu: true},
    {y: '2020', who: 'GIANNIS', k: 'giannis', c: 'GRC', eu: true},
    {y: '2021', who: 'JOKIĆ', k: 'jokic', c: 'SRB', eu: true},
    {y: '2022', who: 'JOKIĆ', k: 'jokic', c: 'SRB', eu: true},
    {y: '2023', who: 'EMBIID', k: 'embiid', eu: false},
    {y: '2024', who: 'JOKIĆ', k: 'jokic', c: 'SRB', eu: true},
  ];
  const gridA = win(t, S.hookEnd - 0.05, C.giannis - 0.05, 0.25, 0.22);
  const giaA = win(t, C.giannis - 0.12, C.jokic - 0.02, 0.2, 0.15);
  const jokA = win(t, C.jokic - 0.1, S.mvpEnd + 0.05, 0.18, 0.2);

  // ---------------------------------------------------------------- 70 counter
  const n70 = Math.round(70 * eio((t - (C.seventy - 0.1)) / 0.9));

  // ---------------------------------------------------------------- render helpers
  const bgGrad = <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, ${NAVY2}, ${NAVY} 70%)`}} />;
  const vignette = <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />;
  const zoomTrial = props.trial ? 1.03 : 1;
  const hookOnly = props.previewHookOnly;

  return (
    <AbsoluteFill style={{backgroundColor: NAVY, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${zoomTrial}) translateX(${shake}px)`, filter: props.trial ? 'saturate(1.08) contrast(1.05)' : undefined}}>
        {bgGrad}

        {/* A. hook background (also the loop target at the very end) */}
        {(t < S.hookEnd + 0.3 || loopA > 0) && (
          <AbsoluteFill style={{opacity: t < S.hookEnd + 0.3 ? hookBgA : loopA}}>
            <Sequence from={frame - Math.round((t < S.hookEnd + 0.3 ? hookSrc : 5.2) * fps)} layout="none">
              <AbsoluteFill style={{transform: `scale(${1.32 - 0.06 * clamp(t / 3)})`, filter: 'blur(7px) brightness(0.38) saturate(0.8)'}}>
                <OffthreadVideo src={staticFile(props.clip3d)} muted style={{width: 1080, height: 1920}} />
              </AbsoluteFill>
            </Sequence>
            {vignette}
          </AbsoluteFill>
        )}

        {/* the map (continuous camera) */}
        {mapA > 0 && !hookOnly && (
          <MapLayer cam={cam} focusY={focusY} hi={hi} dim={mapA}>
            {s70 > 0 &&
              (['ljubljana', 'belgrade', 'athens', 'paris', 'berlin'] as const).map((k, i) => {
                const prog = clamp((t - (C.made + i * 0.12)) / 1.4);
                const end = mid(P[k], P.newyork, 0.6);
                return (
                  <g key={k} opacity={s70}>
                    <path d={arcPath(P[k], end, 0.22)} fill="none" stroke={GOLD} strokeWidth={3 / cam.z} strokeDasharray="1600" strokeDashoffset={1600 * (1 - prog)} opacity={0.75} />
                    <Pin p={P[k]} z={cam.z} a={eo((t - C.seventy - 0.4 - i * 0.12) / 0.3)} pulse={(t * 0.8 + i * 0.2) % 1} size={0.8} />
                  </g>
                );
              })}
            <Pin p={P.madrid} z={cam.z} a={win(t, S.lukaB, S.lukaC + 0.2, 0.3, 0.2)} label="MADRID" pulse={(t * 0.7) % 1} size={1.2} />
            <Pin p={P.berlin} z={cam.z} a={win(t, S.ger + 0.2, S.stage + 0.3, 0.3, 0.3)} pulse={(t * 0.7) % 1} size={1.2} />
            {t > S.stage &&
              (['madrid', 'paris', 'ljubljana', 'belgrade', 'athens', 'berlin'] as const).map((k, i) => {
                const prog = eio((t - (S.stage + 0.5 + i * 0.1)) / 1.1);
                return prog > 0 ? (
                  <g key={k}>
                    <path d={arcPath(P[k], P.nba, 0.2)} fill="none" stroke={GOLD} strokeWidth={4 / cam.z} strokeDasharray="4000" strokeDashoffset={4000 * (1 - prog)} opacity={0.85} />
                    <Pin p={P[k]} z={cam.z} a={1} size={0.75} pulse={(t + i * 0.15) % 1} />
                  </g>
                ) : null;
              })}
          </MapLayer>
        )}
        {mapA > 0 && !hookOnly && <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.9) 0%, rgba(11,28,61,0) 30%, rgba(11,28,61,0) 68%, rgba(11,28,61,0.85) 100%)', opacity: mapA}} />}

        {/* A. hook typography */}
        {t < S.hookEnd + 0.3 && (
          <AbsoluteFill style={{opacity: 1 - eo((t - S.hookEnd) / 0.22)}}>
            <StopHook t={t} at={C.stop} variant={props.hook} y={400} />
            <Txt y={900} size={100} a={eo((t - C.over + 0.02) / 0.15)} rise={(1 - eo((t - C.over) / 0.2)) * 30} ls={4}>
              OVERLOOKING
            </Txt>
            <Txt y={1020} size={140} color={GOLD} a={eo((t - C.euro + 0.02) / 0.15)} rise={(1 - eo((t - C.euro) / 0.2)) * 30} ls={3}>
              EUROPEAN
            </Txt>
            <Txt y={1170} size={140} a={eo((t - C.bball + 0.02) / 0.15)} rise={(1 - eo((t - C.bball) / 0.2)) * 30} ls={3}>
              BASKETBALL
            </Txt>
          </AbsoluteFill>
        )}
        {flash > 0 && <AbsoluteFill style={{background: STOP_RED, opacity: 0.35 * flash, mixBlendMode: 'screen'}} />}

        {!hookOnly && (
          <>
            {/* B1. MVP portrait timeline 2019-2024 */}
            {gridA > 0 && (
              <AbsoluteFill style={{opacity: gridA, transform: `scale(${1 + 0.06 * eio((t - (C.giannis - 0.4)) / 0.4)})`}}>
                <Txt y={170} size={40} font={BODY} weight={800} color={GOLD} ls={7} a={eo((t - S.hookEnd) / 0.3) * (1 - eo((t - C.five + 0.1) / 0.2))}>
                  NBA MVP · 2019–2024
                </Txt>
                {/* 5/6 counter */}
                <div style={{position: 'absolute', left: 0, right: 0, top: 140, textAlign: 'center', opacity: eo((t - C.five) / 0.2), transform: `scale(${1 + 0.25 * (1 - eo((t - C.five) / 0.3))})`}}>
                  <span style={{fontFamily: DISPLAY, fontSize: 250, color: GOLD, letterSpacing: 4, textShadow: '0 8px 30px rgba(0,0,0,0.6)'}}>5</span>
                  <span style={{fontFamily: DISPLAY, fontSize: 160, color: WHITE, opacity: 0.9, margin: '0 22px'}}>/</span>
                  <span style={{fontFamily: DISPLAY, fontSize: 250, color: WHITE, letterSpacing: 4}}>6</span>
                </div>
                <Txt y={445} size={34} font={BODY} weight={800} ls={4} a={eo((t - C.mvpAw) / 0.3)}>
                  NBA MVP AWARDS · EUROPEAN-BORN
                </Txt>
                {/* timeline rail */}
                <div style={{position: 'absolute', left: 90, right: 90, top: 1012, height: 6, borderRadius: 3, background: 'rgba(255,255,255,0.18)'}} />
                <div style={{position: 'absolute', left: 90, width: 900 * eio((t - C.from) / 2.0), top: 1012, height: 6, borderRadius: 3, background: GOLD}} />
                {MVP.map((m, i) => {
                  const col = i % 3, row = Math.floor(i / 3);
                  const x = 75 + col * 320, y = 540 + row * 500;
                  const enter = (t - (C.from + 0.05 + i * 0.3)) / 0.35;
                  const state = t < C.born + 0.2 + i * 0.1 ? 'neutral' : m.eu ? 'euro' : 'out';
                  const focus = m.who === 'GIANNIS' ? win(t, C.giannis - 0.6, C.giannis, 0.2, 0.1) : 0;
                  const award = m.eu ? eo((t - (C.mvpAw + i * 0.07)) / 0.25) : 0;
                  return (
                    <React.Fragment key={m.y}>
                      <PortraitCard src={CUT(m.k)} x={x} y={y} w={290} h={430} year={m.y} name={m.who} flag={m.c} state={state} a={1} enter={enter} focus={focus}
                        tag={!m.eu && state === 'out' ? 'NOT EUROPEAN-BORN' : undefined} objY={m.k === 'jokic' ? 6 : 0} />
                      {award > 0 && (
                        <div style={{position: 'absolute', left: x + 290 - 64, top: y + 430 - 120, opacity: award, transform: `scale(${0.6 + 0.4 * award})`}}>
                          <AwardIcon size={56} />
                        </div>
                      )}
                    </React.Fragment>
                  );
                })}
                <PhotoCredit text="Photos: Erik Drost (CC BY 2.0); All-Pro Reels (CC BY-SA 2.0)" a={1} />
              </AbsoluteFill>
            )}

            {/* B2. Giannis twice (spotlight, enters from the left over Greek stripes) */}
            {giaA > 0 && (
              <AbsoluteFill style={{opacity: giaA}}>
                <AbsoluteFill style={{background: `linear-gradient(115deg, ${NAVY} 0%, ${NAVY2} 60%, #0D5EAF 140%)`}} />
                <div style={{position: 'absolute', left: -40, top: 260, fontFamily: DISPLAY, fontSize: 330, color: 'rgba(255,255,255,0.06)', letterSpacing: 10, transform: `translateX(${(t - C.giannis) * 40}px)`}}>GIANNIS</div>
                <PlayerCut src={CUT('giannis')} x={360} bottom={1920} h={1520} enter={(t - C.giannis + 0.1) / 0.35} from="left" drift={(t - C.giannis) * 18} />
                <AbsoluteFill style={{background: 'linear-gradient(270deg, rgba(11,28,61,0.95) 0%, rgba(11,28,61,0.75) 38%, rgba(11,28,61,0) 62%)'}} />
                <div style={{position: 'absolute', right: 70, top: 520, textAlign: 'right'}}>
                  <div style={{display: 'flex', justifyContent: 'flex-end', marginBottom: 14}}><Flag c="GRC" w={110} /></div>
                  <div style={{fontFamily: DISPLAY, fontSize: 230, color: GOLD, lineHeight: 1}}>2×</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 80, color: WHITE, lineHeight: 1}}>NBA MVP</div>
                  <div style={{display: 'flex', justifyContent: 'flex-end', gap: 8, margin: '18px 0'}}>
                    {[0, 1].map((k) => <div key={k} style={{opacity: eo((t - C.giannis - 0.25 - k * 0.15) / 0.2)}}><AwardIcon size={70} /></div>)}
                  </div>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, color: WHITE, letterSpacing: 3}}>2019 · 2020</div>
                </div>
                <PhotoCredit text={CREDIT.giannis} />
              </AbsoluteFill>
            )}

            {/* B3. Jokic three times (diagonal wipe in from the right) */}
            {jokA > 0 && (
              <AbsoluteFill style={{opacity: jokA, clipPath: `polygon(${lerp(120, 0, eio((t - C.jokic + 0.1) / 0.3))}% 0, 100% 0, 100% 100%, ${lerp(140, -20, eio((t - C.jokic + 0.1) / 0.3))}% 100%)`}}>
                <AbsoluteFill style={{background: `linear-gradient(245deg, ${NAVY} 0%, ${NAVY2} 60%, #0C4076 140%)`}} />
                <div style={{position: 'absolute', left: 20, top: 260, fontFamily: DISPLAY, fontSize: 330, color: 'rgba(255,255,255,0.06)', letterSpacing: 10, transform: `translateX(${-(t - C.jokic) * 40}px)`}}>JOKIĆ</div>
                <PlayerCut src={CUT('jokic')} x={760} bottom={1920} h={1380} enter={(t - C.jokic + 0.05) / 0.35} from="right" drift={-(t - C.jokic) * 18} />
                <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(11,28,61,0.95) 0%, rgba(11,28,61,0.75) 38%, rgba(11,28,61,0) 62%)'}} />
                <div style={{position: 'absolute', left: 70, top: 520}}>
                  <div style={{marginBottom: 14}}><Flag c="SRB" w={110} /></div>
                  <div style={{fontFamily: DISPLAY, fontSize: 230, color: GOLD, lineHeight: 1}}>3×</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 80, color: WHITE, lineHeight: 1}}>NBA MVP</div>
                  <div style={{display: 'flex', gap: 8, margin: '18px 0'}}>
                    {[0, 1, 2].map((k) => <div key={k} style={{opacity: eo((t - C.jokic - 0.25 - k * 0.12) / 0.2)}}><AwardIcon size={70} /></div>)}
                  </div>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, color: WHITE, letterSpacing: 3}}>2021 · 2022 · 2024</div>
                </div>
                <PhotoCredit text={CREDIT.jokic} align="right" />
              </AbsoluteFill>
            )}

            {/* C. 70 European players: counter + NBA mark + season + three verified seasons + recognisable faces on the map */}
            {s70 > 0 && (
              <AbsoluteFill style={{opacity: win(t, S.mvpEnd, S.q + 0.05, 0.25, 0.3)}}>
                <div style={{position: 'absolute', left: 0, right: 0, top: 150, textAlign: 'center', fontFamily: DISPLAY, fontSize: 360, lineHeight: 1, color: GOLD, letterSpacing: 6, transform: `scale(${0.7 + 0.3 * eo((t - C.seventy + 0.1) / 0.4)})`, textShadow: '0 12px 40px rgba(0,0,0,0.55)'}}>{n70}</div>
                <Txt y={540} size={84} ls={4} a={eo((t - (C.seventy + 0.45)) / 0.25)}>EUROPEAN PLAYERS</Txt>
                <LeagueMark src={NBA} x={300} y={720} h={110} t={t} at={C.nbaR - 0.05} />
                <div style={{position: 'absolute', left: 390, top: 668, opacity: eo((t - C.rosters) / 0.25)}}>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 32, color: WHITE, letterSpacing: 3}}>OPENING-NIGHT ROSTERS</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 52, color: GOLD, letterSpacing: 2, opacity: eo((t - C.season) / 0.25)}}>SEASON 2026–27</div>
                </div>
                {/* recognisable players on their countries */}
                {([['luka_nba', 'ljubljana', 'SVN'], ['jokic', 'belgrade', 'SRB'], ['giannis', 'athens', 'GRC'], ['wemby_nba', 'paris', 'FRA']] as const).map(([k, city], i) => {
                  const p = P[city];
                  const sx = 540 + (p[0] - cam.x) * cam.z, sy = focusY + (p[1] - cam.y) * cam.z;
                  const a = eo((t - (C.made + 0.1 + i * 0.14)) / 0.25);
                  return a > 0 ? (
                    <div key={k} style={{position: 'absolute', left: sx - 62, top: sy - 150, width: 124, height: 124, borderRadius: 62, overflow: 'hidden', border: `4px solid ${GOLD}`, background: NAVY2, opacity: a, transform: `scale(${0.5 + 0.5 * a})`, boxShadow: '0 8px 20px rgba(0,0,0,0.6)'}}>
                      <Img src={staticFile(CUT(k))} style={{position: 'absolute', left: '50%', top: 4, width: k === 'wemby_nba' ? 200 : 190, transform: 'translateX(-50%)'}} />
                    </div>
                  ) : null;
                })}
                {/* three seasons */}
                {(() => {
                  const rows = [['2024–25', 61], ['2025–26', 71], ['2026–27', 70]] as const;
                  const a0 = eo((t - (C.rosters + 0.2)) / 0.3);
                  return a0 > 0 ? (
                    <div style={{position: 'absolute', left: 120, right: 120, top: 1250, opacity: a0}}>
                      {rows.map(([s, v], i) => {
                        const g = eio((t - (C.rosters + 0.3 + i * 0.18)) / 0.5);
                        const cur = i === 2;
                        return (
                          <div key={s} style={{display: 'flex', alignItems: 'center', gap: 18, height: 62}}>
                            <div style={{width: 170, fontFamily: BODY, fontWeight: 800, fontSize: 28, color: cur ? GOLD : 'rgba(255,255,255,0.75)', letterSpacing: 1}}>{s}</div>
                            <div style={{height: 30, width: (520 * v * g) / 71, background: cur ? GOLD : 'rgba(255,255,255,0.35)', borderRadius: 4}} />
                            <div style={{fontFamily: DISPLAY, fontSize: 40, color: cur ? GOLD : WHITE, opacity: g}}>{v}{i === 1 ? '  RECORD' : ''}</div>
                          </div>
                        );
                      })}
                    </div>
                  ) : null;
                })()}
                <PhotoCredit text="Photos: Erik Drost (CC BY 2.0); Daiei Onoguchi (CC BY 4.0) · Map: Natural Earth" />
              </AbsoluteFill>
            )}

            {/* question bridge */}
            {t > S.q - 0.1 && t < C.luka + 0.2 && (
              <AbsoluteFill style={{opacity: win(t, S.q, C.luka - 0.1, 0.2, 0.15)}}>
                <Txt y={330} size={116} ls={3} rise={(1 - eo((t - C.where) / 0.35)) * 24}>WHERE DID THEY</Txt>
                <Txt y={455} size={116} color={GOLD} ls={3} a={eo((t - (C.where + 0.6)) / 0.22)} rise={(1 - eo((t - C.where - 0.6) / 0.3)) * 24}>LEARN THE GAME?</Txt>
              </AbsoluteFill>
            )}

            {/* D. LUKA — four shots: portrait intro / Madrid map / first-team photo / European success -> NBA */}
            {t > S.lukaA - 0.1 && t < S.jok + 0.2 && (() => {
              const shotA = win(t, S.lukaA, S.lukaB + 0.05, 0.15, 0.15);
              const shotB = win(t, S.lukaB, S.lukaC, 0.15, 0.15);
              const shotC = win(t, S.lukaC, S.lukaD, 0.15, 0.15);
              const shotD = win(t, S.lukaD, S.jok, 0.15, 0.12);
              return (
                <AbsoluteFill>
                  {/* A: portrait intro */}
                  {shotA > 0 && (
                    <AbsoluteFill style={{opacity: shotA}}>
                      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, ${NAVY2}, ${NAVY} 75%)`}} />
                      <PlayerCut src={CUT('luka_rm2')} x={540} bottom={1500} h={1240 * (1 + 0.04 * (t - S.lukaA))} enter={(t - S.lukaA) / 0.3} />
                      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 55%, rgba(11,28,61,0.95) 78%)'}} />
                      <Txt y={1170} size={150} ls={3}>LUKA DONČIĆ</Txt>
                      <Txt y={1330} size={40} font={BODY} weight={800} color={GOLD} ls={7} a={eo((t - S.lukaA - 0.2) / 0.2)}>FROM MADRID TO THE NBA</Txt>
                      <PhotoCredit text={CREDIT.luka_rm2} />
                    </AbsoluteFill>
                  )}
                  {/* B: Madrid on the map + club identity (text, no crest) + age 13 */}
                  {shotB > 0 && (
                    <AbsoluteFill style={{opacity: shotB}}>
                      <div style={{position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', justifyContent: 'center', opacity: eo((t - C.real) / 0.2)}}>
                        <div style={{border: `3px solid ${WHITE}`, borderRadius: 12, padding: '10px 34px', fontFamily: DISPLAY, fontSize: 70, color: WHITE, letterSpacing: 6, background: 'rgba(11,28,61,0.8)'}}>REAL MADRID</div>
                      </div>
                      <div style={{position: 'absolute', left: 250, right: 250, top: 1130, padding: '10px 0 18px', borderRadius: 20, background: 'rgba(11,28,61,0.9)', border: `3px solid ${GOLD}`, textAlign: 'center', opacity: eo((t - C.thirteen + 0.05) / 0.2), transform: `scale(${1 + 0.2 * (1 - eo((t - C.thirteen) / 0.3))})`}}>
                        <span style={{fontFamily: DISPLAY, fontSize: 210, color: WHITE, lineHeight: 1}}>13</span>
                        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, color: GOLD, letterSpacing: 2}}>JOINS THE YOUTH SYSTEM · 2012</div>
                      </div>
                    </AbsoluteFill>
                  )}
                  {/* C: photo panel, first-team debut at 16 */}
                  {shotC > 0 && (
                    <AbsoluteFill style={{opacity: shotC}}>
                      {bgGrad}
                      <div style={{position: 'absolute', left: 90, right: 90, top: 300, height: 900, borderRadius: 22, overflow: 'hidden', border: `4px solid ${GOLD}`, boxShadow: '0 24px 60px rgba(0,0,0,0.6)', clipPath: `inset(0 ${100 - 100 * eio((t - S.lukaC) / 0.35)}% 0 0)`}}>
                        <Img src={staticFile(PHOTO('luka_rm'))} style={{position: 'absolute', width: '100%', top: -120, transform: `scale(${1.05 + 0.05 * (t - S.lukaC) / 2})`, transformOrigin: '50% 35%'}} />
                      </div>
                      <div style={{position: 'absolute', left: 0, right: 0, top: 1230, textAlign: 'center', opacity: eo((t - C.sixteen + 0.05) / 0.2)}}>
                        <span style={{fontFamily: DISPLAY, fontSize: 200, color: GOLD, lineHeight: 1}}>16</span>
                        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 32, color: WHITE, letterSpacing: 3}}>FIRST-TEAM DEBUT · 2015</div>
                      </div>
                      <PhotoCredit text={`${CREDIT.luka_rm} · Real Madrid, EuroLeague 2017`} />
                    </AbsoluteFill>
                  )}
                  {/* D: European success -> NBA */}
                  {shotD > 0 && (
                    <AbsoluteFill style={{opacity: shotD}}>
                      {bgGrad}
                      <div style={{position: 'absolute', right: 70, top: 340, textAlign: 'right', opacity: win(t, C.before - 0.05, C.elmvp - 0.05, 0.2, 0.15)}}>
                        <div style={{fontFamily: DISPLAY, fontSize: 84, color: WHITE, letterSpacing: 2, lineHeight: 1}}>BEFORE THE</div>
                        <div style={{display: 'flex', justifyContent: 'flex-end', margin: '18px 0 22px'}}>
                          <div style={{background: WHITE, borderRadius: 14, padding: 12, boxShadow: '0 12px 30px rgba(0,0,0,0.45)', transform: `scale(${0.7 + 0.3 * eo((t - C.nbaL + 0.05) / 0.3)})`, transformOrigin: 'right center', opacity: eo((t - C.nbaL + 0.05) / 0.15)}}>
                            <Img src={staticFile(NBA)} style={{height: 170, display: 'block'}} />
                          </div>
                        </div>
                        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 32, color: GOLD, letterSpacing: 5, opacity: eo((t - C.nbaL - 0.5) / 0.25)}}>EUROPE CAME FIRST</div>
                      </div>
                      <PlayerCut src={CUT('luka_rm2')} x={300} bottom={1920} h={1100} enter={(t - S.lukaD) / 0.3} from="left" a={1 - eo((t - C.elmvp - 0.75) / 0.3)} drift={(t - S.lukaD) * 10} />
                      <PlayerCut src={CUT('luka_nba')} x={720} bottom={1920} h={1250} enter={(t - C.elmvp - 0.75) / 0.35} from="right" a={eo((t - C.elmvp - 0.75) / 0.2)} />
                      <div style={{position: 'absolute', right: 60, top: 330, textAlign: 'right', opacity: eo((t - C.elmvp) / 0.2) * (1 - eo((t - C.elmvp - 0.8) / 0.2))}}>
                        <div style={{display: 'flex', justifyContent: 'flex-end'}}><CupTrophy size={150} /></div>
                        <div style={{fontFamily: DISPLAY, fontSize: 110, color: GOLD, lineHeight: 1}}>EUROLEAGUE</div>
                        <div style={{fontFamily: DISPLAY, fontSize: 110, color: WHITE, lineHeight: 1}}>MVP · 2018</div>
                        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, color: 'rgba(255,255,255,0.8)', letterSpacing: 2, marginTop: 10}}>+ EUROLEAGUE CHAMPION · FINAL FOUR MVP</div>
                      </div>
                      <div style={{position: 'absolute', left: 70, top: 700, opacity: eo((t - C.elmvp - 0.95) / 0.2)}}>
                        <div style={{fontFamily: DISPLAY, fontSize: 96, color: WHITE, lineHeight: 1}}>NBA</div>
                        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: GOLD, letterSpacing: 3}}>DRAFT · 2018</div>
                      </div>
                      <PhotoCredit text={t < C.elmvp + 0.8 ? CREDIT.luka_rm2 : CREDIT.luka_nba} />
                    </AbsoluteFill>
                  )}
                  <PathTracker
                    y={150}
                    a={win(t, S.lukaB, S.jok, 0.2, 0.12)}
                    steps={[
                      {label: 'MADRID', lit: eo((t - C.real) / 0.3)},
                      {label: 'EUROPEAN SUCCESS', lit: eo((t - C.elmvp) / 0.3)},
                      {label: 'NBA', lit: eo((t - C.elmvp - 0.8) / 0.3)},
                    ]}
                    markSrc={NBA}
                    markLit={eo((t - C.elmvp - 0.8) / 0.3)}
                  />
                </AbsoluteFill>
              );
            })()}

            {/* E. JOKIC (Serbian bands sweep), GIANNIS (Greek stripes), WEMBANYAMA (French panels, tall portrait) */}
            {t > S.jok - 0.1 && t < S.gia + 0.15 && (
              <AbsoluteFill style={{opacity: win(t, S.jok + 0.12, S.gia + 0.1, 0.05, 0.12)}}>
                <AbsoluteFill style={{background: `linear-gradient(160deg, ${NAVY2}, ${NAVY})`}} />
                <PlayerCut src={CUT('jokic')} x={790} bottom={1920} h={1250} enter={(t - S.jok - 0.15) / 0.35} from="right" drift={-(t - S.jok) * 14} />
                <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(11,28,61,0.95) 0%, rgba(11,28,61,0.75) 38%, rgba(11,28,61,0) 62%)'}} />
                <MapInset cx={250} cy={1130} r={190} cam={{t: 0, x: P.belgrade[0] + 45, y: P.belgrade[1], z: 3.0}} iso="SRB" pin={P.belgrade} label="BELGRADE" a={eo((t - C.serbia + 0.2) / 0.25)} t={t} />
                <SpotText name="NIKOLA JOKIĆ" country="SERBIA" flag="SRB" lines={['MEGA BASKET · 2012–15', 'DRAFTED 41ST · 2014']} x={70} y={300} align="left" t={t} at={S.jok + 0.15} />
                <PhotoCredit text={CREDIT.jokic} align="right" />
              </AbsoluteFill>
            )}
            <FlagSweep c="SRB" p={(t - (S.jok - 0.22)) / 0.5} />
            {t > S.gia - 0.1 && t < S.wem + 0.15 && (
              <AbsoluteFill style={{opacity: win(t, S.gia + 0.12, S.wem + 0.1, 0.05, 0.12)}}>
                <AbsoluteFill style={{background: `linear-gradient(200deg, ${NAVY2}, ${NAVY})`}} />
                <PlayerCut src={CUT('giannis')} x={300} bottom={1920} h={1300} enter={(t - S.gia - 0.15) / 0.35} from="left" drift={(t - S.gia) * 14} />
                <AbsoluteFill style={{background: 'linear-gradient(270deg, rgba(11,28,61,0.95) 0%, rgba(11,28,61,0.75) 38%, rgba(11,28,61,0) 62%)'}} />
                <MapInset cx={830} cy={1130} r={190} cam={{t: 0, x: P.athens[0] + 45, y: P.athens[1] - 10, z: 3.0}} iso="GRC" pin={P.athens} label="ATHENS" a={eo((t - C.greece + 0.2) / 0.25)} t={t} />
                <SpotText name="GIANNIS ANTETOKOUNMPO" country="GREECE" flag="GRC" lines={['FILATHLITIKOS · 2012–13', 'DRAFTED 15TH · 2013']} x={70} y={300} align="right" t={t} at={S.gia + 0.15} size={84} />
                <PhotoCredit text={CREDIT.giannis} />
              </AbsoluteFill>
            )}
            <FlagSweep c="GRC" p={(t - (S.gia - 0.22)) / 0.5} dir={-1} />
            {t > S.wem - 0.1 && t < S.diff + 0.15 && (
              <AbsoluteFill style={{opacity: win(t, S.wem + 0.12, S.diff + 0.1, 0.05, 0.12)}}>
                <AbsoluteFill style={{background: `linear-gradient(180deg, ${NAVY}, ${NAVY2})`}} />
                {/* vertical portrait: the tallest player gets the full frame height */}
                <PlayerCut src={CUT('wemby_fr')} x={720} bottom={1920} h={1820} enter={(t - S.wem - 0.12) / 0.4} from="bottom" drift={-(t - S.wem) * 8} />
                <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(11,28,61,0.95) 0%, rgba(11,28,61,0.75) 38%, rgba(11,28,61,0) 62%)'}} />
                <div style={{position: 'absolute', left: 60, top: 260}}>
                  <div style={{opacity: eo((t - S.wem - 0.1) / 0.2)}}><Flag c="FRA" w={100} /></div>
                  {['VICTOR', 'WEMBA-', 'NYAMA'].map((w, i) => (
                    <div key={w} style={{fontFamily: DISPLAY, fontSize: 118, color: WHITE, lineHeight: 1, marginTop: i === 0 ? 14 : 0, opacity: eo((t - S.wem - 0.15 - i * 0.07) / 0.22), textShadow: '0 6px 24px rgba(0,0,0,0.7)'}}>{w}</div>
                  ))}
                  <div style={{fontFamily: DISPLAY, fontSize: 60, color: GOLD, letterSpacing: 4, marginTop: 10, opacity: eo((t - S.wem - 0.4) / 0.2)}}>FRANCE</div>
                </div>
                {([['NANTERRE', '2019–21'], ['ASVEL', '2021–22'], ['METROPOLITANS 92', '2022–23']] as const).map(([club, yrs], i) => {
                  const a = eo((t - (C.french - 0.15 + i * 0.22)) / 0.22);
                  return (
                    <div key={club} style={{position: 'absolute', left: 60, top: 1000 + i * 108, opacity: a, transform: `translateX(${(1 - a) * -40}px)`, background: 'rgba(11,28,61,0.88)', border: `3px solid ${i === 2 ? GOLD : 'rgba(255,255,255,0.4)'}`, borderRadius: 12, padding: '10px 20px'}}>
                      <div style={{fontFamily: DISPLAY, fontSize: 44, color: WHITE, lineHeight: 1}}>{club}</div>
                      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 22, color: GOLD, letterSpacing: 2}}>{yrs}</div>
                    </div>
                  );
                })}
                <PhotoCredit text={`${CREDIT.wemby_fr} · Metropolitans 92, 2022`} align="right" />
              </AbsoluteFill>
            )}
            {/* France: three vertical panels drop */}
            {t > S.wem - 0.25 && t < S.wem + 0.35 && (
              <AbsoluteFill>
                {['#0055A4', WHITE, '#EF4135'].map((col, i) => {
                  const u = clamp((t - (S.wem - 0.22) - i * 0.05) / 0.4);
                  return <div key={col} style={{position: 'absolute', left: `${i * 33.34}%`, width: '33.4%', top: 0, bottom: 0, background: col, transform: `translateY(${(-1 + 2 * eio(u)) * 100}%)`}} />;
                })}
              </AbsoluteFill>
            )}

            {/* F. different journeys -> the skills (four strips split open onto the court) */}
            {t > S.diff - 0.1 && t < props.clip3dAt + 0.6 && (() => {
              const open = eio((t - (C.look + 0.3)) / 0.7);
              const strips = [['luka_nba', 'SVN'], ['jokic', 'SRB'], ['giannis', 'GRC'], ['wemby_nba', 'FRA']] as const;
              return (
                <AbsoluteFill style={{opacity: eo((t - S.diff) / 0.15)}}>
                  {/* the court waits behind the strips (first frame of the insert, frozen) */}
                  <Sequence from={frame} layout="none">
                    <AbsoluteFill style={{opacity: open}}>
                      <OffthreadVideo src={staticFile(props.clip3d)} muted style={{width: 1080, height: 1920}} />
                    </AbsoluteFill>
                  </Sequence>
                  {strips.map(([k, f], i) => {
                    const a = eo((t - (S.diff + i * 0.08)) / 0.25);
                    const dx = (i < 2 ? -1 : 1) * open * (i === 0 || i === 3 ? 620 : 900);
                    return (
                      <div key={k} style={{position: 'absolute', left: i * 270, top: 0, width: 270, height: 1920, overflow: 'hidden', background: i % 2 ? NAVY2 : NAVY, borderRight: i < 3 ? `3px solid ${GOLD}` : undefined, opacity: a, transform: `translate(${dx}px, ${(1 - a) * (i % 2 ? 80 : -80)}px)`}}>
                        <Img src={staticFile(CUT(k))} style={{position: 'absolute', left: '50%', top: 520, height: 1150, transform: 'translateX(-50%)'}} />
                        <div style={{position: 'absolute', left: 0, right: 0, top: 1440, display: 'flex', justifyContent: 'center'}}><Flag c={f} w={84} /></div>
                      </div>
                    );
                  })}
                  <div style={{position: 'absolute', left: 0, right: 0, top: 170, opacity: 1 - open}}>
                    <Txt y={0} size={120} ls={3}>DIFFERENT</Txt>
                    <Txt y={120} size={120} color={GOLD} ls={3} a={eo((t - (C.different + 0.15)) / 0.2)}>JOURNEYS</Txt>
                  </div>
                  <PhotoCredit text="Photos: Erik Drost (CC BY 2.0); Daiei Onoguchi (CC BY 4.0)" a={1 - open} />
                </AbsoluteFill>
              );
            })()}

            {/* G. the 3D fundamentals (3 shots, graphics tied to the action) */}
            <Sequence from={Math.round(props.clip3dAt * fps)} durationInFrames={Math.max(1, Math.round((clipEnd - props.clip3dAt) * fps))}>
              <AbsoluteFill>
                <OffthreadVideo src={staticFile(props.clip3d)} muted style={{width: 1080, height: 1920}} />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.78) 0%, rgba(11,28,61,0) 20%, rgba(11,28,61,0) 72%, rgba(11,28,61,0.85) 92%)'}} />
              </AbsoluteFill>
            </Sequence>
            {[
              {at: C.read, end: C.move, n: '01', l: 'READ THE GAME', s: 'SEE THE HELP COMING'},
              {at: C.move, end: C.make, n: '02', l: 'MOVE WITHOUT THE BALL', s: 'CUT INTO SPACE'},
              {at: C.make, end: clipEnd, n: '03', l: 'MAKE THE RIGHT DECISION', s: 'THE EXTRA PASS'},
            ].map((s) =>
              t > s.at - 0.1 && t < s.end + 0.1 ? (
                <div key={s.n} style={{position: 'absolute', left: 60, top: 170, opacity: win(t, s.at - 0.05, s.end, 0.12, 0.1)}}>
                  <div style={{display: 'flex', alignItems: 'center', gap: 18, transform: `translateX(${(1 - eo((t - s.at) / 0.25)) * -40}px)`}}>
                    <span style={{fontFamily: DISPLAY, fontSize: 92, color: GOLD, lineHeight: 1}}>{s.n}</span>
                    <div>
                      <div style={{fontFamily: DISPLAY, fontSize: 62, color: WHITE, letterSpacing: 2, lineHeight: 1}}>{s.l}</div>
                      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, color: GOLD, letterSpacing: 3, marginTop: 6}}>{s.s}</div>
                    </div>
                  </div>
                  <div style={{height: 5, width: 600, background: GOLD, marginTop: 14, transformOrigin: 'left', transform: `scaleX(${clamp((t - s.at) / (s.end - s.at))})`}} />
                </div>
              ) : null,
            )}

            {/* H. GERMANY: map -> photo -> two titles */}
            {t > S.ger - 0.1 && t < S.stage + 0.3 && (() => {
              const photoIn = eo((t - (C.germany + 0.55)) / 0.35);
              return (
                <AbsoluteFill style={{opacity: win(t, S.ger, S.stage + 0.15, 0.12, 0.25)}}>
                  <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(11,28,61,0) 30%, rgba(11,28,61,0.92) 62%)`, opacity: photoIn}} />
                  <PlayerCut src={CUT('germany')} x={760} bottom={1500} h={1120} enter={(t - (C.germany + 0.55)) / 0.35} from="right" a={photoIn} drift={-(t - C.germany) * 8} />
                  <div style={{position: 'absolute', left: 70, top: 200, display: 'flex', gap: 22, alignItems: 'center', opacity: eo((t - C.germany) / 0.2)}}>
                    <Flag c="DEU" w={120} />
                    <div style={{fontFamily: DISPLAY, fontSize: 132, color: WHITE, letterSpacing: 4}}>GERMANY</div>
                  </div>
                  {[
                    {at: C.wc, y: 1060, big: 'WORLD CHAMPIONS', yr: '2023', ev: 'FIBA BASKETBALL WORLD CUP', icon: <GlobeTrophy size={150} />},
                    {at: C.eb + 0.1, y: 1300, big: 'EUROPEAN CHAMPIONS', yr: '2025', ev: 'FIBA EUROBASKET', icon: <CupTrophy size={150} />},
                  ].map((c) => {
                    const a = eo((t - c.at) / 0.25);
                    return (
                      <div key={c.yr} style={{position: 'absolute', left: 70, right: 70, top: c.y, height: 210, borderRadius: 20, background: 'rgba(11,28,61,0.92)', border: `3px solid ${GOLD}`, display: 'flex', alignItems: 'center', gap: 26, padding: '0 30px', opacity: a, transform: `translateX(${(1 - a) * -80}px)`, boxShadow: '0 16px 40px rgba(0,0,0,0.5)'}}>
                        {c.icon}
                        <div>
                          <div style={{fontFamily: DISPLAY, fontSize: 64, color: WHITE, lineHeight: 1}}>{c.big}</div>
                          <div style={{display: 'flex', gap: 16, alignItems: 'baseline'}}>
                            <span style={{fontFamily: DISPLAY, fontSize: 72, color: GOLD, lineHeight: 1.1}}>{c.yr}</span>
                            <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 24, color: 'rgba(255,255,255,0.85)', letterSpacing: 2}}>{c.ev}</span>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                  <PhotoCredit text={`${CREDIT.germany} · Dennis Schröder, Germany, Aug 2023`} a={photoIn} />
                </AbsoluteFill>
              );
            })()}

            {/* I. the biggest stage: NBA mark */}
            {t > S.stage && t < S.mont + 0.2 && (
              <AbsoluteFill style={{opacity: win(t, S.stage, S.mont + 0.05, 0.2, 0.12)}}>
                <LeagueMark src={NBA} x={540} y={560} h={300} t={t} at={C.nbaS - 0.05} />
                <Txt y={800} size={92} ls={3} a={eo((t - C.stage - 0.6) / 0.25)}>THE BIGGEST STAGE</Txt>
              </AbsoluteFill>
            )}

            {/* J. montage: stars, court, national team, Europe (fast cuts on the beat of the line) */}
            {t > S.mont && t < S.end + 0.3 && (() => {
              const cuts = [
                {k: 'luka_nba', bg: '#0000FF'},
                {k: 'jokic', bg: '#0C4076'},
                {k: 'giannis', bg: '#0D5EAF'},
                {k: 'wemby_nba', bg: '#0055A4'},
                {k: 'court', bg: NAVY},
                {k: 'germany', bg: '#2A2410'},
                {k: 'map', bg: NAVY},
              ];
              const span = (S.end - S.mont) / cuts.length;
              const i = Math.min(cuts.length - 1, Math.floor((t - S.mont) / span));
              const lt = t - S.mont - i * span;
              const c = cuts[i];
              return (
                <AbsoluteFill style={{opacity: 1 - eo((t - S.end) / 0.25)}}>
                  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, ${c.bg}, ${NAVY} 80%)`}} />
                  {c.k === 'court' ? (
                    <Sequence from={frame - Math.round(6.6 * fps)} layout="none">
                      <AbsoluteFill style={{transform: `scale(${1.1 + 0.08 * lt})`}}>
                        <OffthreadVideo src={staticFile(props.clip3d)} muted style={{width: 1080, height: 1920}} />
                      </AbsoluteFill>
                    </Sequence>
                  ) : c.k === 'map' ? (
                    <MapLayer cam={{t: 0, x: P.europe[0], y: P.europe[1] + 30, z: 1.0 + 0.15 * lt}} focusY={960} hi={{SVN: 1, SRB: 1, GRC: 1, FRA: 1, DEU: 1, ESP: 0.6}} dim={1} />
                  ) : (
                    <PlayerCut src={CUT(c.k)} x={540} bottom={1920} h={1500 * (1.02 + 0.06 * lt)} enter={1} rim />
                  )}
                  <AbsoluteFill style={{background: WHITE, opacity: 0.25 * (1 - clamp(lt / 0.08))}} />
                  <Txt y={300} size={96} ls={4} a={eo((t - C.stars) / 0.2)}>EUROPE HELPS</Txt>
                  <Txt y={400} size={96} color={GOLD} ls={4} a={eo((t - C.stars - 0.5) / 0.2)}>BUILD THE STARS</Txt>
                </AbsoluteFill>
              );
            })()}

            {/* K. end card with momentum, then the loop back to the opening frame */}
            {t > S.end && (
              <AbsoluteFill>
                <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, ${NAVY2}, ${NAVY} 75%)`, opacity: 1 - loopA * 0.0}} />
                <AbsoluteFill style={{opacity: 1 - loopA}}>
                  <Txt y={560} size={150} ls={4} rise={(1 - eo((t - C.learn) / 0.3)) * 40}>LEARN THE</Txt>
                  <Txt y={720} size={160} color={GOLD} ls={2} a={eo((t - (C.learn + 0.2)) / 0.2)} rise={(1 - eo((t - C.learn - 0.2) / 0.3)) * 40}>EUROPEAN WAY</Txt>
                  <div style={{position: 'absolute', left: 0, right: 0, top: 960, display: 'flex', justifyContent: 'center', opacity: eo((t - (C.learn + 0.4)) / 0.2)}}>
                    <Img src={staticFile(LOGO)} style={{width: 260, transform: `scale(${1.25 - 0.25 * eo((t - C.learn - 0.4) / 0.35) + 0.04 * clamp((t - C.learn - 0.8) / 1.0)})`}} />
                  </div>
                  <div style={{position: 'absolute', left: 300, right: 300, top: 900, height: 5, background: GOLD, transform: `scaleX(${eo((t - C.learn - 0.3) / 0.4)})`}} />
                </AbsoluteFill>
              </AbsoluteFill>
            )}
            {/* the loop arena layer must sit above the end card */}
            {loopA > 0 && (
              <AbsoluteFill style={{opacity: loopA}}>
                <Sequence from={frame - Math.round(5.2 * fps)} layout="none">
                  <AbsoluteFill style={{transform: 'scale(1.32)', filter: 'blur(7px) brightness(0.38) saturate(0.8)'}}>
                    <OffthreadVideo src={staticFile(props.clip3d)} muted style={{width: 1080, height: 1920}} />
                  </AbsoluteFill>
                </Sequence>
                {vignette}
              </AbsoluteFill>
            )}

            {props.cover && (
              <>
                <Txt y={1450} size={120} ls={3}>{"THE NBA'S"}</Txt>
                <Txt y={1570} size={120} color={GOLD} ls={3}>EUROPEAN SECRET</Txt>
              </>
            )}
            {!props.cover && (
              <PremiumSubtitles
                words={subWords}
                t={t}
                keys={['STOP', '5', '6', '70', '13', '16', 'EuroLeague', 'Serbia', 'Greece', 'French', 'skills', 'Read the game', 'Move without the ball', 'right decision', 'extra pass', 'Germany', 'biggest stage', 'stars']}
                hideRanges={[
                  [0, C.from - 0.05],
                  [C.where - 0.05, C.luka - 0.03],
                  [C.different - 0.05, C.look - 0.03],
                  [C.stars - 0.05, total + 1],
                ]}
                y={1600}
                size={50}
                block
              />
            )}
          </>
        )}
      </AbsoluteFill>
      {!props.cover && <Audio src={staticFile(props.audio)} />}
    </AbsoluteFill>
  );
};
