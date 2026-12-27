// MDS v1 — compositions of the 'sports' module. Each module registers only its own compositions here.
// Galleries use FICTIONAL teams/players with SAMPLE values (each card shows a SAMPLE DATA tag). Real facts only where
// certain: FIBA/NBA rule values (CompetitionCompare) and distances computed from coordinates (WorldMap, LocationCard).
import React from 'react';
import {AbsoluteFill, Composition, Sequence, useVideoConfig} from 'remotion';
import {C, SAFE_16x9, SAFE_9x16} from '../core/tokens';
import {Field, GalleryCaption, HalfCourtSVG, Logo} from '../core/primitives';
import {Team} from './kit';
import {Scoreboard, ShotClock, ResultCard, ScoreTimeline, ScorePoint} from './scores';
import {PlayerCompare, StatBars, Standings, PercentRing, PercentBar, RecordBadge, PerformanceRadar} from './stats';
import {MoneyMagnitude, ContractCard, TransferCard} from './money';
import {ShotChart, PlayerTag, Shot} from './court';
import {TeamIntro, PlayerCard, CompetitionCompare, Timeline, RuleRow} from './people';
import {WorldMap, LocationCard, CITY} from './geo';
import {formatDistance, haversineKm} from './format';
import {rng} from '../core/motion';

// ---------------------------------------------------------------- sample data (fictional)
const HARBOUR: Team = {name: 'Harbour City', short: 'HBC', color: '#14595E'};
const COSTA: Team = {name: 'Costa Blanca', short: 'CBL', color: '#E9E4D8'};
const NORTE: Team = {name: 'Norte Bilbo', short: 'NRT', color: '#3B4A8C'};
const SURF: Team = {name: 'Surf Coast', short: 'SRF', color: '#C46A2B'};
const PLAINS: Team = {name: 'Red Plains', short: 'RPL', color: '#7A2E3A'};
const S = 'Fictional example';

const series = (seed: number, final: number): ScorePoint[] => {
  const r = rng(seed);
  const pts: ScorePoint[] = [[0, 0]];
  for (let m = 2; m <= 40; m += 2) pts.push([m, Math.round((final * m) / 40 + (m < 40 ? (r() - 0.5) * 8 : 0))]);
  pts[pts.length - 1] = [40, final];
  for (let i = 1; i < pts.length; i++) pts[i][1] = Math.max(pts[i][1], pts[i - 1][1]);
  return pts;
};

const shots: Shot[] = (() => {
  const r = rng(7);
  const out: Shot[] = [];
  for (let i = 0; i < 22; i++) {
    const a = (r() * 0.9 + 0.05) * Math.PI;
    const d = i % 3 === 0 ? 6.9 + r() * 0.6 : i % 3 === 1 ? 1 + r() * 2 : 3.5 + r() * 2;
    out.push({x: Math.cos(a) * d * -1, y: 1.575 + Math.sin(a) * d, made: r() < 0.5});
  }
  return out;
})();

// Real rule values (FIBA Official Basketball Rules / NBA Official Rules). Certain; no SAMPLE.
export const FIBA_NBA_RULES: RuleRow[] = [
  {label: '3PT LINE', a: '6.75 m', b: '7.24 m', bSub: '23 ft 9 in'},
  {label: '3PT CORNER', a: '6.60 m', b: '6.71 m', bSub: '22 ft'},
  {label: 'QUARTER', a: '10 min', b: '12 min'},
  {label: 'GAME', a: '40 min', b: '48 min'},
  {label: 'SHOT CLOCK', a: '24 s', b: '24 s'},
  {label: 'FOUL-OUT', a: '5 fouls', b: '6 fouls'},
];

const SYD_BCN = [{name: 'Sydney', at: CITY.SYDNEY, sub: 'Australia'}, {name: 'Barcelona', at: CITY.BARCELONA, sub: 'Spain'}];

// ---------------------------------------------------------------- scenes
type Scene = {name: string; note: string; dur: number; render: (dur: number) => React.ReactNode; full?: boolean};

