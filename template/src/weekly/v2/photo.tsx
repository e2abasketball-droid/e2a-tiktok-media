// E2A Weekly V2 — photo layer. Photography is the protagonist; every slot is an ID from the episode's asset manifest.
// A slot without an approved file renders a clearly labelled PLACEHOLDER (never a random image, owner brief V002 §9).
// Swapping a photo = drop public/weekly/<ep>/photos/<ID>.jpg and set assets.photos[ID].src in episode.src.json.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {C, DISPLAY, BODY, W, H, clamp01, prog, easeInOut} from '../kit';

export type Slot = {src?: string; status?: string; desc?: string; label?: string; credit?: string; file?: boolean;
  focus?: number[]};

export type PhotoSpec = {slot: string; focus?: number[]; move?: 'left' | 'right' | 'up' | 'down' | 'none' | 'push';
  dim?: number; grade?: string; split?: string; reveal?: 'none' | 'mask' | 'iris' | 'bars'};

/** Placeholder: dark slate, dashed frame, ID + description. Unmistakable in review, never mistaken for a real image. */
export const Placeholder: React.FC<{id: string; slot?: Slot; t: number; accent: string}> = ({id, slot, t, accent}) => {
  const sweep = (t * 160) % (W + 600) - 300;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden',
      background: `linear-gradient(160deg, ${accent}2E 0%, #141E2F 45%, #0C1320 100%)`}}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: 0.14}}>
        {Array.from({length: 40}).map((_, i) => (
          <line key={i} x1={i * 60 - 600} y1={0} x2={i * 60 + 400} y2={H} stroke="#8FA3C0" strokeWidth={2} />
        ))}
      </svg>
      <div style={{position: 'absolute', left: sweep, top: 0, width: 220, height: H, opacity: 0.05,
        background: 'linear-gradient(90deg, transparent, #fff, transparent)'}} />
      {/* faint watermark ID: identifies the slot without competing with the graphics */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center', fontFamily: DISPLAY, fontSize: 420,
        color: 'rgba(255,255,255,0.06)', lineHeight: 1}}>{id}</div>
      <div style={{position: 'absolute', left: 40, right: 40, top: 300, bottom: 620, border: `3px dashed ${accent}55`, borderRadius: 16}} />
      <div style={{position: 'absolute', left: 70, right: 70, top: 1228, display: 'flex', alignItems: 'center', gap: 14}}>
        <div style={{padding: '4px 10px', background: accent, color: C.navy, fontFamily: BODY, fontWeight: 800, fontSize: 20, letterSpacing: 2}}>
          {id} · PHOTO PLACEHOLDER</div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 20, color: 'rgba(255,255,255,0.6)', whiteSpace: 'nowrap', overflow: 'hidden',
          textOverflow: 'ellipsis'}}>{slot?.label ?? 'pending owner photo'}</div>
      </div>
    </div>
  );
};

/** Full-bleed photo with controlled motion: lateral drift ≤ 36 px, or one motivated push (1.00 → 1.05, max 1–2 per video). */
export const PhotoLayer: React.FC<{spec: PhotoSpec; slots: Record<string, Slot>; t: number; len: number; accent: string}> =
  ({spec, slots, t, len, accent}) => {
  const slot = slots[spec.slot];
  const p = easeInOut(clamp01(t / Math.max(0.6, len)));
  const d = 36;
  const mv = spec.move ?? 'left';
  const dx = mv === 'left' ? -d * p + d / 2 : mv === 'right' ? d * p - d / 2 : 0;
  const dy = mv === 'up' ? -d * p + d / 2 : mv === 'down' ? d * p - d / 2 : 0;
  const sc = mv === 'push' ? 1 + 0.05 * p : 1;
  const dim = spec.dim ?? 0.35;
  const focus = spec.focus ?? slot?.focus ?? [0.5, 0.4];
  if (!slot?.src) return <Placeholder id={spec.slot} slot={slot} t={t} accent={accent} />;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
      <Img src={staticFile(slot.src)} style={{position: 'absolute', left: -40, top: -40, width: W + 80, height: H + 80, objectFit: 'cover',
        objectPosition: `${focus[0] * 100}% ${focus[1] * 100}%`, transform: `translate(${dx}px, ${dy}px) scale(${sc})`,
        filter: spec.grade ?? 'contrast(1.06) saturate(1.04)'}} />
      {/* light grade only where text sits (top band + bottom caption band); the subject keeps its light */}
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(6,18,42,${dim}) 0%, rgba(6,18,42,${dim * 0.25}) 30%,
        rgba(6,18,42,0) 48%, rgba(6,18,42,${dim * 0.5}) 66%, rgba(6,18,42,${Math.min(0.9, dim + 0.4)}) 100%)`}} />
    </div>
  );
};

/** Small honest status tag on any photo that is not cleared for a master (file photo, rights pending). */
export const PhotoTag: React.FC<{slot?: Slot; t: number}> = ({slot, t}) => {
  if (!slot?.src) return null;
  const txt = slot.status === 'APPROVED' || slot.status === 'REUSABLE' ? slot.credit
    : [slot.credit, slot.status === 'USER_PROVIDED_PENDING_RIGHTS' ? 'RIGHTS PENDING' : slot.status].filter(Boolean).join(' · ');
  if (!txt) return null;
  return (
    <div style={{position: 'absolute', right: 70, top: 214, fontFamily: BODY, fontWeight: 600, fontSize: 18, letterSpacing: 1,
      color: 'rgba(255,255,255,0.66)', textShadow: '0 1px 4px rgba(0,0,0,0.9)', opacity: prog(t, 0.1, 0.4), textAlign: 'right'}}>{txt}</div>
  );
};

/** Mosaic of photo slots (identity sting / recap): panels slide in with a stagger; each panel is a mini photo or placeholder ID. */
export const Mosaic: React.FC<{ids: string[]; slots: Record<string, Slot>; t: number; accent: string; stagger?: number; cols?: number}> =
  ({ids, slots, t, accent, stagger = 0.06, cols = 2}) => {
  const rows = Math.ceil(ids.length / cols);
  const gw = W / cols, gh = H / rows;
  return (
    <>
      {ids.map((id, i) => {
        const p = prog(t, i * stagger, i * stagger + 0.28);
        const s = slots[id];
        const c = i % cols, r = Math.floor(i / cols);
        const fromX = c === 0 ? -1 : 1;
        return (
          <div key={id + i} style={{position: 'absolute', left: c * gw, top: r * gh, width: gw, height: gh, overflow: 'hidden',
            transform: `translateX(${(1 - p) * fromX * gw}px)`, borderRight: c < cols - 1 ? `3px solid ${C.navyDeep}` : undefined,
            borderBottom: r < rows - 1 ? `3px solid ${C.navyDeep}` : undefined}}>
            {s?.src ? (
              <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover',
                objectPosition: `${(s.focus ?? [0.5, 0.3])[0] * 100}% ${(s.focus ?? [0.5, 0.3])[1] * 100}%`}} />
            ) : (
              <div style={{width: '100%', height: '100%', background: '#141E2F', display: 'flex', alignItems: 'center', justifyContent: 'center',
                flexDirection: 'column', border: `3px dashed ${accent}66`, boxSizing: 'border-box'}}>
                <div style={{fontFamily: DISPLAY, fontSize: 72, color: 'rgba(255,255,255,0.7)'}}>{id}</div>
                <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 18, letterSpacing: 3, color: accent}}>PLACEHOLDER</div>
              </div>
            )}
          </div>
        );
      })}
    </>
  );
};
