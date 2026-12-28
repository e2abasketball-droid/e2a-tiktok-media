// E2A Graphics Engine V2 · editing layer, press-break kit (full-court press reel, 26 Dec 2026): a rule clock that counts the real seconds of a possession
// and a recap of numbered lessons that check off with the voice. Same type, curves and gold thread as titles.tsx / reel.tsx.
// Guide: docs/graphics-engine-v2/kit/PRESSBREAK.md
import React from 'react';
import {clamp, DUR, go, INK, LINE, mix} from './design';
import type {LayerProps} from './titles';
import {DISPLAY, leave, Rise, Scrim, SHADE} from './titles';

const GREEN = '#3DDC84';

/** RULECLOCK {time: [[s of the layer, play second], ...] (the time map of the shots under it), from: play second at which the count starts, stop?: play second at which
 *  it stops (the team is over the line), limit?: 8, label?: '8 SECONDS',
 *  verdict?: {at: s of the layer, text: 'IN TIME' | 'VIOLATION', bad?: true}, x?: 'left' | 'right', y?: share of the height} :
 *  a round clock with `limit` ticks. Before `from` it stands at 0.0; then it runs with the PLAY (a slow motion slows it: the seconds are the seconds of the play;
 *  the edit gives `from`, `stop` and `time` from the marks and time maps of the shots: never typed by hand); at `stop` it holds the figure and its ring turns green, a verdict comes under it.
 *  A clock that reaches the limit turns red */
