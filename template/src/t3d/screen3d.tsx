// E2A 3D engine — screen-space layer: kinetic titles, result stamps, projected player labels,
// premium word-by-word subtitles, freeze/rewind treatments and the logo. Designed for 1080x1920
// inside the Reels/TikTok/Shorts safe area (top 220 px, bottom 420 px, right 150 px kept clear).
import React from 'react';
import {Img, staticFile, useVideoConfig} from 'remotion';
import {BODY, DISPLAY, GOLD, NAVY, WHITE} from '../pro/brand';
import {T} from './brandTheme';
import '../cinematic/e2aElite'; // E2A Elite fonts (Barlow) for the opt-in 'mark' pins

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const inOut = (age: number, dur: number, fin = 0.28, fout = 0.22) => Math.min(eo(age / fin), eo((dur - age) / fout));

/** big kinetic title: mask-wipe reveal per line, gold rule, gentle settle */
/** reveal 'mask' (default, unchanged): each line slides up inside a clipping mask (half glyphs for ~0.2 s).
 *  reveal 'block' (2026-11-23, 1-3-1 V2 typography fix): no clipping at all; the whole block fades + rises 18 px, so every
 *  glyph is complete on every frame. */
export const KineticTitle: React.FC<{lines: string[]; age: number; dur: number; y?: number; size?: number; gold?: number[]; accent?: string; sub?: string; reveal?: 'mask' | 'block'; hold?: number; noOut?: boolean}> = ({lines, age, dur, y = 300, size = 120, gold = [], accent, sub, reveal = 'mask', hold = 0, noOut = false}) => {
  // block mode: `hold` first lines are already on screen (continuation of the previous title, no re-entry = no ghost),
  // `noOut` = hard cut at the end (the next title takes over on the same frame)
  const out = noOut ? 1 : clamp((dur - age) / 0.22);
  const block = reveal === 'block';
  const bin = hold > 0 ? 1 : eo(age / 0.2);
  return (
    <div style={{position: 'absolute', left: 70, right: 160, top: y, opacity: block ? eo(out) * bin : eo(out), transform: block ? `translateY(${(1 - bin) * 18}px)` : undefined}}>
      {lines.map((l, i) => {
        const a = block ? 1 : eo((age - i * 0.14) / 0.32);
        const lo = block && hold > 0 && i >= hold ? eo(age / 0.2) : 1;
        return (
          <div key={i} style={{overflow: block ? 'visible' : 'hidden', height: size * 1.04, opacity: lo, transform: lo < 1 ? `translateY(${(1 - lo) * 18}px)` : undefined}}>
            <div
              data-qc="title"
              data-qc-text="1"
              style={{
                fontFamily: DISPLAY,
                fontSize: size,
                lineHeight: 1.04,
                letterSpacing: 1,
                color: gold.includes(i) ? (accent ?? GOLD) : WHITE,
                transform: block ? undefined : `translateY(${(1 - a) * 100}%) scale(${1 + 0.04 * (1 - eo(age / 0.6))})`,
                transformOrigin: 'left bottom',
                textShadow: '0 6px 30px rgba(0,0,0,0.65), 0 2px 0 rgba(0,0,0,0.35)',
              }}
            >
              {l}
            </div>
          </div>
        );
      })}
      <div style={{height: 7, width: `${(hold > 0 ? 1 : eo((age - 0.15) / 0.4)) * 180}px`, background: GOLD, marginTop: 14, borderRadius: 4}} />
      {sub && (
        <div data-qc="title-sub" data-qc-text="1" style={{fontFamily: BODY, fontWeight: 800, fontSize: 38, letterSpacing: 4, color: 'rgba(255,255,255,0.85)', marginTop: 16, opacity: eo((age - 0.25) / 0.3), textTransform: 'uppercase'}}>{sub}</div>
      )}
    </div>
  );
};

