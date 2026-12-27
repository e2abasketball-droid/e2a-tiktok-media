// MDS DEMO C — "Weekly Report" motion test (9:16, 27.5 s).
// Re-edit of E2A Weekly EP001 V004 (hook A + Bucks + Curry) with MDS components, on the EXISTING V004 voice take
// (0-26.30 s of stems/voice.flac, cut in a measured silence) and the V004 E2A music stem. No new voice, no photos
// (typographic treatment only), every figure from docs/03_VERIFICACION_NOTICIAS.md (see README on the mount).
// Timing: all cues come from the master STT (stt_master_A.json, Scribe) -> F(seconds).
import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {C, DUR, FONT, TRACK} from '../../core/tokens';
import {Field, HalfCourtSVG, Logo, Tag} from '../../core/primitives';
import {ramp, stagger, life} from '../../core/motion';
import {CountUpNumber, ImpactTitle, Lockup, MaskReveal} from '../../type';
import {MoneyMagnitude, ResultCard, Standings} from '../../sports';
import {SubtitleTrack, SubsData} from '../../subs/SubtitleTrack';
import {AbsSeries, Boundary, F, SceneDef} from '../series';
import subs from './subs.json';

export const DEMO_C_FRAMES = 825; // 27.5 s: voice ends 26.30 s, music tail fades to 27.5 s

const SRC = {
  bucks: 'ESPN · AP · Sky Sports',
  boston: 'ESPN · AP',
  rank: 'Yahoo Sports · ClutchPoints',
  curryMil: 'Warriors.com',
};

/** navy field + one faint half court (owned geometry) — the weekly "studio" */
const Studio: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <Field vignette={0.4}>
    <div style={{position: 'absolute', left: -60, right: -60, bottom: -40, opacity: 0.55}}>
      <HalfCourtSVG stroke={C.gold} opacity={0.12} width={0.04} style={{width: 1200, transform: 'rotate(180deg)'}} />
    </div>
    {children}
  </Field>
);

/** chapter tag at the top band (level 4) */
const Chapter: React.FC<{n: string; text: string; inAt: number}> = ({n, text, inAt}) => {
  const f = useCurrentFrame();
  const k = ramp(f, inAt, DUR.quick, 'punch');
  return (
    <div style={{position: 'absolute', left: 130, top: 272, display: 'flex', alignItems: 'center', gap: 18, opacity: k, transform: `translateX(${(1 - k) * -24}px)`}}>
      <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 40, color: C.gold}}>{n}</span>
      <div style={{width: 36 * k, height: 3, background: C.gold}} />
      <Tag color={C.white} size={32}>{text}</Tag>
    </div>
  );
};

