// E2A Learn -> Graphics Engine bridge (docs/graphics-engine-v2/LEARN_BRIDGE.md): registers the floor painter `learnOv3` (the 3D
// telestration of a Learn shot as floor light) and the edit layer `learn` (the 2D Learn graphics: intro, chapter, caption, point, badge,
// verdict, summary, outro, legend, progress, bug, name, table, diagram...). Opt-in: nothing else in the engine changes.
import React from 'react';
import {registerLayer} from '../edit/layers';
import {calm} from '../edit/ctx';
import {LearnLayer} from './LearnLayer';
import './ov3';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const eo = (x: number) => 1 - (1 - Math.max(0, Math.min(1, x))) ** 3;
/** `shot.screen` pin of a Learn shot (Tactical3D 'pin'): a short label over the player's head, through the camera of the shot */
const Pin: React.FC<{a: any; c: any; since: number; left: number}> = ({a, c, since, left}) => {
  const id: string = a.player;
  if (!c.shot.anim.players[id]) return null;
  // head of the DRAWN body: calm hips height + 1.02 x the player's scale (players are scaled ~0.87 and crouch; a fixed 1.95 m floated
  // ~0.45 m over the head and showed on close cameras: found by the E2AL-016 thread)
  const z = a.z ?? calm(c.shot.anim, id, c.shot.pt)[2] + 1.02 * c.shot.anim.players[id].sc;
  const q = c.shot.px(c.shot.at(id, z));
  if (!q.visible || q.x < 0 || q.x > c.W || q.y < 0 || q.y > c.H) return null;
  const size = (a.size ?? 40) * c.u, age = since, k = Math.min(eo(age / 0.25), eo(left / 0.2));
  const tone = a.tone === 'tagRed' ? 'red' : a.tone === 'tag' ? 'white' : a.tone ?? 'gold', bg = tone === 'red' ? '#E5483A' : tone === 'white' ? 'rgba(255,255,255,0.95)' : '#C9A24D', fg = tone === 'red' ? '#FFFFFF' : '#0B1C3D';
  // E2AL-056: keep the whole label inside the frame and under the chapter tag / top badges (a player near the top edge on a close
  // camera pushed it under the '01 THE DEFENSIVE PROBLEM' tag and off the left edge). Estimated box: Inter 900 caps ~0.68 em per glyph.
  const boxW = String(a.text).length * size * 0.68 + 32 * c.u, boxH = size * 1.25 + 12 * c.u, mx = 24 * c.u;
  const ty = Math.max(c.safe.y0 + size * 1.5, 124 * c.u + boxH, q.y + (a.dy ?? -30) * c.u), lead = Math.abs(q.y - ty);
  const lx = Math.min(c.W - mx - boxW / 2, Math.max(mx + boxW / 2, q.x));
  return (
    <>
      <div style={{position: 'absolute', left: q.x - 1.5, top: Math.min(q.y, ty), width: 3 * c.u, height: lead * eo(age / 0.25), background: bg, opacity: k * 0.9}} />
      <div style={{position: 'absolute', left: lx, top: ty, transform: `translate(-50%, -100%) scale(${0.85 + 0.15 * eo(age / 0.25)})`, opacity: k,
        fontFamily: 'Inter, sans-serif', fontWeight: 900, fontSize: size, letterSpacing: 1.5, color: fg, background: bg, padding: '6px 16px', borderRadius: 10, whiteSpace: 'nowrap', boxShadow: '0 8px 24px rgba(0,0,0,0.45)'}}>{a.text}</div>
    </>
  );
};
/** all pins of one shot in one layer (one graphic for the lint), each with its own life in piece seconds */
registerLayer('learnPins', ({a, c}) => (
  <>{(a.items ?? []).filter((p: any) => c.t >= p.t0 && c.t < p.t1).map((p: any, j: number) => <Pin key={j} a={p} c={c} since={c.t - p.t0} left={p.t1 - c.t} />)}</>
));

registerLayer('learn', ({a}) => <LearnLayer items={a.items ?? []} plays={a.plays ?? {}} />);
