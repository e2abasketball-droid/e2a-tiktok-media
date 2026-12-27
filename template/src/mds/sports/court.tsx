// MDS v1 · sports — court graphics: ShotChart (half court in FIBA metres, basket up) and PlayerTag (attachable label).
import React from 'react';
import {DUR, FONT} from '../core/tokens';
import {drawOn, ramp} from '../core/motion';
import {HalfCourtSVG} from '../core/primitives';
import {Card, enterStyle, Footer, Lbl, Name, Num, SportsBase, useSports} from './kit';
import {formatPercent} from './format';

// ------------------------------------------------------------------ ShotChart
/** x: metres from the basket centre line (-7.5 left .. 7.5 right); y: metres from the baseline (0 .. 14). */
export type Shot = {x: number; y: number; made: boolean};
/** zone split; with x/y (court metres) it is drawn on the court, otherwise in a row under it (cleaner, never covers markers) */
export type ShotZone = {label: string; made: number; att: number; x?: number; y?: number};
export type ShotChartProps = SportsBase & {
  shots: Shot[];
  /** optional zone percentages placed at court coordinates */
  zones?: ShotZone[];
  title?: string;
  /** frames over which the shots appear (in the order given) */
  revealDur?: number;
};

/** Half-court shot chart: court lines draw in, made (gold dot) / missed (white cross) markers pop in order, summary line. */
export const ShotChart: React.FC<ShotChartProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {shots, zones = [], title, revealDur = 36} = p;
  const made = shots.filter((s) => s.made).length;
  const courtK = ramp(t, 0, DUR.slow, 'calm');
  const svgW = width - 72 * u;
  const pct = shots.length ? (made / shots.length) * 100 : 0;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: 18 * u}}>
          <div>{title && <Name size={46 * u} color={pal.text}>{title}</Name>}</div>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 12 * u, opacity: ramp(t, 10 + revealDur, DUR.std)}}>
            <Num size={56 * u} color={pal.accent}>{`${made}/${shots.length}`}</Num>
            <Lbl size={28 * u} color={pal.textSoft}>{`FG ${formatPercent(pct, 0)}`}</Lbl>
          </div>
        </div>
        <div style={{position: 'relative', width: svgW, height: (svgW * 14.6) / 15.6, borderRadius: 8 * u, overflow: 'hidden', background: pal.bg}}>
          <HalfCourtSVG stroke={pal.text} width={0.05} opacity={0.35 * courtK} style={{width: svgW, height: (svgW * 14.6) / 15.6, display: 'block'}}>
            {zones.filter((z) => z.x !== undefined && z.y !== undefined).map((z, i) => {
              const zx = z.x as number, zy = z.y as number;
              const zk = ramp(t, 14 + revealDur + i * 2, DUR.std);
              return (
                <g key={`z${i}`} opacity={zk}>
                  <rect x={zx - 1.15} y={zy - 0.62} width={2.3} height={1.24} rx={0.18} fill={pal.surface} stroke={pal.line} strokeWidth={0.03} />
                  <text x={zx} y={zy + 0.06} textAnchor="middle" fill={pal.accent} fontFamily={FONT.display} fontWeight={700} fontSize={0.62} style={{fontVariantNumeric: 'tabular-nums'}}>{formatPercent(z.att ? (z.made / z.att) * 100 : 0, 0)}</text>
                  <text x={zx} y={zy + 0.46} textAnchor="middle" fill={pal.textSoft} fontFamily={FONT.sub} fontWeight={700} fontSize={0.27} letterSpacing="0.04">{`${z.made}/${z.att} ${z.label.toUpperCase()}`}</text>
                </g>
              );
            })}
            {shots.map((s, i) => {
              const at = 10 + (shots.length > 1 ? (i / (shots.length - 1)) * revealDur : 0);
              const k = ramp(t, at, DUR.quick, 'settle');
              if (k <= 0) return null;
              const r = 0.26 * k;
              return s.made ? (
                <circle key={i} cx={s.x} cy={s.y} r={r} fill={pal.accent} stroke={pal.bg} strokeWidth={0.05} />
              ) : (
                <g key={i} transform={`translate(${s.x} ${s.y}) scale(${k})`} opacity={0.8}>
                  <line x1={-0.17} y1={-0.17} x2={0.17} y2={0.17} stroke={pal.text} strokeWidth={0.07} strokeLinecap="round" />
                  <line x1={-0.17} y1={0.17} x2={0.17} y2={-0.17} stroke={pal.text} strokeWidth={0.07} strokeLinecap="round" />
                </g>
              );
            })}
          </HalfCourtSVG>
        </div>
        {zones.some((z) => z.x === undefined || z.y === undefined) && (
          <div style={{display: 'flex', marginTop: 18 * u, borderBottom: `1px solid ${pal.line}`, paddingBottom: 16 * u}}>
            {zones.filter((z) => z.x === undefined || z.y === undefined).map((z, i) => (
              <div key={i} style={{flex: 1, borderLeft: i ? `1px solid ${pal.line}` : 'none', paddingLeft: i ? 20 * u : 0, opacity: ramp(t, 14 + revealDur + i * 3, DUR.std)}}>
                <div style={{display: 'flex', alignItems: 'baseline', gap: 12 * u}}>
                  <Num size={50 * u} color={pal.accent}>{formatPercent(z.att ? (z.made / z.att) * 100 : 0, 0)}</Num>
                  <Num size={30 * u} color={pal.textSoft} weight={600}>{`${z.made}/${z.att}`}</Num>
                </div>
                <div style={{marginTop: 6 * u}}><Lbl size={22 * u} color={pal.textSoft}>{z.label}</Lbl></div>
              </div>
            ))}
          </div>
        )}
        <div style={{display: 'flex', gap: 28 * u, marginTop: 16 * u}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10 * u}}><svg width={20 * u} height={20 * u} viewBox="-1 -1 2 2"><circle r={0.9} fill={pal.accent} /></svg><Lbl size={25 * u} color={pal.textSoft}>MADE</Lbl></div>
          <div style={{display: 'flex', alignItems: 'center', gap: 10 * u}}><svg width={20 * u} height={20 * u} viewBox="-1 -1 2 2"><path d="M -0.7 -0.7 L 0.7 0.7 M -0.7 0.7 L 0.7 -0.7" stroke={pal.text} strokeWidth={0.3} strokeLinecap="round" /></svg><Lbl size={25 * u} color={pal.textSoft}>MISSED</Lbl></div>
        </div>
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ PlayerTag
export type PlayerTagProps = Omit<SportsBase, 'width'> & {
  name: string;
  number?: number | string;
  position?: string;
  /** anchor point in px of the parent (e.g. the player's feet / chest on screen) */
  anchor: {x: number; y: number};
  /** chip placement relative to the anchor */
  side?: 'left' | 'right' | 'up-left' | 'up-right';
  /** leader line length in px */
  reach?: number;
  scale?: number;
};