/** result stamp: navy plate with gold edge, slides up and settles */
export const Stamp: React.FC<{text: string; age: number; dur: number; y?: number; tone?: 'gold' | 'white'; badge?: string}> = ({text, age, dur, y = 360, tone = 'gold', badge}) => {
  const a = inOut(age, dur, 0.25, 0.2);
  const s = 0.9 + 0.1 * eo(age / 0.3);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: a, transform: `translateY(${(1 - eo(age / 0.3)) * 30}px) scale(${s})`}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', gap: 18, background: `rgba(${T.navyRgb},0.92)`, border: `3px solid ${GOLD}`, borderRadius: 18, padding: '14px 30px', boxShadow: '0 14px 50px rgba(0,0,0,0.55)'}}>
        {badge && <span style={{fontFamily: DISPLAY, fontSize: 70, color: NAVY, background: GOLD, borderRadius: 12, padding: '0 16px', lineHeight: 1.15}}>{badge}</span>}
        <span style={{fontFamily: DISPLAY, fontSize: 78, letterSpacing: 2, color: tone === 'gold' ? GOLD : WHITE, lineHeight: 1.1}}>{text}</span>
      </div>
    </div>
  );
};

/** text width with the real font (canvas measureText), used to keep projected labels inside the safe area */
let measureCtx: CanvasRenderingContext2D | null = null;
export const textWidth = (text: string, font: string, letterSpacing = 0) => {
  if (!measureCtx) measureCtx = document.createElement('canvas').getContext('2d');
  if (!measureCtx) return text.length * 0.6 * parseFloat(font.match(/(\d+)px/)?.[1] ?? '40');
  measureCtx.font = font;
  return measureCtx.measureText(text).width + letterSpacing * text.length;
};

/** Reels/TikTok/Shorts safe area in a 1080x1920 frame (same numbers as scripts/qc-bounds.mts): header
 *  220 px, caption 420 px, 40 px side margins, and the action-button rail (right 150 px from y 760 down) */
export const SAFE = {left: 40, right: 1080 - 40, top: 220, bottom: 1920 - 420, railX: 1080 - 150, railY0: 760};

/** label pinned to a player (projected from 3D), with a short leader line. The label box is kept inside
 *  the safe area (it slides sideways / down when the player is near an edge); the leader line keeps
 *  pointing at the player. Script, play and edit timing are untouched. */
