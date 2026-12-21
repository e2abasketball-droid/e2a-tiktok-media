// E2A Innovation Lab S2 / studio5 (team F, 2026-12-21): ClubFormatReel = WHITE-LABEL twin of the Lab FormatReel
// (template/src/lab/formats/FormatReel.tsx). Same props (tools/lab/formats/build_format.py via tools/lab/pipeline/run.py), plus a
// `skin` (club palette + bundled fonts) and a `club` block (name lower third, crest, disclaimer) written by
// tools/lab/studio/whitelabel_format.py. Nothing here reads the E2A palette (MG / brandkit E2A) or the E2A logo: every colour comes
// from props.skin, so a white-labelled reel cannot leak navy/gold (checked by tools/tests/test_lab_studio5.py, static + pixels).
// FormatReel itself is untouched (fork, not an edit): its layout geometry (layoutOf, plateTime, compare timeline) is imported.
// The disclaimer badge ("DEMO CON MARCA FICTICIA") is drawn on EVERY frame, including the text-free `clean` twin.
import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Freeze, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Board} from '../Board';
import type {BrandConfig} from '../brandkit';
import {loadBrandFonts} from '../brandv2/fonts';
import {sample} from '../../tactical/play.ts';
import type {Play} from '../../tactical/play.ts';
import {BOARD_TOP, W, layoutOf, plateTime} from '../formats/FormatReel';
import type {CaptionSpec, CardsSpec, Clip, FormatReelProps, OverlaySpec, PlateSpec, TitleSpec} from '../formats/FormatReel';
import {compareTimeline} from '../mg2/compare';

loadBrandFonts();

export type ClubSkin = {
  bg: string; bgDeep: string; displayK: number; panel: string; accent: string; accentDeep: string; onAccent: string; ink: string; muted: string;
  onWhite: string; error: string; display: string; displayW: number; body: string; bodyW: number; upper: boolean;
  board: Pick<BrandConfig, 'primary' | 'secondary' | 'ink' | 'defence' | 'error' | 'body'>;
};
export type ClubBlock = {
  client_id: string; name: string; short: string; crest: string | null; disclaimer: string;
  lowerThird: {kicker: string; title: string; start: number; end: number};
};
export type ClubFormatReelProps = FormatReelProps & {skin: ClubSkin; club: ClubBlock};

const SHADOW = '0 1px 2px rgba(0,0,0,.55), 0 2px 10px rgba(0,0,0,.35)';
const PXM = 72;
const Skin = createContext<ClubSkin | null>(null);
const useSkin = () => useContext(Skin)!;
const inWin = (w: {start: number; end: number}, t: number) => t >= w.start && t < w.end;
const fade = (w: {start: number; end: number}, t: number, k = 0.2) => Math.max(0, Math.min(1, (t - w.start) / k, (w.end - t) / k));
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const ease = (x: number) => 1 - (1 - clamp01(x)) ** 3;
const prog = (t: number, a: number, b: number) => ease((t - a) / Math.max(1e-6, b - a));
type Tone = 'gold' | 'white' | 'red';
const toneCol = (S: ClubSkin, tone: Tone) => (tone === 'gold' ? S.accent : tone === 'red' ? S.error : '#FFFFFF');
const toneInk = (S: ClubSkin, tone: Tone) => (tone === 'gold' ? S.onAccent : tone === 'red' ? '#FFFFFF' : S.onWhite);

// ------------------------------------------------------------------------------------------------ overlays (court space)
const Pill: React.FC<{x: number; y: number; text: string; tone: Tone; size?: number; lp?: [number, number]; hb?: number}> = ({x, y: y0, text, tone, size = 34, lp, hb = 1e9}) => {
  const S = useSkin();
  const w = text.length * size * 0.66 + 28;
  const cx = Math.max(w / 2 + 6, Math.min(W - w / 2 - 6, x + (lp?.[0] ?? 0)));
  const y = Math.max(0.95 * size + 6, Math.min(hb - 0.4 * size - 6, y0 + (lp?.[1] ?? 0)));
  return (
    <g>
      <rect x={cx - w / 2} y={y - size * 0.95} width={w} height={size * 1.35} rx={8} fill={toneCol(S, tone)} stroke={S.bgDeep} strokeOpacity={0.5} strokeWidth={3} />
      <text x={cx} y={y} textAnchor="middle" fontFamily={S.body} fontWeight={900} fontSize={size} letterSpacing={2} fill={toneInk(S, tone)}>{text}</text>
    </g>
  );
};

