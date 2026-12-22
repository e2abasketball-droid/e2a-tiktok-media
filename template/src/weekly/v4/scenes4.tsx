// E2A Weekly V4 scenes (EP001 V004 "Premium Sports Media" upgrade, 22 Dec 2026).
// Local time t (s from scene start), local cues c (spoken anchors resolved by tools/weekly/build_v3.py), asset table A,
// variant v and data d (all figures come from episode.src.json `data`, never typed in the scene).
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {PAL, W, H, Asset, Cues, p01, lerp, easeInOut, clamp01, Bg, Vignette, Cut, Pic, FileTag, Kicker as K0, Disp, Reveal} from '../v3/kit3';
import {LOGO, LOGO_ASPECT} from '../../brand';
import {
  TeamLogoReveal, MoneyCounter, MoneyField, DraftPickRemoval, HistoricScoringRank, StatCounter, WinStreakTracker,
  SportsScoreboard, RecordProgressBar, ScheduleReveal, ChampionshipReveal, Trophy,
} from './components4';

export type SceneProps = {t: number; c: Cues; A: Record<string, Asset>; v: string; d: any; len: number};
const Kicker: React.FC<React.ComponentProps<typeof K0>> = (p) => <K0 {...p} style={{whiteSpace: 'nowrap', ...p.style}} />;
const abs = (s: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', ...s});
const HOU = {red: '#CE1141', deep: '#3A0512'};
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/** Side light: soft beam from one side (depth without patterns). */
const SideLight: React.FC<{from?: 'left' | 'right'; color?: string; o?: number}> = ({from = 'left', color = '255,255,255', o = 0.16}) => (
  <AbsoluteFill style={{background: `linear-gradient(${from === 'left' ? 100 : 260}deg, rgba(${color},${o}) 0%, rgba(${color},0) 45%)`}} />
);

/** Sweep of light across the frame between a and b (logo reveals, record moments). */
const Sheen: React.FC<{t: number; a: number; b: number; color?: string}> = ({t, a, b, color = '255,255,255'}) => {
  const s = p01(t, a, b, easeInOut);
  if (s <= 0 || s >= 1) return null;
  return <AbsoluteFill style={{background: `linear-gradient(100deg, transparent ${lerp(-30, 110, s)}%, rgba(${color},0.18) ${lerp(-15, 125, s)}%, transparent ${lerp(0, 140, s)}%)`}} />;
};

// =================================================================== HOOK FRAMES (each frame: local q = 0..1 over its beat)
type FrameP = {k: string; t: number; a: number; b: number; A: Record<string, Asset>; d: any};

const FMoney: React.FC<FrameP> = ({t, a, A, d}) => (
  <AbsoluteFill>
    <Bg c1="#0B4A25" c2="#021108" at="30% 30%" />
    <MoneyField t={t} at={a} y={1000} count={10} />
    <AbsoluteFill style={{background: `rgba(120,8,16,${0.55 * p01(t, a + 1.0, a + 1.5)})`}} />
    <TeamLogoReveal logo={A.logo_bucks} t={t} at={a - 0.3} x={540} y={470} size={420} dur={0.25} />
    <div style={abs({left: 0, right: 0, top: 760, display: 'flex', justifyContent: 'center'})}>
      <MoneyCounter t={t} at={a + 0.12} value={d.bucks.fine} dur={1.15} size={190} color="#fff" />
    </div>
    <div style={abs({left: 0, right: 0, top: 980, display: 'flex', justifyContent: 'center', opacity: p01(t, a + 1.2, a + 1.4)})}>
      <div style={{background: '#E0303A', padding: '10px 26px 6px', borderRadius: 6}}><Disp size={70} color="#fff">NBA FINE</Disp></div>
    </div>
  </AbsoluteFill>
);

const FCurry: React.FC<FrameP & {word?: string}> = ({t, a, b, A, word = 'HISTORIC'}) => {
  const q = p01(t, a, b, (x) => x);
  return (
    <AbsoluteFill>
      <Bg c1="#1D428A" c2="#040B22" at="55% 35%" />
      <div style={abs({left: 0, right: 0, top: 240, display: 'flex', justifyContent: 'center', transform: `scale(${lerp(1.08, 1, q)})`})}>
        <Disp size={word.length > 8 ? 170 : 240} color="#FFC72C">{word}</Disp>
      </div>
      <Cut a={A.curry_celebrate} h={880} cx={560} bottom={1360} fade={220} scale={lerp(1.0, 1.05, q)} />
      <Vignette o={0.4} />
    </AbsoluteFill>
  );
};

const FOlaj: React.FC<FrameP> = ({t, a, b, A}) => {
  const q = p01(t, a, b, (x) => x);
  return (
    <AbsoluteFill>
      <Bg c1={HOU.red} c2={HOU.deep} at="45% 35%" />
      <div style={abs({left: 64, top: 250})}><Kicker color="#fff" size={30} ls={8}>HAKEEM</Kicker><Disp size={170} color="#fff">OLAJUWON</Disp></div>
      <Cut a={A.olajuwon} h={980} cx={lerp(800, 780, q)} bottom={1350} fade={120} />
    </AbsoluteFill>
  );
};

const FBoston: React.FC<FrameP & {nineAt: number}> = ({t, a, A, nineAt}) => (
  <AbsoluteFill>
    <Bg c1="#0A6B33" c2="#021A10" at="50% 30%" />
    <SideLight />
    <TeamLogoReveal logo={A.logo_celtics} t={t} at={a} x={540} y={470} size={360} glow="rgba(255,255,255,0.15)" />
    <WinStreakTracker t={t} at={nineAt} n={9} step={0.07} x={64} y={760} w={952} on="#fff" off="rgba(255,255,255,0.14)" ink="#fff" label="" />
  </AbsoluteFill>
);

const FGlimpse: React.FC<FrameP> = ({k, t, a, b, A}) => {
  const q = p01(t, a, b, (x) => x);
  if (k === 'giannis') return (
    <AbsoluteFill>
      <Bg c1="#5A0714" c2="#0B0203" />
      <Img src={staticFile(A.logo_heat.src)} style={abs({left: 140, top: 260, width: 800, height: 800, opacity: 0.22})} />
      <Cut a={A.giannis} w={1200} cx={560} bottom={1360} fade={150} scale={lerp(1.05, 1, q)} />
    </AbsoluteFill>
  );
  if (k === 'zvezda') return (
    <AbsoluteFill>
      <Bg c1={PAL.zvz.red} c2={PAL.zvz.deep} />
      <Pic a={A.zvezda_team} x={0} y={380} w={1080} h={760} push={0.05 * q} />
      <div style={abs({left: 64, top: 1150})}><Disp size={180} color="#fff">+40</Disp></div>
    </AbsoluteFill>
  );
  if (k === 'comets') return (
    <AbsoluteFill>
      <Bg c1={PAL.wnba.navy} c2={PAL.wnba.deep} />
      <Pic a={A.comets} x={190} y={330} w={700} h={880} push={0.05 * q} radius={12} />
    </AbsoluteFill>
  );
  if (k === 'ahly') return (
    <AbsoluteFill>
      <Bg c1="#4A0A10" c2={PAL.ahly.deep} />
      <Pic a={A.ahly} x={190} y={300} w={700} h={880} focus={[0.5, 0.45]} push={0.05 * q} radius={12} />
    </AbsoluteFill>
  );
  if (k === 'bucks') return (
    <AbsoluteFill>
      <Bg c1="#0B4A25" c2="#021108" />
      <TeamLogoReveal logo={A.logo_bucks} t={t} at={a - 0.3} x={540} y={760} size={640} dur={0.2} />
    </AbsoluteFill>
  );
  if (k === 'celtics') return (
    <AbsoluteFill>
      <Bg c1="#0A6B33" c2="#021A10" />
      <TeamLogoReveal logo={A.logo_celtics} t={t} at={a - 0.3} x={540} y={760} size={560} dur={0.2} />
    </AbsoluteFill>
  );
  return <FCurry {...{k, t, a, b, A, d: {}}} word="CURRY" />;
};

const FDuel: React.FC<FrameP> = ({t, a, b, A}) => {
  const q = p01(t, a, b, (x) => x);
  const s = p01(t, a, a + 0.3, easeInOut);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `linear-gradient(115deg, ${HOU.red} 0%, ${HOU.deep} 50%, #1D428A 50%, #040B22 100%)`}} />
      <Cut a={A.olajuwon} h={980} cx={lerp(160, 300, s)} bottom={1330} fade={120} />
      <Cut a={A.curry_celebrate} h={900} cx={lerp(960, 770, s)} bottom={1350} fade={180} scale={lerp(1, 1.03, q)} />
      <div style={abs({left: 64, top: 240})}><Disp size={110} color="#fff">OLAJUWON</Disp></div>
      <div style={abs({right: 64, top: 1150, textAlign: 'right'})}><Disp size={130} color="#FFC72C">CURRY</Disp></div>
    </AbsoluteFill>
  );
};