export const PinLabel: React.FC<{x: number; y: number; text: string; age: number; dur: number; tone?: 'gold' | 'red' | 'white' | 'tag' | 'tagRed' | 'mark' | 'markCyan'; dy?: number; dx?: number; size?: number}> = ({x, y, text, age, dur, tone = 'gold', dy = -70, dx = 0, size = 40}) => {
  // 2026-12-03 (FBCV V4 edu): frame-size aware. Portrait 1080x1920 keeps the exact previous SAFE box; any other
  // frame (16:9) uses its own size, so pins on the right half of a landscape frame are no longer dropped.
  const {width: FW, height: FH} = useVideoConfig();
  const land = FW !== 1080 || FH !== 1920;
  const SF = land ? {left: 60, right: FW - 60, top: 70, railX: FW - 60, railY0: FH} : SAFE;
  // the player itself is out of shot: no label (it was never visible before either)
  if (x < 0 || x > FW || y < 0 || y > FH) return null;
  const a = inOut(age, dur, 0.25, 0.2);
  // 2026-12-14 (Iverson V3, opt-in): 'mark' / 'markCyan' = E2A Premium Player Identification: no box. A hairline leader from the
  // player, white condensed label, a short role-coloured underline (gold offence / cyan defence) drawn after the text.
  if (tone === 'mark' || tone === 'markCyan') {
    const col = tone === 'markCyan' ? '#5CC8FF' : GOLD;
    const ty2 = Math.max(SF.top + size * 1.4, y + dy);
    const tw = textWidth(text, `700 ${size}px ${BODY}`, 2) * 0.86;
    const cx2 = Math.min(Math.max(x + dx, SF.left + tw / 2), SF.right - tw / 2);
    const g = eo(age / 0.3), u = eo((age - 0.15) / 0.3);
    return (
      <>
        <svg width={FW} height={FH} style={{position: 'absolute', left: 0, top: 0, opacity: a}}>
          <line x1={x} y1={y} x2={x + (cx2 - x) * g} y2={y + (ty2 + 8 - y) * g} stroke="rgba(255,255,255,0.75)" strokeWidth={2} />
          <circle cx={x} cy={y} r={4} fill="#FFFFFF" />
        </svg>
        <div style={{position: 'absolute', left: cx2, top: ty2, transform: 'translate(-50%, -100%)', opacity: a, textAlign: 'center'}}>
          <div data-qc="pin" style={{fontFamily: '"Barlow Semi Condensed", Inter, sans-serif', fontWeight: 700, fontSize: size, letterSpacing: 2, color: WHITE, whiteSpace: 'nowrap',
            textShadow: '0 2px 10px rgba(0,0,0,0.55)', clipPath: `inset(0 ${(1 - g) * 100}% 0 0)`}}>{text}</div>
          <div style={{height: 3, width: `${u * 100}%`, background: col, margin: '2px auto 0'}} />
        </div>
      </>
    );
  }
  // 2026-12-09 (Stack PnR V2, opt-in): 'tag' / 'tagRed' = discreet broadcast tag (translucent navy, white text, thin coloured edge)
  const tag = tone === 'tag' || tone === 'tagRed';
  const edge = tone === 'tagRed' ? '#E5483A' : GOLD;
  const bg = tag ? edge : tone === 'red' ? '#E5483A' : tone === 'white' ? 'rgba(255,255,255,0.95)' : GOLD;
  const fg = tone === 'white' ? NAVY : tone === 'red' ? WHITE : NAVY;
  const ty = Math.max(SF.top + size * 1.5, y + dy);
  // full-scale box (the pop-in scale only shrinks it): text + horizontal padding 2x16 + safety 6
  const half = (textWidth(text, `900 ${size}px ${BODY}`, 1.5) + 32 + 6) / 2;
  const right = ty > SF.railY0 ? SF.railX : SF.right; // ty = bottom edge of the label box
  const cx = Math.min(Math.max(x + dx, SF.left + half), right - half);
  const lead = Math.abs(y - ty);
  // side placement (V2): the leader runs diagonally from the player to the near edge of the label
  const side = Math.abs(cx - x) > half;
  const ex = side ? (cx > x ? cx - half : cx + half) : x;
  const ey = side ? ty - size * 0.7 : ty;
  const grow = eo(age / 0.25);
  return (
    <>
      {side ? (
        <svg width={FW} height={FH} style={{position: 'absolute', left: 0, top: 0, opacity: a * 0.9}}>
          <line x1={x} y1={y} x2={x + (ex - x) * grow} y2={y + (ey - y) * grow} stroke={bg} strokeWidth={3} />
        </svg>
      ) : (
        <div style={{position: 'absolute', left: x - 1.5, top: Math.min(y, ty), width: 3, height: lead * grow, background: bg, opacity: a * 0.9}} />
      )}
      <div style={{position: 'absolute', left: cx, top: ty, transform: `translate(-50%, -100%) scale(${0.85 + 0.15 * eo(age / 0.25)})`, opacity: a}}>
        {tag ? (
          <div data-qc="pin" style={{fontFamily: BODY, fontWeight: 800, fontSize: size, letterSpacing: 2, color: WHITE, background: 'rgba(11,28,61,0.72)', padding: '5px 14px 5px 12px', borderLeft: `4px solid ${edge}`, borderRadius: 4, whiteSpace: 'nowrap', boxShadow: '0 6px 18px rgba(0,0,0,0.35)'}}>{text}</div>
        ) : (
          <div data-qc="pin" style={{fontFamily: BODY, fontWeight: 900, fontSize: size, letterSpacing: 1.5, color: fg, background: bg, padding: '6px 16px', borderRadius: 10, whiteSpace: 'nowrap', boxShadow: '0 8px 24px rgba(0,0,0,0.45)'}}>{text}</div>
        )}
      </div>
    </>
  );
};

/** freeze treatment: thin gold corner brackets and a small "PAUSE" tag, no flash */
export const FreezeFrame: React.FC<{age: number; dur: number; label?: string}> = ({age, dur, label = 'FREEZE'}) => {
  const a = inOut(age, dur, 0.15, 0.15);
  const L = 70;
  // 2026-12-03 (FBCV V4 edu): a non-portrait frame puts the brackets in its own corners; portrait unchanged
  const {width: FW, height: FH} = useVideoConfig();
  const land = FW !== 1080 || FH !== 1920;
  const TOP = land ? 50 : 240, BOT = land ? 50 : 440;
  const corner = (s: React.CSSProperties) => <div style={{position: 'absolute', width: L, height: L, borderColor: GOLD, borderStyle: 'solid', borderWidth: 0, opacity: a, ...s}} />;
  return (
    <>
      {corner({left: 40, top: TOP, borderLeftWidth: 5, borderTopWidth: 5})}
      {corner({right: 40, top: TOP, borderRightWidth: 5, borderTopWidth: 5})}
      {corner({left: 40, bottom: BOT, borderLeftWidth: 5, borderBottomWidth: 5})}
      {corner({right: 40, bottom: BOT, borderRightWidth: 5, borderBottomWidth: 5})}
      {/* label '' (2026-11-24 V3 opt-in): corners only, no tag */}
      {label ? <div data-qc="freeze" style={{position: 'absolute', right: 60, top: TOP + 18, fontFamily: BODY, fontWeight: 900, fontSize: 26, letterSpacing: 5, color: NAVY, background: GOLD, padding: '4px 12px', borderRadius: 6, opacity: a}}>❚❚ {label}</div> : null}
    </>
  );
};

