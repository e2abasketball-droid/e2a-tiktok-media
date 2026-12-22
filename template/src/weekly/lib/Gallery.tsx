// E2A Weekly MG Library v1 — WeeklyLibGallery (timed showcase, 2.5 s per entry) and WeeklyLooksCompare (3 looks, stacked still).
// All data below is FICTIONAL demo data (placeholder names/teams) — never real claims.
import React from 'react';
import {AbsoluteFill, Freeze, Sequence, useCurrentFrame} from 'remotion';
import {ThemeProvider, LookId, LOOKS, useLook, C, W, BODY, DISPLAY} from './theme';
import {LookBackground, Label, Display} from './base';
import * as S from './stats';
import * as R from './results';
import * as PL from './players';
import * as G from './geo';
import * as N from './news';
import * as E from './editing';
import * as CP from './competition';

export const ENTRY_FRAMES = 75; // 2.5 s at 30 fps
// Demo plates are procedural (DemoPlate): the repo's CC photos show team logos on the floor, and the series rule is no logos.
// In an episode pass plate="weekly/epNNN/img/<file>.jpg" (free licence) and add a <SourceLine> credit.
const PHOTO: string | undefined = undefined;
const PHOTO_CREDIT = 'Plate: E2A procedural demo plate (no photo)';

/** an animated demo clip (plate + moving ball marker) so FreezeFrame has motion to freeze */
const DemoMotion: React.FC = () => {
  const f = useCurrentFrame();
  const look = useLook();
  const x = 160 + (f % 75) * 10;
  return (
    <AbsoluteFill>
      <E.Plate src={PHOTO} filter="brightness(0.75)" />
      <div style={{position: 'absolute', left: x, top: 980 - Math.abs(Math.sin(f / 9)) * 160, width: 54, height: 54, borderRadius: 27, background: look.accent, boxShadow: '0 0 30px rgba(201,162,77,0.9)'}} />
    </AbsoluteFill>
  );
};

type Entry = {name: string; cat: string; look: LookId; full?: boolean; credit?: boolean; node: React.ReactNode};
const L3: LookId[] = ['premium', 'fastbreak', 'global'];
const all3 = (name: string, cat: string, node: React.ReactNode, full = false): Entry[] => L3.map((look) => ({name, cat, look, node, full}));

const rows = [
  {name: 'Player Alpha', value: '31.4', sub: 'GUARD · CLUB A'}, {name: 'Player Bravo', value: '29.8', sub: 'FORWARD · CLUB B'},
  {name: 'Player Charlie', value: '28.1', sub: 'CENTER · CLUB C'}, {name: 'Player Delta', value: '27.5', sub: 'GUARD · CLUB D'},
  {name: 'Player Echo', value: '26.0', sub: 'WING · CLUB E'},
];

