// E2A Graphics Engine V3 · editing layer: DEFENSIVE TRANSITION components (made for E2A_DEFENSIVE_TRANSITION_V001, 26 Dec 2026; reusable for any
// fast break, press break or numbers situation). Every figure is MEASURED on the baked motion of the shot (hips and ball of e2a.anim/v1) at the
// play second the picture shows, so slow motion slows the clock and a freeze stops it. Nothing is typed in by hand except the words.
//   reactionClock  seconds since a play moment (the change of possession), stops at a second play moment (the reaction): REACTION 1.8 s
//   backCount      players of one team between the ball and their own basket, live: BEHIND THE BALL 1 / 5
//   numbers        attackers level with or ahead of the ball against defenders between the ball and the basket: 3 v 2 (red when they have more)
//   gap            live metres between two players, written beside them
//   ruleCard       one rule with its source (a rule card: a title, two short lines, the source in small type)
import React from 'react';
import {ballAt, hipsAt} from '../anim';
import type {LayerCtx} from './ctx';
import {go, INK, LINE, TYPE} from './design';
import type {LayerProps} from './titles';
import {abs, BODY, Digits, DISPLAY, leave, Rise, Scrim, SHADE, Thread} from './titles';

export const GOOD = '#3DDC84';
const tone = (t?: string) => (t === 'good' ? GOOD : t === 'error' ? INK.red : t === 'gold' ? INK.goldLight : INK.white);
const label = (c: LayerCtx, s: React.CSSProperties = {}): React.CSSProperties => ({fontFamily: BODY, fontWeight: 700, fontSize: TYPE.small * c.u, lineHeight: 1.15, letterSpacing: '.12em', color: INK.white, textShadow: SHADE, whiteSpace: 'nowrap', ...s});
const hip = (c: LayerCtx, id: string, t = c.shot.pt) => { const h = hipsAt(c.shot.anim, id, Math.max(0, Math.min(c.shot.anim.duration, t))); return [h[0], h[1]] as [number, number]; };
const ballY = (c: LayerCtx) => ballAt(c.shot.anim, c.shot.pt)[1];
/** top right corner box under the title band: x share, y share */
const corner = (c: LayerCtx, a: any, w: number) => ({x: a.x !== undefined ? a.x * c.W : c.safe.x1 - w, y: a.y !== undefined ? a.y * c.H : c.safe.y0 + 6 * c.u});

/** REACTION CLOCK {from: play second, stop?: play second, label?, tone?: 'error' | 'good' (colour once stopped), x?, y?} */
const ReactionClock: React.FC<LayerProps> = ({a, c}) => {
  const from = a.from ?? 0, stop = a.stop ?? 1e9, v = Math.max(0, Math.min(c.shot.pt, stop) - from), done = c.shot.pt >= stop, S = (a.size ?? TYPE.value) * c.u, w = 460 * c.u, p = corner(c, a, w), out = leave(c), k = go(c.since, 0, 0.35);
  return (
    <div style={abs(p.x, p.y, {width: w, textAlign: 'right', opacity: k * (1 - out)})}>
      <div style={label(c, {color: done ? tone(a.tone) : INK.goldLight})}>{String(a.label ?? 'SINCE THE TURNOVER').toUpperCase()}</div>
      <div style={{display: 'flex', justifyContent: 'flex-end', alignItems: 'baseline', gap: 10 * c.u}}>
        <Digits text={v.toFixed(1)} size={S} color={done ? tone(a.tone) : INK.white} /><span style={{fontFamily: DISPLAY, fontSize: S * 0.5, color: INK.white, textShadow: SHADE}}>S</span>
      </div>
    </div>
  );
};

/** BACK COUNT {team: 'X', ids?: [..], dir: +1 | -1 (their basket lies toward +y or -y), ref?: 'ball' | 'runner' (the deepest attacker), margin?: m, need?: n for green, label?, x?, y?} :
 *  n of the team between the ball (or the deepest attacker) and their basket */
const BackCount: React.FC<LayerProps> = ({a, c}) => {
  const ids: string[] = a.ids ?? Object.keys(c.shot.anim.players).filter((id) => id.startsWith(a.team ?? 'X')).sort(), dir = a.dir ?? 1, m = a.margin ?? 0.5;
  const other = Object.keys(c.shot.anim.players).filter((id) => !id.startsWith(a.team ?? 'X'));
  const by = a.ref === 'runner' ? Math.max(...other.map((id) => hip(c, id)[1] * dir)) * dir : ballY(c);
  const back = ids.filter((id) => (hip(c, id)[1] - by) * dir > m), n = back.length, need = a.need ?? 3, col = n >= need ? GOOD : INK.red;
  const R = 15 * c.u, w = 460 * c.u, p = corner(c, a, w), out = leave(c), k = go(c.since, 0, 0.35), S = (a.size ?? TYPE.value) * c.u;
  return (
    <div style={abs(p.x, p.y, {width: w, textAlign: 'right', opacity: k * (1 - out)})}>
      <div style={label(c, {color: INK.goldLight})}>{String(a.label ?? 'BEHIND THE BALL').toUpperCase()}</div>
      <div style={{display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 16 * c.u}}>
        <div style={{display: 'flex', gap: 8 * c.u}}>{ids.map((id, i) => <span key={id} style={{width: 2 * R, height: 2 * R, borderRadius: R, boxSizing: 'border-box', border: `${3 * c.u}px solid ${i < n ? col : 'rgba(250,250,247,.5)'}`, background: i < n ? col : 'transparent'}} />)}</div>
        <Digits text={`${n}/${ids.length}`} size={S} color={col} />
      </div>
    </div>
  );
};