// label (2026-12-03 FBCV V2 opt-in): replaces 'REWIND' (e.g. 'REPETICIÓN'); default unchanged
export const RewindTag: React.FC<{age: number; dur: number; label?: string}> = ({age, dur, label}) => {
  const a = inOut(age, dur, 0.08, 0.12);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: `rgba(${T.navyRgb},0.18)`, opacity: a}} />
      <div data-qc="rewind" data-qc-text="1" style={{position: 'absolute', left: 60, top: 258, fontFamily: BODY, fontWeight: 900, fontSize: 30, letterSpacing: 5, color: WHITE, opacity: a}}>◀◀ {label ?? 'REWIND'}</div>
      {Array.from({length: 5}, (_, i) => (
        <div key={i} style={{position: 'absolute', left: 0, right: 0, top: ((age * 2400 + i * 380) % 1920) | 0, height: 2, background: 'rgba(255,255,255,0.18)', opacity: a}} />
      ))}
    </>
  );
};

export const Logo: React.FC<{age: number; big?: boolean; y?: number; width?: number}> = ({age, big, y, width}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: y ?? (big ? 1010 : 1640), display: 'flex', justifyContent: 'center', opacity: eo(age / 0.4)}}>
    <Img data-qc="logo" src={staticFile(T.logo)} style={{width: width ?? (big ? 380 : 170), opacity: 0.95}} />
  </div>
);

type W = {text: string; start: number; end: number};
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');

/** premium subtitles: max two short lines, words appear exactly when spoken, key words in gold */
/** E2A MINIMAL WHITE SUBTITLE STANDARD (owner rule 2026-12-11, BSTS V3 brief sec. 57-62) = the DEFAULT from now on:
 *  white text only (no gold key words, no plate/box, no word-by-word reveal), sentence case, Inter semibold, a minimal soft
 *  shadow only for legibility, the whole phrase appears/disappears with a short fade. `look: 'legacy'` (ep.subtitleStyle)
 *  restores the previous look (gold key words, uppercase 900, per-word reveal, optional plate) to re-render old episodes. */