/** nine W blocks lighting one by one (stagger budget 15 f) */
const Streak: React.FC<{n: number; inAt: number; y: number}> = ({n, inAt, y}) => {
  const f = useCurrentFrame();
  const s = 74, gap = 12, w = n * s + (n - 1) * gap;
  return (
    <div style={{position: 'absolute', left: (1080 - w) / 2 - 22, top: y, display: 'flex', gap}}>
      {Array.from({length: n}, (_, i) => {
        const k = ramp(f, inAt + stagger(i, n, 2, 15), DUR.quick, 'settle');
        return (
          <div key={i} style={{width: s, height: s, borderRadius: 8, background: k > 0.5 ? C.gold : 'rgba(255,255,255,0.08)', border: `2px solid ${k > 0.5 ? C.goldLight : C.hairline}`,
            display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.7 + 0.3 * k})`}}>
            <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 44, color: k > 0.5 ? C.navy : C.haze}}>W</span>
          </div>
        );
      })}
    </div>
  );
};

/** draft pick chips that get struck through (gold rule, dimmed: no red outside defence errors) */
const PickChips: React.FC<{years: string[]; inAt: number; strikeAt: number; y: number}> = ({years, inAt, strikeAt, y}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: 130, top: y, display: 'flex', gap: 22}}>
      {years.map((yr, i) => {
        const k = ramp(f, inAt + i * 4, DUR.std, 'punch');
        const s = ramp(f, strikeAt + i * 4, DUR.std, 'enter');
        return (
          <div key={yr} style={{position: 'relative', width: 388, padding: '18px 26px', background: C.navyLift, border: `1px solid ${C.hairline}`, borderRadius: 10,
            opacity: k * (1 - 0.45 * s), transform: `translateY(${(1 - k) * 30}px)`}}>
            <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 64, color: C.white, lineHeight: 1}}>{yr}</div>
            <div style={{marginTop: 6, fontFamily: FONT.sub, fontWeight: 700, fontSize: 26, letterSpacing: TRACK.label, color: C.mist}}>1ST-ROUND PICK</div>
            <div style={{position: 'absolute', left: 18, right: 18, top: '50%', height: 5, background: C.gold, transformOrigin: '0 50%', transform: `scaleX(${s}) rotate(-6deg)`}} />
          </div>
        );
      })}
    </div>
  );
};

const Note: React.FC<{text: string; inAt: number; y: number; outAt?: number}> = ({text, inAt, y, outAt = 1e9}) => {
  const f = useCurrentFrame();
  const L = life(f, inAt, outAt, DUR.std);
  return (
    <div style={{position: 'absolute', left: 130, top: y, opacity: L.k, transform: `translateY(${(1 - L.inK) * 18}px)`}}>
      <Tag color={C.mist} size={30}>{text}</Tag>
    </div>
  );
};

const LogoIn: React.FC<{inAt: number}> = ({inAt}) => {
  const f = useCurrentFrame();
  const k = ramp(f, inAt, DUR.std, 'enter');
  return <div style={{position: 'absolute', left: 130, top: 330, opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}><Logo h={120} /></div>;
};

// all-time rank goes in the name (the 40 px team chip is too small to read a number at phone size); blank chip = colour key
const row = (rank: string, name: string, pts: string, color?: string) => ({team: {name: `${rank}   ${name}`, short: ' ', color}, pts});

// ------------------------------------------------------------------------------------------------ scenes
const scenes: SceneDef[] = [
  {id: 'hook-money', from: 0, to: 78, render: (t0) => (
    <Studio>
      <CountUpNumber value={15000000} decimals={0} prefix="$" label="NBA fine · Milwaukee Bucks" source={SRC.bucks}
        inAt={F(0.26) - t0} dur={30} intensity="punch" size={190} box={{x: 110, y: 560, w: 820, h: 440}} />
    </Studio>
  )},
  {id: 'hook-curry', from: 78, to: 144, render: (t0) => (
    <Studio>
      <ImpactTitle text="Historic night" inAt={F(2.74) - t0} box={{x: 110, y: 560, w: 820, h: 300}} />
      <MaskReveal text="Steph Curry" level={2} inAt={F(3.94) - t0} box={{x: 110, y: 900, w: 820, h: 120}} color={C.gold} />
    </Studio>
  )},
  {id: 'hook-boston', from: 144, to: 211, render: (t0) => (
    <Studio>
      <CountUpNumber value={9} decimals={0} unit="STRAIGHT" label="wins · Boston Celtics" source={SRC.boston}
        inAt={F(5.12) - t0} dur={16} intensity="punch" size={260} box={{x: 110, y: 480, w: 820, h: 440}} />
      <Streak n={9} inAt={F(5.48) - t0} y={1010} />
    </Studio>
  )},
  {id: 'title', from: 211, to: 264, render: (t0) => (
    <Studio>
      <LogoIn inAt={F(7.12) - t0} />
      <Lockup title="E2A Weekly" secondary="Your week in basketball" tag="Dec 14–20, 2026" inAt={F(7.12) - t0} box={{x: 130, y: 540, w: 800, h: 420}} />
    </Studio>
  )},
  {id: 'bucks', from: 264, to: 486, render: (t0) => (
    <Studio>
      <Chapter n="01" text="The money" inAt={F(8.9) - t0} />
      <div style={{position: 'absolute', left: 130, top: 370}}>
        <MoneyMagnitude amount={15000000} currency="USD" label="NBA FINE · MILWAUKEE BUCKS" source={SRC.bucks} width={790}
          inAt={F(10.08) - t0} countDur={F(11.98) - F(10.08) - 6} />
      </div>
      <PickChips years={['2031', '2032']} inAt={F(13.4) - t0} strikeAt={F(14.2) - t0} y={760} />
      <Note text="For salary cap circumvention" inAt={F(15.08) - t0} y={960} />
    </Studio>
  )},
  {id: 'curry-rank', from: 486, to: 700, render: (t0) => (
    <Studio>
      <Chapter n="02" text="Now, Curry" inAt={F(16.4) - t0} />
      <Note text="One night · Toronto" inAt={F(17.48) - t0} y={360} />
      <div style={{position: 'absolute', left: 130, top: 440}}>
        <Standings title="ALL-TIME NBA SCORING · BEFORE" rank={false} width={790} highlight={2} source={SRC.rank}
          columns={[{key: 'pts', label: 'PTS', width: 170}]} inAt={F(17.94) - t0} outAt={F(21.36) - t0}
          rows={[row('15', 'DeMar DeRozan', '26,952'), row('16', 'Hakeem Olajuwon', '26,946'), row('17', 'Steph Curry', '26,940', C.gold)]} />
      </div>
      <div style={{position: 'absolute', left: 130, top: 440}}>
        <Standings title="ALL-TIME NBA SCORING · AFTER" rank={false} width={790} highlight={0} source={SRC.rank}
          columns={[{key: 'pts', label: 'PTS', width: 170}]} inAt={F(21.36) - t0}
          rows={[row('15', 'Steph Curry', '26,959', C.gold), row('16', 'DeMar DeRozan', '26,952'), row('17', 'Hakeem Olajuwon', '26,946')]} />
      </div>
    </Studio>
  )},
  {id: 'curry-mil', from: 700, to: DEMO_C_FRAMES, render: (t0) => (
    <Studio>
      <Note text="Two days later" inAt={F(23.5) - t0} y={300} />
      <CountUpNumber value={31} decimals={0} unit="PTS" label="Steph Curry · in Milwaukee" inAt={F(24.52) - t0} dur={16}
        intensity="punch" size={230} box={{x: 110, y: 380, w: 820, h: 360}} />
      <div style={{position: 'absolute', left: 130, top: 790}}>
        <ResultCard width={790} status="FINAL · DEC 20" context="6 THREES" source={SRC.curryMil} inAt={F(25.7) - t0}
          home={{name: 'Milwaukee', short: 'MIL', score: 101}} away={{name: 'Golden State', short: 'GSW', score: 116}} />
      </div>
    </Studio>
  )},
];

// one transition family for story changes (weekly profile): layer-slide on hook -> title -> story 1 -> story 2
const cuts: Boundary[] = [null, null, {id: 'tr.layer-slide', dur: 20}, {id: 'tr.layer-slide', dur: 20}, {id: 'tr.layer-slide', dur: 20}, null];

const EndMark: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, F(26.45), DUR.slow, 'calm');
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1290, display: 'flex', justifyContent: 'center', opacity: k * (1 - ramp(f, DEMO_C_FRAMES - 12, 12, 'exit'))}}>
      <Logo h={96} />
    </div>
  );
};

export const MdsDemoCWeekly: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <AbsSeries scenes={scenes} cuts={cuts} />
    <SubtitleTrack data={subs as SubsData} styleId="sports-minimal" />
    <EndMark />
    <Audio src={staticFile('mds/demos/C/weekly_c_mix.wav')} />
  </AbsoluteFill>
);
