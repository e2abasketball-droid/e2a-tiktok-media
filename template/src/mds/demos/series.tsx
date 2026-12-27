// MDS demos C/D — absolute-time scene series on top of @remotion/transitions.
// Each scene is authored in ABSOLUTE frames [from, to) of the master timeline (the voice never moves); a transition of
// `dur` frames is centred on the boundary. The scene renderer receives `t0` = absolute frame where its Sequence starts, so
// components get `inAt = absFrame - t0` and footage can be seeked with `startFrom = t0` (picture stays in sync with audio).
import React from 'react';
import {TransitionSeries} from '@remotion/transitions';
import {T} from '../transitions';

export type SceneDef = {id: string; from: number; to: number; render: (t0: number) => React.ReactNode};
export type Boundary = {id: string; dur: number; props?: Record<string, unknown>} | null;

/** scenes[i].to must equal scenes[i+1].from; cuts[i] = transition between scene i and i+1 (null = straight cut). */
export const AbsSeries: React.FC<{scenes: SceneDef[]; cuts: Boundary[]}> = ({scenes, cuts}) => {
  const half = (b: Boundary | undefined, side: 'a' | 'b') => (b ? (side === 'a' ? Math.floor(b.dur / 2) : b.dur - Math.floor(b.dur / 2)) : 0);
  const out: React.ReactNode[] = [];
  scenes.forEach((s, i) => {
    const pre = i > 0 ? half(cuts[i - 1], 'a') : 0; // starts earlier by the first half of the incoming transition
    const post = i < scenes.length - 1 ? half(cuts[i], 'b') : 0; // ends later by the second half of the outgoing one
    const t0 = s.from - pre;
    out.push(
      <TransitionSeries.Sequence key={s.id} durationInFrames={s.to + post - t0}>
        {s.render(t0)}
      </TransitionSeries.Sequence>,
    );
    const c = cuts[i];
    if (i < scenes.length - 1 && c) {
      const d = T(c.id);
      out.push(<TransitionSeries.Transition key={`${s.id}-t`} presentation={d.make(c.props ?? {})} timing={d.timing(c.dur)} />);
    }
  });
  return <TransitionSeries>{out}</TransitionSeries>;
};

/** seconds -> frame at 30 fps (word timings are in seconds) */
export const F = (s: number) => Math.round(s * 30);