export const PremiumSubtitles: React.FC<{words: W[]; t: number; keys: string[]; y?: number; size?: number; hideRanges?: [number, number][]; sizes?: number[]; block?: boolean; sentence?: boolean; commas?: boolean; plate?: boolean; look?: 'white' | 'legacy'}> = ({words, t, keys, y = 1290, size = 56, hideRanges = [], sizes, block = false, sentence = false, commas = false, plate = false, look = 'white'}) => {
  const groups = React.useMemo(() => {
    // explicit burst sizes (2026-11-15, Ghost Screen brief: 3-7 words per burst) when the episode gives them
    if (sizes && sizes.reduce((a, b) => a + b, 0) === words.length) {
      let k = 0;
      return sizes.map((n) => words.slice(k, (k += n)));
    }
    const out: W[][] = [];
    let cur: W[] = [];
    const len = (c: W[]) => c.reduce((n, w) => n + w.text.length + 1, 0);
    words.forEach((w, i) => {
      if (cur.length && len(cur) + w.text.length > 26) {
        out.push(cur);
        cur = [];
      }
      cur.push(w);
      const next = words[i + 1];
      if (/[.?!:]$/.test(w.text) || (next && next.start - w.end > 0.4) || cur.length >= 5) {
        out.push(cur);
        cur = [];
      }
    });
    if (cur.length) out.push(cur);
    return out;
  }, [words, sizes]);
  if (hideRanges.some(([a, b]) => t >= a && t < b)) return null;
  const kset = keys.map((k) => k.split(/\s+/).map(norm));
  const g = groups.find((c, i) => t >= c[0].start - 0.03 && t < Math.min(c[c.length - 1].end + 0.35, groups[i + 1]?.[0].start ?? 1e9));
  if (!g) return null;
  // key words (single or two-word keys like "stagger screen")
  const isKey = (i: number) =>
    kset.some((k) => {
      for (let s = 0; s < k.length; s++) {
        const st = i - s;
        if (st < 0 || st + k.length > g.length) continue;
        if (k.every((kw, j) => norm(g[st + j].text) === kw)) return true;
      }
      return false;
    });
  const end = g[g.length - 1].end + 0.35;
  const outA = clamp((end - t) / 0.18);
  if (look !== 'legacy') {
    const inA = eo((t - g[0].start + 0.03) / 0.1);
    return (
      <div style={{position: 'absolute', left: 80, right: 80, top: y, display: 'flex', justifyContent: 'center', opacity: Math.min(outA, inA)}}>
        <div data-qc="subtitle" style={{fontFamily: BODY, fontWeight: 600, fontSize: size, lineHeight: 1.22, letterSpacing: 0.2, color: '#FAFAF7',
          textAlign: 'center', maxWidth: 860, textShadow: '0 1px 2px rgba(0,0,0,0.55), 0 2px 10px rgba(0,0,0,0.35)'}}>
          {g.map((w) => (commas ? w.text : w.text.replace(/[,;]$/, ''))).join(' ')}
        </div>
      </div>
    );
  }
  return (
    // 2026-11-24 (NBA vs EuroLeague V3, opt-in `sentence`): sentence case, centred on the frame, slightly lighter weight
    <div style={{position: 'absolute', left: sentence ? 70 : 90, right: sentence ? 70 : 170, top: y, display: 'flex', justifyContent: 'center', opacity: outA}}>
    {/* 2026-12-07 (2-3 Zone V2, opt-in `subtitlePlate`): soft navy plate behind the sense unit, so court lines never touch the text */}
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `4px ${size * 0.26}px`, ...(plate ? {background: `rgba(${T.navyRgb},0.62)`, padding: '8px 22px 10px', borderRadius: 16} : {})}}>
      {g.map((w, i) => {
        // block mode (Ghost V2 brief: no word-by-word reveal): the whole sense unit appears at once
        const t0 = block ? g[0].start : w.start;
        const on = t >= t0 - 0.03;
        const a = eo((t - t0 + 0.03) / 0.12);
        const k = isKey(i);
        return (
          <span
            key={i}
            data-qc="subtitle"
            style={{
              fontFamily: BODY,
              fontWeight: sentence ? 800 : 900,
              fontSize: size,
              lineHeight: 1.2,
              letterSpacing: sentence ? 0 : 0.5,
              textTransform: sentence ? 'none' : 'uppercase',
              color: k ? GOLD : WHITE,
              opacity: on ? 0.35 + 0.65 * a : 0.0,
              transform: `translateY(${(1 - a) * 10}px)`,
              textShadow: '0 3px 0 rgba(0,0,0,0.6), 0 6px 22px rgba(0,0,0,0.75)',
            }}
          >
            {/* opt-in `subtitleCommas` (IQ01 V2): keep list commas, e.g. "A, B, or C?" */}
            {commas ? w.text : w.text.replace(/[,;]$/, '')}
          </span>
        );
      })}
    </div>
    </div>
  );
};

/** numbered step (2026-11-17, character episodes): gold disc with the navy number + navy plate with gold words,
 *  top-left inside the safe area. data-qc="stamp" so the bounds QC measures it. */
