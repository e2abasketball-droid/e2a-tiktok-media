// E2A Weekly MG Library v1 — PLAYERS components (8) + DemoSilhouette placeholder.
// Cut-outs: pass a transparent PNG path under public/ (e.g. 'weekly/ep002/cut/x.png'); without it a neutral drawn silhouette
// is shown (labelled DEMO), so templates render without any third-party image. Text always sits IN FRONT of the cut-out (EP001 lesson).
import React from 'react';
import {Img, staticFile} from 'remotion';
import {useClock, C} from './theme';
import {Base, Pos, Panel, Label, Display} from './base';
import {FlagSvg, FLAGS} from './flags';

/** neutral drawn player bust used when no cut-out is supplied (not a real person) */
export const DemoSilhouette: React.FC<{w?: number; h?: number; color?: string; jersey?: string}> = ({w = 600, h = 800, color = '#1B3466', jersey = '#24427D'}) => (
  <svg width={w} height={h} viewBox="0 0 600 800" style={{display: 'block'}}>
    <defs><linearGradient id="sil" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor={color} /><stop offset="1" stopColor="#0E1F40" /></linearGradient></defs>
    <path d="M 300 90 C 362 90 392 140 390 205 C 388 262 360 300 300 304 C 240 300 212 262 210 205 C 208 140 238 90 300 90 Z" fill="url(#sil)" />
    <path d="M 250 280 L 350 280 L 362 372 L 238 372 Z" fill="#132A55" />
    <path d="M 70 800 C 70 560 120 420 230 372 L 300 360 L 370 372 C 480 420 530 560 530 800 Z" fill={jersey} />
    <path d="M 230 372 C 250 420 350 420 370 372 L 380 380 C 360 450 240 450 220 380 Z" fill="url(#sil)" />
    <path d="M 160 470 L 190 800 M 440 470 L 410 800" stroke="#0E1F40" strokeWidth={10} opacity={0.5} />
  </svg>
);

/**
 * CutoutPortrait — frame for a PNG cut-out with bottom fade mask (hides old-club jerseys) and optional accent arch/circle/rect.
 * @param src cut-out path in public/ (optional → DemoSilhouette) · @param frame 'arch' | 'circle' | 'rect' | 'none' · @param fade 0..1 where the bottom fade starts (0.7)
 * @param w,h box px (620×820) · @example <CutoutPortrait src="weekly/ep002/cut/player.png" frame="arch"/>
 */
export type CutoutPortraitProps = Base & {src?: string; frame?: 'arch' | 'circle' | 'rect' | 'none'; fade?: number; w?: number; h?: number; focusY?: number};
export const CutoutPortrait: React.FC<CutoutPortraitProps> = ({src, frame = 'arch', fade = 0.7, w = 620, h = 820, focusY = 0.2, at = 0, x, y = 420, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.5);
  const mask = `linear-gradient(180deg, #000 0%, #000 ${fade * 100}%, transparent 100%)`;
  const frameEl = frame === 'none' ? null : (
    <div style={{position: 'absolute', left: w * 0.08, right: w * 0.08, top: frame === 'circle' ? h * 0.08 : h * 0.12, height: frame === 'circle' ? w * 0.84 : h * 0.72,
      borderRadius: frame === 'arch' ? `${w}px ${w}px 0 0` : frame === 'circle' ? '50%' : look.radius,
      background: look.id === 'global' ? 'transparent' : `linear-gradient(180deg, ${look.accent} 0%, ${look.accent2} 100%)`,
      border: look.id === 'global' ? `2px solid ${look.accent}` : undefined, opacity: P(0, 0.35),
      clipPath: look.id === 'fastbreak' ? 'polygon(12% 0, 100% 0, 88% 100%, 0 100%)' : undefined, transform: `scaleY(${0.6 + 0.4 * p})`, transformOrigin: 'bottom'}} />
  );
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{position: 'relative', width: w, height: h}}>
        {frameEl}
        <div style={{position: 'absolute', inset: 0, WebkitMaskImage: mask, maskImage: mask, opacity: p, transform: `translateY(${(1 - p) * 60}px)`}}>
          {src ? <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `50% ${focusY * 100}%`, filter: 'drop-shadow(0 18px 40px rgba(0,0,0,0.55))'}} />
            : <DemoSilhouette w={w} h={h} />}
        </div>
        {!src && <div style={{position: 'absolute', right: 10, bottom: 10, opacity: 0.6}}><Label size={16}>DEMO SILHOUETTE</Label></div>}
      </div>
    </Pos>
  );
};

