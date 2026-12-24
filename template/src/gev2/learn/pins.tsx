// E2A Learn -> Graphics Engine bridge: `pin` items of a Learn shot (`shot.screen`, a label pinned to a player: "LOW MAN",
// "SCREENER'S DEFENDER"...). Same look as the old engine (PinLabel of t3d/screen3d, pinV2: gold / white / red box, leader line; copied here because screen3d loads fonts the gev2 bundle does not serve), but anchored to the DRAWN bodies of the gev2
// shot (baked hips, same camera as the picture). Placement like pinV2: above the head, else below the feet; chosen ONCE per pin from six
// moments of its life (the candidate that covers the fewest other players), so the label never jumps between the two places.
// Layer `learnPins`, one per shot: args {items: [{player, text, tone, size, from, to, dy?, z?}]} with from/to in seconds of the shot.
import React from 'react';
import type {LayerProps} from '../edit/titles';
import type {Shot} from '../edit/ctx';
import {calm} from '../edit/ctx';
import {timeAt} from '../World';

type Pin = {player: string; text: string; tone?: 'gold' | 'red' | 'white' | 'tag' | 'tagRed' | 'mark' | 'markCyan'; size?: number; from: number; to: number; dy?: number; z?: number};
type Box = [number, number, number, number];
const HEAD = 2.12, FEET = 0.02;

const NAVY = '#0B1C3D', GOLD = '#C9A24D', RED = '#E5483A', WHITE = '#FFFFFF', BODY = 'Inter, sans-serif';
const clamp = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const inOut = (age: number, dur: number, fin = 0.25, fout = 0.2) => Math.min(eo(age / fin), eo((dur - age) / fout));
let mctx: CanvasRenderingContext2D | null = null;
const textWidth = (text: string, font: string, ls = 0) => {
  if (!mctx) mctx = document.createElement('canvas').getContext('2d');
  if (!mctx) return text.length * 0.6 * parseFloat(font.match(/(\d+)px/)?.[1] ?? '40');
  mctx.font = font;
  return mctx.measureText(text).width + ls * text.length;
};

/** the pinV2 label of the old engine (16:9 branch of PinLabel): box kept 60 px inside the frame, leader line to the player */
const PinLabel: React.FC<{x: number; y: number; text: string; age: number; dur: number; tone?: string; dy: number; size?: number; W: number; H: number}> = ({x, y, text, age, dur, tone = 'gold', dy, size = 40, W, H}) => {
  if (x < 0 || x > W || y < 0 || y > H) return null;
  const a = inOut(age, dur);
  const bg = tone === 'red' || tone === 'tagRed' ? RED : tone === 'white' ? 'rgba(255,255,255,0.95)' : GOLD;
  const fg = tone === 'red' || tone === 'tagRed' ? WHITE : NAVY;
  const ty = Math.max(70 + size * 1.5, y + dy);
  const half = (textWidth(text, `900 ${size}px ${BODY}`, 1.5) + 38) / 2;
  const cx = Math.min(Math.max(x, 60 + half), W - 60 - half);
  const side = Math.abs(cx - x) > half;
  const ex = side ? (cx > x ? cx - half : cx + half) : x, ey = side ? ty - size * 0.7 : ty;
  const grow = eo(age / 0.25);
  return (
    <>
      {side ? (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: a * 0.9}}>
          <line x1={x} y1={y} x2={x + (ex - x) * grow} y2={y + (ey - y) * grow} stroke={bg} strokeWidth={3} />
        </svg>
      ) : (
        <div style={{position: 'absolute', left: x - 1.5, top: Math.min(y, ty), width: 3, height: Math.abs(y - ty) * grow, background: bg, opacity: a * 0.9}} />
      )}
      <div style={{position: 'absolute', left: cx, top: ty, transform: `translate(-50%, -100%) scale(${0.85 + 0.15 * eo(age / 0.25)})`, opacity: a}}>
        <div data-qc="pin" style={{fontFamily: BODY, fontWeight: 900, fontSize: size, letterSpacing: 1.5, color: fg, background: bg, padding: '6px 16px', borderRadius: 10, whiteSpace: 'nowrap', boxShadow: '0 8px 24px rgba(0,0,0,0.45)'}}>{text}</div>
      </div>
    </>
  );
};

const bodyBox = (s: Shot, id: string, pt: number, clip: number) => {
  const h = calm(s.anim, id, pt, 0.2);
  const f = s.px([h[0], h[1], FEET], clip), t = s.px([h[0], h[1], HEAD], clip);
  const half = Math.max(18, Math.abs(f.y - t.y) * 0.2);
  return {head: t, feet: f, box: [Math.min(f.x, t.x) - half, Math.min(f.y, t.y), Math.max(f.x, t.x) + half, Math.max(f.y, t.y)] as Box};
};
const overlap = (a: Box, b: Box) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));

/** both candidates at one moment: anchor point, dy and how much of other bodies the label box covers */
const cands = (s: Shot, p: Pin, clip: number) => {
  const pt = Math.max(0, Math.min(s.anim.duration, timeAt(s.spec.time, clip)));
  const size = p.size ?? 40;
  const w = p.text.length * size * 0.66 + 38, hgt = size * 1.45 + 12;
  const me = bodyBox(s, p.player, pt, clip);
  const others = Object.keys(s.anim.players).filter((q) => q !== p.player).map((q) => bodyBox(s, q, pt, clip).box);
  const list = p.z !== undefined
    ? [{x: s.px([...calm(s.anim, p.player, pt).slice(0, 2), p.z] as [number, number, number], clip), dy: p.dy ?? -40}]
    : [{x: me.head, dy: p.dy ?? -36}, {x: me.feet, dy: hgt + 24}];
  return list.map(({x: q, dy}) => {
    const box: Box = dy < 0 ? [q.x - w / 2, q.y + dy - hgt, q.x + w / 2, q.y + dy] : [q.x - w / 2, q.y + dy - hgt, q.x + w / 2, q.y + dy];
    return {q, dy, cover: others.reduce((u, b) => u + overlap(box, b), 0) / (w * hgt)};
  });
};

const PinOne: React.FC<{s: Shot; p: Pin; clip: number; W: number; H: number}> = ({s, p, clip, W, H}) => {
  const dur = p.to - p.from, age = clip - p.from;
  const pick = React.useMemo(() => {
    const score = [0, 0];
    for (const u of [0, 0.2, 0.4, 0.6, 0.8, 1]) cands(s, p, p.from + u * dur * 0.999).forEach((c, k) => { score[k] += c.cover; });
    return score.length > 1 && score[1] < score[0] - 0.15 ? 1 : 0;
  }, [s.spec, p.player, p.text, p.from, p.to]);
  const c = cands(s, p, clip)[Math.min(pick, p.z !== undefined ? 0 : 1)];
  if (!c.q.visible) return null;
  return <PinLabel x={c.q.x} y={c.q.y} text={p.text} age={age} dur={dur} tone={p.tone} dy={c.dy} size={p.size} W={W} H={H} />;
};

export const LearnPins: React.FC<LayerProps> = ({a, c}) => {
  const items: Pin[] = a.items ?? [];
  const clip = c.shot.clip;
  return (
    <>
      {items.filter((p) => clip >= p.from && clip < p.to && c.shot.anim.players[p.player]).map((p, i) => <PinOne key={i} s={c.shot} p={p} clip={clip} W={c.W} H={c.H} />)}
    </>
  );
};