const Center: React.FC<{children: React.ReactNode; top?: number}> = ({children, top}) => {
  const {width, height} = useVideoConfig();
  const s = height > width ? SAFE_9x16 : SAFE_16x9;
  const bottom = height > width ? s.bottom : 200;
  return (
    <div style={{position: 'absolute', left: s.left, width: width - s.left - s.right, top: top ?? s.top, height: height - (top ?? s.top) - bottom, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      {children}
    </div>
  );
};

const PlayerTagDemo: React.FC<{dur: number}> = ({dur}) => {
  // procedural court with player dots (no footage); tags attached to points, clear of the dots themselves
  const W = 800, Hh = (W * 14.6) / 15.6;
  const players = [{x: -4.2, y: 6.3, n: 7, name: 'Navarro', pos: 'Guard'}, {x: 1.5, y: 9.0, n: 21, name: 'Okafor', pos: 'Forward'}];
  const toPx = (x: number, y: number) => ({x: ((x + 7.8) / 15.6) * W, y: ((y + 0.3) / 14.6) * Hh});
  return (
    <div style={{position: 'relative', width: W, height: Hh, background: C.navyDeep, borderRadius: 14, border: `1.5px solid ${C.hairline}`}}>
      <HalfCourtSVG width={0.05} opacity={0.4} style={{width: W, height: Hh, display: 'block'}}>
        {players.map((p, i) => <circle key={i} cx={p.x} cy={p.y} r={0.32} fill={C.white} stroke={C.navy} strokeWidth={0.06} />)}
        <circle cx={-4.2 + 0.36} cy={6.3 + 0.1} r={0.14} fill={C.gold} />
      </HalfCourtSVG>
      <PlayerTag name="Navarro" number={7} position="Point guard" anchor={toPx(-4.2, 6.3 - 0.4)} side="up-right" reach={120} inAt={6} outAt={dur} sample />
      <PlayerTag name="Okafor" number={21} position="Power forward" anchor={toPx(1.5, 9.0 - 0.4)} side="left" reach={90} inAt={22} outAt={dur} sample />
      <div style={{position: 'absolute', right: 16, bottom: 16}}><span style={{fontFamily: 'Barlow Semi Condensed', fontWeight: 700, fontSize: 19, letterSpacing: '0.12em', color: C.mist, border: `1.5px solid ${C.mist}`, borderRadius: 4, padding: '3px 8px'}}>SAMPLE DATA</span></div>
    </div>
  );
};

const scenes9x16: Scene[] = [
  {name: 'Scoreboard', note: 'Centre-out reveal, score count-up, running game clock', dur: 88, render: (d) => <Scoreboard home={{...HARBOUR, score: 84}} away={{...COSTA, score: 79}} period="Q4" clock={134} clockRunning label="Round 14 · Liga example" outAt={d} source={S} sample />},
  {name: 'Shot clock', note: 'Deterministic 24 s countdown, tenths under 5 s', dur: 88, render: (d) => <ShotClock start={8} stopAt={2.4} speed={2} caption="Shot goes up at 2.4" outAt={d} width={460} />},
  {name: 'Result card', note: 'Winner row in gold, scores land with a settle', dur: 76, render: (d) => <ResultCard home={{...NORTE, score: 91}} away={{...SURF, score: 88}} status="Final · OT" context="Round 14" note="Top scorer: M. Navarro, 27 pts" outAt={d} source={S} sample />},
  {name: 'Score timeline', note: 'Both lines draw on with heads; final values land', dur: 88, render: (d) => <ScoreTimeline title="How the game moved" home={{...HARBOUR, points: series(3, 84)}} away={{...COSTA, points: series(11, 79)}} outAt={d} source={S} sample />},
  {name: 'Player compare', note: 'Mirrored bars, leader of each row in gold', dur: 92, render: (d) => <PlayerCompare title="Per game" a={{name: 'Navarro', number: 7, meta: 'Harbour City · PG'}} b={{name: 'Okafor', number: 21, meta: 'Costa Blanca · PF'}} rows={[{label: 'Points', a: 18.4, b: 15.1, decimals: 1}, {label: 'Assists', a: 7.2, b: 2.3, decimals: 1}, {label: 'Rebounds', a: 3.9, b: 8.8, decimals: 1}, {label: 'Turnovers', a: 2.9, b: 1.6, decimals: 1, lowerIsBetter: true}]} outAt={d} source={S} sample />},
  {name: 'Stat bars', note: 'Rows stagger, one highlighted bar', dur: 76, render: (d) => <StatBars title="Assists per game" highlight={1} decimals={1} rows={[{label: 'Silva', value: 7.9}, {label: 'Navarro', value: 7.2}, {label: 'Brennan', value: 6.4}, {label: 'Duarte', value: 5.8}, {label: 'Kowalski', value: 5.1}]} outAt={d} source={S} sample />},
  {name: 'Standings', note: 'Row stagger, highlighted row, tabular columns', dur: 82, render: (d) => <Standings title="Standings" highlight={1} columns={[{key: 'w', label: 'W'}, {key: 'l', label: 'L'}, {key: 'diff', label: '+/-', width: 110}]} rows={[{team: NORTE, w: 11, l: 3, diff: '+96'}, {team: HARBOUR, w: 10, l: 4, diff: '+71'}, {team: SURF, w: 9, l: 5, diff: '+22'}, {team: COSTA, w: 7, l: 7, diff: '-8'}, {team: PLAINS, w: 4, l: 10, diff: '-64'}]} outAt={d} source={S} sample />},
  {name: 'Percent ring + bar', note: 'Ring and bar fill, value counts up, optional reference tick', dur: 88, render: (d) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 70}}>
      <PercentRing value={41.3} label="3PT %" detail="38/92" outAt={d} sample />
      <PercentBar value={86.5} label="Free throws" detail="64/74" reference={{value: 77, label: 'League avg'}} outAt={d} inAt={8} sample />
    </div>)},
  {name: 'Record badge', note: 'Seal draws on, number lands with a settle', dur: 82, render: (d) => <RecordBadge value={12} scope="Club record" label="3-pointers in a game" previous="Previous: 10 (2019)" outAt={d} source={S} sample />},
  {name: 'Money magnitude', note: 'Count-up + unit squares only when a unit is given', dur: 92, render: (d) => <MoneyMagnitude amount={4_600_000} label="Total contract value" unit={{amount: 250_000, label: '€250K per square'}} outAt={d} source={S} sample />},
  {name: 'Contract card', note: 'Team band wipe, value count-up, computed yearly average', dur: 88, render: (d) => <ContractCard player="Mateo Navarro" team={HARBOUR} amount={4_600_000} years={3} span="2026–2029" status="Official" outAt={d} source={S} sample />},
  {name: 'Transfer card', note: 'From → to club colours, travelling arrow, fee optional', dur: 88, render: (d) => <TransferCard player="Okafor" from={SURF} to={COSTA} fee={350_000} status="Official" date="Dec 2026" outAt={d} source={S} sample />},
  {name: 'Shot chart', note: 'Half court in metres (basket up), made/missed pop in order', dur: 92, render: (d) => <ShotChart title="Shot chart" shots={shots} zones={[{label: 'Paint', made: 7, att: 10}, {label: 'Mid-range', made: 2, att: 4}, {label: 'Three', made: 3, att: 8}]} outAt={d} source={S} sample />},
  {name: 'Performance radar', note: '6 axes, polygon grows from centre, dashed comparison', dur: 88, render: (d) => <PerformanceRadar name="Navarro" axes={[{label: 'Scoring', value: 78}, {label: 'Playmaking', value: 91}, {label: 'Defence', value: 64}, {label: 'Rebounding', value: 42}, {label: 'Shooting', value: 81}, {label: 'IQ', value: 88}]} compare={{label: 'League avg', values: [55, 50, 55, 55, 52, 54]}} outAt={d} source={S} sample />},
  {name: 'Player tag', note: 'Attachable label: dot, leader line, chip (off faces & ball)', dur: 76, render: (d) => <PlayerTagDemo dur={d} />},
  {name: 'Team intro', note: 'Diagonal colour wipe, crest slot or monogram, name reveal', dur: 82, full: true, render: (d) => <TeamIntro team={HARBOUR} subtitle="Fictional club · Example league" outAt={d} sample />},
  {name: 'Player card', note: 'Photo slot (mask reveal, no zoom) + key stats', dur: 88, render: (d) => <PlayerCard name="Mateo Navarro" number={7} position="Point guard" team={HARBOUR} context="2026–27 · per game" stats={[{label: 'PTS', value: 18.4}, {label: 'AST', value: 7.2}, {label: 'REB', value: 3.9}]} outAt={d} source={S} sample />},
  {name: 'Competition compare', note: 'Real rule values: FIBA vs NBA', dur: 112, render: (d) => <CompetitionCompare title="Same game, different rules" a="FIBA" b="NBA" rows={FIBA_NBA_RULES} outAt={d} source="FIBA Official Basketball Rules · NBA Official Rules" />},
  {name: 'Timeline', note: 'Line draws, milestones land in order', dur: 88, render: (d) => <Timeline title="Pathway" highlight={3} items={[{date: '2019', title: 'Junior club', text: 'Under-16 state team'}, {date: '2022', title: 'Academy', text: 'Moves to Spain'}, {date: '2024', title: 'First pro contract', text: 'Second division'}, {date: '2026', title: 'Top-flight debut', text: 'Round 1 starter'}]} outAt={d} sample />},
  {name: 'World map', note: 'Great-circle arc, travelling dot, computed distance', dur: 122, full: true, render: (d) => <WorldMap stops={SYD_BCN} fitBox={{x: 170, y: 520, w: 680, h: 480}} outAt={d} source="Computed from city coordinates (haversine)" />},
  {name: 'Location card', note: 'Pin drop + one ripple, coordinates, facts', dur: 88, render: (d) => <LocationCard name="Barcelona" country="Spain" at={CITY.BARCELONA} facts={[{label: 'Time zone (winter)', value: 'UTC+1'}, {label: 'From Sydney', value: formatDistance(haversineKm(CITY.SYDNEY, CITY.BARCELONA))}]} outAt={d} source="Coordinates; distance computed" />},
];