const OverlayG: React.FC<{o: OverlaySpec; t: number; f: ReturnType<typeof sample>; px: (x: number, y: number) => [number, number]; s: number; hb: number; clean: boolean}> = ({o, t, f, px, s, hb, clean}) => {
  const S = useSkin();
  const LP = {lp: o.lp, hb};
  const P = (id?: string | null) => (id && f.players[id] ? px(f.players[id].pos[0], f.players[id].pos[1]) : null);
  const op = fade(o, t);
  const tone = (o.tone ?? 'gold') as Tone;
  const col = toneCol(S, tone);
  if (o.k === 'ring') {
    const p = P(o.who);
    if (!p) return null;
    const pulse = 1 + 0.06 * Math.sin((t - o.start) * 7);
    return (
      <g opacity={op}>
        <circle cx={p[0]} cy={p[1]} r={0.78 * s * pulse} fill="none" stroke={S.bgDeep} strokeOpacity={0.55} strokeWidth={14} />
        <circle cx={p[0]} cy={p[1]} r={0.78 * s * pulse} fill={col} fillOpacity={0.16} stroke={col} strokeWidth={8} />
        {o.label && !clean ? <Pill x={p[0]} y={p[1] - 1.05 * s} text={o.label} tone={tone} {...LP} /> : null}
      </g>
    );
  }
  if (o.k === 'lane') {
    const a = P(o.from), b = typeof o.to === 'string' ? P(o.to) : null;
    if (!a || !b) return null;
    const open = o.status === 'open';
    const c = open ? S.accent : '#FFFFFF';
    const ang = Math.atan2(b[1] - a[1], b[0] - a[0]);
    const k = Math.min(1, (t - o.start) / 0.45);
    const e: [number, number] = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
    const hw = 0.55 * s, nx = -Math.sin(ang) * hw, ny = Math.cos(ang) * hw;
    const poly = `${a[0] + nx},${a[1] + ny} ${e[0] + nx},${e[1] + ny} ${e[0] - nx},${e[1] - ny} ${a[0] - nx},${a[1] - ny}`;
    const bl = P(o.by);
    const mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    return (
      <g opacity={op}>
        <polygon points={poly} fill={c} fillOpacity={0.22} stroke={c} strokeWidth={5} strokeDasharray="18 12" />
        <line x1={a[0]} y1={a[1]} x2={e[0]} y2={e[1]} stroke={c} strokeWidth={7} strokeLinecap="round" />
        {k >= 1 ? <polygon points={`${b[0]},${b[1]} ${b[0] - 30 * Math.cos(ang - 0.45)},${b[1] - 30 * Math.sin(ang - 0.45)} ${b[0] - 30 * Math.cos(ang + 0.45)},${b[1] - 30 * Math.sin(ang + 0.45)}`} fill={c} /> : null}
        {!open && bl && k >= 1 ? (
          <g transform={`translate(${bl[0]} ${bl[1]})`}>
            <circle r={0.62 * s} fill="none" stroke="#FFFFFF" strokeWidth={6} />
            <path d="M-16,-16 L16,16 M16,-16 L-16,16" stroke="#FFFFFF" strokeWidth={8} strokeLinecap="round" transform={`translate(0 ${-1.15 * s})`} />
          </g>
        ) : null}
        {k >= 1 && !clean ? <Pill x={mid[0]} y={mid[1] - 0.7 * s} text={open ? 'LANE OPEN' : 'LANE CLOSED'} tone={open ? 'gold' : 'white'} size={30} {...LP} /> : null}
      </g>
    );
  }
  if (o.k === 'tape') {
    const a = P(o.a), b = P(o.b);
    if (!a || !b) return null;
    const m = Math.hypot(b[0] - a[0], b[1] - a[1]) / s;
    const mid: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    return (
      <g opacity={op}>
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={S.bgDeep} strokeOpacity={0.5} strokeWidth={11} />
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={col} strokeWidth={5} strokeDasharray="10 8" />
        {clean ? null : <Pill x={mid[0]} y={mid[1] - 0.45 * s} text={`${o.label ? o.label + ' ' : ''}${m.toFixed(1)} M`} tone={tone} size={28} {...LP} />}
      </g>
    );
  }
  if (o.k === 'arrow') {
    const a = P(o.who);
    if (!a || !Array.isArray(o.to)) return null;
    const tgt = px(o.to[0], o.to[1]);
    const L = Math.hypot(tgt[0] - a[0], tgt[1] - a[1]);
    const ang = Math.atan2(tgt[1] - a[1], tgt[0] - a[0]);
    const k = Math.min(1, (t - o.start) / 0.45);
    const len = Math.max(0, L - 1.0 * s) * k;
    const e: [number, number] = [a[0] + Math.cos(ang) * len, a[1] + Math.sin(ang) * len];
    return (
      <g opacity={op}>
        <line x1={a[0]} y1={a[1]} x2={e[0]} y2={e[1]} stroke={col} strokeWidth={10} strokeLinecap="round" />
        <polygon points={`${e[0] + 26 * Math.cos(ang)},${e[1] + 26 * Math.sin(ang)} ${e[0] - 18 * Math.cos(ang - 1.1)},${e[1] - 18 * Math.sin(ang - 1.1)} ${e[0] - 18 * Math.cos(ang + 1.1)},${e[1] - 18 * Math.sin(ang + 1.1)}`} fill={col} />
        {o.label && !clean ? <Pill x={(a[0] + e[0]) / 2 + 0.9 * s} y={(a[1] + e[1]) / 2} text={o.label} tone={tone} size={30} {...LP} /> : null}
      </g>
    );
  }
  return null;
};

