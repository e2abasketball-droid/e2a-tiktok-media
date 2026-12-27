// MDS DEMO E — "What E2A Studio can make for your club" (Creative Studio profile, 9:16, ~27.7 s).
// One composition, three skins: only `skin` (palette + club name + crest + fictional flag) changes between versions.
// Components (catalog ids): sp.team-intro, sp.player-card, sp.result-card, sp.stat-bars, sp.standings, ty.impact-title,
// ty.club-color-text, tr.team-color (the ONE transition family, 3 uses), plus a demo-local SVG crest.
// All numbers are SAMPLE DATA (fictional players / teams) and every card shows the SAMPLE DATA tag.
// Deterministic: everything is a pure function of the frame; audio is a pre-rendered file (see README / audio_demoE.py).
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {TransitionSeries} from '@remotion/transitions';
import {DUR, FONT, SAFE_9x16, TRACK} from '../../core/tokens';
import {ramp, stagger} from '../../core/motion';
import {Field, Logo} from '../../core/primitives';
import {T} from '../../transitions';
import {ImpactTitle, ClubColorText} from '../../type';
import {TeamIntro, PlayerCard, ResultCard, StatBars, Standings, Team, TeamMark, textOn} from '../../sports';
import {Crest} from './Crest';
import {ClubSkin} from './skins';
import timeline from './timeline.json';

export const DEMO_E_AUDIO = 'mds/demos/E/demoE_mix.wav';
export const sceneStarts = () => {
  const tr = timeline.transition.dur;
  let at = 0;
  return timeline.scenes.map((s) => {
    const st = at;
    at += s.dur - (s.transitionAfter ? tr : 0);
    return st;
  });
};
export const DEMO_E_FRAMES = timeline.scenes.reduce((a, s) => a + s.dur - (s.transitionAfter ? timeline.transition.dur : 0), 0);

const S = 'Sample data · fictional';
// fictional opponents (same in every skin)
const OPP: Team[] = [
  {name: 'Lakeside', short: 'LKS', color: '#3E4C5E'},
  {name: 'Northshore', short: 'NSH', color: '#5B5F66'},
  {name: 'Westgate', short: 'WGT', color: '#6A5A4A'},
  {name: 'Eastport', short: 'EPT', color: '#47515A'},
];

const SAFE = SAFE_9x16;
const COL_X = SAFE.left;
const COL_W = 1080 - SAFE.left - SAFE.right; // 866

/** persistent header: studio chip (left) + concept disclaimer (right, fictional skins only) */
const Header: React.FC<{skin: ClubSkin; teamFrom: number; teamTo: number}> = ({skin, teamFrom, teamTo}) => {
  const f = useCurrentFrame();
  // over the full-frame team-colour field of the team intro, switch to the readable ink for that colour
  const onTeam = f >= teamFrom + 16 && f < teamTo - 4;
  const ink = textOn(skin.teamColor);
  const p = onTeam ? {...skin.palette, accent: ink, text: ink, textSoft: ink} : skin.palette;
  return (
    <div style={{position: 'absolute', left: COL_X, width: COL_W, top: SAFE.top + 6, display: 'flex', justifyContent: 'space-between', alignItems: 'center', zIndex: 60}}>
      <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 26, letterSpacing: TRACK.label, color: p.accent, textTransform: 'uppercase'}}>E2A Studio · club content</span>
      {skin.fictional && (
        <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 22, letterSpacing: TRACK.label, color: p.text, border: `1.5px solid ${p.textSoft}`, borderRadius: 4, padding: '4px 10px', textTransform: 'uppercase', whiteSpace: 'nowrap'}}>
          Concept — fictional club
        </span>
      )}
    </div>
  );
};

/** section label: what the client gets ("02 · PLAYER CARD"), enters with the scene */
const SectionLabel: React.FC<{n: number; text: string; skin: ClubSkin; dur: number; delay: number; onTeam: boolean}> = ({n, text, skin, dur, delay, onTeam}) => {
  const f = useCurrentFrame();
  const k = ramp(f, delay, DUR.quick, 'enter') * (1 - ramp(f, dur - 6, 5, 'exit'));
  const ink = textOn(skin.teamColor);
  const p = onTeam ? {...skin.palette, accent: ink, text: ink} : skin.palette;
  return (
    <div style={{position: 'absolute', left: COL_X, top: SAFE.top + 62, display: 'flex', alignItems: 'baseline', gap: 16, opacity: k, transform: `translateY(${(1 - k) * 12}px)`, zIndex: 60}}>
      <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 40, color: p.accent, fontVariantNumeric: 'tabular-nums'}}>{String(n).padStart(2, '0')}</span>
      <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 40, letterSpacing: TRACK.caps, color: p.text, textTransform: 'uppercase'}}>{text}</span>
    </div>
  );
};

