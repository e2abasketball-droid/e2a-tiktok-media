// E2A Graphics Engine V2 · editing layer: what a teaching reel needs besides titles: a promise in heavy type whose key words are gold, a counter
// that says how many answers are still open, and the last card with one thing to do. Same type, same three curves, same gold thread as titles.tsx.
import React from 'react';
import {LOGO_ASPECT} from '../../brand.ts';
import {clamp, DUR, go, INK, LINE, mix, TYPE} from './design';
import {LogoReveal, NavyGround} from './identity';
import type {LayerProps} from './titles';
import raw from './anton-outlines.json';
import {BODY, DISPLAY, leave, Rise, Scrim, Thread} from './titles';

/** "TWO *SCREENS.*" -> [{t: 'TWO ', gold: false}, {t: 'SCREENS.', gold: true}] */
export const parts = (s: string) => s.split('*').map((t, i) => ({t: t.toUpperCase(), gold: i % 2 === 1})).filter((p) => p.t);
const plain = (s: string) => s.replace(/\*/g, '');
const ANTON = raw as unknown as {em: number; g: Record<string, [number, ...unknown[]]>; k: Record<string, number>};
/** width of a word in Anton, in font sizes: real letters with their kerning (titles.tsx estimates them, a long line then runs 7 % wide) */
export const real = (s: string) => { const x = s.toUpperCase(); return [...x].reduce((w, ch, i) => w + (ANTON.g[ch]?.[0] ?? 0.21 * ANTON.em) + (ANTON.k[x.slice(i, i + 2)] ?? 0), 0) / ANTON.em + 0.004 * x.length; };

/** STATEMENT: `join` ('in', 'out' or 'in out') = the shade stays on when one title follows another inside a shot (t1 of the first = t0 of the next); without it the picture gets brighter for a moment between them */
/** STATEMENT {lines: ['Two *screens.*', '*Three* ways to score.'], at?: [seconds of the layer at which each line comes], size?, y?: share of the height (upper edge), align?: 'left' | 'center', scrim?} :
 *  up to three heavy lines, one after the other, with the voice. Every line is as wide as the frame allows, so the short one is the loud one (cap: `size`) */
const Statement: React.FC<LayerProps> = ({a, c}) => {
  const lines: string[] = (a.lines ?? []).slice(0, 4), out = leave(c), w = (c.safe.x1 - c.safe.x0) * (a.w ?? 1), cap = (a.size ?? TYPE.word) * c.u, y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 110 * c.u, left = a.align !== 'center';
  return (
    <>
      <Scrim side="top" k={(a.join?.includes('in') ? 1 : go(c.since, a.at?.[0] ?? 0, 0.35)) * (a.join?.includes('out') ? 1 : c.k) * (a.scrim ?? 1)} size={a.air ?? 0.6} />
      <div style={{position: 'absolute', left: c.safe.x0, width: c.safe.x1 - c.safe.x0, top: y, display: 'flex', flexDirection: 'column', alignItems: left ? 'flex-start' : 'center'}}>
        {lines.map((l, i) => {
          const size = Math.min(cap, w / real(plain(l))), t0 = a.at?.[i] ?? i * 0.12;
          return <Rise key={i} k={go(c.since, t0, 0.5)} out={out} size={size} style={{marginBottom: size * 0.05}}>{parts(l).map((p, j) => <span key={j} style={{color: p.gold ? INK.goldLight : INK.white, whiteSpace: 'pre'}}>{p.t}</span>)}</Rise>;
        })}
        {a.rule === false ? null : <Thread k={go(c.since, a.ruleAt ?? (a.at?.[lines.length - 1] ?? 0) + 0.2, 0.6, 'io')} out={out} from={left ? 'left' : 'center'} w={150 * c.u} h={LINE.bold * c.u} style={{marginTop: 18 * c.u}} />}
      </div>
    </>
  );
};

/** TRACKER {items: [{word: 'Cut', at: second of the piece at which the answer is found, from?: second at which this read begins}], y?} : [1 ?] [2 ?] [3 ?], one tab for every answer: a gold block with the number,
 *  then the question mark. The read that runs has a full gold block and a gold thread that grows until its answer is there; then the question mark turns over and the word stands. The tabs never move, so the
 *  eye reads them without looking; the word is as big as a subtitle (readable on a phone) */
