// E2A — THE EUROPEAN WAY · EP02 "THE KID WHO CONQUERED EUROPE" (Luka Dončić), 2026-12-08.
// Character-driven documentary reel built on the EP01 V02 system (EuropeanWay.tsx map + Txt, ewKit.tsx LeagueMark / PhotoCredit /
// FlagX / AwardIcon / CupTrophy, PremiumSubtitles) plus the new series kit ewSeries.tsx (face-aligned photos for age match cuts,
// rolling age counter, chips, career rail, light rays, grain). Every visual beat is anchored to a narration word (makeCue):
// change the take -> words.json -> the edit follows. Content (photos, faces, credits) lives in ep02Luka.ts.
import React from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BODY} from '../theme';
import {PremiumSubtitles} from '../t3d/screen3d';
import {LOGO} from '../brand';
import {DISPLAY, NAVY, NAVY2, GOLD, WHITE, clamp, eo, eio, lerp, win, norm, makeCue, P, camAt, arcPath, MapLayer, Pin, Txt, type Cam, type EWWord} from './EuropeanWay';
import {PhotoCredit, LeagueMark, AwardIcon, CupTrophy, FlagX as Flag} from './ewKit';
import {SeriesPhoto, AgeNumber, Chip, LightRays, GrainVignette, Bubble, CareerRail, arcPoint, type SeriesImage} from './ewSeries';
import {IMG, EP02_NBA_MARK as NBA} from './ep02Luka';

export type EuropeanWayEP02Props = {
  words: EWWord[];
  audio?: string; // final mix (wav); omitted in silent previews
  tail: number;
  hook: 'A' | 'B' | 'C';
  previewHookOnly?: boolean;
  trial?: boolean;
  cover?: boolean;
};

export const ewEP02Duration = (p: EuropeanWayEP02Props) => (p.previewHookOnly ? 4.2 : p.words[p.words.length - 1].end + p.tail);

const YEARS: Record<string, string> = {twelve: '2012', eighteen: '2018'};
const NUMS: Record<string, string> = {thirteen: '13', sixteen: '16', nineteen: '19'};