const scenes16x9: Scene[] = [
  {name: 'Scoreboard', note: '16:9 for E2A Learn', dur: 90, render: (d) => <Scoreboard width={1100} home={{...HARBOUR, score: 84}} away={{...COSTA, score: 79}} period="Q4" clock={134} clockRunning label="Round 14 · Liga example" outAt={d} source={S} sample />},
  {name: 'Player compare', note: '16:9 for E2A Learn', dur: 96, render: (d) => <PlayerCompare width={900} a={{name: 'Navarro', number: 7, meta: 'Harbour City · PG'}} b={{name: 'Okafor', number: 21, meta: 'Costa Blanca · PF'}} rows={[{label: 'Points', a: 18.4, b: 15.1, decimals: 1}, {label: 'Assists', a: 7.2, b: 2.3, decimals: 1}, {label: 'Rebounds', a: 3.9, b: 8.8, decimals: 1}]} outAt={d} source={S} sample />},
  {name: 'Competition compare', note: 'Real rule values: FIBA vs NBA', dur: 120, render: (d) => <CompetitionCompare width={980} a="FIBA" b="NBA" rows={FIBA_NBA_RULES.slice(0, 4)} outAt={d} source="FIBA Official Basketball Rules · NBA Official Rules" />},
  {name: 'Timeline', note: 'Horizontal layout in 16:9', dur: 96, render: (d) => <Timeline width={1500} title="Pathway" highlight={3} items={[{date: '2019', title: 'Junior club'}, {date: '2022', title: 'Academy in Spain'}, {date: '2024', title: 'First pro contract'}, {date: '2026', title: 'Top-flight debut'}]} outAt={d} sample />},
  {name: 'World map', note: 'Great-circle arc, computed distance', dur: 130, full: true, render: (d) => <WorldMap stops={SYD_BCN} fitBox={{x: 260, y: 140, w: 1000, h: 560}} readout="none" outAt={d} />},
];

