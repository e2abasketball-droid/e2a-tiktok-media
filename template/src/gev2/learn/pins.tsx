// E2A Learn -> Graphics Engine bridge: the `pin` labels of a Learn shot (ov3 and shot.screen items {type:'pin', player, text, tone, dy, z, size, from, to}),
// same look as PinLabel of the old engine (src/t3d/screen3d.tsx: gold / white / red box, or the navy 'tag' with a coloured edge, a short leader
// down to the player). Ported, not imported: screen3d loads fonts the gev2 bundle does not ship. The anchor is the drawn body (hips averaged over
// 0.36 s, ctx.calm) lifted to head height and sent through the camera of the shot. `from` / `to` = seconds of the shot (clip).
// tools/gev2/learn/bridge.py writes one layer per shot: {type: 'learnPins', shot: i, t0, t1, args: {pins}}.
import React from 'react';
import '../../theme';
import type {LayerProps} from '../edit/layers';

const GOLD = '#C9A24D', NAVY = '#0B1C3D', WHITE = '#FFFFFF', RED = '#E5483A', INTER = 'Inter, sans-serif';
const c01 = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - (1 - c01(x)) ** 3;
type Tone = 'gold' | 'red' | 'white' | 'tag' | 'tagRed';
type Pin = {player: string; text: string; tone?: Tone; dy?: number; dx?: number; z?: number; size?: number; from: number; to: number};
let cv: CanvasRenderingContext2D | null = null;
const textW = (t: string, font: string, ls: number) => { cv ??= document.createElement('canvas').getContext('2d'); cv!.font = font; return cv!.measureText(t).width + ls * t.length; };

const Label: React.FC<{x: number; y: number; W: number; H: number; p: Pin; age: number}> = ({x, y, W, H, p, age}) => {
  const size = p.size ?? 40, dy = p.dy ?? -70, dx = p.dx ?? 0, tone = p.tone ?? 'gold', dur = p.to - p.from;
  if (x < 0 || x > W || y < 0 || y > H) return null;
  const a = Math.min(c01(age / 0.25), c01((dur - age) / 0.2));
  const tag = tone === 'tag' || tone === 'tagRed', edge = tone === 'tagRed' ? RED : GOLD;
  const bg = tag ? edge : tone === 'red' ? RED : tone === 'white' ? 'rgba(255,255,255,0.95)' : GOLD;
  const fg = tone === 'red' ? WHITE : NAVY;
  const L = 60, T = 70, ty = Math.max(T + size * 1.5, y + dy);
  const half = (textW(p.text, `900 ${size}px ${INTER}`, 1.5) + 38) / 2;
  const cx = Math.min(Math.max(x + dx, L + half), W - L - half), lead = Math.abs(y - ty), grow = eo(age / 0.25);
  const side = Math.abs(cx - x) > half, ex = side ? (cx > x ? cx - half : cx + half) : x, ey = side ? ty - size * 0.7 : ty;
  return (
    <>
      {side ? (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: a * 0.9}}>
          <line x1={x} y1={y} x2={x + (ex - x) * grow} y2={y + (ey - y) * grow} stroke={bg} strokeWidth={3} />
        </svg>
      ) : (
        <div style={{position: 'absolute', left: x - 1.5, top: Math.min(y, ty), width: 3, height: lead * grow, background: bg, opacity: a * 0.9}} />
      )}
      <div style={{position: 'absolute', left: cx, top: ty, transform: `translate(-50%, -100%) scale(${0.85 + 0.15 * eo(age / 0.25)})`, opacity: a}}>
        {tag ? (
          <div data-qc="pin" style={{fontFamily: INTER, fontWeight: 800, fontSize: size, letterSpacing: 2, color: WHITE, background: 'rgba(11,28,61,0.72)', padding: '5px 14px 5px 12px', borderLeft: `4px solid ${edge}`, borderRadius: 4, whiteSpace: 'nowrap', boxShadow: '0 6px 18px rgba(0,0,0,0.35)'}}>{p.text}</div>
        ) : (
          <div data-qc="pin" style={{fontFamily: INTER, fontWeight: 900, fontSize: size, letterSpacing: 1.5, color: fg, background: bg, padding: '6px 16px', borderRadius: 10, whiteSpace: 'nowrap', boxShadow: '0 8px 24px rgba(0,0,0,0.45)'}}>{p.text}</div>
        )}
      </div>
    </>
  );
};

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const LearnPins: React.FC<LayerProps> = ({a, c}: any) => {
  const clip: number = c.shot.clip, pins: Pin[] = a.pins ?? [];
  return (
    <>
      {pins.map((p, i) => {
        if (clip < p.from || clip >= p.to || !c.shot.anim.players[p.player]) return null;
        const q = c.shot.px(c.shot.at(p.player, p.z ?? 2.25));
        return q.visible ? <Label key={i} x={q.x} y={q.y} W={c.W} H={c.H} p={p} age={clip - p.from} /> : null;
      })}
    </>
  );
};
