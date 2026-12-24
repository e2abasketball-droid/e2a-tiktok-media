// E2A Learn -> Graphics Engine bridge: player pins of a Learn shot (E2AL-020, 24 Dec 2026). The old engine drew `shot.screen` items of type
// `pin` (and `ov3` items of type `pin`) as a label above the player, projected from 3D, with a short leader line (src/t3d/screen3d.tsx
// PinLabel, 16:9 branch, gold / red / white boxes). Same look here, drawn over the gev2 picture, anchored on the DRAWN body (c.shot.at =
// hips averaged over 0.36 s, so the label does not shake with each step) and projected through the same camera as the 3D render (c.shot.px).
// Copied, not imported: screen3d.tsx pulls the E2A Elite fonts, which the gev2 bundle does not carry.
// Items: {shot: <learn shot id>, player, text, tone, size, dy, from, to}; from / to = seconds of that SHOT (clip), as in the props.
// A pin is drawn only while its own shot is on screen. Opt-in: only an edit with a `learnPins` layer draws anything.
import React from 'react';
import {registerLayer} from '../edit/layers';

const NAVY = '#0B1C3D', GOLD = '#C9A24D', RED = '#E5483A', WHITE = '#FFFFFF', BODY = 'Inter, Arial, sans-serif';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const inOut = (age: number, dur: number, fin = 0.25, fout = 0.2) => Math.min(eo(age / fin), eo((dur - age) / fout));
let mctx: CanvasRenderingContext2D | null = null;
const textWidth = (text: string, font: string, ls = 0) => {
  if (!mctx) mctx = document.createElement('canvas').getContext('2d');
  if (!mctx) return text.length * 0.6 * parseFloat(font.match(/(\d+)px/)?.[1] ?? '28');
  mctx.font = font;
  return mctx.measureText(text).width + ls * text.length;
};

type Tone = 'gold' | 'red' | 'white';
type PinItem = {shot: string; player: string; text: string; tone?: Tone; size?: number; dy?: number; z?: number; from: number; to: number};

const Pin: React.FC<{x: number; y: number; text: string; age: number; dur: number; tone: Tone; dy: number; size: number; W: number; H: number}> = ({x, y, text, age, dur, tone, dy, size, W, H}) => {
  if (x < 0 || x > W || y < 0 || y > H) return null;
  const SF = {left: 60 * W / 1920, right: W - 60 * W / 1920, top: 70 * H / 1080};
  const a = inOut(age, dur);
  const bg = tone === 'red' ? RED : tone === 'white' ? 'rgba(255,255,255,0.95)' : GOLD, fg = tone === 'red' ? WHITE : NAVY;
  const ty = Math.max(SF.top + size * 1.5, y + dy);
  const half = (textWidth(text, `900 ${size}px ${BODY}`, 1.5) + 32 + 6) / 2;
  const cx = Math.min(Math.max(x, SF.left + half), SF.right - half);
  const side = Math.abs(cx - x) > half, ex = side ? (cx > x ? cx - half : cx + half) : x, ey = side ? ty - size * 0.7 : ty, grow = eo(age / 0.25);
  return (
    <>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: a * 0.9}}>
        <line x1={x} y1={y} x2={x + (ex - x) * grow} y2={y + (ey - y) * grow} stroke={bg} strokeWidth={3 * W / 1920} />
      </svg>
      <div style={{position: 'absolute', left: cx, top: ty, transform: `translate(-50%, -100%) scale(${0.85 + 0.15 * eo(age / 0.25)})`, opacity: a}}>
        <div data-qc="pin" style={{fontFamily: BODY, fontWeight: 900, fontSize: size, letterSpacing: 1.5, color: fg, background: bg, padding: `${6 * W / 1920}px ${16 * W / 1920}px`,
          borderRadius: 10 * W / 1920, whiteSpace: 'nowrap', boxShadow: '0 8px 24px rgba(0,0,0,0.45)'}}>{text}</div>
      </div>
    </>
  );
};

// eslint-disable-next-line @typescript-eslint/no-explicit-any
registerLayer('learnPins', ({a, c}) => {
  const s = c.shot, id = (s.spec as any).learnShot as string | undefined;
  if (!id) return null;
  const k = c.W / 1920;                                  // sizes of the props are px of a 1920 x 1080 frame
  const out: React.ReactNode[] = [];
  (a.items as PinItem[]).forEach((p, i) => {
    if (p.shot !== id || s.clip < p.from || s.clip > p.to || !s.anim.players[p.player]) return;
    const q = s.px(s.at(p.player, p.z ?? 2.05));
    if (!q.visible) return;
    out.push(<Pin key={i} x={q.x} y={q.y} text={p.text} age={s.clip - p.from} dur={p.to - p.from} tone={p.tone ?? 'gold'} dy={(p.dy ?? -40) * k} size={(p.size ?? 28) * k} W={c.W} H={c.H} />);
  });
  return <>{out}</>;
});