export const StepBadge: React.FC<{n: number; text: string; age: number; dur: number; y?: number}> = ({n, text, age, dur, y = 262}) => {
  const a = inOut(age, dur, 0.25, 0.2);
  const pop = eo(age / 0.35);
  return (
    <div style={{position: 'absolute', left: 60, top: y, display: 'flex', alignItems: 'center', gap: 0, opacity: a, transform: `translateX(${(1 - pop) * -14}px)`}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', boxShadow: '0 14px 44px rgba(0,0,0,0.5)', borderRadius: 60}}>
        <div style={{width: 112, height: 112, borderRadius: 56, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontSize: 78, color: NAVY, transform: `scale(${0.6 + 0.4 * eo(age / 0.25)})`, zIndex: 1}}>{n}</div>
        <div style={{marginLeft: -26, paddingLeft: 44, paddingRight: 30, height: 86, display: 'flex', alignItems: 'center', background: `rgba(${T.navyRgb},0.94)`, border: `3px solid ${GOLD}`, borderLeft: 'none', borderRadius: '0 18px 18px 0', fontFamily: DISPLAY, fontSize: 60, letterSpacing: 2, color: GOLD, clipPath: `inset(0 ${(1 - eo((age - 0.1) / 0.35)) * 100}% 0 0)`}}>{text}</div>
      </div>
    </div>
  );
};

/** offers counter: open-hand icon + k/total; the number pops when it changes (`steps` = local times of +1) */
export const OfferCounter: React.FC<{steps: number[]; total: number; age: number; dur: number; y?: number; base?: number}> = ({steps, total, age, dur, y = 392, base = 0}) => {
  const a = inOut(age, dur, 0.25, 0.2);
  const n = steps.filter((s) => age >= s).length;
  const k = base + n;
  const last = n > 0 ? age - steps[n - 1] : 9;
  const pop = last < 0.35 ? 1 + 0.28 * Math.sin((Math.PI * last) / 0.35) : 1;
  const full = k >= total;
  return (
    <div style={{position: 'absolute', left: 60, top: y, opacity: a}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', gap: 16, background: full ? GOLD : `rgba(${T.navyRgb},0.94)`, border: `3px solid ${GOLD}`, borderRadius: 18, padding: '8px 26px 8px 18px', boxShadow: '0 12px 40px rgba(0,0,0,0.5)'}}>
        <svg width="58" height="58" viewBox="0 0 24 24">
          <path d="M7 11V5.5a1.5 1.5 0 0 1 3 0V10m0-5.5V4a1.5 1.5 0 0 1 3 0v6m0-5a1.5 1.5 0 0 1 3 0v6m0-3.5a1.5 1.5 0 0 1 3 0V15a7 7 0 0 1-7 7h-1.2a6 6 0 0 1-4.8-2.4l-3.2-4.3a1.6 1.6 0 0 1 2.5-2L7 15" fill="none" stroke={full ? NAVY : GOLD} strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
        <span style={{fontFamily: DISPLAY, fontSize: 66, color: full ? NAVY : WHITE, display: 'inline-block', transform: `scale(${pop})`, lineHeight: 1.1}}>
          {k}<span style={{color: full ? NAVY : GOLD}}>/{total}</span>
        </span>
      </div>
    </div>
  );
};

/** Eurostep step counter (2026-11-18), driven by PLAY time so it follows the real contacts (slow motion, rewinds):
 *  GATHER chip lights at the gather; circle k fills (gold, with its number) on the frame its step lands; the label
 *  of the last counted step ("1 · LEFT") slides in beside. Hollow vs filled, so colour is not the only signal. */
export const StepCounter: React.FC<{pt: number; gather: number; lands: number[]; labels: string[]; age: number; dur: number; y?: number; gatherLabel?: boolean}> = ({pt, gather, lands, labels, age, dur, y = 330, gatherLabel = true}) => {
  const a = inOut(age, dur, 0.25, 0.2);
  const g = pt >= gather - 1 / 60;
  const k = lands.filter((l) => pt >= l - 1 / 60).length;
  const since = k > 0 ? pt - lands[k - 1] : g ? pt - gather : -1;
  const pop = since >= 0 && since < 0.25 ? 1 + 0.3 * Math.sin((Math.PI * since) / 0.25) : 1;
  const label = k > 0 ? labels[k - 1] : g && gatherLabel ? 'GATHER' : '';
  return (
    <div style={{position: 'absolute', left: 60, top: y, opacity: a, display: 'flex', alignItems: 'center', gap: 18}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', gap: 14, background: `rgba(${T.navyRgb},0.94)`, border: `3px solid ${GOLD}`, borderRadius: 18, padding: '10px 18px', boxShadow: '0 12px 40px rgba(0,0,0,0.5)'}}>
        <span style={{fontFamily: DISPLAY, fontSize: 40, letterSpacing: 2, color: g ? GOLD : 'rgba(255,255,255,0.45)', marginRight: 4}}>GATHER</span>
        {lands.map((_, i) => {
          const on = i < k;
          const s = on && i === k - 1 ? pop : 1;
          return (
            <div key={i} style={{width: 58, height: 58, borderRadius: 29, border: `4px solid ${on ? GOLD : 'rgba(255,255,255,0.7)'}`, background: on ? GOLD : 'transparent', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: DISPLAY, fontSize: 40, color: on ? NAVY : 'rgba(255,255,255,0.0)', transform: `scale(${s})`}}>
              {i + 1}
            </div>
          );
        })}
        <span style={{fontFamily: DISPLAY, fontSize: 40, color: WHITE, marginLeft: 4}}>
          {k}
          <span style={{color: GOLD}}>/{lands.length}</span>
        </span>
      </div>
      {label && (
        <div data-qc="stamp" key={label} style={{fontFamily: DISPLAY, fontSize: 64, letterSpacing: 2, color: k > 0 ? GOLD : WHITE, textShadow: '0 4px 18px rgba(0,0,0,0.75)', transform: `scale(${pop})`, transformOrigin: 'left center'}}>
          {label}
        </div>
      )}
    </div>
  );
};

/** FocusVignette (2026-11-19, Spain PnR 2.0 "the defender who decides"): the frame dims around ONE player (projected
 *  from 3D every frame), so the eye goes straight to him. Pure function of the projected point and age. */
export const FocusVignette: React.FC<{x: number; y: number; age: number; dur: number; r?: number; strength?: number}> = ({x, y, age, dur, r = 260, strength = 0.5}) => {
  const a = inOut(age, dur, 0.25, 0.25);
  if (a <= 0.001) return null;
  const rr = r * (1.25 - 0.25 * eo(age / 0.4));
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        opacity: a,
        background: `radial-gradient(circle ${Math.round(rr * 2.4)}px at ${x.toFixed(1)}px ${y.toFixed(1)}px, rgba(5,10,21,0) 0%, rgba(5,10,21,0) ${Math.round((100 * rr) / (rr * 2.4))}%, rgba(5,10,21,${strength}) 100%)`,
      }}
    />
  );
};