const FWords: React.FC<FrameP & {lines: string[]}> = ({t, a, lines}) => (
  <AbsoluteFill>
    <Bg c1={PAL.e2a.bg} c2={PAL.e2a.deep} />
    <div style={abs({left: 64, top: 520})}>
      {lines.map((l, i) => (
        <Reveal key={i} p={i === 0 ? 1 : p01(t, a + (i - 1) * 0.12, a + (i - 1) * 0.12 + 0.25)}><Disp size={190} color={i === lines.length - 1 ? PAL.e2a.acc : '#fff'}>{l}</Disp></Reveal>
      ))}
    </div>
  </AbsoluteFill>
);

const LockUp: React.FC<{t: number; a: number; period: string}> = ({t, a, period}) => {
  const p = p01(t, a, a + 0.3);
  return (
    <AbsoluteFill>
      <Bg c1={PAL.e2a.bg} c2={PAL.e2a.deep} at="50% 42%" />
      <Sheen t={t} a={a + 0.05} b={a + 0.8} color="201,162,77" />
      <div style={abs({left: 0, right: 0, top: 560, display: 'flex', flexDirection: 'column', alignItems: 'center'})}>
        <Img src={staticFile(LOGO)} style={{width: 180 * LOGO_ASPECT, height: 180, opacity: p, transform: `scale(${lerp(0.9, 1, p)})`}} />
        <Reveal p={p} style={{marginTop: 30}}><Disp size={170} color="#fff"><span style={{color: PAL.e2a.acc}}>E2A</span> WEEKLY</Disp></Reveal>
        <Reveal p={p01(t, a + 0.12, a + 0.4)} style={{marginTop: 16}}><Kicker color="rgba(255,255,255,0.85)" size={30} ls={9}>{period}</Kicker></Reveal>
      </div>
    </AbsoluteFill>
  );
};