const activePlate = (plates: PlateSpec[], t: number) => plates.find((p) => inWin(p, t)) ?? (t >= (plates[plates.length - 1]?.end ?? 0) ? plates[plates.length - 1] : plates[0]);

const ClubCourtClip: React.FC<{clip: Clip; plays: Record<string, Play>; ymax: number; scale: number; t?: number; clean?: boolean}> = ({clip, plays, ymax, scale, t: tIn, clean = false}) => {
  const S = useSkin();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = tIn ?? f / fps;
  const pl = activePlate(clip.plates, t);
  if (!pl) return null;
  const play = plays[pl.play];
  const pt = Math.max(0, Math.min(play.duration, plateTime(pl, t)));
  const ovs = clip.overlays.filter((o) => inWin(o, t));
  const h = ymax * PXM;
  const brand = {client_id: 'club', is_demo: true, name: '', short: '', display: S.display, language: 'en', producer_credit: false, ...S.board} as BrandConfig;
  return (
    <AbsoluteFill style={{background: S.bgDeep}}>
      <div style={{position: 'absolute', top: BOARD_TOP, left: (W - W * scale) / 2, width: W, height: h, overflow: 'hidden', transform: `scale(${scale})`, transformOrigin: 'top left',
        borderTop: `4px solid ${S.accentDeep}`, borderBottom: `4px solid ${S.accentDeep}`}}>
        <Board play={play} t={pt} size={W} brand={brand} dim={pl.dim ?? 0} dimExcept={pl.focus}
          over={({px, s, f: fr}) => <g>{ovs.map((o, i) => <OverlayG key={i} o={o} t={t} f={fr} px={px} s={s} hb={h} clean={clean} />)}</g>} />
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ text layers (club type)
/** one-line fit for the club display font (k = glyph width / size, written by whitelabel_format.py DISPLAY_K) */
const fitSize = (text: string, width: number, max: number, k: number, min = 40) => Math.max(min, Math.min(max, Math.floor(width / (k * Math.max(4, text.length)))));

/** one line up to 96 px; long titles go to 2 lines at <= 58 px so kicker + title stay above the board (top 400) */
const titleSize = (text: string, width: number, k: number) => {
  const one = fitSize(text, width, 96, k);
  return one >= 56 ? one : Math.max(40, Math.min(58, Math.floor((2 * width) / (1.15 * k * Math.max(4, text.length)))));
};

const Title: React.FC<{s: TitleSpec; t: number; width?: number}> = ({s, t, width = 870}) => {
  const S = useSkin();
  const k = fade(s, t, 0.18);
  return (
    <div style={{position: 'absolute', top: 222, left: 60, width, opacity: k, transform: `translateY(${(1 - Math.min(1, (t - s.start) / 0.2)) * 18}px)`}}>
      {s.kicker ? <div style={{fontFamily: S.body, fontWeight: 800, fontSize: 30, letterSpacing: 5, color: S.accent, textShadow: SHADOW, marginBottom: 6}}>{s.kicker}</div> : null}
      <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: titleSize(s.text, width, S.displayK), lineHeight: 1.02, color: S.ink, textShadow: SHADOW, letterSpacing: 1}}>{s.text}</div>
    </div>
  );
};