/** TacticalHUD chip (2026-11-19): small top-left read tag ("A" + "HE STAYS"), wipe in, hold, clean exit. */
export const TacticalHUD: React.FC<{tag: string; text: string; age: number; dur: number; y?: number}> = ({tag, text, age, dur, y = 262}) => {
  const a = inOut(age, dur, 0.2, 0.2);
  return (
    <div style={{position: 'absolute', left: 60, top: y, opacity: a, transform: `translateX(${(1 - eo(age / 0.3)) * -16}px)`}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', boxShadow: '0 10px 30px rgba(0,0,0,0.45)', borderRadius: 10, overflow: 'hidden'}}>
        <span style={{fontFamily: DISPLAY, fontSize: 44, lineHeight: 1.2, color: NAVY, background: GOLD, padding: '0 16px'}}>{tag}</span>
        <span style={{fontFamily: BODY, fontWeight: 900, fontSize: 30, letterSpacing: 3, color: WHITE, background: `rgba(${T.navyRgb},0.92)`, padding: '12px 18px', clipPath: `inset(0 ${(1 - eo((age - 0.08) / 0.3)) * 100}% 0 0)`}}>{text}</span>
      </div>
    </div>
  );
};

/** scene-layer camera FX (2026-11-19): punch-in zoom on an impact, whip blur on a cut. Returns a CSS style for the 3D
 *  layer from the live items (pure function of their ages). */
export const sceneFx = (items: {type: string; age: number; dur: number; amount?: number; dir?: number}[]) => {
  let scale = 1;
  let blur = 0;
  let tx = 0;
  for (const s of items) {
    if (s.type === 'punch') {
      const k = s.amount ?? 0.045;
      const up = eo(s.age / 0.09);
      const down = 1 - eo((s.age - 0.09) / Math.max(0.1, s.dur - 0.09));
      scale *= 1 + k * Math.min(up, s.age < 0.09 ? 1 : down);
    }
    if (s.type === 'whip') {
      const u = clamp(s.age / Math.max(0.05, s.dur));
      const env = Math.sin(Math.PI * u);
      blur = Math.max(blur, (s.amount ?? 14) * env);
      tx += (s.dir ?? 1) * 60 * env * (u < 0.5 ? 1 : -1) * (1 - u);
    }
  }
  return {scale, blur, tx};
};