/** WeeklyHook: a data-driven list of beats {k, a}; each beat runs until the next one (fast mask cut between beats). */
export const Hook: React.FC<SceneProps> = ({t, c, A, v, d, len}) => {
  let beats: {k: string; a: number}[];
  if (v === 'B') {
    const w = c.wild, step = Math.max(0.3, (c.steph - 0.1 - w) / 6);
    beats = [{k: 'words', a: 0}, ...['bucks', 'curry', 'celtics', 'giannis', 'zvezda', 'comets'].map((k, i) => ({k: `g:${k}`, a: w + i * step})),
      {k: 'duel', a: c.steph - 0.1}, {k: 'money', a: c.mil - 0.1}, {k: 'g:ahly', a: c.here}, {k: 'lock', a: c.here + 0.5}];
  } else if (v === 'C') {
    const step = (c.miss - 0.2 - c.follow) / 6;
    beats = [{k: 'wordsC', a: 0}, ...['bucks', 'curry', 'celtics', 'giannis', 'zvezda', 'comets'].map((k, i) => ({k: `g:${k}`, a: c.follow + 0.3 + i * step})),
      {k: 'lock', a: c.miss}];
  } else {
    beats = [{k: 'money', a: 0}, {k: 'curry', a: c.hist - 0.08}, {k: 'olaj', a: c.steph - 0.5}, {k: 'curryName', a: c.steph},
      {k: 'boston', a: c.and9 - 0.05}, {k: 'g:giannis', a: c.here}, {k: 'g:zvezda', a: c.here + 0.28}, {k: 'g:comets', a: c.here + 0.56},
      {k: 'lock', a: c.here + 0.84}];
  }
  let i = 0; beats.forEach((b, k) => { if (t >= b.a) i = k; });
  const bt = beats[i];
  const nb = i + 1 < beats.length ? beats[i + 1].a : len;
  const fp: FrameP = {k: bt.k, t, a: bt.a, b: nb, A, d};
  let el: React.ReactNode;
  if (bt.k === 'money') el = <FMoney {...fp} />;
  else if (bt.k === 'curry') el = <FCurry {...fp} />;
  else if (bt.k === 'curryName') el = <FCurry {...fp} word="STEPH CURRY" />;
  else if (bt.k === 'olaj') el = <FOlaj {...fp} />;
  else if (bt.k === 'boston') el = <FBoston {...fp} nineAt={c.nine} />;
  else if (bt.k === 'duel') el = <FDuel {...fp} />;
  else if (bt.k === 'words') el = <FWords {...fp} lines={['THE', 'WILDEST', 'WEEK?']} />;
  else if (bt.k === 'wordsC') el = <FWords {...fp} lines={["DON'T", 'MISS', 'THIS WEEK']} />;
  else if (bt.k === 'lock') el = <LockUp t={t} a={bt.a} period={d.period} />;
  else el = <FGlimpse {...fp} k={bt.k.slice(2)} />;
  const inP = i === 0 ? 1 : p01(t, bt.a, bt.a + 0.1);
  if (inP >= 1) return <AbsoluteFill>{el}</AbsoluteFill>;
  const pb = beats[i - 1];
  const prev = <Hook t={bt.a - 0.001} c={c} A={A} v={v} d={d} len={len} />;   // previous beat frozen underneath (no black gap)
  return (
    <AbsoluteFill>
      {pb && prev}
      <AbsoluteFill style={{clipPath: `inset(0 0 ${(1 - inP) * 100}% 0)`}}>{el}</AbsoluteFill>
    </AbsoluteFill>
  );
};