/** minimal white subtitle (owner standard): white, no box, soft shadow; club BODY font */
const Caption: React.FC<{s: CaptionSpec; t: number; top: number}> = ({s, t, top}) => {
  const S = useSkin();
  return (
    <div style={{position: 'absolute', top, left: 80, right: 80, textAlign: 'center', opacity: fade(s, t, 0.12), fontFamily: S.body, fontWeight: 600, fontSize: 46,
      lineHeight: 1.22, color: '#FFFFFF', textShadow: SHADOW}}>{s.text}</div>
  );
};

const Cards: React.FC<{c: CardsSpec; t: number; top: number}> = ({c, t, top}) => {
  const S = useSkin();
  const hl = c.highlight.find((h) => inWin(h, t));
  return (
    <>
      {c.items.map((it, i) => {
        const k = clamp01((t - c.start - i * 0.25) / 0.25) * fade(c, t, 0.2);
        const on = hl && hl.index === i;
        const off = hl && hl.index !== i;
        const best = on && hl!.tone === 'best';
        return (
          <div key={it.key} style={{position: 'absolute', top: top + i * 88, left: 90, width: 840, height: 78, opacity: k * (off ? 0.4 : 1), display: 'flex', alignItems: 'center',
            background: S.panel, borderRadius: 12, boxShadow: `0 0 0 5px ${on ? (best ? S.accent : '#FFFFFF') : 'transparent'}, 0 6px 18px rgba(0,0,0,.35)`, transform: `translateX(${(1 - k) * -40}px)`}}>
            <div style={{width: 78, height: 78, lineHeight: '78px', textAlign: 'center', background: best ? S.accent : on ? '#FFFFFF' : S.accentDeep, color: best ? S.onAccent : on ? S.onWhite : S.onAccent,
              fontFamily: S.display, fontWeight: S.displayW, fontSize: 50, borderRadius: '12px 0 0 12px'}}>{it.key}</div>
            <div style={{flex: 1, paddingLeft: 24, fontFamily: S.display, fontWeight: S.displayW, fontSize: fitSize(it.label, 560, 46, S.displayK, 30), color: S.ink, letterSpacing: 1}}>{it.label}</div>
            {on ? <div style={{paddingRight: 22, fontFamily: S.body, fontWeight: 900, fontSize: 26, letterSpacing: 2, color: best ? S.accent : '#FFFFFF'}}>
              {best ? '✓ ' : '✕ '}{hl!.tag}</div> : null}
          </div>
        );
      })}
    </>
  );
};

