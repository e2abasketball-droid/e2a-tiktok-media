// E2A INNOVATION LAB (2026-12-20, integration wave) - one composition that exercises the Wave A systems TOGETHER through the
// real engine composition: Tactical3D (episode.stableOverlays + shot.vi = Visual Intelligence hook) + an optional screen-space
// Motion Graphics callout anchored to a 3D player with src/lab/project3d.ts. Lab only (own entry, Root.tsx untouched).
// Props: tools/lab/integ/gen_integ_props.py.
import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Episode3} from '../../t3d/Tactical3D';
import {Tactical3D} from '../../t3d/Tactical3D';
import {AdvantageBadge, OpenPlayerCallout} from '../mg';
import {sample} from '../../tactical/play.ts';
import type {EpisodeLike} from '../project3d.ts';
import {playerScreen, shotViewAt} from '../project3d.ts';

export type IntegMG = {kind: 'open' | 'advantage'; player: string; from: number; dur?: number; label?: string; value?: string};
export type IntegDemoProps = {episode: Episode3; mg?: IntegMG[]};

/** the MG element follows the player: anchor recomputed every frame from the engine camera of the current shot */
const AnchoredMG: React.FC<{ep: Episode3; m: IntegMG; t0: number}> = ({ep, m, t0}) => {
  const f = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = t0 + f / fps;
  const E = ep as unknown as EpisodeLike;
  const me = playerScreen(E, t, m.player, {W, H, z: 0});
  if (!me || !me.visible) return null;
  if (m.kind === 'advantage') return <AdvantageBadge at={[me.x, me.y]} value={m.value} label={m.label} duration={m.dur ?? 2.5} />;
  // nearest defender, measured from the same sample the engine draws (never a hand-typed distance)
  const v = shotViewAt(E, t);
  const fr = sample(v.play, v.pt);
  const P = fr.players[m.player].pos;
  let best: string | null = null, bd = Infinity;
  for (const p of v.play.players) {
    if (!p.id.startsWith('X')) continue;
    const q = fr.players[p.id].pos, d = Math.hypot(q[0] - P[0], q[1] - P[1]);
    if (d < bd) { bd = d; best = p.id; }
  }
  const nd = best ? playerScreen(E, t, best, {W, H, z: 0}) : null;
  return <OpenPlayerCallout at={[me.x, me.y]} nearest={nd ? [nd.x, nd.y] : undefined} metres={Math.round(bd * 10) / 10} label={m.label ?? 'OPEN'} duration={m.dur ?? 2.5} />;
};

export const IntegDemo: React.FC<IntegDemoProps> = ({episode, mg = []}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill>
      <Tactical3D episode={episode} />
      {mg.map((m, i) => (
        <Sequence key={`mg:${m.kind}:${m.player}:${m.from}`} from={Math.round(m.from * fps)} durationInFrames={Math.round((m.dur ?? 2.5) * fps)} layout="none">
          <AnchoredMG ep={episode} m={m} t0={Math.round(m.from * fps) / fps} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