const BASE: Entry[] = [
  // STATS
  {name: 'CountUp', cat: 'STATS', look: 'premium', node: <S.CountUp value={15} prefix="$" suffix="M" label="FINE (DEMO)" />},
  ...all3('GiantNumber', 'STATS', <S.GiantNumber value="61" unit="PTS" caption="Career high · demo data" />),
  {name: 'NumberCompare', cat: 'STATS', look: 'fastbreak', node: <S.NumberCompare title="POINTS PER GAME" a={{label: 'LAST SEASON', value: 18.4}} b={{label: 'THIS SEASON', value: 27.9}} decimals={1} />},
  {name: 'RecordBar', cat: 'STATS', look: 'global', node: <S.RecordBar label="3-pointers in a game (demo)" value={15} record={14} />},
  ...all3('RankingTable', 'STATS', <S.RankingTable title="MVP LADDER" rows={rows} highlight={2} />),
  {name: 'TimelineEvolution', cat: 'STATS', look: 'premium', node: <S.TimelineEvolution title="POINTS PER GAME BY SEASON" points={[11.2, 16.8, 22.5, 27.9]} labels={['2023', '2024', '2025', '2026']} />},
  {name: 'PercentRing', cat: 'STATS', look: 'fastbreak', node: <S.PercentRing value={47.6} label="3PT % · DEMO" />},
  {name: 'StreakLights', cat: 'STATS', look: 'global', node: <S.StreakLights total={10} lit={10} big="10" label="STRAIGHT WINS" />},
  {name: 'TriStat', cat: 'STATS', look: 'premium', node: <S.TriStat stats={[{value: 34, label: 'POINTS'}, {value: 12, label: 'REBOUNDS'}, {value: 9, label: 'ASSISTS'}]} />},
  {name: 'PlayerStatLine', cat: 'STATS', look: 'fastbreak', node: <S.PlayerStatLine y={800} name="PLAYER ALPHA" team="CLUB A" stats={[{k: 'PTS', v: 34}, {k: 'REB', v: 12}, {k: 'AST', v: 9}, {k: 'STL', v: 3}, {k: 'FG%', v: '58'}]} />},
  {name: 'TeamStatCompare', cat: 'STATS', look: 'global', node: <S.TeamStatCompare a="HOME" b="AWAY" rows={[{label: 'REB', a: 52, b: 38}, {label: 'AST', a: 24, b: 29}, {label: '3PM', a: 14, b: 9}, {label: 'TOV', a: 8, b: 15}]} />},
  // RESULTS
  ...all3('Scoreboard', 'RESULTS', <R.Scoreboard home={{name: 'HOME', score: 112, sub: 'CLUB A'}} away={{name: 'AWAY', score: 108, sub: 'CLUB B'}} status="FINAL · OT" competition="EUROLEAGUE" />),
  {name: 'WinLossBadge', cat: 'RESULTS', look: 'fastbreak', node: <R.WinLossBadge result="W" record="12-3" />},
  {name: 'OvertimeTag', cat: 'RESULTS', look: 'global', node: <R.OvertimeTag periods={2} />},
  {name: 'HistoricResult', cat: 'RESULTS', look: 'premium', node: <R.HistoricResult big="1998" text="Club reaches the final (demo)" />},
  {name: 'ResultsCompare', cat: 'RESULTS', look: 'fastbreak', node: <R.ResultsCompare title="LAST NIGHT" games={[{a: 'AAA', as: 101, b: 'BBB', bs: 99}, {a: 'CCC', as: 88, b: 'DDD', bs: 95}, {a: 'EEE', as: 120, b: 'FFF', bs: 117, note: 'OT'}, {a: 'GGG', as: 77, b: 'HHH', bs: 80}]} />},
  {name: 'BracketProgress', cat: 'RESULTS', look: 'global', node: <R.BracketProgress team="CLUB A" rounds={['R16', 'QF', 'SF', 'FINAL']} reached={3} />},
  // PLAYERS
  {name: 'PlayerReveal', cat: 'PLAYERS', look: 'premium', node: <PL.PlayerReveal first="PLAYER" last="ALPHA" meta="CLUB A · GUARD" number={7} />},
  {name: 'CutoutPortrait', cat: 'PLAYERS', look: 'fastbreak', node: <PL.CutoutPortrait y={380} frame="circle" />},
  ...all3('NameTag', 'PLAYERS', <PL.NameTag first="PLAYER" last="BRAVOVIC" meta="CLUB B · FORWARD · 2.06 M" number={23} y={900} />),
  {name: 'TeamTag', cat: 'PLAYERS', look: 'global', node: <PL.TeamTag name="CLUB A" color="#4A7BE0" record="12-3" />},
  ...all3('TransferArrow', 'PLAYERS', <PL.TransferArrow player="PLAYER DELTA" from="CLUB A" to="CLUB B" status="OFFICIAL · DEMO" />),
  {name: 'PlayerVsPlayer', cat: 'PLAYERS', look: 'premium', node: <PL.PlayerVsPlayer a={{name: 'ALPHA', stat: '31'}} b={{name: 'BRAVO', stat: '28'}} statLabel="PPG" />},
  {name: 'NationalityFlag', cat: 'PLAYERS', look: 'fastbreak', node: <>{['ESP', 'AUS', 'SRB', 'USA', 'FRA', 'LTU'].map((c, i) => <PL.NationalityFlag key={c} code={c} at={i * 0.08} y={400 + i * 170} x={120} width={180} />)}</>},
  {name: 'PositionTag', cat: 'PLAYERS', look: 'global', node: <PL.PositionTag pos="PG" height="1.91 M" />},
  // GEOGRAPHY
  ...all3('WorldMapPing', 'GEOGRAPHY', <G.WorldMapPing view="EUROPE" title="EUROLEAGUE NIGHT" pings={[{at: 'MADRID'}, {at: 'BELGRADE'}, {at: 'ATHENS'}, {at: 'ISTANBUL'}, {at: 'KAUNAS'}, {at: 'TEL AVIV'}]} />),
  {name: 'CountryHop', cat: 'GEOGRAPHY', look: 'premium', node: <G.CountryHop from="MELBOURNE" to="MADRID" fromLabel="NBL" toLabel="LIGA ACB" />},
  {name: 'CompetitionLocator', cat: 'GEOGRAPHY', look: 'fastbreak', node: <G.CompetitionLocator competition="NBL" venues={['PERTH', 'ADELAIDE', 'MELBOURNE', 'SYDNEY', 'BRISBANE']} />},
  // NEWS
  ...all3('Headline', 'NEWS', <N.Headline kicker="NBA · DEMO" lines={['$15M FINE', 'FOR TANKING']} hl={['$15M']} />),
  {name: 'BreakingBanner', cat: 'NEWS', look: 'fastbreak', node: <N.BreakingBanner label="OFFICIAL" text="Club A signs guard until 2028 (demo)" />},
  ...all3('NewsCounter', 'NEWS', <N.NewsCounter n={3} total={8} big label="STORY" />),
  {name: 'ProgressBar', cat: 'NEWS', look: 'global', node: <><N.ProgressBar ticks={8} dur={2.3} y={760} label="EPISODE PROGRESS" /><N.ProgressBar ticks={0} dur={2.3} y={900} /></>},
  {name: 'StoryTransition · wipe', cat: 'NEWS', look: 'premium', node: <><N.Headline lines={['STORY 03']} y={800} /><N.StoryTransition mode="wipe" at={0.7} competition="EUROLEAGUE" /></>},
  {name: 'StoryTransition · slam', cat: 'NEWS', look: 'fastbreak', node: <><N.Headline lines={['STORY 04']} y={800} /><N.StoryTransition mode="slam" n={4} at={0.6} competition="FIBA" /></>},
  {name: 'StoryTransition · bars', cat: 'NEWS', look: 'global', node: <><N.Headline lines={['STORY 05']} y={800} /><N.StoryTransition mode="bars" at={0.7} /></>},
  {name: 'CategoryChip', cat: 'NEWS', look: 'premium', node: <>{(['NBA', 'EUROLEAGUE', 'FIBA', 'ACB', 'NBL'] as const).map((c, i) => <N.CategoryChip key={c} competition={c} at={i * 0.08} y={420 + i * 130} />)}<N.CategoryChip text="RECORD" at={0.45} y={1080} /></>},
  {name: 'DateStamp', cat: 'NEWS', look: 'fastbreak', node: <N.DateStamp main="DEC 14–20" sub="2026 · WEEK 51" />},
  {name: 'SourceLine', cat: 'NEWS', look: 'global', node: <><N.Headline lines={['FACT CHECKED']} kicker="EVERY STORY" y={760} /><N.SourceLine text="Source: official league release · Photo: Author Name, CC BY 4.0" /></>},
  // EDITING (full-frame)
  {name: 'FreezeFrame', cat: 'EDITING', look: 'premium', full: true, credit: true, node: <E.FreezeFrame freezeAt={1.0} label="WATCH THE BALL"><DemoMotion /></E.FreezeFrame>},
  {name: 'Photo25D', cat: 'EDITING', look: 'fastbreak', full: true, credit: true, node: <E.Photo25D plate={PHOTO} title="2.5D DEPTH" drift={[-70, -10]} />},
  {name: 'MaskReveal', cat: 'EDITING', look: 'global', full: true, credit: true, node: <E.MaskReveal shape="circle" origin={[540, 900]} at={0.2}><E.Plate src={PHOTO} filter="brightness(0.8)" /></E.MaskReveal>},
  {name: 'TextBehindSubject', cat: 'EDITING', look: 'premium', full: true, credit: true, node: <E.TextBehindSubject text="MVP" plate={PHOTO} />},
  {name: 'SportsWipe', cat: 'EDITING', look: 'fastbreak', full: true, node: <E.SportsWipe cut={1.1} a={<><LookBackground /><N.Headline lines={['SHOT A']} y={800} align="center" /></>} b={<><LookBackground accent="#4A7BE0" /><N.Headline lines={['SHOT B']} y={800} align="center" /></>} />},
  {name: 'ControlledZoom', cat: 'EDITING', look: 'global', full: true, credit: true, node: <E.ControlledZoom from={1} to={1.3} focus={[0.5, 0.5]} start={0.3} end={2.0}><E.Plate src={PHOTO} filter="brightness(0.8)" /></E.ControlledZoom>},
  {name: 'SelectiveFocus', cat: 'EDITING', look: 'premium', full: true, credit: true, node: <E.SelectiveFocus focus={[540, 930]} radius={260} label="FOCUS HERE"><E.Plate src={PHOTO} /></E.SelectiveFocus>},
  {name: 'LightSweep', cat: 'EDITING', look: 'fastbreak', node: <div style={{position: 'absolute', top: 760, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}><E.LightSweep delay={0.4}><Display size={260} color={C.gold}>MVP</Display></E.LightSweep></div>},
  // COMPETITION THEMES
  {name: 'CompetitionBadge', cat: 'COMPETITION', look: 'premium', node: <>{(['EUROLEAGUE', 'NBA', 'NBL'] as const).map((c, i) => <CP.CompetitionBadge key={c} competition={c} at={i * 0.12} y={520 + i * 250} sub={i === 0 ? 'ROUND 16' : undefined} />)}</>},
  {name: 'CompetitionThemeBoard', cat: 'COMPETITION', look: 'global', node: <CP.CompetitionThemeBoard />},
];

export const GALLERY: Entry[] = BASE;
export const galleryFrames = GALLERY.length * ENTRY_FRAMES;

const EntryLabel: React.FC<{e: Entry; i: number}> = ({e, i}) => {
  const L = LOOKS[e.look];
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 200, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start',
      padding: '12px 18px', background: 'rgba(5,7,13,0.72)', borderLeft: `5px solid ${C.gold}`}}>
      <div>
        <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 20, letterSpacing: 4, color: 'rgba(255,255,255,0.6)'}}>{String(i + 1).padStart(2, '0')}/{GALLERY.length} · {e.cat}</div>
        <div style={{fontFamily: DISPLAY, fontSize: 52, color: C.white, lineHeight: 1.05}}>{e.name}</div>
      </div>
      <div style={{textAlign: 'right'}}>
        <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 20, letterSpacing: 4, color: 'rgba(255,255,255,0.6)'}}>LOOK</div>
        <div style={{fontFamily: DISPLAY, fontSize: 44, color: C.gold, lineHeight: 1.05}}>{L.code} · {L.name}</div>
      </div>
    </div>
  );
};