const Countdown: React.FC<{start: number; n: number; t: number}> = ({start, n, t}) => {
  const S = useSkin();
  if (t < start || t >= start + n) return null;
  const left = n - Math.floor(t - start);
  const frac = (t - start) % 1;
  const r = 52, c = 2 * Math.PI * r;
  return (
    <svg style={{position: 'absolute', left: 800, top: 236}} width={130} height={130}>
      <circle cx={65} cy={65} r={r} fill={S.panel} stroke="rgba(255,255,255,0.25)" strokeWidth={8} />
      <circle cx={65} cy={65} r={r} fill="none" stroke={S.accent} strokeWidth={8} strokeDasharray={`${c * (1 - frac)} ${c}`} transform="rotate(-90 65 65)" strokeLinecap="round" />
      <text x={65} y={88} textAnchor="middle" fontFamily={S.display} fontWeight={S.displayW} fontSize={64} fill={S.ink}>{left}</text>
    </svg>
  );
};

const RewindFx: React.FC<{k: number; y: number}> = ({k, y}) => {
  const S = useSkin();
  return (
    <>
      <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.07) 0 3px, transparent 3px 9px)', opacity: k}} />
      <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center', fontFamily: S.display, fontWeight: S.displayW, fontSize: 110, color: S.ink, textShadow: SHADOW, opacity: k, letterSpacing: 4}}>◀◀ REWIND</div>
    </>
  );
};