const total = (sc: Scene[]) => sc.reduce((s, x) => s + x.dur, 0);

const Gallery: React.FC<{scenes: Scene[]}> = ({scenes}) => {
  const {width, height} = useVideoConfig();
  const portrait = height > width;
  let from = 0;
  return (
    <Field vignette={0.3}>
      <div style={{position: 'absolute', left: portrait ? 64 : 96, top: portrait ? 120 : 40, zIndex: 40}}><Logo h={portrait ? 64 : 56} /></div>
      {scenes.map((sc, i) => {
        const at = from;
        from += sc.dur;
        return (
          <Sequence key={i} from={at} durationInFrames={sc.dur} name={sc.name}>
            {sc.full ? <AbsoluteFill>{sc.render(sc.dur)}</AbsoluteFill> : <Center>{sc.render(sc.dur)}</Center>}
            <GalleryCaption index={i + 1} name={sc.name} note={sc.note} />
          </Sequence>
        );
      })}
    </Field>
  );
};

export const MdsSportsGallery: React.FC = () => <Gallery scenes={scenes9x16} />;
export const MdsSportsGallery16x9: React.FC = () => <Gallery scenes={scenes16x9} />;
/** frame where each scene is ~70 % in (for stills / contact sheets) */
export const SPORTS_STILL_FRAMES = (() => {
  let f = 0;
  return scenes9x16.map((s) => { const r = {name: s.name, frame: f + Math.round(s.dur * 0.72)}; f += s.dur; return r; });
})();
export const SPORTS_STILL_FRAMES_16x9 = (() => {
  let f = 0;
  return scenes16x9.map((s) => { const r = {name: s.name, frame: f + Math.round(s.dur * 0.72)}; f += s.dur; return r; });
})();

export const SportsCompositions: React.FC = () => (
  <>
    <Composition id="MdsSportsGallery" component={MdsSportsGallery} durationInFrames={total(scenes9x16)} fps={30} width={1080} height={1920} />
    <Composition id="MdsSportsGallery16x9" component={MdsSportsGallery16x9} durationInFrames={total(scenes16x9)} fps={30} width={1920} height={1080} />
  </>
);