export const EuropeanWayEP02: React.FC<EuropeanWayEP02Props> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const total = ewEP02Duration(props);
  const cue0 = React.useMemo(() => makeCue(props.words), [props.words]);
  // Scribe may write years as digits or words: try each spelling
  const cue = React.useCallback(
    (alts: string | string[], nth = 0) => {
      const list = Array.isArray(alts) ? alts : [alts];
      for (const a of list) {
        try {
          return cue0(a, nth);
        } catch {
          /* next spelling */
        }
      }
      throw new Error(`cue not found: ${list.join(' | ')}`);
    },
    [cue0],
  );
  const C = React.useMemo(
    () => ({
      h13: cue(['At thirteen', 'At 13']), h16: cue(['At sixteen', 'At 16']), h19: cue(['At nineteen', 'At 19']), then: cue('And only then'), cameNba: cue('came the NBA'),
      intro: cue('This is Luka'), y2012: cue(['In twenty twelve', 'In 2012']), slov: cue('Slovenian teenager'), ljub: cue('left Ljubljana'), acad: cue(["Real Madrid's academy", 'Madrids academy']),
      three: cue('Three years later'), at16: cue(['at sixteen', 'at 16'], 1), debut: cue('senior debut'), wasnt: cue(["He wasn't just", 'He wasnt just']), learn: cue('learning to compete'), pros: cue('experienced professionals'),
      by18: cue(['By twenty eighteen', 'By 2018']), stars: cue('biggest stars'), elmvp: cue('EuroLeague MVP'), ffmvp: cue('Final Four MVP'), champ: cue('EuroLeague champion'), all19: cue(['All at nineteen', 'All at 19']),
      month: cue('One month later'), draft: cue('the NBA Draft'), third: cue('third overall pick'), so: cue('So Luka'), unknown: cue('unknown kid'), prove: cue('prove himself'),
      arrived: cue('He arrived as'), champEu: cue('champion of Europe'), way: cue('This is the European Way'),
    }),
    [cue],
  );
  const subWords = React.useMemo(() => {
    const out: EWWord[] = [];
    const ws = props.words;
    for (let i = 0; i < ws.length; i++) {
      const w = ws[i], n = norm(w.text), nx = ws[i + 1] ? norm(ws[i + 1].text) : '';
      const punct = (x: string) => (x.match(/[.,?!:;]+$/) ?? [''])[0];
      if (n === 'twenty' && YEARS[nx]) {
        out.push({text: YEARS[nx] + punct(ws[i + 1].text), start: w.start, end: ws[i + 1].end});
        i++;
      } else if (NUMS[n]) out.push({...w, text: NUMS[n] + punct(w.text)});
      else out.push(w);
    }
    return out;
  }, [props.words]);

  // ------------------------------------------------------------------ scene boundaries (all from words)
  const S = {
    b16: C.h16 - 0.12, b19: C.h19 - 0.12, bN: C.then - 0.05, intro: C.intro - 0.12, map: C.y2012 - 0.1, debut: C.three - 0.12, pros: C.wasnt - 0.1,
    rail: C.by18 - 0.1, mvp: C.elmvp - 0.08, ff: C.ffmvp - 0.08, champ: C.champ - 0.08, n19: C.all19 - 0.08, draft: C.month - 0.1, so: C.so - 0.1,
    mont: C.arrived - 0.08, end: C.way - 0.08,
  };
  const hookOnly = !!props.previewHookOnly;
  const variant = props.hook;
  const zoomTrial = props.trial ? 1.03 : 1;
  const bgGrad = <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, ${NAVY2}, ${NAVY} 72%)`}} />;
  const credit = (img: SeriesImage, a = 1, align: 'left' | 'right' = 'left') => <PhotoCredit text={`${img.credit}${img.caption ? ` · ${img.caption}` : ''}`} a={a} align={align} />;

  // ------------------------------------------------------------------ HOOK A: 13 -> 16 -> 19 -> NBA, one escalating card
  const CARD = {x: 60, y: 210, w: 960, h: 1030};
  const FACE = {x: 480, y: 400};
  const beats = [
    {from: 0, to: S.b16, img: IMG.y2014, age: 13, prev: undefined as number | undefined, label: 'LEFT HOME', chip: '2012 · SLOVENIA → MADRID', at: C.h13},
    {from: S.b16, to: S.b19, img: IMG.y2015, age: 16, prev: 13, label: 'PRO BASKETBALL', chip: '2015 · SENIOR DEBUT', at: C.h16},
    {from: S.b19, to: S.bN, img: IMG.el1718close, age: 19, prev: 16, label: 'EUROPEAN CHAMPION', chip: '2018 · EUROLEAGUE', at: C.h19},
  ];
  const hookCard = (k: number, tt: number, opts: {loop?: boolean} = {}) => {
    const b = beats[k];
    const lt = tt - b.from;
    const big = k === 2;
    const inP = k === 0 ? 1 : clamp(lt / 0.26);
    const faceSize = (big ? 330 : 300) * (1 + 0.13 * eio(clamp(lt / 2.8))) * (k === 0 && !opts.loop ? 1 + 0.12 * (1 - eo(tt / 0.5)) : 1);
    return (
      <AbsoluteFill key={`hk${k}`}>
        <SeriesPhoto img={b.img} faceSize={faceSize * 1.6} fy={760} blur={22} dim={0.62} grade="cold" />
        <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(11,28,61,0.35), rgba(11,28,61,0.1) 40%, rgba(11,28,61,0.92) 80%)`}} />
        {big && <LightRays cx={540} cy={640} p={0.85 * eo(lt / 0.4)} rot={tt * 6} />}
        <div style={{position: 'absolute', left: CARD.x - 6, top: CARD.y - 6, width: CARD.w + 12, height: CARD.h + 12, borderRadius: 32, border: `6px solid ${GOLD}`, boxShadow: big ? '0 0 80px rgba(201,162,77,0.6), 0 30px 70px rgba(0,0,0,0.6)' : '0 30px 70px rgba(0,0,0,0.6)'}} />
        <SeriesPhoto img={b.img} box={CARD} fx={FACE.x} fy={FACE.y} faceSize={faceSize} radius={26} mask={k === 0 ? 'none' : 'bars'} maskP={inP} grade={big ? 'warm' : 'doc'} />
        {big && <div style={{position: 'absolute', left: CARD.x + CARD.w - 210, top: CARD.y + 40, opacity: eo((lt - 0.25) / 0.2), transform: `scale(${0.6 + 0.4 * eo((lt - 0.25) / 0.3)}) rotate(${-8 + 8 * eo((lt - 0.25) / 0.3)}deg)`, filter: 'drop-shadow(0 10px 24px rgba(0,0,0,0.6))'}}><CupTrophy size={170} /></div>}
      </AbsoluteFill>
    );
  };
  const hookA = (tt: number, loop = false) => {
    const k = tt < S.b16 ? 0 : tt < S.b19 ? 1 : 2;
    const b = beats[k];
    const lt = tt - b.from;
    const flash = k > 0 && lt < 0.12 ? 1 - lt / 0.12 : 0;
    const numP = k === 0 ? (loop ? 1 : eo(tt / 0.35)) : clamp((tt - b.from) / 0.4);
    return (
      <AbsoluteFill>
        {k > 0 && lt < 0.3 && hookCard(k - 1, tt)}
        {hookCard(k, tt, {loop})}
        <AgeNumber value={b.age} from={b.prev} p={numP} y={1020} size={k === 2 ? 520 : 470} a={k === 0 && !loop ? eo(tt / 0.15) : 1} />
        <Txt y={1500} size={k === 2 ? 84 : 76} ls={5} color={k === 2 ? GOLD : WHITE} a={loop ? 1 : eo((tt - b.at - 0.05) / 0.18)} rise={loop ? 0 : (1 - eo((tt - b.at) / 0.25)) * 26}>
          {b.label}
        </Txt>
        <Chip text={b.chip} y={128} enter={loop ? 1 : (tt - b.from - 0.1) / 0.25} size={28} />
        <AbsoluteFill style={{background: WHITE, opacity: 0.45 * flash, mixBlendMode: 'screen'}} />
        {credit(b.img, 0.85)}
      </AbsoluteFill>
    );
  };
  // NBA reveal: the three ages collapse into a row, the NBA mark lands
  const hookNBA = (tt: number) => {
    const u = tt - S.bN;
    const row = eio(u / 0.45);
    return (
      <AbsoluteFill style={{transform: `scale(${1 + 0.035 * clamp(u / 3.2)})`}}>
        {bgGrad}
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 46%, rgba(255,255,255,0.10), rgba(255,255,255,0) 50%)'}} />
        {beats.map((b, i) => {
          const W = lerp(960, 250, row), H = lerp(1030, 320, row);
          const x = lerp(60, 70 + i * 335, row), y = lerp(210, 220, row);
          const a = i === 2 ? 1 : eo((u - 0.1 - i * 0.05) / 0.2);
          return (
            <React.Fragment key={b.age}>
              <div style={{position: 'absolute', left: x - 4, top: y - 4, width: W + 8, height: H + 8, borderRadius: 22, border: `4px solid ${GOLD}`, opacity: a}} />
              <SeriesPhoto img={b.img} box={{x, y, w: W, h: H}} fx={W / 2} fy={H * 0.39} faceSize={lerp(i === 2 ? 250 : 300, 92, row)} radius={18} a={a} grade={i === 2 ? 'warm' : 'doc'} />
              <AgeNumber value={b.age} x={x + W / 2} y={y + H - 70} size={110} a={a * row} />
            </React.Fragment>
          );
        })}
        <Txt y={680} size={86} ls={6} a={eo((C.then - tt + 0.0) * -1 / 0.2)} rise={(1 - eo((tt - C.then) / 0.3)) * 24}>AND ONLY THEN</Txt>
        <LeagueMark src={NBA} x={540} y={1090} h={300} t={tt} at={C.cameNba + 0.1} />
        <div style={{position: 'absolute', left: 340, right: 340, top: 1340, height: 6, background: GOLD, transform: `scaleX(${eo((tt - C.cameNba - 0.3) / 0.35)})`}} />
      </AbsoluteFill>
    );
  };
  // HOOK B (test): the trophy first, "HE WAS ONLY 19"; HOOK C (test): the question over his portrait
  const hookB = (tt: number) => (
    <AbsoluteFill>
      <SeriesPhoto img={IMG.el1718close} faceSize={700 * (1 + 0.04 * tt)} fy={640} grade="warm" />
      <LightRays cx={540} cy={640} p={0.6} rot={tt * 6} />
      <div style={{position: 'absolute', left: 720, top: 1340, opacity: eo((tt - 1.0) / 0.2), transform: `scale(${0.6 + 0.4 * eo((tt - 1.0) / 0.3)})`}}><CupTrophy size={200} /></div>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 45%, rgba(11,28,61,0.95) 80%)'}} />
      <Txt y={1180} size={110} ls={4} a={eo((tt - 0.3) / 0.2)}>HE WAS ONLY</Txt>
      <AgeNumber value={19} y={1290} size={420} a={eo((tt - 0.8) / 0.15)} p={1} />
      {credit(IMG.el1718close)}
    </AbsoluteFill>
  );
  const hookC = (tt: number) => (
    <AbsoluteFill>
      <SeriesPhoto img={IMG.el1718close} faceSize={760 * (1 + 0.03 * tt)} fy={620} grade="cold" />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 40%, rgba(11,28,61,0.96) 72%)'}} />
      <Txt y={1150} size={92} ls={3} a={eo((tt - 0.1) / 0.2)}>WHAT HAD LUKA DONČIĆ</Txt>
      <Txt y={1250} size={92} ls={3} color={GOLD} a={eo((tt - 0.5) / 0.2)}>ALREADY WON</Txt>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1360, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22, opacity: eo((tt - 0.9) / 0.2)}}>
        <span style={{fontFamily: DISPLAY, fontSize: 92, color: WHITE}}>BEFORE THE</span>
        <div style={{background: WHITE, borderRadius: 12, padding: 8}}><Img src={staticFile(NBA)} style={{height: 96, display: 'block'}} /></div>
        <span style={{fontFamily: DISPLAY, fontSize: 92, color: WHITE}}>?</span>
      </div>
      {credit(IMG.el1718close)}
    </AbsoluteFill>
  );

  // ------------------------------------------------------------------ map camera (Ljubljana -> Madrid, later Madrid -> New York)
  const lj = P.ljubljana, md = P.madrid, ny = P.newyork;
  const mapKeys: Cam[] = [
    {t: S.map - 0.2, x: lj[0], y: lj[1], z: 5.2},
    {t: C.slov + 0.2, x: lj[0] - 10, y: lj[1] + 5, z: 4.2},
    {t: C.ljub + 0.1, x: (lj[0] + md[0]) / 2, y: (lj[1] + md[1]) / 2 + 20, z: 1.75},
    {t: C.acad + 0.4, x: (lj[0] + md[0]) / 2 - 20, y: (lj[1] + md[1]) / 2 + 22, z: 1.85},
    {t: S.debut, x: md[0], y: md[1], z: 4.5},
    {t: S.draft, x: md[0], y: md[1], z: 2.6},
    {t: C.draft - 0.1, x: (md[0] + ny[0]) / 2, y: (md[1] + ny[1]) / 2 + 40, z: 0.42},
    {t: S.so, x: (md[0] + ny[0]) / 2 + 30, y: (md[1] + ny[1]) / 2 + 40, z: 0.45},
  ];
  const mapScene = t > S.map - 0.1 && t < S.debut + 0.35;
  const draftScene = t > S.draft - 0.1 && t < S.so + 0.3;
  const cam = camAt(mapKeys, t);
  const focusY = draftScene ? 1180 : 900;
  const toScreen = (p: [number, number]): [number, number] => [540 + (p[0] - cam.x) * cam.z, focusY + (p[1] - cam.y) * cam.z];
  const routeP = eio((t - C.ljub) / 1.5);
  const nyP = eio((t - (S.draft + 0.2)) / 1.4);

  // ------------------------------------------------------------------ render
  return (
    <AbsoluteFill style={{backgroundColor: NAVY, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${zoomTrial})`, filter: props.trial ? 'saturate(1.08) contrast(1.05)' : undefined}}>
        {bgGrad}

        {/* ============ 1. HOOK (0 -> "This is Luka") */}
        {t < S.intro + 0.3 &&
          (hookOnly && variant === 'B' ? hookB(t) : hookOnly && variant === 'C' ? hookC(t) : (
            <>
              {t < S.bN + 0.3 && <AbsoluteFill style={{opacity: 1 - eo((t - S.bN) / 0.25)}}>{hookA(Math.min(t, S.bN + 0.29))}</AbsoluteFill>}
              {t >= S.bN && <AbsoluteFill style={{opacity: eo((t - S.bN) / 0.2)}}>{hookNBA(t)}</AbsoluteFill>}
            </>
          ))}

        {!hookOnly && (
          <>
            {/* ============ 2. THIS IS LUKA DONČIĆ (iris out of the NBA mark) */}
            {t > S.intro && t < S.map + 0.35 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.map) / 0.3)}}>
                <SeriesPhoto img={IMG.el1718close} faceSize={700 * (1 + 0.14 * clamp((t - S.intro) / 2.4))} fy={640} mask="iris" maskP={(t - S.intro) / 0.45} maskAt={[50, 57]} grade="doc" />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 46%, rgba(11,28,61,0.95) 70%)'}} />
                <Txt y={1090} size={150} ls={6} a={eo((t - C.intro - 0.3) / 0.2)} rise={(1 - eo((t - C.intro - 0.3) / 0.3)) * 30}>LUKA</Txt>
                <Txt y={1235} size={200} ls={4} color={GOLD} a={eo((t - C.intro - 0.5) / 0.2)} rise={(1 - eo((t - C.intro - 0.5) / 0.3)) * 30}>DONČIĆ</Txt>
                <div style={{position: 'absolute', left: 0, right: 0, top: 1460, display: 'flex', justifyContent: 'center', gap: 18, alignItems: 'center', opacity: eo((t - C.intro - 0.8) / 0.25)}}>
                  <Flag c="SVN" w={72} />
                  <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: WHITE, letterSpacing: 4}}>SLOVENIA · BORN 1999</span>
                </div>
                {credit(IMG.el1718close)}
              </AbsoluteFill>
            )}

            {/* ============ 3. SLOVENIA -> MADRID (2012, age 13): map with the travelling portrait */}
            {mapScene && (
              <AbsoluteFill style={{opacity: win(t, S.map, S.debut + 0.3, 0.3, 0.3)}}>
                <MapLayer cam={cam} focusY={focusY} hi={{SVN: eo((t - S.map) / 0.4), ESP: 0.55 * eo((t - C.acad + 0.1) / 0.4)}} dim={1}>
                  <path d={arcPath(lj, md, 0.22)} fill="none" stroke={GOLD} strokeWidth={5 / cam.z} strokeDasharray="1200" strokeDashoffset={1200 * (1 - routeP)} strokeLinecap="round" />
                  <Pin p={lj} z={cam.z} a={eo((t - S.map - 0.2) / 0.3)} label="LJUBLJANA" pulse={(t * 0.8) % 1} size={1.3} />
                  <Pin p={md} z={cam.z} a={eo((t - C.acad) / 0.3)} label="MADRID" pulse={(t * 0.8 + 0.5) % 1} size={1.3} />
                </MapLayer>
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.92) 0%, rgba(11,28,61,0) 26%, rgba(11,28,61,0) 70%, rgba(11,28,61,0.9) 100%)'}} />
                {(() => {
                  const p = arcPoint(lj, md, routeP, 0.22);
                  const [sx, sy] = toScreen(p);
                  const grow = eio((t - (S.debut - 0.35)) / 0.4);
                  return <Bubble img={IMG.y2014} x={lerp(sx, 540, grow)} y={lerp(sy - 150, 900, grow)} r={lerp(120, 560, grow)} a={eo((t - C.slov) / 0.3)} />;
                })()}
                <div style={{position: 'absolute', left: 70, top: 200, opacity: eo((t - C.y2012 + 0.05) / 0.25)}}>
                  <div style={{fontFamily: DISPLAY, fontSize: 190, color: GOLD, lineHeight: 0.95}}>2012</div>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, color: WHITE, letterSpacing: 4, marginTop: 6}}>AGE 13</div>
                </div>
                <div style={{position: 'absolute', right: 70, top: 236, display: 'flex', alignItems: 'center', gap: 16, opacity: eo((t - C.slov) / 0.25)}}>
                  <Flag c="SVN" w={84} />
                  <span style={{fontFamily: DISPLAY, fontSize: 64, color: WHITE, letterSpacing: 2}}>SLOVENIA</span>
                </div>
                <Chip text="SLOVENIA → MADRID" x={1010} y={330} align="right" enter={(t - C.ljub) / 0.3} size={30} />
                <div style={{position: 'absolute', left: 0, right: 0, top: 1400, display: 'flex', justifyContent: 'center', opacity: win(t, C.acad - 0.05, S.debut - 0.3, 0.25, 0.2)}}>
                  <div style={{border: `3px solid ${WHITE}`, borderRadius: 14, padding: '12px 34px', background: 'rgba(11,28,61,0.85)', textAlign: 'center'}}>
                    <div style={{fontFamily: DISPLAY, fontSize: 66, color: WHITE, letterSpacing: 5, lineHeight: 1}}>REAL MADRID</div>
                    <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 26, color: GOLD, letterSpacing: 6, marginTop: 6}}>YOUTH ACADEMY</div>
                  </div>
                </div>
                <PhotoCredit text={`${IMG.y2014.credit} · ${IMG.y2014.caption} · Map: Natural Earth`} a={eo((t - C.slov) / 0.3)} />
              </AbsoluteFill>
            )}

            {/* ============ 4. SENIOR DEBUT AT 16 (photo from the debut day) */}
            {t > S.debut - 0.05 && t < S.pros + 0.3 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.pros) / 0.25)}}>
                <SeriesPhoto img={IMG.y2015} faceSize={520} fy={700} blur={20} dim={0.6} />
                <div style={{position: 'absolute', left: 76, top: 226, width: 928, height: 928, borderRadius: 30, border: `6px solid ${GOLD}`, opacity: eo((t - S.debut) / 0.3)}} />
                <SeriesPhoto img={IMG.y2015} box={{x: 82, y: 232, w: 916, h: 916}} fx={458} fy={330} faceSize={300 * (1 + 0.14 * clamp((t - S.debut) / 4))} radius={26} mask="iris" maskP={(t - S.debut) / 0.35} grade="doc" />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 55%, rgba(11,28,61,0.9) 70%)'}} />
                <AgeNumber value={16} from={13} p={(t - C.at16 + 0.05) / 0.45} x={80} y={1080} size={330} align="left" a={eo((t - C.at16 + 0.1) / 0.15)} />
                <div style={{position: 'absolute', left: 430, top: 1150, opacity: eo((t - C.at16) / 0.25)}}>
                  <div style={{fontFamily: DISPLAY, fontSize: 92, color: WHITE, lineHeight: 1}}>YEARS OLD</div>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: GOLD, letterSpacing: 4, marginTop: 8}}>SENIOR DEBUT · 30 APRIL 2015</div>
                </div>
                <Chip text="LIGA ACB · REAL MADRID FIRST TEAM" y={1410} enter={(t - C.debut) / 0.3} size={28} />
                {credit(IMG.y2015)}
              </AbsoluteFill>
            )}

            {/* ============ 5. AGAINST EXPERIENCED PROFESSIONALS (EuroLeague, 2015-16 debut season) */}
            {t > S.pros - 0.05 && t < S.rail + 0.3 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.rail) / 0.25)}}>
                <SeriesPhoto img={IMG.el2016} faceSize={120 * (1 + 0.32 * clamp((t - S.pros) / 5.2))} fx={560} fy={420} mask="bars" maskP={(t - S.pros) / 0.35} grade="cold" />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.55) 0%, rgba(11,28,61,0) 22%, rgba(11,28,61,0) 50%, rgba(11,28,61,0.95) 74%)'}} />
                <div style={{position: 'absolute', left: 70, top: 1120}}>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: GOLD, letterSpacing: 6, opacity: eo((t - S.pros - 0.1) / 0.25)}}>NOT JUST MINUTES</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 132, color: WHITE, lineHeight: 1, marginTop: 6, opacity: eo((t - C.learn) / 0.25), transform: `translateX(${(1 - eo((t - C.learn) / 0.3)) * -40}px)`}}>EUROLEAGUE</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 74, color: GOLD, lineHeight: 1.05, opacity: eo((t - C.learn - 0.2) / 0.25)}}>DEBUT · 2015–16 SEASON</div>
                </div>
                <Chip text="AGE 16 · VS EXPERIENCED PROS" x={70} y={1430} align="left" enter={(t - C.pros) / 0.3} size={28} />
                {credit(IMG.el2016)}
              </AbsoluteFill>
            )}

            {/* ============ 6. THE DEVELOPMENT YEARS: 2015 -> 2018 rail */}
            {t > S.rail - 0.05 && t < S.mvp + 0.3 && (
              <AbsoluteFill style={{opacity: win(t, S.rail, S.mvp + 0.15, 0.25, 0.18), transform: `scale(${1 + 0.05 * clamp((t - S.rail) / 3.8)})`}}>
                {bgGrad}
                <Txt y={210} size={150} ls={4} rise={(1 - eo((t - C.by18) / 0.3)) * 26}>BY 2018</Txt>
                <Txt y={380} size={56} ls={4} color={GOLD} a={eo((t - C.stars + 0.05) / 0.25)}>ONE OF EUROPE'S BIGGEST STARS</Txt>
                <CareerRail
                  y={560}
                  lit={1 + 3 * eio((t - C.by18) / Math.max(0.6, C.stars - C.by18 + 0.4))}
                  focus={t > C.stars ? 3 : -1}
                  items={[
                    {year: '2015', img: IMG.y2015, tag: 'SENIOR DEBUT'},
                    {year: '2016', img: IMG.y2016, tag: 'EUROLEAGUE'},
                    {year: '2017', img: IMG.y2017svn, tag: 'EUROBASKET GOLD\nWITH SLOVENIA'},
                    {year: '2018', img: IMG.el1718, tag: 'REAL MADRID STAR'},
                  ]}
                />
                <PhotoCredit text="Photos: Roblowe2012 (CC BY-SA 4.0); J. Mendia García (CC BY 2.0); T. Vitikainen (CC BY-SA 4.0); Sakhalinio (CC BY-SA 4.0)" />
              </AbsoluteFill>
            )}

            {/* ============ 7. THE 2018 CLIMAX: three compositions, then 19 */}
            {/* a. EuroLeague MVP: photo right, title left */}
            {t > S.mvp - 0.05 && t < S.ff + 0.3 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.ff) / 0.2)}}>
                <SeriesPhoto img={IMG.el1718} faceSize={340 * (1 + 0.12 * clamp((t - S.mvp) / 2.2))} fx={700} fy={560} mask="wipeR" maskP={(t - S.mvp) / 0.3} grade="doc" />
                <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(11,28,61,0.96) 0%, rgba(11,28,61,0.7) 36%, rgba(11,28,61,0) 60%)'}} />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 70%, rgba(11,28,61,0.85) 100%)'}} />
                <div style={{position: 'absolute', left: 64, top: 760}}>
                  <div style={{opacity: eo((t - C.elmvp - 0.05) / 0.2), transform: `scale(${0.6 + 0.4 * eo((t - C.elmvp) / 0.3)})`, transformOrigin: 'left center'}}><AwardIcon size={120} /></div>
                  <div style={{fontFamily: DISPLAY, fontSize: 120, color: WHITE, lineHeight: 1, marginTop: 10, opacity: eo((t - C.elmvp) / 0.2), transform: `translateX(${(1 - eo((t - C.elmvp) / 0.3)) * -50}px)`}}>EUROLEAGUE</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 250, color: GOLD, lineHeight: 0.95, opacity: eo((t - C.elmvp - 0.12) / 0.2), transform: `translateX(${(1 - eo((t - C.elmvp - 0.12) / 0.3)) * -50}px)`}}>MVP</div>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, color: WHITE, letterSpacing: 5, marginTop: 10, opacity: eo((t - C.elmvp - 0.3) / 0.2)}}>2017–18 SEASON</div>
                </div>
                {credit(IMG.el1718, 1, 'right')}
              </AbsoluteFill>
            )}
            {/* b. Final Four MVP: big close portrait, title on top, Belgrade */}
            {t > S.ff - 0.05 && t < S.champ + 0.3 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.champ) / 0.2)}}>
                <SeriesPhoto img={IMG.el1718close} faceSize={620 * (1 + 0.14 * clamp((t - S.ff) / 2.2))} fx={540} fy={1000} mask="wipeUp" maskP={(t - S.ff) / 0.3} grade="warm" />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.97) 0%, rgba(11,28,61,0.8) 26%, rgba(11,28,61,0) 46%, rgba(11,28,61,0) 78%, rgba(11,28,61,0.85) 100%)'}} />
                <div style={{position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center'}}>
                  <div style={{fontFamily: DISPLAY, fontSize: 130, color: WHITE, lineHeight: 1, opacity: eo((t - C.ffmvp) / 0.2), transform: `translateY(${(1 - eo((t - C.ffmvp) / 0.3)) * -40}px)`}}>FINAL FOUR</div>
                  <div style={{display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 24, opacity: eo((t - C.ffmvp - 0.12) / 0.2)}}>
                    <AwardIcon size={110} />
                    <span style={{fontFamily: DISPLAY, fontSize: 230, color: GOLD, lineHeight: 1}}>MVP</span>
                  </div>
                </div>
                <Chip text="BELGRADE · 20 MAY 2018" y={1420} enter={(t - C.ffmvp - 0.3) / 0.3} size={30} />
                {credit(IMG.el1718close)}
              </AbsoluteFill>
            )}
            {/* c. EuroLeague champion: the trophy photo, iris + rays (the payoff) */}
            {t > S.champ - 0.05 && t < S.draft + 0.3 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.draft) / 0.25)}}>
                <SeriesPhoto img={IMG.el1718close} faceSize={700} fy={760} blur={20} dim={0.55} grade="warm" />
                <LightRays cx={540} cy={560} p={0.9 * eo((t - S.champ - 0.1) / 0.5)} rot={t * 5} />
                {(() => {
                  const box = {x: 70, y: 250, w: 940, h: 636};
                  const out = eio((t - S.n19) / 0.35);
                  return (
                    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-60 * out}px)`}}>
                      <div style={{position: 'absolute', left: box.x - 6, top: box.y - 6, width: box.w + 12, height: box.h + 12, borderRadius: 24, border: `6px solid ${GOLD}`, boxShadow: '0 0 70px rgba(201,162,77,0.55), 0 30px 60px rgba(0,0,0,0.6)', opacity: eo((t - S.champ) / 0.3)}} />
                      <SeriesPhoto img={IMG.team2018} box={box} fx={470} fy={300} faceSize={IMG.team2018.faceH * 1.02 * (1 + 0.06 * clamp((t - S.champ) / 3))} radius={20} mask="iris" maskP={(t - S.champ) / 0.4} grade="warm" />
                      <div style={{position: 'absolute', left: box.x, width: box.w, top: box.y + box.h + 18, textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: 22, letterSpacing: 2, color: 'rgba(255,255,255,0.8)', opacity: eo((t - S.champ - 0.3) / 0.3)}}>THE 2018 CHAMPIONS · MADRID, 21 MAY 2018</div>
                    </AbsoluteFill>
                  );
                })()}
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 50%, rgba(11,28,61,0.94) 76%)'}} />
                <div style={{position: 'absolute', left: 0, right: 0, top: 1110, textAlign: 'center', opacity: 1 - eo((t - S.n19) / 0.2)}}>
                  <div style={{display: 'flex', justifyContent: 'center', opacity: eo((t - C.champ - 0.05) / 0.2), transform: `scale(${0.6 + 0.4 * eo((t - C.champ) / 0.35)})`}}><CupTrophy size={130} /></div>
                  <div style={{fontFamily: DISPLAY, fontSize: 132, color: WHITE, lineHeight: 1, opacity: eo((t - C.champ) / 0.2)}}>EUROLEAGUE</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 150, color: GOLD, lineHeight: 1, opacity: eo((t - C.champ - 0.15) / 0.2)}}>CHAMPION</div>
                  <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 28, color: WHITE, letterSpacing: 5, marginTop: 10, opacity: eo((t - C.champ - 0.35) / 0.2)}}>REAL MADRID · 2018</div>
                </div>
                {/* d. ALL AT 19 */}
                {t > S.n19 - 0.05 && (
                  <>
                    <AgeNumber value={19} y={330} size={640} a={eo((t - C.all19 - 0.25) / 0.12)} p={1} />
                    <Txt y={900} size={84} ls={8} a={eo((t - C.all19 - 0.4) / 0.2)}>YEARS OLD</Txt>
                    {['EUROLEAGUE MVP', 'FINAL FOUR MVP', 'EUROLEAGUE CHAMPION'].map((s, i) => (
                      <Chip key={s} text={`✓  ${s}`} y={1080 + i * 108} enter={(t - C.all19 - 0.2 - i * 0.12) / 0.25} gold={i === 2} size={36} />
                    ))}
                  </>
                )}
                {credit(IMG.team2018, 1 - eo((t - S.n19) / 0.3))}
              </AbsoluteFill>
            )}

            {/* ============ 8. THE NBA DRAFT (Madrid -> Brooklyn, 21 June 2018; picked 3rd by Atlanta, rights traded to Dallas) */}
            {draftScene && (
              <AbsoluteFill style={{opacity: win(t, S.draft, S.so + 0.2, 0.3, 0.25)}}>
                <MapLayer cam={cam} focusY={focusY} hi={{ESP: 0.45, USA: 0.6 * eo((t - S.draft - 0.8) / 0.5)}} dim={1}>
                  <path d={arcPath(md, ny, 0.2)} fill="none" stroke={GOLD} strokeWidth={4 / cam.z} strokeDasharray="5000" strokeDashoffset={5000 * (1 - nyP)} strokeLinecap="round" />
                  <Pin p={md} z={cam.z} a={1} label="MADRID" pulse={(t * 0.8) % 1} size={1.1} />
                  <Pin p={ny} z={cam.z} a={eo((t - S.draft - 1.1) / 0.3)} label="BROOKLYN, NY" pulse={(t * 0.8 + 0.5) % 1} size={1.1} />
                </MapLayer>
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0.95) 0%, rgba(11,28,61,0.6) 40%, rgba(11,28,61,0.2) 60%, rgba(11,28,61,0.85) 100%)'}} />
                <AbsoluteFill style={{transform: `scale(${1 + 0.03 * clamp((t - C.draft) / 3)})`}}>
                <LeagueMark src={NBA} x={540} y={330} h={190} t={t} at={C.draft} />
                <Txt y={470} size={58} ls={5} a={eo((t - C.draft - 0.2) / 0.25)}>2018 NBA DRAFT</Txt>
                <div style={{position: 'absolute', left: 0, right: 0, top: 560, textAlign: 'center', opacity: eo((t - C.third) / 0.15), transform: `scale(${1 + 0.25 * (1 - eo((t - C.third) / 0.3))})`}}>
                  <span style={{fontFamily: DISPLAY, fontSize: 300, color: GOLD, lineHeight: 1}}>3</span>
                  <span style={{fontFamily: DISPLAY, fontSize: 120, color: GOLD, lineHeight: 1}}>RD</span>
                  <div style={{fontFamily: DISPLAY, fontSize: 80, color: WHITE, lineHeight: 1}}>OVERALL PICK</div>
                </div>
                <Chip text="SELECTED BY ATLANTA · RIGHTS TRADED TO DALLAS" y={1440} enter={(t - C.third - 0.5) / 0.3} size={25} />
                </AbsoluteFill>
                <PhotoCredit text="Map: Natural Earth · NBA mark shown for editorial reference" />
              </AbsoluteFill>
            )}

            {/* ============ 9. NOT AN UNKNOWN KID (NBA rookie season photo, Dec 2018) */}
            {t > S.so - 0.05 && t < S.mont + 0.3 && (
              <AbsoluteFill style={{opacity: 1 - eo((t - S.mont) / 0.2)}}>
                <SeriesPhoto img={IMG.nba2018} faceSize={300 * (1 + 0.16 * clamp((t - S.so) / 4.2))} fy={600} mask="wipeL" maskP={(t - S.so) / 0.3} grade="cold" />
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 45%, rgba(11,28,61,0.95) 70%)'}} />
                <div style={{position: 'absolute', left: 0, right: 0, top: 1110, textAlign: 'center'}}>
                  <div style={{position: 'relative', display: 'inline-block', opacity: eo((t - C.unknown + 0.1) / 0.2)}}>
                    <span style={{fontFamily: DISPLAY, fontSize: 140, color: WHITE, letterSpacing: 3}}>UNKNOWN KID</span>
                    <div style={{position: 'absolute', left: -14, right: -14, top: '52%', height: 14, background: GOLD, transformOrigin: 'left', transform: `rotate(-3deg) scaleX(${eio((t - C.prove) / 0.35)})`, boxShadow: '0 4px 14px rgba(0,0,0,0.5)'}} />
                  </div>
                </div>
                <Chip text="NBA ROOKIE · DEC 2018" y={1360} enter={(t - S.so - 0.2) / 0.3} size={28} />
                {credit(IMG.nba2018)}
              </AbsoluteFill>
            )}

            {/* ============ 10. MONTAGE 13 -> 16 -> 19 -> NBA, "CHAMPION OF EUROPE" */}
            {t > S.mont - 0.05 && t < S.end + 0.3 && (() => {
              const cuts: {img: SeriesImage; age: string}[] = [
                {img: IMG.y2014, age: '13'},
                {img: IMG.y2015, age: '16'},
                {img: IMG.el1718close, age: '19'},
              ];
              const span = Math.max(0.3, (C.champEu - 0.15 - S.mont) / (cuts.length - 1));
              const i = clamp(Math.floor((t - S.mont) / span), 0, cuts.length - 1);
              const lt = Math.max(0, t - S.mont - i * span);
              const c = cuts[i];
              const card = {x: 140, y: 260, w: 800, h: 900};
              return (
                <AbsoluteFill style={{opacity: 1 - eo((t - S.end) / 0.22), transform: `scale(${1 + 0.04 * clamp((t - S.mont) / 3.4)})`}}>
                  <SeriesPhoto img={c.img} faceSize={500} fy={700} blur={22} dim={0.6} />
                  <div style={{position: 'absolute', left: card.x - 5, top: card.y - 5, width: card.w + 10, height: card.h + 10, borderRadius: 28, border: `5px solid ${GOLD}`}} />
                  <SeriesPhoto img={c.img} box={card} fx={400} fy={340} faceSize={(c.img === IMG.el1718close ? 330 : 260) * (1.04 + (i === cuts.length - 1 ? 0.07 : 0.05) * lt)} radius={24} grade={i === 2 ? 'warm' : 'doc'} />
                  {i === 2 && <div style={{position: 'absolute', left: card.x + 30, top: card.y + 30, opacity: eo(lt / 0.25)}}><CupTrophy size={150} /></div>}
                  <AbsoluteFill style={{background: WHITE, opacity: 0.3 * (1 - clamp(lt / 0.09)), mixBlendMode: 'screen'}} />
                  {c.age === 'NBA' ? (
                    <div style={{position: 'absolute', left: card.x + card.w - 150, top: card.y + card.h - 170, background: WHITE, borderRadius: 12, padding: 8}}><Img src={staticFile(NBA)} style={{height: 130, display: 'block'}} /></div>
                  ) : (
                    <AgeNumber value={Number(c.age)} x={card.x + card.w - 30} y={card.y + card.h - 150} size={190} align="right" />
                  )}
                  <Txt y={1260} size={120} ls={4} a={eo((t - C.champEu + 0.15) / 0.2)}>CHAMPION</Txt>
                  <Txt y={1385} size={120} ls={4} color={GOLD} a={eo((t - C.champEu + 0.05) / 0.2)}>OF EUROPE</Txt>
                  {credit(c.img)}
                </AbsoluteFill>
              );
            })()}

            {/* ============ 11. SIGNATURE + loop back into the first frame */}
            {t > S.end - 0.05 && (() => {
              const loopA = eo((t - (total - 0.45)) / 0.4);
              return (
                <>
                  <AbsoluteFill style={{opacity: eo((t - S.end) / 0.2), transform: `scale(${1 + 0.05 * clamp((t - S.end) / 2.6)})`}}>
                    {bgGrad}
                    <Txt y={600} size={90} ls={14} rise={(1 - eo((t - C.way) / 0.3)) * 30}>THE</Txt>
                    <Txt y={700} size={146} color={GOLD} ls={3} a={eo((t - C.way - 0.15) / 0.2)} rise={(1 - eo((t - C.way - 0.15) / 0.3)) * 30}>EUROPEAN WAY</Txt>
                    <div style={{position: 'absolute', left: 330, right: 330, top: 900, height: 5, background: GOLD, transform: `scaleX(${eo((t - C.way - 0.3) / 0.4)})`}} />
                    <div style={{position: 'absolute', left: 0, right: 0, top: 960, display: 'flex', justifyContent: 'center', opacity: eo((t - C.way - 0.45) / 0.2)}}>
                      <Img src={staticFile(LOGO)} style={{width: 270, transform: `scale(${1.2 - 0.2 * eo((t - C.way - 0.45) / 0.35) + 0.03 * clamp((t - C.way - 0.8) / 1.2)})`}} />
                    </div>
                    <Txt y={1330} size={30} font={BODY} weight={800} ls={6} color="rgba(255,255,255,0.75)" a={eo((t - C.way - 0.7) / 0.25)}>EPISODE 02 · LUKA DONČIĆ</Txt>
                  </AbsoluteFill>
                  {loopA > 0 && <AbsoluteFill style={{opacity: loopA}}>{hookA(0.0, true)}</AbsoluteFill>}
                </>
              );
            })()}

            {props.cover && (
              <>
                <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,28,61,0) 55%, rgba(11,28,61,0.95) 80%)'}} />
                <Txt y={1420} size={124} ls={3}>HE CONQUERED</Txt>
                <Txt y={1545} size={124} ls={3} color={GOLD}>EUROPE AT 19</Txt>
              </>
            )}
            {!props.cover && (
              <PremiumSubtitles
                words={subWords}
                t={t}
                keys={['13', '16', '19', '2012', '2018', 'Luka Dončić', 'Ljubljana', 'Real Madrid', 'senior debut', 'professionals', 'MVP', 'champion', 'third overall', 'European Way']}
                hideRanges={[
                  [0, C.intro - 0.05],
                  [C.elmvp - 0.05, C.month - 0.03],
                  [C.arrived - 0.05, total + 1],
                ]}
                y={1600}
                size={50}
                block
              />
            )}
          </>
        )}
        <GrainVignette frame={frame} grain={0.05} vig={0.45} />
      </AbsoluteFill>
      {props.audio && !props.cover && <Audio src={staticFile(props.audio)} />}
    </AbsoluteFill>
  );
};