/**
 * NameTag — dynamic lower-third: first name small, LAST NAME big, meta line (team · position · number). Width adapts to the name.
 * @param first · @param last · @param meta · @param number jersey no. · @param accent override · @example <NameTag first="FIRST" last="LASTNAME" meta="CLUB · GUARD" number={7}/>
 */
export type NameTagProps = Base & {first?: string; last: string; meta?: string; number?: number | string; accent?: string};
export const NameTag: React.FC<NameTagProps> = ({first, last, meta, number, accent, at = 0, x = 70, y = 1120, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.35);
  const a = accent ?? look.accent;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', alignItems: 'stretch', clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`, maxWidth: 940}}>
        {number !== undefined && (
          <div style={{background: a, padding: '0 22px', display: 'flex', alignItems: 'center', clipPath: look.cut ? 'polygon(0 0, 100% 0, 82% 100%, 0 100%)' : undefined}}>
            <Display size={96} color={C.navy} noSkew>{number}</Display>
          </div>
        )}
        <div style={{padding: '12px 26px', background: look.id === 'global' ? 'rgba(7,18,38,0.8)' : C.navy, borderTop: look.id === 'global' ? `1px solid ${look.rule}` : `${look.ruleW}px solid ${a}`,
          borderBottom: look.id === 'global' ? `1px solid ${look.rule}` : undefined}}>
          {first && <Label size={28} color={look.ink} style={{opacity: P(0.15, 0.3)}}>{first}</Label>}
          <Display size={88} style={{whiteSpace: 'nowrap'}}>{last}</Display>
          {meta && <Label size={22} color={a} style={{marginTop: 4, opacity: P(0.25, 0.3)}}>{meta}</Label>}
        </div>
      </div>
    </Pos>
  );
};

/**
 * TeamTag — compact team chip: colour swatch (team colour as a plain square, NO logo) + name + record.
 * @param name · @param color team colour swatch (gold) · @param record ('12-3') · @example <TeamTag name="CLUB NAME" color="#4A7BE0" record="12-3"/>
 */
export type TeamTagProps = Base & {name: string; color?: string; record?: string};
export const TeamTag: React.FC<TeamTagProps> = ({name, color, record, at = 0, x, y = 820, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.3);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
        <Panel pad="16px 28px">
          <div style={{display: 'flex', alignItems: 'center', gap: 20}}>
            <div style={{width: 46, height: 46, background: color ?? look.accent, borderRadius: look.id === 'premium' ? 23 : 0, border: '3px solid rgba(255,255,255,0.8)'}} />
            <Display size={62} color={C.white}>{name}</Display>
            {record && <Label size={26} color={look.id === 'fastbreak' ? C.white : look.accent}>{record}</Label>}
          </div>
        </Panel>
      </div>
    </Pos>
  );
};

/**
 * TransferArrow — FROM team → TO team with a travelling arrow (signings, trades). Status word under it.
 * @param from · @param to · @param status ('OFFICIAL' only for confirmed moves; no rumours) · @example <TransferArrow from="CLUB A" to="CLUB B" status="OFFICIAL"/>
 */