const Tracker: React.FC<LayerProps> = ({a, c}) => {
  const items: {word: string; at: number; from?: number}[] = a.items ?? [], n = items.length, gap = 16 * c.u, W = c.safe.x1 - c.safe.x0, w = (W - gap * (n - 1)) / n, h = 92 * c.u, y = (a.y ?? 0.118) * c.H, S = 58 * c.u, N = 78 * c.u, out = leave(c);
  return (
    <div style={{position: 'absolute', left: c.safe.x0, top: y, width: W, height: h, display: 'flex', gap}}>
      {items.map((q, i) => {
        const inn = go(c.since, i * 0.09, 0.5), from = q.from ?? q.at, live = go(c.t, from, 0.3) * (1 - go(c.t, q.at + 0.9, 0.4)), run = clamp((c.t - from) / Math.max(0.2, q.at - from)), flip = go(c.t, q.at, 0.45, 'io'), full = Math.max(go(c.t, from, 0.3), flip), flash = flip * (1 - go(c.t, q.at + 0.3, 0.7)),
          text = String(q.word).toUpperCase(), size = Math.min(S, (w - N - 34 * c.u) / real(text)), mid: React.CSSProperties = {position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, lineHeight: 1};
        return (
          <div key={i} style={{width: w, height: h, position: 'relative', overflow: 'hidden', borderRadius: 10 * c.u, opacity: inn * (1 - out), transform: `translateY(${(1 - inn) * -26 * c.u}px)`, background: `rgba(7,17,40,${mix(0.72, 0.9, Math.max(live, full * 0.6))})`}}>
            <div style={{position: 'absolute', left: 0, top: 0, width: N, height: h, background: `rgba(201,162,77,${mix(0.2, 1, full)})`}} />
            <div style={{...mid, right: 'auto', width: N, fontSize: S, color: full > 0.5 ? INK.navy : INK.goldLight}}>{i + 1}</div>
            <div style={{position: 'absolute', left: N, right: 0, top: 0, height: h, overflow: 'hidden'}}>
              <div style={{position: 'absolute', inset: 0, background: INK.goldLight, opacity: flash * 0.34}} />
              <div style={{...mid, fontSize: S, color: INK.white, opacity: mix(0.62, 1, live), transform: `translateY(${-flip * 104}%)`}}>?</div>
              <div style={{...mid, fontSize: size, letterSpacing: '.01em', color: INK.white, transform: `translateY(${(1 - flip) * 104}%)`}}>{text}</div>
              <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: LINE.bold * c.u, background: INK.goldLight, transform: `scaleX(${full > 0 ? (c.t >= q.at ? 1 : run) : 0})`, transformOrigin: 'left', opacity: 1 - go(c.t, q.at + 0.9, 0.4)}} />
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** CTA {lines: ['Videos like ours', 'for your *club?*'], action?: "DM 'CONTENT'", sub?, cover?, logo?: width} : the last card. Navy, the question, the one thing to do between two gold lines, the 2026 logo
 *  (never redrawn, only uncovered). The first words stand before the navy has finished rising: no empty picture */
const Cta: React.FC<LayerProps> = ({a, c}) => {
  const s = c.since, cover = a.cover ?? 0.34, open = go(s, 0, cover, 'io'), lines: string[] = a.lines ?? [], W = c.safe.x1 - c.safe.x0, size = Math.min((a.size ?? 150) * c.u, ...lines.map((l) => (W * 0.94) / real(plain(l)))), act = a.action ? String(a.action).toUpperCase() : '', AS = act ? Math.min(178 * c.u, (W * 0.9) / real(act)) : 0, lw = (a.logo ?? 0.36) * c.W, lh = lw / LOGO_ASPECT, t0 = a.from ?? 0.16, ta = a.actionAt ?? t0 + 0.55;
  const block = lh + 70 * c.u + lines.length * size * 1.08 + (act ? AS * 1.0 + 130 * c.u : 0), top = (c.H - block) / 2 - 40 * c.u;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: c.left < 0.02 ? 0 : 1}}>
      <div style={{position: 'absolute', inset: 0, clipPath: `inset(${(1 - open) * 100}% 0 0 0)`}}><NavyGround u={c.u} W={c.W} H={c.H} k={go(s, 0.1, 1.2, 'io')} /></div>
      <div style={{position: 'absolute', left: 0, right: 0, top: (1 - open) * c.H, height: LINE.bold * c.u, background: INK.goldLight, opacity: 1 - go(s, cover - 0.06, 0.12)}} />
      <div style={{position: 'absolute', left: 0, right: 0, top, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <LogoReveal s={s - (a.logoAt ?? 0.1)} w={lw} whole={1.3} style={{marginBottom: 70 * c.u, opacity: s < (a.logoAt ?? 0.1) ? 0 : 1}} />
        {lines.map((l, i) => <Rise key={i} k={go(s, t0 + i * 0.1, 0.5)} size={size} style={{marginBottom: size * 0.08}}>{parts(l).map((p, j) => <span key={j} style={{color: p.gold ? INK.goldLight : INK.white, whiteSpace: 'pre'}}>{p.t}</span>)}</Rise>)}
        {act ? <>
          <Thread k={go(s, ta, 0.55, 'io')} from="center" w={AS * real(act) + 40 * c.u} h={LINE.bold * c.u} style={{marginTop: 34 * c.u}} />
          <Rise k={go(s, ta + 0.1, 0.5)} size={AS} color={INK.goldLight} style={{margin: `${24 * c.u}px 0`}}>{act}</Rise>
          <Thread k={go(s, ta, 0.55, 'io')} from="center" w={AS * real(act) + 40 * c.u} h={LINE.bold * c.u} />
        </> : null}
        {a.sub ? <Rise k={go(s, ta + 0.35, DUR.in)} size={40 * c.u} font={BODY} weight={700} track={0.2} style={{marginTop: 34 * c.u}}><span style={{marginRight: '-.2em'}}>{String(a.sub).toUpperCase()}</span></Rise> : null}
      </div>
    </div>
  );
};
/** ROLES {items: [{on: 'O2', text: '#4 attacks', from?: seconds after the layer}], size?, z?, step?} : who is who, one graphic: a short word over the head of each player, one after the other. It follows the player with
 *  the camera of this very frame (his place averaged over 0.4 s of play, so his run does not shake it) and is drawn on the finished picture: sharp at any distance. Put it after the titles, their shade would lie on it */
const Roles: React.FC<LayerProps> = ({a, c}) => {
  const S = (a.size ?? 64) * c.u, s = c.shot, dur = s.anim.duration, out = leave(c);
  return <>{(a.items ?? []).map((it: {on: string; text: string; from?: number}, i: number) => {
    const at = [0, 0, 0], text = it.text.toUpperCase(), k = go(c.since, it.from ?? i * (a.step ?? 0.2), DUR.in), n = 9;
    if (k <= 0) return null;
    for (let j = 0; j < n; j++) { const q = s.at(it.on, a.z ?? 2.12, Math.max(0, Math.min(dur, s.pt + (j - 4) * 0.05))); for (let m = 0; m < 3; m++) at[m] += q[m] / n; }
    const p = s.px(at as [number, number, number]), w = real(text) * S, x = Math.max(c.safe.x0, Math.min(c.safe.x1 - w, p.x - w / 2));
    return p.visible ? (
      <div key={i} style={{position: 'absolute', left: 0, top: 0, transform: `translate(${x}px, ${p.y - S * 1.25}px)`, width: w, opacity: 1 - out}}>
        <Rise k={k} size={S} color={INK.white}>{text}</Rise>
        <Thread k={k} from="center" w={w} h={LINE.bold * c.u} color={INK.goldLight} />
      </div>
    ) : null;
  })}</>;
};
export const REEL: Record<string, React.FC<LayerProps>> = {statement: Statement, tracker: Tracker, cta: Cta, roles: Roles};