/** play second at a layer second through the time map of the edit: [[layer s, play s], ...] (a slow motion slows the clock too) */
const playAt = (K: number[][], s: number) => { if (!K?.length) return s; if (s <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (s <= K[i][0]) return K[i - 1][1] + ((K[i][1] - K[i - 1][1]) * (s - K[i - 1][0])) / Math.max(1e-6, K[i][0] - K[i - 1][0]); return K[K.length - 1][1]; };
const RuleClock: React.FC<LayerProps> = ({a, c}) => {
  const limit = a.limit ?? 8, from = a.from ?? 0, stop = a.stop ?? Infinity, P = playAt(a.time, c.since), held = P >= stop, t = Math.max(0, Math.min(limit, Math.min(P, stop) - from)), u = t / limit, out = leave(c), inn = go(c.since, 0, DUR.in);
  const R = (a.r ?? 118) * c.u, S = R * 2 + 40 * c.u, x = a.x === 'left' ? c.safe.x0 : c.safe.x1 - S, y = (a.y ?? 0.2) * c.H, over = t >= limit - 1e-3;
  const ring = over ? INK.red : held ? GREEN : INK.goldLight, v = a.verdict, vk = v ? go(c.since, v.at, 0.4) : 0;
  const cx = S / 2, cy = S / 2, arc = (p: number) => { const e = -Math.PI / 2 + p * Math.PI * 2; return `M ${cx} ${cy - R} A ${R} ${R} 0 ${p > 0.5 ? 1 : 0} 1 ${cx + R * Math.cos(e)} ${cy + R * Math.sin(e)}`; };
  return (
    <div style={{position: 'absolute', left: x, top: y, width: S, opacity: inn * (1 - out), transform: `scale(${mix(0.86, 1, inn)})`, transformOrigin: 'center top'}}>
      <svg width={S} height={S} style={{display: 'block', filter: 'drop-shadow(0 6px 18px rgba(3,8,20,.55))'}}>
        <circle cx={cx} cy={cy} r={R + 14 * c.u} fill="rgba(7,17,40,.86)" />
        <circle cx={cx} cy={cy} r={R} fill="none" stroke="rgba(255,255,255,.16)" strokeWidth={LINE.bold * 2 * c.u} />
        {Array.from({length: limit}, (_, i) => { const e = -Math.PI / 2 + (i / limit) * Math.PI * 2, r0 = R - 22 * c.u, r1 = R - 10 * c.u;
          return <line key={i} x1={cx + r0 * Math.cos(e)} y1={cy + r0 * Math.sin(e)} x2={cx + r1 * Math.cos(e)} y2={cy + r1 * Math.sin(e)} stroke={i < Math.ceil(t - 1e-6) ? ring : 'rgba(255,255,255,.35)'} strokeWidth={LINE.hair * c.u} />; })}
        {u > 0.002 ? (u > 0.999 ? <circle cx={cx} cy={cy} r={R} fill="none" stroke={ring} strokeWidth={LINE.bold * 2 * c.u} /> : <path d={arc(u)} fill="none" stroke={ring} strokeWidth={LINE.bold * 2 * c.u} strokeLinecap="round" />) : null}
        <text x={cx} y={cy + R * 0.2} textAnchor="middle" fontFamily={DISPLAY} fontSize={R * 0.78} fill={held ? GREEN : over ? INK.red : INK.white}>{t.toFixed(1)}</text>
        <text x={cx} y={cy + R * 0.56} textAnchor="middle" fontFamily={DISPLAY} fontSize={R * 0.2} letterSpacing={R * 0.02} fill={INK.goldLight}>{String(a.label ?? `${limit} SECONDS`).toUpperCase()}</text>
      </svg>
      {v ? <div style={{marginTop: 10 * c.u, display: 'flex', justifyContent: 'center', opacity: vk, transform: `translateY(${(1 - vk) * 14 * c.u}px)`}}>
        <div style={{fontFamily: DISPLAY, fontSize: 50 * c.u, lineHeight: 1.15, padding: `${6 * c.u}px ${18 * c.u}px`, borderRadius: 8 * c.u, whiteSpace: 'nowrap',
          background: v.bad ? INK.red : 'rgba(7,17,40,.88)', color: v.bad ? INK.white : GREEN, borderBottom: `${LINE.bold * c.u}px solid ${v.bad ? INK.white : GREEN}`, textShadow: SHADE}}>{String(v.text).toUpperCase()}</div>
      </div> : null}
    </div>
  );
};

/** RECAP {items: [{word: 'Avoid the traps', at: s of the layer}], title?: 'RECAP', y?: share of the height, size?} : the numbered lessons, one row each, that come
 *  with the voice: a gold number block, the words, and a check that draws itself. The row being said is full white, the ones before it step back a little,
 *  so the eye always knows where the voice is. A shade covers the picture behind them */
const Recap: React.FC<LayerProps> = ({a, c}) => {
  const items: {word: string; at: number}[] = a.items ?? [], out = leave(c), W = c.safe.x1 - c.safe.x0, size = (a.size ?? 74) * c.u, h = size * 1.42, gap = size * 0.3, N = h;
  const top = (a.y ?? 0.2) * c.H, now = items.reduce((k, q, i) => (c.since >= q.at ? i : k), -1);
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.4) * c.k} size={a.air ?? 0.82} />
      <div style={{position: 'absolute', left: c.safe.x0, top, width: W}}>
        {a.title ? <Rise k={go(c.since, 0, 0.45)} out={out} size={size * 0.62} color={INK.goldLight} track={0.16} style={{marginBottom: gap * 1.2}}>{String(a.title).toUpperCase()}</Rise> : null}
        {items.map((q, i) => {
          const k = go(c.since, q.at, 0.45), tick = go(c.since, q.at + 0.25, 0.35, 'io'), past = i < now, L = 2.2 * size * 0.38;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', height: h, marginBottom: gap, opacity: k * (1 - out) * (past ? 0.72 : 1), transform: `translateX(${(1 - k) * -40 * c.u}px)`}}>
              <div style={{width: N, height: h, borderRadius: 10 * c.u, background: i === now ? INK.goldLight : 'rgba(201,162,77,.55)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontSize: size * 0.82, color: INK.navy}}>{i + 1}</div>
              <div style={{flex: 1, height: h, marginLeft: gap * 0.6, borderRadius: 10 * c.u, background: 'rgba(7,17,40,.84)', display: 'flex', alignItems: 'center', padding: `0 ${size * 0.35}px`, borderBottom: `${LINE.bold * c.u}px solid ${i === now ? INK.goldLight : 'transparent'}`}}>
                <span style={{flex: 1, fontFamily: DISPLAY, fontSize: size * 0.8, color: INK.white, whiteSpace: 'nowrap', letterSpacing: '.01em'}}>{String(q.word).toUpperCase()}</span>
                <svg width={size * 0.7} height={size * 0.7} viewBox="0 0 10 10"><path d="M1.5 5.4 L4 7.8 L8.6 2.4" fill="none" stroke={GREEN} strokeWidth={1.4} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={L} strokeDashoffset={L * (1 - tick)} pathLength={L} /></svg>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
};

export const PRESSBREAK: Record<string, React.FC<LayerProps>> = {ruleClock: RuleClock, recap: Recap};