export const WeeklyLibGallery: React.FC = () => (
  <AbsoluteFill style={{background: C.navyDeep}}>
    {GALLERY.map((e, i) => (
      <Sequence key={i} from={i * ENTRY_FRAMES} durationInFrames={ENTRY_FRAMES}>
        <ThemeProvider look={e.look}>
          <AbsoluteFill>
            {!e.full && <LookBackground />}
            {e.node}
            {e.credit && <N.SourceLine text={PHOTO_CREDIT} />}
          </AbsoluteFill>
          <EntryLabel e={e} i={i} />
          <div style={{position: 'absolute', left: 70, right: 70, top: 1500, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 18, letterSpacing: 3,
            color: 'rgba(255,255,255,0.45)'}}>E2A WEEKLY · MOTION GRAPHICS LIBRARY V1 · DEMO DATA</div>
        </ThemeProvider>
      </Sequence>
    ))}
  </AbsoluteFill>
);

// ───────────────────────── WeeklyLooksCompare: the same story card in A / B / C, stacked (frozen at a settled frame → still-friendly)
const StoryCard: React.FC = () => (
  <AbsoluteFill style={{overflow: 'hidden'}}>
    <LookBackground accent="#E5862F" />
    <N.CategoryChip competition="EUROLEAGUE" x={70} y={330} />
    <N.Headline kicker="ROUND 16 · DEMO" lines={['BUZZER-BEATER', 'IN BELGRADE']} hl={['BUZZER-BEATER']} y={470} size={118} />
    <R.Scoreboard home={{name: 'HOME', score: 84}} away={{name: 'AWAY', score: 83}} status="FINAL" competition="EUROLEAGUE" y={860} />
    <S.TriStat stats={[{value: 31, label: 'POINTS'}, {value: 7, label: '3PM'}, {value: 0.4, label: 'SECONDS', decimals: 1}]} y={1230} />
    <N.NewsCounter n={3} total={8} x={790} y={200} />
    <N.SourceLine text="Source: official box score (demo card)" y={1500} />
  </AbsoluteFill>
);