export type TransferArrowProps = Base & {from: string; to: string; status?: string; player?: string};
export const TransferArrow: React.FC<TransferArrowProps> = ({from, to, status = 'OFFICIAL', player, at = 0, x, y = 700, scale, style}) => {
  const {look, P} = useClock(at);
  const k = P(0.25, 0.7);
  const box = (txt: string, on: boolean, d: number) => (
    <div style={{width: 330, opacity: P(d, 0.3)}}>
      <Panel pad="20px 16px" fill={on && look.id !== 'global' ? undefined : look.id === 'global' ? undefined : 'rgba(255,255,255,0.08)'}>
        <Label size={20} color={on ? look.accent : look.muted}>{on ? 'TO' : 'FROM'}</Label>
        <Display size={52} color={C.white} style={{whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{txt}</Display>
      </Panel>
    </div>
  );
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', width: 940}}>
        {player && <div style={{opacity: P(0, 0.3), marginBottom: 24}}><Display size={84}>{player}</Display></div>}
        <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
          {box(from, false, 0)}
          <svg width={240} height={80}>
            <line x1={10} y1={40} x2={10 + 200 * k} y2={40} stroke={look.accent} strokeWidth={look.id === 'global' ? 3 : 10} strokeDasharray={look.id === 'global' ? '10 8' : undefined} />
            <polygon points={`${10 + 200 * k},18 ${36 + 200 * k},40 ${10 + 200 * k},62`} fill={look.accent} opacity={k > 0.05 ? 1 : 0} />
          </svg>
          {box(to, true, 0.55)}
        </div>
        <div style={{marginTop: 26, opacity: P(0.9, 0.3)}}><Label size={28} color={look.accent}>{status}</Label></div>
      </div>
    </Pos>
  );
};

/**
 * PlayerVsPlayer — duel card: two cut-outs (or silhouettes) facing, names + one stat each, VS slam in the middle.
 * @param a/b {name, stat?, statLabel?, src?} · @example <PlayerVsPlayer a={{name:'PLAYER A', stat:'31'}} b={{name:'PLAYER B', stat:'28'}} statLabel="PPG"/>
 */
export type Duelist = {name: string; stat?: string | number; src?: string};
export type PlayerVsPlayerProps = Base & {a: Duelist; b: Duelist; statLabel?: string};
export const PlayerVsPlayer: React.FC<PlayerVsPlayerProps> = ({a, b, statLabel, at = 0, x, y = 420, scale, style}) => {
  const {look, P} = useClock(at);
  const side = (d: Duelist, right: boolean) => {
    const p = P(right ? 0.12 : 0, 0.45);
    return (
      <div style={{position: 'relative', width: 460, height: 900, transform: `translateX(${(1 - p) * (right ? 120 : -120)}px)`, opacity: p}}>
        <div style={{position: 'absolute', top: 0, left: 0, WebkitMaskImage: 'linear-gradient(180deg,#000 60%,transparent 92%)', maskImage: 'linear-gradient(180deg,#000 60%,transparent 92%)',
          transform: right ? 'scaleX(-1)' : undefined}}>
          {d.src ? <Img src={staticFile(d.src)} style={{width: 460, height: 620, objectFit: 'cover'}} /> : <DemoSilhouette w={460} h={620} />}
        </div>
        <div style={{position: 'absolute', top: 560, left: 0, right: 0, textAlign: 'center'}}>
          <Display size={64} style={{whiteSpace: 'nowrap'}}>{d.name}</Display>
          {d.stat !== undefined && <Display size={150} color={look.accent}>{d.stat}</Display>}
          {statLabel && <Label size={26}>{statLabel}</Label>}
        </div>
      </div>
    );
  };
  const v = P(0.35, 0.25);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{position: 'relative', display: 'flex', width: 940, justifyContent: 'space-between'}}>
        {side(a, false)}{side(b, true)}
        <div style={{position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', justifyContent: 'center', opacity: v, transform: `scale(${2 - v})`}}>
          <div style={{background: look.id === 'global' ? look.bgDeep : look.accent, border: `3px solid ${look.accent}`, padding: '4px 22px',
            borderRadius: look.id === 'premium' ? 60 : 0, transform: look.skew ? `skewX(${look.skew}deg)` : undefined}}>
            <Display size={110} color={look.id === 'global' ? look.accent : C.navy} noSkew>VS</Display>
          </div>
        </div>
      </div>
    </Pos>
  );
};

/**
 * NationalityFlag — simplified SVG flag (22 nations, see flags.tsx FLAG_CODES) + country name; flag waves in with a skew.
 * @param code 'ESP','FRA','USA','AUS'… · @param label override name · @param width flag px (200) · @example <NationalityFlag code="ESP"/>
 */
export type NationalityFlagProps = Base & {code: string; label?: string; width?: number; showName?: boolean};
export const NationalityFlag: React.FC<NationalityFlagProps> = ({code, label, width = 200, showName = true, at = 0, x, y = 800, scale, style}) => {
  const {look, P, t} = useClock(at);
  const p = P(0, 0.4);
  const wave = Math.sin((t - at) * 3) * 2 * p;
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', alignItems: 'center', gap: 26, opacity: p}}>
        <div style={{transform: `perspective(600px) rotateY(${(1 - p) * 70 + wave}deg)`, boxShadow: look.shadow === 'none' ? undefined : '0 10px 30px rgba(0,0,0,0.5)',
          clipPath: look.id === 'fastbreak' ? 'polygon(10% 0, 100% 0, 90% 100%, 0 100%)' : undefined}}>
          <FlagSvg code={code} width={width} rounded={look.id === 'premium' ? 6 : 0} />
        </div>
        {showName && <div><Label size={22} color={look.accent}>NATIONALITY</Label><Display size={70}>{label ?? FLAGS[code]?.name ?? code}</Display></div>}
      </div>
    </Pos>
  );
};