/** Small player label attached to a point: dot pops, leader line draws, chip slides out. Keep it off faces and the ball. */
export const PlayerTag: React.FC<PlayerTagProps> = (p) => {
  const {pal, u, L, t} = useSports({...p, width: 100 * (p.scale ?? 1)}, 100, DUR.quick);
  const {name, number, position, anchor, side = 'up-right', reach = 90} = p;
  const dotK = ramp(t, 0, DUR.quick, 'settle');
  const lineK = ramp(t, 4, DUR.std, 'enter');
  const chipK = ramp(t, 10, DUR.std, 'enter');
  const right = side.endsWith('right');
  const up = side.startsWith('up');
  const dx = (right ? 1 : -1) * reach * u * (up ? 0.6 : 1);
  const dy = up ? -reach * u * 0.8 : 0;
  const end = {x: anchor.x + dx, y: anchor.y + dy};
  const len = Math.hypot(dx, dy) + 1;
  const h = 82 * u;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, opacity: L.k, ...p.style}}>
      <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={1} height={1}>
        <line x1={anchor.x} y1={anchor.y} x2={end.x} y2={end.y} stroke={pal.accent} strokeWidth={3 * u} style={drawOn(lineK, len)} />
        <circle cx={anchor.x} cy={anchor.y} r={9 * u * dotK} fill={pal.accent} stroke={pal.bg} strokeWidth={3 * u} />
      </svg>
      <div style={{position: 'absolute', left: end.x, top: end.y - h / 2, transform: `translateX(${right ? 0 : -100}%)`, height: h, display: 'flex', alignItems: 'stretch', borderRadius: 8 * u, overflow: 'hidden', background: pal.surface, border: `${1.5 * u}px solid ${pal.line}`,
        clipPath: right ? `inset(0 ${(1 - chipK) * 100}% 0 0)` : `inset(0 0 0 ${(1 - chipK) * 100}%)`, boxShadow: `0 ${8 * u}px ${24 * u}px rgba(0,0,0,0.3)`}}>
        {number !== undefined && <div style={{background: pal.accent, minWidth: h, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: `0 ${10 * u}px`}}><Num size={38 * u} color={pal.bg} weight={800}>{number}</Num></div>}
        <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'center', padding: `0 ${18 * u}px`, gap: 3 * u}}>
          <Name size={30 * u} color={pal.text} style={{whiteSpace: 'nowrap'}}>{name}</Name>
          {position && <Lbl size={19 * u} color={pal.textSoft} style={{whiteSpace: 'nowrap'}}>{position}</Lbl>}
        </div>
      </div>
    </div>
  );
};