export const WeeklyLooksCompare: React.FC = () => {
  const SC = 0.3, cw = W * SC, ch = 1920 * SC; // 324 × 576
  return (
    <AbsoluteFill style={{background: C.black}}>
      <div style={{position: 'absolute', left: 50, top: 14, fontFamily: DISPLAY, fontSize: 34, color: C.white, letterSpacing: 1}}>
        <span style={{color: C.gold}}>E2A WEEKLY</span> · THREE ART DIRECTIONS · SAME STORY CARD
      </div>
      <Freeze frame={80}>
        {L3.map((id, i) => {
          const L = LOOKS[id];
          const top = 64 + i * 620;
          return (
            <div key={id} style={{position: 'absolute', left: 0, right: 0, top, height: 600}}>
              <div style={{position: 'absolute', left: 50, top: 12, width: cw, height: ch, overflow: 'hidden', boxShadow: '0 0 0 2px rgba(255,255,255,0.18)'}}>
                <div style={{width: W, height: 1920, transform: `scale(${SC})`, transformOrigin: 'top left', position: 'relative'}}>
                  <ThemeProvider look={id}><StoryCard /></ThemeProvider>
                </div>
              </div>
              <div style={{position: 'absolute', left: 50 + cw + 50, right: 50, top: 40}}>
                <ThemeProvider look={id}>
                  <div style={{fontFamily: DISPLAY, fontSize: 150, color: C.gold, lineHeight: 0.9}}>{L.code}</div>
                  <div style={{fontFamily: DISPLAY, fontSize: 84, color: C.white, lineHeight: 1}}>{L.name}</div>
                  <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 28, color: 'rgba(255,255,255,0.75)', marginTop: 14, lineHeight: 1.3}}>{L.tagline}</div>
                  <div style={{display: 'flex', gap: 10, marginTop: 26}}>
                    {[C.navy, C.gold, C.goldDeep, C.white].map((c) => <div key={c} style={{width: 54, height: 54, background: c, border: '1px solid rgba(255,255,255,0.3)', borderRadius: L.radius}} />)}
                  </div>
                  <Label size={20} style={{marginTop: 22}}>{`motion ×${L.speed} · rule ${L.ruleW}px · ${L.cut ? 'slanted cuts' : L.grid ? 'grid + hairlines' : 'solid panels'}`}</Label>
                </ThemeProvider>
              </div>
              {i < 2 && <div style={{position: 'absolute', left: 50, right: 50, bottom: -14, height: 1, background: 'rgba(255,255,255,0.18)'}} />}
            </div>
          );
        })}
      </Freeze>
    </AbsoluteFill>
  );
};