// =================================================================== BUCKS — fine, picks, suspension
export const Bucks: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.bucks;
  const ph = p01(t, 0, 0.5);
  const fineOn = c.m15 - 0.1;                 // counter starts with "$15"
  const red = p01(t, fineOn + 0.9, fineOn + 1.3);
  const phase3 = p01(t, c.two - 0.25, c.two + 0.1);
  const phase4 = p01(t, c.cap - 0.15, c.cap + 0.2);
  const photoOut = p01(t, fineOn - 0.3, fineOn + 0.1);
  return (
    <AbsoluteFill>
      <Bg c1="#0B5A2C" c2="#01100A" at="25% 25%" />
      <AbsoluteFill style={{background: `radial-gradient(120% 80% at 50% 40%, rgba(150,14,24,${0.85 * red * (1 - phase3)}) 0%, rgba(10,0,2,${0.9 * red * (1 - phase3)}) 100%)`}} />
      <SideLight from="left" o={0.18} />
      {/* phase 1: archive photo in depth + logo + headline */}
      <div style={abs({left: 64, top: 520, width: 952, height: 600, opacity: ph * (1 - photoOut), transform: `translateY(${(1 - ph) * 40}px) scale(${1 - 0.04 * photoOut})`,
        boxShadow: '0 40px 80px rgba(0,0,0,0.5)', borderRadius: 10, overflow: 'hidden'})}>
        <Pic a={A.bucks} x={0} y={0} w={952} h={600} focus={[0.35, 0.3]} push={0.04 * p01(t, 0, 3, (x) => x)} />
        <FileTag x={18} y={18} text="ARCHIVE PHOTO" />
      </div>
      <TeamLogoReveal logo={A.logo_bucks} t={t} at={0.05} x={lerp(170, 540, photoOut * (1 - phase3))} y={lerp(350, 420, photoOut * (1 - phase3))}
        size={lerp(260, 300, photoOut)} opacity={1 - 0.75 * phase3} />
      <div style={abs({left: 330, top: 260, opacity: (1 - photoOut)})}>
        <Kicker color={PAL.mil.cream} size={28} ls={7}>MILWAUKEE BUCKS</Kicker>
        <Reveal p={ph}><Disp size={120} color="#fff">NBA RULING</Disp></Reveal>
      </div>
      {/* phase 2: money */}
      <AbsoluteFill style={{opacity: 1 - phase3}}>
        <MoneyField t={t} at={fineOn - 0.2} y={980} count={10} c1={red > 0.5 ? '#6B2A2E' : '#2E6B3F'} c2={red > 0.5 ? '#300A0D' : '#123A22'} />
        <div style={abs({left: 0, right: 0, top: 650, display: 'flex', justifyContent: 'center', opacity: p01(t, fineOn - 0.1, fineOn + 0.05)})}>
          <MoneyCounter t={t} at={fineOn} value={D.fine} dur={1.0} size={185} color="#fff" />
        </div>
        <div style={abs({left: 0, right: 0, top: 870, display: 'flex', justifyContent: 'center', opacity: p01(t, fineOn + 1.0, fineOn + 1.2),
          transform: `scale(${lerp(1.3, 1, p01(t, fineOn + 1.0, fineOn + 1.2))})`})}>
          <div style={{background: '#E0303A', padding: '10px 28px 6px', borderRadius: 6}}><Disp size={76} color="#fff">FINE</Disp></div>
        </div>
      </AbsoluteFill>
      {/* phase 3: draft picks */}
      <div style={abs({left: 64, top: 640, opacity: phase3 * (1 - phase4)})}>
        <Kicker color={PAL.mil.cream} size={30} ls={7}>ALSO LOST</Kicker>
      </div>
      {phase3 > 0 && (
        <DraftPickRemoval t={t} at={c.two - 0.1} strikeAt={c.picks + 0.35} outAt={c.cap - 0.25} y={700}
          picks={D.picks.map((y: string) => ({year: y, label: '1ST-ROUND PICK'}))} logo={A.logo_bucks} ink={PAL.mil.green} card={PAL.mil.cream} />
      )}
      {/* phase 4: why + suspension */}
      <div style={abs({left: 64, right: 64, top: 640, opacity: phase4})}>
        <Kicker color={PAL.mil.cream} size={30} ls={7}>WHY</Kicker>
        <Reveal p={phase4}><Disp size={112} color="#fff" lh={0.95}>SALARY CAP<br />CIRCUMVENTION</Disp></Reveal>
        <div style={{marginTop: 46, display: 'flex', alignItems: 'center', gap: 22, opacity: p01(t, c.cap + 0.2, c.cap + 0.5)}}>
          <div style={{background: '#E0303A', padding: '8px 18px 5px', borderRadius: 5}}><Kicker color="#fff" size={26} ls={4}>SUSPENDED</Kicker></div>
          <Kicker color="#fff" size={26} ls={3}>{D.suspension}</Kicker>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== CURRY — intro → duel + ranking (17→16→15)
export const CurryRank: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.curry;
  const intro = 1 - p01(t, c.toronto - 0.1, c.toronto + 0.12, easeInOut);   // intro composition until "Toronto"
  const duel = 1 - intro;
  const swap1 = p01(t, c.olaj - 0.05, c.olaj + 0.35, easeInOut);
  const derIn = p01(t, c.der - 0.25, c.der + 0.15, easeInOut);
  return (
    <AbsoluteFill>
      <Bg c1="#1D428A" c2="#040B22" at="60% 30%" />
      {/* INTRO */}
      <AbsoluteFill style={{opacity: intro}}>
        <div style={abs({left: 0, right: 0, top: 260, display: 'flex', justifyContent: 'center'})}>
          <Disp size={330} color="rgba(255,199,44,0.95)">CURRY</Disp>
        </div>
        <Cut a={A.curry_celebrate} h={1000} cx={560} bottom={1360} fade={220} scale={lerp(1.06, 1, p01(t, 0, 1))} />
        <div style={abs({left: 64, top: 1180, opacity: p01(t, c.night - 0.1, c.night + 0.2)})}>
          <Kicker color="#fff" size={34} ls={8}>ONE NIGHT IN TORONTO</Kicker>
        </div>
      </AbsoluteFill>
      {/* DUEL panel (top) */}
      <div style={abs({left: 0, top: 210, width: W, height: 640, overflow: 'hidden', opacity: duel, transform: `translateY(${(1 - duel) * -60}px)`})}>
        <AbsoluteFill style={{background: `linear-gradient(112deg, ${HOU.red} 0%, ${HOU.deep} 50%, #1D428A 50%, #0B1E4A 100%)`}} />
        <Cut a={A.olajuwon} h={700} cx={250} bottom={700} shadow fade={60} style={{opacity: lerp(1, 0.55, derIn)}} />
        <Cut a={A.curry_celebrate} h={600} cx={820} bottom={660} fade={60} />
        <div style={abs({left: 40, top: 520, opacity: lerp(1, 0, derIn)})}>
          <Disp size={64} color="#fff">OLAJUWON</Disp>
          <Kicker color="#fff" size={26} ls={3}>{D.olajPts} PTS</Kicker>
        </div>
        <div style={abs({left: 40, top: 520, opacity: derIn})}>
          <Disp size={64} color="#fff">DEROZAN</Disp>
          <Kicker color="#fff" size={26} ls={3}>{D.derPts} PTS</Kicker>
        </div>
        <div style={abs({right: 40, top: 30, textAlign: 'right'})}>
          <Disp size={64} color="#FFC72C">CURRY</Disp>
        </div>
        <div style={abs({right: 40, top: 110, opacity: swap1})}>
          <div style={{background: '#FFC72C', padding: '6px 14px 3px', borderRadius: 5}}><Kicker color={PAL.gsw.ink} size={24} ls={4}>PASSED</Kicker></div>
        </div>
      </div>
      {/* RANKING (bottom) */}
      <div style={abs({left: 0, top: 0, opacity: duel})}>
        <div style={abs({left: 64, top: 880})}><Kicker color="rgba(255,255,255,0.7)" size={24} ls={6}>NBA ALL-TIME SCORING</Kicker></div>
        <HistoricScoringRank t={t} firstRank={D.firstRank} start={['der', 'olaj', 'curry']}
          rows={[{key: 'der', name: 'DEMAR DEROZAN', pts: D.derPts}, {key: 'olaj', name: 'HAKEEM OLAJUWON', pts: D.olajPts},
            {key: 'curry', name: 'STEPH CURRY', hero: true}]}
          moves={[{at: c.olaj, hero: 'curry', passes: 'olaj'}, {at: c.der, hero: 'curry', passes: 'der'}]}
          x={64} y={930} w={952} rh={118} ink="#fff" muted="rgba(255,255,255,0.45)" heroBg="#FFC72C" heroInk={PAL.gsw.ink} heroAccent={PAL.gsw.ink}
          heroPts={D.curryPts} showHeroPtsAt={c.der + 0.3} />
      </div>
    </AbsoluteFill>
  );
};

export const Curry15: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.curry;
  const a = p01(t, 0, 0.35);
  return (
    <AbsoluteFill>
      <Bg c1="#FFC72C" c2="#E0A800" at="50% 30%" />
      <SideLight from="right" o={0.3} />
      <div style={abs({left: 0, right: 0, top: 230, display: 'flex', justifyContent: 'center', transform: `scale(${lerp(1.15, 1, a)})`, opacity: a})}>
        <Disp size={470} color={PAL.gsw.blue}>15TH</Disp>
      </div>
      <Cut a={A.curry_celebrate} h={820} cx={560} bottom={1350} fade={200} scale={lerp(1.04, 1, p01(t, 0, 1.4))} />
      <div style={abs({left: 0, right: 0, top: 700, display: 'flex', justifyContent: 'center', opacity: p01(t, 0.15, 0.45)})}>
        <div style={{background: PAL.gsw.blue, padding: '10px 24px 6px', borderRadius: 6}}><Kicker color="#fff" size={34} ls={8}>ALL-TIME SCORING</Kicker></div>
      </div>
      <div style={abs({left: 64, right: 64, top: 1180, display: 'flex', justifyContent: 'space-between', opacity: p01(t, 0.7, 1.0)})}>
        <div style={{background: 'rgba(14,30,63,0.88)', padding: '10px 18px 7px', borderRadius: 6}}><Kicker color="#fff" size={24} ls={3}>{D.curryPts} PTS</Kicker></div>
        <div style={{background: 'rgba(14,30,63,0.88)', padding: '10px 18px 7px', borderRadius: 6}}><Kicker color="#FFC72C" size={24} ls={3}>NEXT: {D.next}</Kicker></div>
      </div>
      <Sheen t={t} a={0.05} b={0.9} />
    </AbsoluteFill>
  );
};

