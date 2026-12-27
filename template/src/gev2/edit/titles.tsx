// E2A Graphics Engine V2 · editing layer: titles and text. Anton for what is shouted, Inter for what is explained, one thin gold line
// that leads the eye. Text comes out of a mask (it never pops), stands still while it is read, and leaves faster than it came.
import React from 'react';
import {timeAt} from '../World';
import type {LayerCtx, On, Px} from './ctx';
import {DUR, go, INK, LINE, mix, TYPE} from './design';

export type LayerProps = {a: any; c: LayerCtx};
export const DISPLAY = 'Anton, Impact, sans-serif', BODY = 'Inter, Arial, sans-serif';
/** readable on wood, paint and stands without a box */
export const SHADE = '0 2px 4px rgba(3,8,20,.55), 0 6px 26px rgba(3,8,20,.45)';
export const abs = (x: number, y: number, s: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', left: x, top: y, whiteSpace: 'nowrap', ...s});

/** a line of text behind a mask: k 0..1 = up from under the line, out 0..1 = leaves upwards */
export const Rise: React.FC<{k: number; out?: number; size: number; font?: string; weight?: number; color?: string; track?: number; down?: boolean; style?: React.CSSProperties; children: React.ReactNode}> = ({k, out = 0, size, font = DISPLAY, weight = 400, color = INK.white, track = 0.004, down, style, children}) => (
  <div style={{overflow: 'hidden', height: size * (font === DISPLAY ? 1.0 : 1.28), margin: `0 ${-size * 0.1}px`, padding: `0 ${size * 0.1}px`, ...style}}>
    <div style={{fontFamily: font, fontWeight: weight, fontSize: size, lineHeight: font === DISPLAY ? 1 : 1.28, letterSpacing: `${track}em`, color, transform: `translateY(${((1 - k) * (down ? -1 : 1) - out) * 104}%)`, whiteSpace: 'nowrap', textShadow: SHADE}}>{children}</div>
  </div>
);
/** the gold thread: grows from the left (or the centre), leaves to the right */
export const Thread: React.FC<{k: number; out?: number; w: number; h?: number; color?: string; from?: 'left' | 'center' | 'right'; style?: React.CSSProperties}> = ({k, out = 0, w, h = LINE.hair, color = INK.gold, from = 'left', style}) => (
  <div style={{width: w, height: h, position: 'relative', overflow: 'hidden', ...style}}><div style={{position: 'absolute', inset: 0, background: color, transform: `scaleX(${out > 0 ? 1 - out : k})`, transformOrigin: out > 0 ? 'right' : from}} /></div>
);
/** soft navy air behind a text zone; no edges */
export const Scrim: React.FC<{side: 'top' | 'bottom' | 'left'; k: number; size?: number}> = ({side, k, size = 0.46}) => {
  const d = side === 'top' ? '180deg' : side === 'bottom' ? '0deg' : '90deg';
  return <div style={{position: 'absolute', inset: 0, opacity: k, background: `linear-gradient(${d}, rgba(5,13,31,.86) 0%, rgba(5,13,31,.62) ${size * 38}%, rgba(5,13,31,.22) ${size * 74}%, rgba(5,13,31,0) ${size * 100}%)`}} />;
};
/** figures in cells of equal width: a running number does not tremble */
export const Digits: React.FC<{text: string; size: number; color?: string; style?: React.CSSProperties}> = ({text, size, color = INK.white, style}) => (
  <span style={{display: 'inline-flex', fontFamily: DISPLAY, fontSize: size, lineHeight: 1, color, textShadow: SHADE, ...style}}>
    {[...text].map((ch, i) => <span key={i} style={{display: 'inline-block', textAlign: 'center', width: /\d/.test(ch) ? size * 0.505 : /[.:,]/.test(ch) ? size * 0.235 : undefined}}>{ch}</span>)}
  </span>
);
export const leave = (c: LayerCtx) => 1 - c.k;
/** longest side of an Anton line in em, close enough to choose a size before the browser measures it */
const WIDE: Record<string, number> = {I: 0.245, ' ': 0.21, '.': 0.21, ',': 0.21, ':': 0.21, "'": 0.18, '!': 0.23, '1': 0.33, J: 0.33, M: 0.63, W: 0.71, '&': 0.52, '-': 0.29, E: 0.36, F: 0.35, L: 0.35, T: 0.39};
export const antonWidth = (s: string) => [...s.toUpperCase()].reduce((w, ch) => w + (WIDE[ch] ?? 0.47), 0);
export const fitSize = (lines: string[], max: number, width: number) => Math.min(max, width / Math.max(...lines.map(antonWidth)));

/** HOOK {lines: ['SPAIN', 'PICK & ROLL'], kicker?, accent?: index of the gold line, y?} : the promise of the video, first two seconds */
const Hook: React.FC<LayerProps> = ({a, c}) => {
  const lines: string[] = (a.lines ?? [a.text]).slice(0, 2), out = leave(c), w = c.safe.x1 - c.safe.x0, size = fitSize(lines, (a.size ?? TYPE.hook) * c.u, w * 0.98), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 8 * c.u;
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k * (a.scrim ?? 1)} size={0.52} />
      <div style={abs(c.safe.x0, y)}>
        {a.kicker ? <Rise k={go(c.since, 0.1, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={700} color={INK.goldLight} track={TYPE.track}>{String(a.kicker).toUpperCase()}</Rise> : null}
        <Thread k={go(c.since, 0, 0.5, 'io')} out={out} w={150 * c.u} h={LINE.bold * c.u} style={{margin: `${14 * c.u}px 0 ${20 * c.u}px`}} />
        {lines.map((l, i) => <Rise key={i} k={go(c.since, 0.16 + i * 0.11, 0.55)} out={out} size={size} color={i === (a.accent ?? -1) ? INK.goldLight : INK.white} style={{marginBottom: size * 0.03}}>{l.toUpperCase()}</Rise>)}
      </div>
    </>
  );
};
/** CHAPTER {n: '01', title, sub?} : where we are in the lesson */
const Chapter: React.FC<LayerProps> = ({a, c}) => {
  const out = leave(c), S = TYPE.chapter * c.u, h = S * (a.sub ? 1.72 : 1.0), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 8 * c.u;
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k * (a.scrim ?? 0.8)} size={0.38} />
      <div style={abs(c.safe.x0, y, {display: 'flex', alignItems: 'flex-start', gap: 22 * c.u})}>
        <Rise k={go(c.since, 0.08, DUR.in)} out={out} size={h * 1.04} color={INK.goldLight}>{a.n ?? '01'}</Rise>
        <div style={{width: LINE.hair * c.u, height: h, marginTop: h * 0.04, background: INK.gold, transform: `scaleY(${out > 0 ? 1 - out : go(c.since, 0, 0.45, 'io')})`, transformOrigin: out > 0 ? 'top' : 'bottom'}} />
        <div>
          <Rise k={go(c.since, 0.16, DUR.in)} out={out} size={S}>{String(a.title ?? '').toUpperCase()}</Rise>
          {a.sub ? <Rise k={go(c.since, 0.24, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={600} track={0} style={{marginTop: S * 0.12}}>{a.sub}</Rise> : null}
        </div>
      </div>
    </>
  );
};
/** KEY WORD {text, sub?, y?} : one word at the moment it is true */
const Word: React.FC<LayerProps> = ({a, c}) => {
  const text = String(a.text ?? '').toUpperCase(), out = leave(c), size = fitSize([text], (a.size ?? TYPE.word) * c.u, (c.safe.x1 - c.safe.x0) * 0.92), y = (a.y ?? 0.56) * c.H, x = a.align === 'left' ? c.safe.x0 : c.W / 2;
  return (
    <div style={abs(x, y, {transform: a.align === 'left' ? undefined : 'translateX(-50%)', textAlign: a.align === 'left' ? 'left' : 'center'})}>
      <div style={{display: 'flex', justifyContent: a.align === 'left' ? 'flex-start' : 'center', overflow: 'hidden', height: size, padding: `0 ${size * 0.06}px`, margin: `0 ${-size * 0.06}px`}}>
        {[...text].map((ch, i) => <span key={i} style={{fontFamily: DISPLAY, fontSize: size, lineHeight: 1, whiteSpace: 'pre', color: a.gold ? INK.goldLight : INK.white, textShadow: SHADE, transform: `translateY(${((1 - go(c.since, i * DUR.letter, 0.5)) - out) * 104}%)`}}>{ch}</span>)}
      </div>
      <Thread k={go(c.since, 0.18, 0.5, 'io')} out={out} from={a.align === 'left' ? 'left' : 'center'} w={size * (a.align === 'left' ? 1 : 1.1)} h={LINE.bold * c.u} style={{margin: a.align === 'left' ? `${size * 0.07}px 0` : `${size * 0.07}px auto`}} />
      {a.sub ? <Rise k={go(c.since, 0.28, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={600} track={0.01}>{a.sub}</Rise> : null}
    </div>
  );
};
/** SHADE {k?, size?} : navy from the top edge, for a word in front of lettered boards */
const Shade: React.FC<LayerProps> = ({a, c}) => <Scrim side="top" k={go(c.since, 0, 0.35) * c.k * (a.k ?? 0.8)} size={a.size ?? 0.34} />;
/** NUMBER {value, decimals?, unit?, label, from?} : one measured figure, counted once */
const NumberCall: React.FC<LayerProps> = ({a, c}) => {
  const k = go(c.since, 0.1, a.count ?? 0.8), v = mix(a.from ?? 0, a.value ?? 0, k), S = (a.size ?? TYPE.number) * c.u, out = leave(c), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 8 * c.u;
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k * (a.scrim ?? 0.9)} size={0.46} />
      <div style={abs(a.x !== undefined ? a.x * c.W : c.safe.x0, y)}>
        <div style={{overflow: 'hidden', height: S * 1.0, display: 'flex', alignItems: 'baseline', gap: S * 0.08}}>
          <div style={{transform: `translateY(${((1 - go(c.since, 0, 0.5)) - out) * 104}%)`, display: 'flex', alignItems: 'baseline', gap: S * 0.08}}>
            <Digits text={v.toFixed(a.decimals ?? 0)} size={S} />
            {a.unit ? <span style={{fontFamily: DISPLAY, fontSize: S * 0.4, color: INK.goldLight, textShadow: SHADE}}>{a.unit}</span> : null}
          </div>
        </div>
        <Thread k={k} out={out} w={S * 1.7} h={LINE.bold * c.u} style={{margin: `${S * 0.08}px 0`}} />
        {a.label ? <Rise k={go(c.since, 0.25, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={600} track={0.01}>{a.label}</Rise> : null}
      </div>
    </>
  );
};
/** shade of the subtitles: no plate (E2A_SUBTITLE_STANDARD), but a tight navy edge and a dense soft dark behind the letters, so that white reads on lit maple and over the lines of the court */
export const SUB_SHADE = `${[[2, 0], [-2, 0], [0, 2], [0, -2], [1.5, 1.5], [-1.5, 1.5], [1.5, -1.5], [-1.5, -1.5]].map(([x, y]) => `${x}px ${y}px 1.5px rgba(3,8,20,.62)`).join(', ')}, 0 0 9px rgba(3,8,20,.85), 0 0 18px rgba(3,8,20,.8), 0 1px 30px rgba(3,8,20,.75), 0 2px 46px rgba(3,8,20,.7)`;
/** SUBTITLES {cues: [{t0, t1, text}], y?} : E2A_SUBTITLE_STANDARD: white, no plate, one or two lines, 0.1 s fades. Times = seconds of the piece.
 *  Opt-in (owner brief Zoom Rip, 27 Dec 2026): *word* in a cue paints that keyword in E2A gold; cues without '*' are unchanged */
const Subtitles: React.FC<LayerProps> = ({a, c}) => {
  const q = (a.cues as {t0: number; t1: number; text: string}[] | undefined)?.find((x) => c.t >= x.t0 && c.t < x.t1);
  if (!q) return null;
  const k = Math.min(1, (c.t - q.t0) / 0.1, (q.t1 - c.t) / 0.1), y = a.y !== undefined ? a.y * c.H : c.H > c.W ? c.safe.y1 - 120 * c.u : c.safe.y1 - 60 * c.u;
  return (
    <div style={{position: 'absolute', left: c.safe.x0, width: c.safe.xLow - c.safe.x0, top: y, transform: 'translateY(-50%)', opacity: Math.max(0, k), textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: TYPE.sub * c.u, lineHeight: 1.24, color: INK.white, textShadow: SUB_SHADE, whiteSpace: 'pre-line', textWrap: 'balance'} as React.CSSProperties}>{q.text.includes('*') ? q.text.split('*').map((t, i) => (i % 2 ? <span key={i} style={{color: INK.goldLight}}>{t}</span> : t)) : q.text}</div>
  );
};

// ---------------------------------------------------------------- callout: text tied to a player or a place
type Box = {x: number; y: number; w: number; h: number};
const over = (p: Box, q: Box) => Math.max(0, Math.min(p.x + p.w, q.x + q.w) - Math.max(p.x, q.x)) * Math.max(0, Math.min(p.y + p.h, q.y + q.h) - Math.max(p.y, q.y));
/** offsets tried when the author gives none: beside, above, below, near first */
const SPOTS = [[0.12, -0.075], [-0.12, -0.075], [0.15, -0.12], [-0.15, -0.12], [0.13, 0.0], [-0.13, 0.0], [0.10, -0.17], [-0.10, -0.17], [0.13, 0.085], [-0.13, 0.085], [0.2, -0.05], [-0.2, -0.05]];
/** corners of the word on the apron behind the baseline (Court.tsx) */
const WORD: [number, number, number][] = [[-3.3, -0.4, 0], [3.3, -0.4, 0], [3.3, -1.65, 0], [-3.3, -1.65, 0]];
/** the offset that hides least: bodies, ball and rim during the whole life of the layer; decided once, so the text never jumps */
const spot = (c: LayerCtx, on: On, z: number, w: number, h: number): [number, number] => {
  const s = c.shot, dur = s.spec.duration ?? 5, c0 = Math.max(0, s.clip - c.since), c1 = Math.min(dur, s.clip + c.left), N = 5, things: {at: Px; boxes: Box[]}[] = [];
  for (let i = 0; i < N; i++) {
    const cl = c0 + ((c1 - c0) * i) / (N - 1), t = Math.max(0, Math.min(s.anim.duration, timeAt(s.spec.time, cl))), boxes: Box[] = [];
    for (const id of Object.keys(s.anim.players)) { const p = s.at(id, 0, t), foot = s.px([p[0], p[1], 0], cl), head = s.px([p[0], p[1], 2.05], cl), hh = Math.abs(foot.y - head.y), ww = Math.max(hh * 0.42, 60 * c.u); if (foot.visible) boxes.push({x: head.x - ww / 2, y: Math.min(head.y, foot.y) - 8, w: ww, h: hh + ww * 0.3}); }
    const b = s.px(s.at('ball', 0, t), cl), r = s.px([0, 1.575, 3.05], cl);
    boxes.push({x: b.x - 60 * c.u, y: b.y - 60 * c.u, w: 120 * c.u, h: 120 * c.u}, {x: r.x - 60 * c.u, y: r.y - 60 * c.u, w: 120 * c.u, h: 120 * c.u});
    // letters on letters cannot be read: the word painted behind the baseline is an obstacle as well
    const q = WORD.map((k) => s.px(k, cl)), xs = q.map((k) => k.x), ys = q.map((k) => k.y);
    if (q.every((k) => k.visible)) boxes.push({x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys)});
    things.push({at: s.px(s.at(on, z, t), cl), boxes});
  }
  let best = Infinity, out = SPOTS[0];
  SPOTS.forEach((q, i) => {
    let cost = i * 0.02 * w * h;
    for (const k of things) {
      const box = {x: k.at.x + q[0] * c.W - (q[0] < 0 ? w : 0), y: k.at.y + q[1] * c.H - h / 2, w, h};
      for (const o of k.boxes) cost += over(box, o) / N;
      const lim = box.y + h > c.H / 2 ? c.safe.xLow : c.safe.x1;
      cost += (Math.max(0, c.safe.x0 - box.x) + Math.max(0, box.x + w - lim)) * h * 1.5 / N + (Math.max(0, c.safe.y0 - box.y) + Math.max(0, box.y + h - c.safe.y1)) * w * 1.5 / N;
    }
    if (cost < best) { best = cost; out = q; }
  });
  return [out[0], out[1]];
};
/** where the text of a callout stands: its anchor averaged over a second (it floats after the player, never shakes), inside the safe area.
 *  Without dx / dy the quietest place is found */
export const floatAt = (c: LayerCtx, on: On, z: number, dx: number | undefined, dy: number | undefined, w: number, h: number) => {
  const [DX, DY] = dx === undefined && dy === undefined ? spot(c, on, z, w, h) : [dx ?? 0.13, dy ?? -0.08];
  let x = 0, y = 0;
  const n = 11, s = c.shot, dur = s.spec.duration ?? 5;
  for (let i = 0; i < n; i++) { const cl = Math.max(0, Math.min(dur, s.clip - 0.55 + (1.1 * i) / (n - 1))), p = s.px(s.at(on, z, Math.max(0, Math.min(s.anim.duration, timeAt(s.spec.time, cl)))), cl); x += p.x / n; y += p.y / n; }
  const Y = Math.max(c.safe.y0, Math.min(c.safe.y1 - h, y + DY * c.H - h / 2)), lim = Y + h > c.H / 2 ? c.safe.xLow : c.safe.x1, X = Math.max(c.safe.x0, x + DX * c.W - (DX < 0 ? w : 0));
  return {x: Math.min(X, lim - w), y: Y, right: DX >= 0};
};
/** thin line from a point to a text, with a small ring at the point; k = drawn share */
export const Leader: React.FC<{p: Px; q: {x: number; y: number}; k: number; out: number; u: number; color?: string}> = ({p, q, k, out, u, color = INK.goldLight}) => {
  const r = 13 * u, dx = q.x - p.x, elbow = {x: p.x + Math.sign(dx) * Math.min(Math.abs(dx) * 0.55, Math.abs(q.y - p.y) * 0.8), y: q.y}, a = Math.atan2(elbow.y - p.y, elbow.x - p.x), s = {x: p.x + Math.cos(a) * r, y: p.y + Math.sin(a) * r};
  const d = `M ${s.x} ${s.y} L ${elbow.x} ${elbow.y} L ${q.x} ${q.y}`, L = Math.hypot(elbow.x - s.x, elbow.y - s.y) + Math.abs(q.x - elbow.x);
  return (
    <svg style={{position: 'absolute', inset: 0, width: '100%', height: '100%', overflow: 'visible'}}>
      {[['rgba(3,8,20,.45)', 7], [color, 3]].map(([col, w], i) => (
        <g key={i} stroke={col as string} strokeWidth={(w as number) * u} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={1 - out}>
          <circle cx={p.x} cy={p.y} r={r * go(k, 0, 0.4)} />
          <path d={d} strokeDasharray={`${L} ${L}`} strokeDashoffset={L * (1 - go(k, 0.15, 0.85, 'io'))} />
        </g>
      ))}
    </svg>
  );
};
/** CALLOUT {on: 'O5' | 'ball' | [x, y] | [x, y, z], text, sub?, z?, dx?, dy?} : names what is happening to this player, here */
const Callout: React.FC<LayerProps> = ({a, c}) => {
  const S = (a.size ?? TYPE.callout) * c.u, text = String(a.text ?? '').toUpperCase(), sub = a.sub ? String(a.sub) : '', w = Math.max(antonWidth(text) * S * 1.02, sub.length * TYPE.small * c.u * 0.545), h = S * 1.08 + (sub ? TYPE.small * c.u * 1.4 : 0);
  const on: On = a.on ?? 'ball', z = a.z ?? (typeof on === 'string' && on !== 'ball' ? 2.0 : 0), p = c.shot.px(c.shot.at(on, z)), f = floatAt(c, on, z, a.dx, a.dy, w, h), out = leave(c), right = f.x + w / 2 > p.x, k = go(c.since, 0, 0.42, 'io');
  if (!p.visible) return null;
  return (
    <>
      <Leader p={p} q={{x: right ? f.x - 14 * c.u : f.x + w + 14 * c.u, y: f.y + S * 0.54}} k={k} out={out} u={c.u} color={a.error ? INK.red : INK.goldLight} />
      <div style={abs(f.x, f.y, {width: w, textAlign: right ? 'left' : 'right', opacity: 1 - out})}>
        <Rise k={go(c.since, 0.26, DUR.in)} size={S} color={a.error ? INK.red : INK.white}>{text}</Rise>
        {sub ? <Rise k={go(c.since, 0.34, DUR.in)} size={TYPE.small * c.u} font={BODY} weight={600} track={0}>{sub}</Rise> : null}
      </div>
    </>
  );
};
export const TITLES: Record<string, React.FC<LayerProps>> = {hook: Hook, chapter: Chapter, word: Word, shade: Shade, number: NumberCall, subtitles: Subtitles, callout: Callout};