/** coverage / topic lower third in the club's language (slab in club panel colour, accent edge, accent kicker chip) */
const ClubLowerThird: React.FC<{kicker?: string; title: string; sub?: string; y: number; t: number; dur: number}> = ({kicker, title, sub, y, t, dur}) => {
  const S = useSkin();
  const a = Math.min(clamp01(t / 0.05), clamp01((dur - t) / 0.3));
  const s = prog(t, 0, 0.4), tx = prog(t, 0.2, 0.55), rule = prog(t, 0.45, 0.9);
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: 60, top: y, width: 870, clipPath: `polygon(0 0, ${s * 100}% 0, calc(${s * 100}% - 40px) 100%, 0 100%)`}}>
        <div style={{background: S.panel, padding: '22px 60px 26px 34px', borderLeft: `12px solid ${S.accent}`}}>
          {kicker ? <div style={{overflow: 'hidden', height: 44}}><div style={{transform: `translateY(${(1 - tx) * 44}px)`}}>
            <span style={{fontFamily: S.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: S.onAccent, background: S.accent, padding: '3px 12px', borderRadius: 6}}>{kicker}</span>
          </div></div> : null}
          <div style={{overflow: 'hidden', marginTop: 8}}>
            <div style={{transform: `translateY(${(1 - tx) * 110}px)`, fontFamily: S.display, fontWeight: S.displayW, fontSize: fitSize(title, 760, 76, S.displayK), lineHeight: 1.1, color: S.ink, whiteSpace: 'nowrap'}}>{title}</div>
          </div>
          <div style={{height: 6, width: `${rule * 60}%`, background: S.accent, marginTop: 10, borderRadius: 3}} />
          {sub ? <div style={{fontFamily: S.body, fontWeight: S.bodyW, fontSize: 32, color: S.muted, marginTop: 10, opacity: prog(t, 0.55, 0.85)}}>{sub}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Chip: React.FC<{text: string; col: string; ink: string; mark: '✓' | '✕'; k: number}> = ({text, col, ink, mark, k}) => {
  const S = useSkin();
  return (
    <div style={{position: 'absolute', top: 260, left: 60, opacity: k, transform: `translateX(${(1 - k) * -40}px)`, display: 'flex', alignItems: 'center',
      borderRadius: 12, overflow: 'hidden', boxShadow: '0 6px 18px rgba(0,0,0,.35)'}}>
      <div style={{background: col, color: ink, fontFamily: S.body, fontWeight: 900, fontSize: 46, width: 74, height: 74, lineHeight: '74px', textAlign: 'center'}}>{mark}</div>
      <div style={{background: S.panel, color: S.ink, fontFamily: S.display, fontWeight: S.displayW, fontSize: 50, padding: '0 24px', height: 74, lineHeight: '74px', letterSpacing: 1}}>{text}</div>
    </div>
  );
};

/** sequential WRONG -> freeze ✕ -> rewind -> RIGHT ✓ (same timeline maths as mg2 CorrectWrong; offensive mistake = white ✕) */
const ClubCompare: React.FC<{wrong: React.ReactNode; right: React.ReactNode; switchAt: number; hold: number; rewind: number; why: string; wrongLabel: string; rightLabel: string}> = ({wrong, right, switchAt, hold, rewind, why, wrongLabel, rightLabel}) => {
  const S = useSkin();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const ph = compareTimeline(f, fps, switchAt, rewind, hold);
  const tb = switchAt + hold + rewind;
  if (ph.phase !== 'b') {
    const hk = ph.phase === 'hold' ? prog(t, switchAt, switchAt + 0.15) : ph.phase === 'rewind' ? 1 : 0;
    const rk = ph.phase === 'rewind' ? Math.min(1, (t - switchAt - hold) / 0.1) : 0;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{filter: hk ? `brightness(${1 - 0.25 * hk})` : undefined}}><Freeze frame={ph.a}>{wrong}</Freeze></AbsoluteFill>
        <Chip text={wrongLabel} col="#FFFFFF" ink={S.onWhite} mark="✕" k={prog(t, 0, 0.3) * (1 - rk)} />
        {ph.phase === 'hold' ? (
          <div style={{position: 'absolute', top: 760, left: 0, right: 0, textAlign: 'center', transform: `scale(${1.4 - 0.4 * hk}) rotate(-6deg)`, opacity: hk}}>
            <span style={{display: 'inline-block', fontFamily: S.display, fontWeight: S.displayW, fontSize: 150, color: '#FFFFFF', border: '10px solid #FFFFFF', borderRadius: 24, padding: '0 40px', textShadow: SHADOW}}>✕</span>
          </div>
        ) : null}
        <RewindFx k={rk} y={860} />
      </AbsoluteFill>
    );
  }
  const k = prog(t, tb, tb + 0.3);
  return (
    <AbsoluteFill>
      <Freeze frame={ph.b}>{right}</Freeze>
      <AbsoluteFill style={{boxShadow: `inset 0 0 0 ${10 * k}px ${S.accent}`}} />
      <Chip text={rightLabel} col={S.accent} ink={S.onAccent} mark="✓" k={k} />
      {why ? <div style={{position: 'absolute', top: 350, left: 64, right: 150, fontFamily: S.body, fontWeight: 800, fontSize: 40, color: '#FFFFFF', textShadow: SHADOW,
        opacity: prog(t, tb + 0.3, tb + 0.6)}}>{why}</div> : null}
    </AbsoluteFill>
  );
};

/** club mark top-left: crest (generated FICTIONAL crest, never a third-party logo) + club name in the club display font */
const ClubMark: React.FC<{club: ClubBlock}> = ({club}) => {
  const S = useSkin();
  return (
    <div style={{position: 'absolute', left: 60, top: 112, height: 92, display: 'flex', alignItems: 'center', gap: 18}}>
      {club.crest ? <Img src={staticFile(club.crest)} style={{height: 92, width: 92, objectFit: 'contain'}} /> : null}
      <div style={{fontFamily: S.display, fontWeight: S.displayW, fontSize: 40, lineHeight: 1.0, color: S.ink, textShadow: SHADOW, letterSpacing: 1, maxWidth: 560,
        textTransform: S.upper ? 'uppercase' : 'none'}}>{club.name}</div>
    </div>
  );
};

/** ALWAYS on (also in the clean twin): Spanish demo disclaimer, bottom-right outside the subtitle band */
export const DisclaimerBadge: React.FC<{text: string}> = ({text}) => (
  <div data-disclaimer="1" style={{position: 'absolute', left: 60, right: 60, top: 1838, textAlign: 'center'}}>
    <span style={{display: 'inline-block', fontFamily: 'Inter, Arial, sans-serif', fontWeight: 800, fontSize: 21, letterSpacing: 1.5, color: '#FFFFFF', whiteSpace: 'nowrap',
      background: 'rgba(0,0,0,0.55)', padding: '6px 16px', borderRadius: 8}}>{text}</span>
  </div>
);