export const CurryMil: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.curryMil;
  return (
    <AbsoluteFill>
      <Bg c1="#123677" c2="#030A1F" at="70% 30%" />
      <Img src={staticFile(A.logo_bucks.src)} style={abs({left: 560, top: 250, width: 560 * A.logo_bucks.w / A.logo_bucks.h * 1.4, height: 560 * 1.4, opacity: 0.13 * p01(t, 0, 0.4),
        filter: 'blur(2px)', transform: `translateX(${-30 * p01(t, 0, 3, (x) => x)}px)`})} />
      <Cut a={A.curry_dribble} h={930} cx={720} bottom={1350} fade={160} scale={lerp(1.04, 1, p01(t, 0, 1))} />
      <div style={abs({left: 64, top: 250})}>
        <Kicker color="#FFC72C" size={30} ls={7}>TWO DAYS LATER</Kicker>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, marginTop: 14, opacity: p01(t, c.mil - 0.3, c.mil)}}>
          <Img src={staticFile(A.logo_bucks.src)} style={{height: 70, width: 70 * A.logo_bucks.w / A.logo_bucks.h}} />
          <Kicker color="#fff" size={30} ls={4}>AT MILWAUKEE</Kicker>
        </div>
      </div>
      <div style={abs({left: 50, top: 520})}>
        <StatCounter t={t} at={c.p31 - 0.1} value={D.pts} label="POINTS" size={330} color="#FFC72C" labelColor="#fff" dur={0.45} />
      </div>
      <div style={abs({left: 64, top: 930, opacity: p01(t, c.mil, c.mil + 0.3)})}>
        <Disp size={84} color="#fff">{D.result}</Disp>
        <Kicker color="#FFC72C" size={28} ls={4} style={{marginTop: 10}}>{D.threes} THREES</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== BOSTON