/**
 * PositionTag — position chip: PG / SG / SF / PF / C with the full word, optional height.
 * @param pos 'PG'|'SG'|'SF'|'PF'|'C' or any text · @param height e.g. '2.06 m' · @example <PositionTag pos="PG" height="1.91 m"/>
 */
const POS_NAMES: Record<string, string> = {PG: 'POINT GUARD', SG: 'SHOOTING GUARD', SF: 'SMALL FORWARD', PF: 'POWER FORWARD', C: 'CENTER', G: 'GUARD', F: 'FORWARD'};
export type PositionTagProps = Base & {pos: string; height?: string};
export const PositionTag: React.FC<PositionTagProps> = ({pos, height, at = 0, x, y = 900, scale, style}) => {
  const {look, P} = useClock(at);
  const p = P(0, 0.3);
  return (
    <Pos x={x} y={y} scale={scale} style={style}>
      <div style={{display: 'flex', alignItems: 'center', gap: 18, opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
        <div style={{minWidth: 120, height: 120, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '0 14px',
          background: look.id === 'global' ? 'transparent' : look.accent, border: `3px solid ${look.accent}`, borderRadius: look.id === 'premium' ? 60 : 0,
          transform: look.skew ? `skewX(${look.skew}deg)` : undefined}}>
          <Display size={70} color={look.id === 'global' ? look.accent : C.navy} noSkew>{pos}</Display>
        </div>
        <div>
          <Label size={30} color={look.ink}>{POS_NAMES[pos] ?? pos}</Label>
          {height && <Label size={24} color={look.accent} style={{marginTop: 6}}>{height}</Label>}
        </div>
      </div>
    </Pos>
  );
};

/**
 * PlayerReveal — hero player intro: accent slab wipes in, cut-out rises (bottom-faded), name tag slams IN FRONT.
 * @param first/last/meta/number as NameTag · @param src cut-out png (DemoSilhouette if omitted) · @param frame portrait frame ('arch')
 * @example <PlayerReveal src="weekly/ep002/cut/p.png" first="FIRST" last="LASTNAME" meta="CLUB · GUARD" number={7}/>
 */
export type PlayerRevealProps = Base & {first?: string; last: string; meta?: string; number?: number | string; src?: string; frame?: CutoutPortraitProps['frame']};
export const PlayerReveal: React.FC<PlayerRevealProps> = ({first, last, meta, number, src, frame = 'arch', at = 0, y = 330, style}) => {
  const {look, P} = useClock(at);
  const w = P(0, 0.45);
  return (
    <div style={{position: 'absolute', inset: 0, ...style}}>
      <div style={{position: 'absolute', left: -200, right: -200, top: y + 260, height: 420, background: look.id === 'global' ? 'transparent' : look.accent2,
        border: look.id === 'global' ? `1px solid ${look.rule}` : undefined, opacity: 0.35,
        transform: `rotate(${look.id === 'global' ? 0 : -10}deg) translateX(${(1 - w) * -1400}px)`}} />
      <CutoutPortrait at={at + 0.15} src={src} frame={frame} y={y} />
      <NameTag at={at + 0.55} first={first} last={last} meta={meta} number={number} y={y + 780} />
    </div>
  );
};