/** NUMBERS {att: 'O', def: 'X', dir: +1 | -1 (toward the basket they attack), behind?: m an attacker may trail the ball and still count, label?, x?, y?} : 3 v 2 */
const Numbers: React.FC<LayerProps> = ({a, c}) => {
  const all = Object.keys(c.shot.anim.players), dir = a.dir ?? -1, by = ballY(c), behind = a.behind ?? 1.2;
  const att = all.filter((id) => id.startsWith(a.att ?? 'O') && (hip(c, id)[1] - by) * dir >= -behind).length;
  const def = all.filter((id) => id.startsWith(a.def ?? 'X') && (hip(c, id)[1] - by) * dir > 0.3).length;
  const col = att > def ? INK.red : GOOD, S = (a.size ?? TYPE.value * 1.15) * c.u, w = 460 * c.u, p = corner(c, a, w), out = leave(c), k = go(c.since, 0, 0.35);
  return (
    <div style={abs(p.x, p.y, {width: w, textAlign: 'right', opacity: k * (1 - out)})}>
      <div style={label(c, {color: INK.goldLight})}>{String(a.label ?? 'NUMBERS AT THE BALL').toUpperCase()}</div>
      <div style={{display: 'flex', justifyContent: 'flex-end', alignItems: 'baseline', gap: 14 * c.u}}>
        <Digits text={String(att)} size={S} color={col} /><span style={{fontFamily: DISPLAY, fontSize: S * 0.55, color: INK.white, textShadow: SHADE}}>V</span><Digits text={String(def)} size={S} color={INK.white} />
      </div>
    </div>
  );
};

/** GAP {a, b, label?, tone?, dz?} : live metres between two players, beside the second one */
const Gap: React.FC<LayerProps> = ({a, c}) => {
  const pa = hip(c, a.a), pb = hip(c, a.b), d = Math.hypot(pa[0] - pb[0], pa[1] - pb[1]), q = c.shot.px(c.shot.at(a.b, a.dz ?? 2.25)), out = leave(c), k = go(c.since, 0, 0.35), S = (a.size ?? 64) * c.u;
  if (!q.visible) return null;
  return (
    <div style={abs(q.x - 160 * c.u, q.y - S * 1.9, {width: 320 * c.u, textAlign: 'center', opacity: k * (1 - out)})}>
      {a.label ? <div style={label(c, {color: INK.goldLight, fontSize: TYPE.small * 0.85 * c.u})}>{String(a.label).toUpperCase()}</div> : null}
      <Digits text={`${d.toFixed(1)} M`} size={S} color={tone(a.tone)} style={{justifyContent: 'center'}} />
    </div>
  );
};

/** RULE CARD {title, lines: [..], source, tone?, y?} : a rule and where it is written */
const RuleCard: React.FC<LayerProps> = ({a, c}) => {
  const out = leave(c), w = c.safe.x1 - c.safe.x0, y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 40 * c.u, T = (a.size ?? 96) * c.u, col = tone(a.tone ?? 'error');
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k} size={0.5} />
      <div style={abs(c.safe.x0, y, {width: w, whiteSpace: 'normal'})}>
        <Rise k={go(c.since, 0, 0.5)} out={out} size={T} color={col}>{String(a.title ?? '').toUpperCase()}</Rise>
        <Thread k={go(c.since, 0.2, 0.6, 'io')} out={out} w={150 * c.u} h={LINE.bold * c.u} color={col} style={{margin: `${12 * c.u}px 0`}} />
        {(a.lines ?? []).map((l: string, i: number) => <Rise key={i} k={go(c.since, 0.35 + i * 0.35, 0.5)} out={out} size={TYPE.callout * c.u} color={INK.white}>{String(l).toUpperCase()}</Rise>)}
        {a.source ? <div style={label(c, {marginTop: 14 * c.u, opacity: go(c.since, 0.9, 0.4) * (1 - out), letterSpacing: '.06em', fontWeight: 600})}>{a.source}</div> : null}
      </div>
    </>
  );
};

export const TRANSITION: Record<string, React.FC<LayerProps>> = {reactionClock: ReactionClock, backCount: BackCount, numbers: Numbers, gap: Gap, ruleCard: RuleCard};