export const Boston: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.boston;
  const tat = p01(t, c.tatum - 0.35, c.tatum + 0.1, easeInOut);
  return (
    <AbsoluteFill>
      <Bg c1="#08743A" c2="#011A0E" at="40% 25%" />
      <SideLight from="right" o={0.14} />
      <TeamLogoReveal logo={A.logo_celtics} t={t} at={0.0} x={lerp(540, 150, p01(t, 0.15, 0.5, easeInOut))} y={lerp(560, 330, p01(t, 0.15, 0.5, easeInOut))}
        size={lerp(420, 170, p01(t, 0.15, 0.5, easeInOut))} glow="rgba(255,255,255,0.12)" />
      <div style={abs({left: 270, top: 290, opacity: p01(t, 0.35, 0.6)})}><Disp size={84} color="#fff">BOSTON CELTICS</Disp></div>
      <AbsoluteFill style={{opacity: p01(t, 0.4, 0.6)}}>
        <WinStreakTracker t={t} at={c.won - 0.05} n={D.streak} step={0.09} x={64} y={480} w={952} on="#fff" off="rgba(255,255,255,0.12)" ink="#fff" label="" />
      </AbsoluteFill>
      <Cut a={A.tatum} h={900} cx={lerp(1250, 830, tat)} bottom={1350} fade={140} />
      <div style={abs({left: 64, top: 880, opacity: tat})}>
        <Kicker color="#fff" size={30} ls={6}>JAYSON TATUM</Kicker>
        <StatCounter t={t} at={c.p35 - 0.1} value={D.tatumPts} label="POINTS" size={260} color="#fff" labelColor="rgba(255,255,255,0.85)" dur={0.4} />
        <Kicker color="#fff" size={24} ls={3} style={{marginTop: 12, opacity: p01(t, c.det - 0.1, c.det + 0.2)}}>{D.result}</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== GIANNIS / MIAMI
export const Giannis: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.giannis;
  const a = p01(t, 0, 0.6);
  const rim = p01(t, c.rim - 0.4, c.rim);
  return (
    <AbsoluteFill>
      <Bg c1="#6A0A17" c2="#0B0102" at="50% 30%" />
      <Img src={staticFile(A.logo_heat.src)} style={abs({left: 60, top: 180, width: 960, height: 960, opacity: 0.2 * a,
        transform: `scale(${lerp(1.1, 1, a)}) translateY(${-20 * p01(t, 0, 5, (x) => x)}px)`, filter: 'blur(1.5px)'})} />
      <SideLight from="left" o={0.2} />
      <Cut a={A.giannis} w={1180} cx={600} bottom={1360} fade={170} scale={lerp(1.06, 1, a)} />
      <div style={abs({left: 64, top: 236})}>
        <TeamLogoReveal logo={A.logo_heat} t={t} at={0.1} x={50} y={46} size={92} />
        <div style={{marginLeft: 120}}>
          <Kicker color="#fff" size={26} ls={6}>GIANNIS · MIAMI HEAT</Kicker>
        </div>
      </div>
      {/* three stat components: points (lead), rebounds, blocks */}
      <div style={abs({left: 64, top: 330})}>
        <StatCounter t={t} at={c.p33 - 0.1} value={D.pts} label="POINTS" size={250} color="#fff" labelColor="#fff" dur={0.45} />
      </div>
      <div style={abs({left: 64, top: 690, display: 'flex', gap: 40})}>
        <div style={{background: 'rgba(0,0,0,0.45)', padding: '16px 24px', borderRadius: 10}}>
          <StatCounter t={t} at={c.reb - 0.1} value={D.reb} label="REBOUNDS" size={120} color="#fff" labelColor="#fff" dur={0.3} />
        </div>
      </div>
      <div style={abs({left: 64, top: 960, opacity: 1})}>
        <div style={{background: rim > 0 ? PAL.mia.red : 'rgba(0,0,0,0.45)', padding: '16px 24px', borderRadius: 10, display: 'inline-block',
          boxShadow: rim > 0.5 ? '0 0 40px rgba(200,16,46,0.6)' : 'none'}}>
          <StatCounter t={t} at={c.blk - 0.1} value={D.blk} label="BLOCKS" size={120} color="#fff" labelColor="#fff" dur={0.3} />
        </div>
        <Kicker color="#fff" size={22} ls={3} style={{marginTop: 12, opacity: rim}}>SEASON HIGH · {D.result}</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== ZVEZDA — scoreboard, then assists record bar
export const ZvezdaScore: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.zvezda;
  const sb = p01(t, c.red - 0.3, c.red + 0.1);
  return (
    <AbsoluteFill>
      <Bg c1={PAL.zvz.red} c2="#2A0207" />
      <Pic a={A.zvezda_team} x={0} y={210} w={1080} h={760} push={0.05 * p01(t, 0, 8, (x) => x)} />
      <AbsoluteFill style={{background: `linear-gradient(to bottom, rgba(0,0,0,0) 30%, rgba(42,2,7,${lerp(0.6, 0.95, sb)}) 52%)`}} />
      <div style={abs({left: 64, top: 236, opacity: 1 - sb * 0.0})}>
        <div style={{background: '#F25C05', padding: '8px 18px 5px', borderRadius: 5, display: 'inline-block'}}><Kicker color="#fff" size={26} ls={6}>EUROLEAGUE · ROUND {D.round}</Kicker></div>
      </div>
      <div style={abs({left: 64, top: 860, opacity: p01(t, 0.15, 0.45) * (1 - sb)})}>
        <Kicker color="#fff" size={32} ls={8}>EVEN CRAZIER IN</Kicker>
        <Disp size={170} color="#fff">EUROLEAGUE</Disp>
      </div>
      <SportsScoreboard t={t} at={c.beat} home={{name: D.home, score: D.hs, color: PAL.zvz.red}} away={{name: D.away, score: D.as, color: '#1A1A1A'}}
        x={64} y={860} w={952} tag={`+${D.hs - D.as}`} tagAt={c.by40} />
      <div style={abs({left: 64, top: 1248, opacity: p01(t, c.biggest - 0.1, c.biggest + 0.25)})}>
        <Disp size={58} color="#fff">BIGGEST EUROLEAGUE WIN</Disp><Disp size={58} color="#fff">IN CLUB HISTORY</Disp>
      </div>
      <Sheen t={t} a={c.biggest} b={c.biggest + 0.9} />
    </AbsoluteFill>
  );
};

export const ZvezdaAssists: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.zvezda;
  return (
    <AbsoluteFill>
      <Bg c1="#8E0A1C" c2="#1A0105" at="30% 20%" />
      <Cut a={A.zvezda_player} w={980} cx={700} bottom={1360} fade={160} style={{opacity: 0.9}} />
      <AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(26,1,5,0.9) 0%, rgba(26,1,5,0.55) 45%, rgba(26,1,5,0) 70%)'}} />
      <div style={abs({left: 64, top: 236})}><Kicker color="#fff" size={28} ls={6}>RED STAR · TEAM ASSISTS</Kicker></div>
      <RecordProgressBar t={t} at={0.1} value={D.ast} record={D.astRecord} x={64} y={290} w={952} fill="#fff" ink="#fff"
        unit="ASSISTS" label={`ONE SHORT OF THE RECORD (${D.astRecord})`} labelAt={c.short - 0.15} />
      <div style={abs({left: 64, top: 1210, opacity: p01(t, c.short + 0.4, c.short + 0.7)})}>
        <div style={{background: 'rgba(0,0,0,0.6)', padding: '10px 18px 7px', borderRadius: 6, display: 'inline-block'}}>
          <Kicker color="#fff" size={22} ls={3}>{D.jones}</Kicker>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== MILANO — comeback 1-10 → 8-10
export const Milano: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.milano;
  const n = D.wins.length;
  const step = Math.min(0.14, (c.since - c.seven + 0.25) / n);
  const lit = D.wins.map((_: string, i: number) => p01(t, c.seven + i * step, c.seven + i * step + 0.12));
  const k = lit.filter((x: number) => x > 0.5).length;
  const pos = k / n;
  const w0 = D.startW;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `linear-gradient(to bottom, ${'#141414'} 0%, ${'#050505'} 100%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(120% 80% at 50% 70%, rgba(215,20,26,${0.55 * pos}) 0%, rgba(0,0,0,0) 70%)`}} />
      <Pic a={A.milano} x={0} y={210} w={1080} h={560} focus={[0.5, 0.5]} push={0.04 * p01(t, 0, 4, (x) => x)}
        imgStyle={{filter: `grayscale(${1 - pos}) brightness(${lerp(0.6, 1, pos)})`}} />
      <div style={abs({left: 64, top: 236})}><Kicker color="#fff" size={26} ls={6}>OLIMPIA MILANO · EUROLEAGUE</Kicker></div>
      <div style={abs({left: 64, top: 790})}>
        <Kicker color={k ? '#fff' : PAL.emi.red} size={28} ls={6}>{k ? 'RECORD' : 'NOVEMBER'}</Kicker>
        <Disp size={250} color={pos >= 1 ? '#fff' : lerp(0, 1, pos) > 0.5 ? '#fff' : PAL.emi.red} style={{fontVariantNumeric: 'tabular-nums'}}>
          {w0 + k}–{D.losses}</Disp>
      </div>
      <div style={abs({left: 64, right: 64, top: 1090, display: 'flex', gap: 10})}>
        {D.wins.map((code: string, i: number) => (
          <div key={code} style={{flex: 1, height: 96, borderRadius: 8, background: lit[i] > 0 ? PAL.emi.red : 'rgba(255,255,255,0.08)',
            transform: `translateY(${(1 - lit[i]) * 16}px)`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
            <span style={{fontFamily: 'Anton, Impact, sans-serif', fontSize: 36, color: lit[i] > 0 ? '#fff' : 'rgba(255,255,255,0.3)'}}>W</span>
            <span style={{fontFamily: 'Inter, Arial, sans-serif', fontWeight: 800, fontSize: 15, letterSpacing: 1, color: 'rgba(255,255,255,0.8)'}}>{code}</span>
          </div>
        ))}
      </div>
      <div style={abs({left: 64, top: 1220, opacity: p01(t, c.since - 0.1, c.since + 0.2)})}>
        <Disp size={70} color="#fff">{n} STRAIGHT WINS</Disp>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== WNBA — schedule
export const Wnba: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.wnba;
  return (
    <AbsoluteFill>
      <Bg c1={PAL.wnba.navy} c2={PAL.wnba.deep} at="50% 25%" />
      <Pic a={A.wnba} x={0} y={210} w={1080} h={600} focus={[0.5, 0.4]} push={0.04 * p01(t, 0, 4, (x) => x)} />
      <AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(6,20,40,0) 30%, rgba(6,20,40,1) 43%)'}} />
      <div style={abs({left: 64, top: 236})}><div style={{background: PAL.wnba.orange, padding: '8px 18px 5px', borderRadius: 5, display: 'inline-block'}}>
        <Kicker color="#fff" size={26} ls={6}>WNBA · {D.year} SCHEDULE</Kicker></div></div>
      <div style={abs({left: 64, top: 840})}>
        <div style={{position: 'relative', height: 140}}>
          <div style={{position: 'absolute', opacity: 1 - p01(t, c.year - 0.15, c.year)}}><Reveal p={p01(t, 0.1, 0.4)}><Disp size={150} color="#fff">WNBA</Disp></Reveal></div>
          <div style={{position: 'absolute'}}><Reveal p={p01(t, c.year - 0.1, c.year + 0.2)}><Disp size={150} color="#fff">{D.year} SEASON</Disp></Reveal></div>
        </div>
      </div>
      <ScheduleReveal t={t} at={c.sched - 0.1} months={D.months} x={64} y={1010} w={952} ink="#fff" on={PAL.wnba.orange}
        subs={D.monthSubs} />
      <div style={abs({right: 64, top: 1150, display: 'flex', alignItems: 'baseline', gap: 14, opacity: p01(t, c.teams - 0.1, c.teams + 0.1)})}>
        <StatCounter t={t} at={c.teams - 0.1} value={D.teams} label="TEAMS" size={120} color={PAL.wnba.orange} labelColor="#fff" dur={0.4} align="center" />
      </div>
    </AbsoluteFill>
  );
};