/** content area under the header: cards centred in the safe column */
const Stage: React.FC<{children: React.ReactNode; top?: number}> = ({children, top = 380}) => (
  <div style={{position: 'absolute', left: COL_X, width: COL_W, top, height: 1920 - SAFE.bottom - top, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{children}</div>
);

const team = (skin: ClubSkin): Team => ({name: skin.name, short: skin.short, color: skin.teamColor, crest: skin.crestImage});

// ------------------------------------------------------------------------------------------------ scenes
const Hook: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => {
  const f = useCurrentFrame();
  const p = skin.palette;
  const ck = ramp(f, 0, DUR.slow, 'settle');
  const lk = ramp(f, 30, DUR.std, 'enter');
  return (
    <Field color={p.bg} vignette={0.3}>
      <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 430, display: 'flex', justifyContent: 'center'}}>
        <div style={{transform: `scale(${0.6 + 0.4 * ck})`, opacity: Math.min(1, ck * 1.6)}}><Crest skin={skin} size={300} /></div>
      </div>
      <ImpactTitle text="Your club. Every screen." palette={p} box={{x: COL_X, y: 800, w: COL_W, h: 330}} inAt={10} outAt={dur + 30} align="center" />
      <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 1170, textAlign: 'center', opacity: lk, transform: `translateY(${(1 - lk) * 16}px)`}}>
        <span style={{fontFamily: FONT.body, fontWeight: 500, fontSize: 36, color: p.textSoft}}>What E2A Studio can build for {skin.club}</span>
      </div>
    </Field>
  );
};

const TeamScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => (
  <Field color={skin.palette.bg} vignette={0.3}>
    <TeamIntro team={team(skin)} subtitle={skin.club} line={skin.league} palette={skin.palette} outAt={dur} sample />
  </Field>
);

const PlayerScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => (
  <Field color={skin.palette.bg} vignette={0.3}>
    <Stage>
      <PlayerCard name="Alex Moreno" number={8} position="Point guard" team={{...team(skin), color: skin.palette.accentDeep}} context="Sample season · per game" palette={skin.palette} width={COL_W}
        stats={[{label: 'PTS', value: 16.2}, {label: 'AST', value: 6.4}, {label: 'REB', value: 4.1}]} inAt={6} outAt={dur} source={S} sample />
    </Stage>
  </Field>
);

const ResultScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => (
  <Field color={skin.palette.bg} vignette={0.3}>
    <Stage>
      <ResultCard home={{...team(skin), score: 78}} away={{...OPP[0], score: 71}} status="Final" context="Round 9" note="Top scorer: A. Moreno, 21 pts"
        palette={skin.palette} width={COL_W} inAt={6} outAt={dur + 30} source={S} sample />
    </Stage>
  </Field>
);

const StatsScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => (
  <Field color={skin.palette.bg} vignette={0.3}>
    <Stage>
      <StatBars title="Assists per game" highlight={0} decimals={1} palette={skin.palette} width={COL_W}
        rows={[{label: 'Moreno', value: 6.4}, {label: 'Okoye', value: 5.1}, {label: 'Lindqvist', value: 4.3}, {label: 'Tavares', value: 3.6}]}
        inAt={6} outAt={dur} source={S} sample />
    </Stage>
  </Field>
);

const StandingsScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => (
  <Field color={skin.palette.bg} vignette={0.3}>
    <Stage>
      <Standings title="Standings" highlight={1} palette={skin.palette} width={COL_W}
        columns={[{key: 'w', label: 'W'}, {key: 'l', label: 'L'}, {key: 'diff', label: '+/-', width: 110}]}
        rows={[{team: OPP[1], w: 8, l: 1, diff: '+64'}, {team: team(skin), w: 7, l: 2, diff: '+41'}, {team: OPP[0], w: 5, l: 4, diff: '+6'}, {team: OPP[2], w: 3, l: 6, diff: '-22'}, {team: OPP[3], w: 2, l: 7, diff: '-49'}]}
        inAt={6} outAt={dur} source={S} sample />
    </Stage>
  </Field>
);

const MatchdayScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin, dur}) => {
  const f = useCurrentFrame();
  const p = skin.palette;
  const row = ramp(f, 14, DUR.std, 'enter');
  const info = (i: number) => ramp(f, 24 + stagger(i, 3, 4), DUR.std, 'enter');
  const home = team(skin);
  return (
    <Field color={p.bg} vignette={0.3}>
      <ClubColorText text="Matchday" colors={{primary: p.text, secondary: p.accent}} palette={p} box={{x: COL_X, y: 400, w: COL_W, h: 200}} inAt={4} outAt={dur + 30} align="center" />
      <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 660, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 56, opacity: row, transform: `translateY(${(1 - row) * 30}px)`}}>
        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, width: 300}}>
          <Crest skin={skin} size={200} />
          <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 40, letterSpacing: TRACK.caps, color: p.text, textTransform: 'uppercase', textAlign: 'center', lineHeight: 1}}>{home.name}</span>
        </div>
        <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 64, color: p.accent}}>VS</span>
        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, width: 300}}>
          <div style={{height: 200, display: 'flex', alignItems: 'center'}}><TeamMark team={OPP[1]} size={170} pal={p} shape="circle" /></div>
          <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 40, letterSpacing: TRACK.caps, color: p.textSoft, textTransform: 'uppercase', lineHeight: 1}}>{OPP[1].name}</span>
        </div>
      </div>
      <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 1000, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18}}>
        <div style={{opacity: info(0), transform: `translateY(${(1 - info(0)) * 18}px)`, fontFamily: FONT.display, fontWeight: 800, fontSize: 86, color: p.text, letterSpacing: TRACK.display, textTransform: 'uppercase', lineHeight: 1}}>Sat · 7:30 PM</div>
        <div style={{opacity: info(1), transform: `translateY(${(1 - info(1)) * 18}px)`, fontFamily: FONT.sub, fontWeight: 700, fontSize: 36, color: p.accent, letterSpacing: TRACK.label, textTransform: 'uppercase'}}>Round 10 · Home court</div>
        <div style={{opacity: info(2), marginTop: 18}}>
          <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 22, letterSpacing: TRACK.label, color: p.textSoft, border: `1.5px solid ${p.textSoft}`, borderRadius: 4, padding: '3px 8px'}}>SAMPLE DATA</span>
        </div>
      </div>
    </Field>
  );
};

const CtaScene: React.FC<{skin: ClubSkin; dur: number}> = ({skin}) => {
  const f = useCurrentFrame();
  const p = skin.palette;
  const ck = ramp(f, 0, DUR.slow, 'settle');
  const by = ramp(f, 40, DUR.std, 'enter');
  const lg = ramp(f, 56, DUR.std, 'enter');
  return (
    <Field color={p.bg} vignette={0.3}>
      <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 400, display: 'flex', justifyContent: 'center'}}>
        <div style={{transform: `scale(${0.7 + 0.3 * ck})`, opacity: Math.min(1, ck * 1.6)}}><Crest skin={skin} size={230} /></div>
      </div>
      <ImpactTitle text="Your club. Your identity." palette={p} box={{x: COL_X, y: 690, w: COL_W, h: 300}} inAt={10} align="center" rule={false} />
      <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 1030, textAlign: 'center', opacity: by, transform: `translateY(${(1 - by) * 18}px)`}}>
        <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 64, letterSpacing: TRACK.caps, color: p.accent, textTransform: 'uppercase'}}>Built by E2A Studio.</span>
      </div>
      {skin.fictional && (
        <div style={{position: 'absolute', left: COL_X, width: COL_W, top: 1150, display: 'flex', justifyContent: 'center', opacity: lg}}>
          <Logo h={150} />
        </div>
      )}
    </Field>
  );
};

const SCENES: Record<string, React.FC<{skin: ClubSkin; dur: number}>> = {
  hook: Hook, team: TeamScene, player: PlayerScene, result: ResultScene, stats: StatsScene, standings: StandingsScene, matchday: MatchdayScene, cta: CtaScene,
};

export type DemoEProps = {skin: ClubSkin; audio?: boolean};

export const DemoE: React.FC<DemoEProps> = ({skin, audio = true}) => {
  const p = skin.palette;
  const tr = T(timeline.transition.id);
  // team-color stripes: club accent, club background, club text (palette-driven re-skin)
  const trColors = [p.accent, p.surface, p.text];
  const starts = sceneStarts();
  let n = 0;
  return (
    <AbsoluteFill style={{background: p.bg}}>
      <TransitionSeries>
        {timeline.scenes.flatMap((s, i) => {
          const Sc = SCENES[s.id];
          const out = [
            <TransitionSeries.Sequence key={s.id} durationInFrames={s.dur} name={s.id}>
              <Sc skin={skin} dur={s.dur} />
            </TransitionSeries.Sequence>,
          ];
          if (s.transitionAfter && i < timeline.scenes.length - 1)
            out.push(<TransitionSeries.Transition key={`${s.id}-tr`} presentation={tr.make({colors: trColors, direction: i % 2 ? 'left' : 'right'})} timing={tr.timing(timeline.transition.dur)} />);
          return out;
        })}
      </TransitionSeries>
      {/* labels live above the transition so they never get wiped mid-read */}
      {timeline.scenes.map((s, i) => {
        if (!s.label) return null;
        n += 1;
        return (
          <Sequence key={`l-${s.id}`} from={starts[i]} durationInFrames={s.dur - (s.transitionAfter ? timeline.transition.dur : 0)} layout="none">
            <SectionLabel n={n} text={s.label} skin={skin} dur={s.dur - (s.transitionAfter ? timeline.transition.dur : 0)}
              delay={i > 0 && timeline.scenes[i - 1].transitionAfter ? timeline.transition.dur + 2 : 2} onTeam={s.id === 'team'} />
          </Sequence>
        );
      })}
      <Header skin={skin} teamFrom={starts[1]} teamTo={starts[2]} />
      {audio && <Audio src={staticFile(DEMO_E_AUDIO)} />}
    </AbsoluteFill>
  );
};