// ------------------------------------------------------------------------------------------------ the reel
export const ClubFormatReel: React.FC<ClubFormatReelProps> = (p) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps;
  const S = p.skin;
  const L = layoutOf(p);
  const cmp = p.compare;
  const cmpFrom = cmp ? Math.round(cmp.start * fps) : 0;
  const cmpDur = cmp ? Math.max(1, Math.round((cmp.end - cmp.start) * fps)) : 0;
  const inCmp = !!cmp && f >= cmpFrom && f < cmpFrom + cmpDur;
  const titles = p.titles.filter((s) => inWin(s, t));
  const caps = p.captions.filter((s) => inWin(s, t));
  const ask = p.countdown.some((c) => t >= c.start && t < c.start + c.n);
  const lt = p.club.lowerThird;
  const ltBusy = p.lowerThirds.some((l) => inWin(l, t));
  return (
    <Skin.Provider value={S}>
      <AbsoluteFill style={{background: S.bgDeep}}>
        {inCmp && p.clean ? (
          <Sequence from={cmpFrom} durationInFrames={cmpDur}>
            <ClubCourtClip clip={cmp!.wrong} plays={p.plays} ymax={L.ymax} scale={L.scale} clean />
          </Sequence>
        ) : inCmp ? (
          <Sequence from={cmpFrom} durationInFrames={cmpDur}>
            <ClubCompare wrong={<ClubCourtClip clip={cmp!.wrong} plays={p.plays} ymax={L.ymax} scale={L.scale} />}
              right={<ClubCourtClip clip={cmp!.right} plays={p.plays} ymax={L.ymax} scale={L.scale} />}
              switchAt={cmp!.switchAt} hold={cmp!.hold} rewind={cmp!.rewind} why={cmp!.why} wrongLabel={cmp!.wrongLabel} rightLabel={cmp!.rightLabel} />
          </Sequence>
        ) : (
          <ClubCourtClip clip={{plates: p.plates, overlays: p.overlays}} plays={p.plays} ymax={L.ymax} scale={L.scale} t={t} clean={p.clean} />
        )}
        {p.clean ? null : <>
          {p.fx.filter((w) => inWin(w, t)).map((w, i) => <RewindFx key={i} k={fade(w, t, 0.08)} y={BOARD_TOP + L.h / 2 - 60} />)}
          {titles.map((s, i) => <Title key={i} s={s} t={t} width={ask ? 720 : 870} />)}
          {p.countdown.map((c, i) => <Countdown key={i} start={c.start} n={c.n} t={t} />)}
          {p.cards.filter((c) => inWin(c, t)).map((c, i) => <Cards key={i} c={c} t={t} top={L.cardsTop} />)}
          {p.lowerThirds.map((l, i) => (
            <Sequence key={i} from={Math.round(l.start * fps)} durationInFrames={Math.max(1, Math.round((l.end - l.start) * fps))}>
              <ClubLowerThird kicker={l.kicker} title={l.title} y={L.bottom + 24} t={t - l.start} dur={l.end - l.start} />
            </Sequence>
          ))}
          {lt && !ltBusy && inWin(lt, t) ? <ClubLowerThird kicker={lt.kicker} title={lt.title} y={L.bottom + 24} t={t - lt.start} dur={lt.end - lt.start} /> : null}
          {caps.map((s, i) => <Caption key={i} s={s} t={t} top={L.captionTop} />)}
          <ClubMark club={p.club} />
        </>}
        <DisclaimerBadge text={p.club.disclaimer} />
      </AbsoluteFill>
    </Skin.Provider>
  );
};

export const clubFormatReelFrames = (p: Pick<FormatReelProps, 'duration' | 'fps'>) => Math.max(1, Math.round(p.duration * (p.fps || 30)));