export const Comets: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.wnba;
  const r = p01(t, 0, 0.7, easeInOut);
  const lines = p01(t, 0, 1.2, (x) => x);
  const g = p01(t, c.games - 0.15, c.games + 0.15);
  return (
    <AbsoluteFill>
      <Bg c1="#0E2A5A" c2="#03081A" at="50% 40%" />
      <AbsoluteFill style={{background: `radial-gradient(60% 40% at 25% 45%, rgba(200,16,46,${0.35 * r}) 0%, rgba(0,0,0,0) 100%), radial-gradient(60% 40% at 80% 40%, rgba(60,120,255,${0.3 * r}) 0%, rgba(0,0,0,0) 100%)`}} />
      {[0, 1, 2, 3, 4].map((i) => (
        <div key={i} style={abs({left: -400 + lerp(0, 1800, (lines + i * 0.17) % 1), top: 330 + i * 170, width: 360, height: 3,
          background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.45))', opacity: 1 - g})} />
      ))}
      <div style={abs({left: 190, top: 300, width: 700, height: 878, transform: `scale(${lerp(1.12, 1, r)}) translateY(${-16 * p01(t, 0, 4, (x) => x)}px)`,
        clipPath: `circle(${r * 80}% at 50% 40%)`, borderRadius: 14, overflow: 'hidden', boxShadow: '0 40px 90px rgba(0,0,0,0.55)', opacity: 1 - 0.65 * g})}>
        <Pic a={A.comets} x={0} y={0} w={700} h={878} />
      </div>
      <div style={abs({left: 0, right: 0, top: 1150, textAlign: 'center', opacity: p01(t, c.back - 0.1, c.back + 0.2) * (1 - g)})}>
        <Disp size={98} color="#fff">HOUSTON COMETS</Disp>
        <Disp size={98} color={PAL.wnba.orange}>ARE BACK</Disp>
      </div>
      <div style={abs({left: 0, right: 0, top: 600, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: g})}>
        <StatCounter t={t} at={c.games - 0.15} value={D.games} label="GAMES EACH · A RECORD" size={380} color="#fff" labelColor={PAL.wnba.orange} dur={0.45} align="center" />
      </div>
      <div style={abs({left: 64, top: 236})}><Kicker color="rgba(255,255,255,0.7)" size={20} ls={3}>IMAGE: WNBA</Kicker></div>
    </AbsoluteFill>
  );
};

// =================================================================== AL AHLY — trophy focus, back-to-back
export const Ahly: React.FC<SceneProps> = ({t, c, A, d}) => {
  const D = d.ahly;
  const s = p01(t, c.score - 0.15, c.score + 0.2);
  return (
    <AbsoluteFill>
      <Bg c1="#5A0A10" c2="#120102" at="50% 35%" />
      <AbsoluteFill style={{background: 'radial-gradient(40% 30% at 50% 38%, rgba(217,180,90,0.25) 0%, rgba(0,0,0,0) 100%)'}} />
      <div style={abs({left: 140, top: 210, width: 800, height: 1000, borderRadius: 12, overflow: 'hidden', boxShadow: '0 40px 90px rgba(0,0,0,0.6)',
        transform: `scale(${lerp(1.0, 1.04, p01(t, 0, 6, (x) => x))})`})}>
        <Pic a={A.ahly} x={0} y={0} w={800} h={1000} focus={[0.5, 0.42]} />
      </div>
      {[[100, 180], [940, 180], [100, 1230], [940, 1230]].map(([x, y], i) => (
        <div key={i} style={abs({left: x - (i % 2 ? 40 : 0), top: y - (i > 1 ? 40 : 0), width: 40, height: 40,
          borderLeft: i % 2 ? 'none' : `3px solid ${PAL.ahly.gold}`, borderRight: i % 2 ? `3px solid ${PAL.ahly.gold}` : 'none',
          borderTop: i < 2 ? `3px solid ${PAL.ahly.gold}` : 'none', borderBottom: i > 1 ? `3px solid ${PAL.ahly.gold}` : 'none', opacity: p01(t, 0.2, 0.6)})} />
      ))}
      <div style={abs({left: 64, top: 236})}><div style={{background: 'rgba(0,0,0,0.6)', padding: '8px 16px 5px', borderRadius: 5}}>
        <Kicker color={PAL.ahly.gold} size={24} ls={5}>AL AHLY · WOMEN'S BASKETBALL LEAGUE AFRICA</Kicker></div></div>
      <AbsoluteFill style={{background: `linear-gradient(to bottom, rgba(18,1,2,0) 50%, rgba(18,1,2,${0.85 * p01(t, c.champs - 0.2, c.champs + 0.2)}) 70%)`}} />
      <div style={abs({left: 64, top: 1040, opacity: p01(t, 0.2, 0.5) * (1 - p01(t, c.champs - 0.25, c.champs - 0.05))})}>
        <div style={{background: 'rgba(18,1,2,0.8)', padding: '10px 20px 4px', borderRadius: 6, display: 'inline-block'}}><Disp size={110} color={PAL.ahly.gold}>AL AHLY</Disp></div>
      </div>
      <div style={abs({left: 64, top: 930, opacity: p01(t, c.champs - 0.1, c.champs + 0.2) * (1 - s)})}>
        <Disp size={120} color="#fff">AFRICAN</Disp><Disp size={120} color={PAL.ahly.gold}>CHAMPIONS</Disp>
      </div>
      <div style={abs({right: 64, top: 950, opacity: p01(t, c.b2b - 0.3, c.b2b) * (1 - s)})}>
        <ChampionshipReveal t={t} at={c.b2b - 0.1} years={D.years} gold={PAL.ahly.gold} ink="#fff" x={-330} y={-20} step={0.3} size={130} />
      </div>
      <div style={abs({left: 64, right: 64, top: 960, opacity: s})}>
        <Kicker color={PAL.ahly.gold} size={26} ls={5}>FINAL</Kicker>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 26}}>
          <Disp size={190} color="#fff" style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(D.hs * p01(t, c.score - 0.15, c.score + 0.4))}–{D.as}</Disp>
          <Trophy size={70} lit={1} gold={PAL.ahly.gold} />
        </div>
        <Kicker color="#fff" size={22} ls={3}>{D.final}</Kicker>
      </div>
      <Sheen t={t} a={c.b2b} b={c.b2b + 0.9} color="217,180,90" />
    </AbsoluteFill>
  );
};

// =================================================================== CLOSE — "One minute. The world of basketball. Every week."
export const Close: React.FC<SceneProps> = ({t, c, A, d, len}) => {
  const words = [{a: 0, w: 'ONE MINUTE.'}, {a: c.world, w: 'THE WORLD OF BASKETBALL.'}, {a: c.every, w: 'EVERY WEEK.'}];
  const logoP = p01(t, c.follow - 0.15, c.follow + 0.3);
  let i = 0; words.forEach((x, k) => { if (t >= x.a) i = k; });
  const thumbs = [A.curry_celebrate, A.tatum, A.giannis, A.zvezda_player];
  return (
    <AbsoluteFill>
      <Bg c1={PAL.e2a.bg} c2={PAL.e2a.deep} at="50% 40%" />
      <AbsoluteFill style={{opacity: 1 - logoP}}>
        <div style={abs({left: 64, top: 300, right: 64})}>
          {words.map((x, k) => (
            <Reveal key={k} p={p01(t, x.a - 0.05, x.a + 0.2)} style={{marginBottom: 10}}>
              <Disp size={k === 1 ? 104 : 150} color={k === i ? PAL.e2a.acc : '#fff'} style={{whiteSpace: 'normal'}}>{x.w}</Disp>
            </Reveal>
          ))}
        </div>
        <div style={abs({left: 64, right: 64, top: 900, display: 'flex', gap: 16})}>
          {thumbs.map((a, k) => (
            <div key={k} style={{flex: 1, height: 330, borderRadius: 10, overflow: 'hidden', position: 'relative', background: 'rgba(255,255,255,0.06)',
              opacity: p01(t, 0.3 + k * 0.12, 0.6 + k * 0.12), transform: `translateY(${(1 - p01(t, 0.3 + k * 0.12, 0.6 + k * 0.12)) * 30}px)`}}>
              <Img src={staticFile(a.src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{opacity: logoP}}>
        <Sheen t={t} a={c.follow} b={c.follow + 1.0} color="201,162,77" />
        <div style={abs({left: 0, right: 0, top: 520, display: 'flex', flexDirection: 'column', alignItems: 'center'})}>
          <Img src={staticFile(LOGO)} style={{width: 230 * LOGO_ASPECT, height: 230, transform: `scale(${lerp(0.9, 1, logoP) * lerp(1, 1.05, p01(t, c.follow + 0.3, len, (x) => x))})`}} />
          <div style={{marginTop: 34}}><Disp size={170} color="#fff"><span style={{color: PAL.e2a.acc}}>E2A</span> WEEKLY</Disp></div>
          <Kicker color="rgba(255,255,255,0.85)" size={30} ls={8} style={{marginTop: 16}}>FOLLOW FOR NEXT WEEK</Kicker>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const SCENES: Record<string, React.FC<SceneProps>> = {
  hook: Hook, bucks: Bucks, curryRank: CurryRank, curry15: Curry15, curryMil: CurryMil, boston: Boston, giannis: Giannis,
  zvezdaScore: ZvezdaScore, zvezdaAssists: ZvezdaAssists, milano: Milano, wnba: Wnba, comets: Comets, ahly: Ahly, close: Close,
};
