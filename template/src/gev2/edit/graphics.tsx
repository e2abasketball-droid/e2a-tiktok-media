// E2A Graphics Engine V2 · editing layer: sports graphics. Small, precise, no boxes: type, thin gold lines, dots. Every figure comes from
// the play (`metrics.ts`: baked motion; `event`: the tactical intelligence file). What is not measured is typed by the author and says so.
import React from 'react';
import type {LayerCtx} from './ctx';
import {DUR, go, INK, LINE, mix, TYPE} from './design';
import {clockText, distanceOf, peakOf, speedOf, spellsOf} from './metrics';
import type {LayerProps} from './titles';
import {abs, antonWidth, BODY, Digits, DISPLAY, floatAt, Leader, leave, Rise, Scrim, SHADE, Thread} from './titles';

const small = (c: LayerCtx, s: React.CSSProperties = {}): React.CSSProperties => ({fontFamily: BODY, fontWeight: 700, fontSize: TYPE.small * c.u, lineHeight: 1.2, letterSpacing: '.08em', color: INK.white, textShadow: SHADE, whiteSpace: 'nowrap', ...s});
const anton = (size: number, s: React.CSSProperties = {}): React.CSSProperties => ({fontFamily: DISPLAY, fontSize: size, lineHeight: 1, color: INK.white, textShadow: SHADE, whiteSpace: 'nowrap', ...s});
const ICE = '#BFE0FF';

/** SCORE {home: {name, score}, away: {name, score}, period, clock (s at the start), shot (s at the start), ball?: 'home' | 'away'} : clocks run with the PLAY (slow motion slows them) */
const Score: React.FC<LayerProps> = ({a, c}) => {
  const S = 62 * c.u, out = leave(c), k = go(c.since, 0, 0.45), ran = c.shot.pt - (a.at ?? 0), clock = (a.clock ?? 60) - ran, shot = a.shot !== undefined ? Math.max(0, a.shot - ran) : undefined;
  const team = (t: any, side: 'home' | 'away') => (
    <div style={{display: 'flex', alignItems: 'baseline', gap: 16 * c.u}}>
      <span style={{width: 12 * c.u, height: 12 * c.u, borderRadius: 9, alignSelf: 'center', background: a.ball === side ? INK.goldLight : 'transparent', border: `${2.5 * c.u}px solid ${a.ball === side ? INK.goldLight : 'rgba(250,250,247,.45)'}`}} />
      <span style={small(c, {fontSize: 34 * c.u, letterSpacing: '.1em'})}>{t?.name ?? side.toUpperCase()}</span><span style={anton(S)}>{t?.score ?? 0}</span>
    </div>
  );
  return (
    <>
      <Scrim side="top" k={k * c.k * 0.75} size={0.3} />
      <div style={abs(c.safe.x0, (a.y !== undefined ? a.y * c.H : c.safe.y0), {width: c.safe.x1 - c.safe.x0})}>
        <div style={{overflow: 'hidden', height: S * 1.12}}><div style={{display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', transform: `translateY(${((1 - k) - out) * 110}%)`}}>
          <div style={{display: 'flex', gap: 40 * c.u}}>{team(a.home, 'home')}{team(a.away, 'away')}</div>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 20 * c.u}}>
            <span style={small(c, {color: INK.goldLight})}>{a.period ?? 'Q4'}</span><Digits text={clockText(clock)} size={S} />
            {shot !== undefined ? <Digits text={String(Math.ceil(shot))} size={S} color={INK.goldLight} style={{minWidth: S * 1.01, justifyContent: 'flex-end'}} /> : null}
          </div>
        </div></div>
        <Thread k={go(c.since, 0.1, 0.6, 'io')} out={out} w={c.safe.x1 - c.safe.x0} h={LINE.hair * c.u} style={{marginTop: 10 * c.u}} />
      </div>
    </>
  );
};
/** SHOTCLOCK {from: seconds on the clock at play second `at` (0), x?, y?} : ring that empties; the last five seconds turn gold, never red */
const ShotClock: React.FC<LayerProps> = ({a, c}) => {
  const total = a.total ?? 24, left = Math.max(0, (a.from ?? 14) - (c.shot.pt - (a.at ?? 0))), R = (a.r ?? 74) * c.u, hot = left <= 5, k = go(c.since, 0, 0.5, 'io'), x = (a.x ?? (c.safe.x1 / c.W)) * c.W - R, y = a.y !== undefined ? a.y * c.H : c.safe.y0 + R + 8 * c.u, P = 2 * Math.PI * R;
  const beat = hot ? 1 - (left % 1 > 0.75 ? (left % 1 - 0.75) * 4 : 0) * 0.05 : 1;
  return (
    <div style={{position: 'absolute', left: x - R, top: y - R, width: 2 * R, height: 2 * R, opacity: Math.min(1, k * 2) * c.k}}>
      <svg width={2 * R} height={2 * R} style={{overflow: 'visible', transform: 'rotate(-90deg)', filter: 'drop-shadow(0 2px 8px rgba(3,8,20,.6))'}}>
        <circle cx={R} cy={R} r={R} fill="none" stroke="rgba(250,250,247,.28)" strokeWidth={3 * c.u} strokeDasharray={`${P * k} ${P}`} />
        <circle cx={R} cy={R} r={R} fill="none" stroke={hot ? INK.goldLight : INK.white} strokeWidth={6 * c.u} strokeLinecap="round" strokeDasharray={`${P * k * Math.min(1, left / total)} ${P}`} />
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${beat})`}}><Digits text={hot ? left.toFixed(1) : String(Math.ceil(left))} size={R * (hot ? 0.84 : 1.0)} color={hot ? INK.goldLight : INK.white} /></div>
    </div>
  );
};
const ROLE: Record<string, string> = {'1': 'POINT GUARD', '2': 'SHOOTING GUARD', '3': 'SMALL FORWARD', '4': 'POWER FORWARD', '5': 'CENTER'};
/** PLAYER {id, role?, line?, y?} : who to watch. Number and role only, never a real name */
const Player: React.FC<LayerProps> = ({a, c}) => {
  const id = a.id ?? 'O1', S = (a.size ?? TYPE.card) * c.u, out = leave(c), num = c.shot.num(id), y = a.y !== undefined ? a.y * c.H : c.safe.y1 - S - 6 * c.u, off = id.startsWith('O'), role = a.role ?? ROLE[id.replace(/\D/g, '')] ?? 'PLAYER', nw = antonWidth(num) * S;
  return (
    <>
      <Scrim side="bottom" k={go(c.since, 0, 0.35) * c.k} size={0.5} />
      <div style={abs(c.safe.x0, y, {display: 'flex', alignItems: 'flex-end', gap: 30 * c.u})}>
        <div style={{overflow: 'hidden', height: S, width: nw + 10 * c.u}}><div style={anton(S, {color: 'transparent', WebkitTextStroke: `${4 * c.u}px ${INK.goldLight}`, textShadow: 'none', transform: `translateY(${((1 - go(c.since, 0, 0.6)) - out) * 104}%)`, position: 'relative'})}>{num}
          <span style={{position: 'absolute', left: 0, top: 0, color: INK.white, WebkitTextStroke: '0px', clipPath: `inset(${(1 - go(c.since, 0.35, 0.7, 'io')) * 100}% 0 0 0)`}}>{num}</span></div></div>
        <div style={{paddingBottom: S * 0.05}}>
          <Rise k={go(c.since, 0.2, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={700} color={INK.goldLight} track={0.14}>{(a.kicker ?? (off ? 'ATTACK' : 'DEFENCE')).toUpperCase()}</Rise>
          <Rise k={go(c.since, 0.26, DUR.in)} out={out} size={TYPE.chapter * c.u}>{role.toUpperCase()}</Rise>
          <Thread k={go(c.since, 0.3, 0.5, 'io')} out={out} w={antonWidth(role) * TYPE.chapter * c.u} h={LINE.hair * c.u} style={{margin: `${12 * c.u}px 0`}} />
          {a.line ? <Rise k={go(c.since, 0.36, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={600} track={0}>{a.line}</Rise> : null}
        </div>
      </div>
    </>
  );
};
/** LINEUP {items: [{id, role?, line?, at}], y?, num?: false} : one card for several players. The card stays where the eye is; `at` = the cut to this player (seconds of the layer): the words of
 *  the one before leave WITH his picture, the new ones rise when the new picture stands. num: false = no number on the card (it stands in the picture already); px = size of the words (66);
 *  scrim: false = no shade behind them; ink: 'navy' in an item = dark words on a light picture; stack: true = one word of the role per line (narrow: stays beside the player) */
const Lineup: React.FC<LayerProps> = ({a, c}) => {
  const L = a.items as {id: string; role?: string; line?: string; at: number}[], i = Math.max(0, L.reduce((q, x, n) => (c.since >= x.at - 1e-6 ? n : q), 0)), k = go(c.since - (i ? L[i].at : 0), i ? 0.03 : 0.1, 0.24), out = leave(c);
  const S = (a.size ?? 200) * c.u, R1 = (a.px ?? 66) * c.u, R2 = R1 * 0.94, dark = (L[i] as {ink?: string}).ink === 'navy', y = a.y !== undefined ? a.y * c.H : c.safe.y1 - S, num = (x: {id: string}) => c.shot.num(x.id), role = (x: {id: string; role?: string}) => (x.role ?? ROLE[x.id.replace(/\D/g, '')] ?? '').toUpperCase();
  const rows = (x: {id: string; role?: string}) => (a.stack ? role(x).split(' ') : [role(x)]), most = Math.max(...L.map((x) => rows(x).length));
  const nw = Math.max(...L.map((x) => antonWidth(num(x)))) * S, rw = Math.max(...L.flatMap((x) => rows(x).map((w) => antonWidth(w)))) * R1;
  const roll = (h: number, w: number, draw: (x: (typeof L)[number]) => React.ReactNode) => (
    <div style={{position: 'relative', overflow: 'hidden', height: h, width: w}}>
      <div style={{position: 'absolute', left: 0, top: 0, transform: `translateY(${((1 - k) - out) * 104}%)`}}>{draw(L[i])}</div>
    </div>
  );
  return (
    <>
      {a.scrim === false ? null : <Scrim side="bottom" k={go(c.since, 0, 0.35) * c.k * 0.9} size={0.42} />}
      <div style={abs(c.safe.x0, y, {display: 'flex', alignItems: 'flex-end', gap: 26 * c.u})}>
        {a.num === false ? null : roll(S, nw + 8 * c.u, (x) => <div style={anton(S)}>{num(x)}</div>)}
        <div style={{paddingBottom: S * 0.04}}>
          {roll(R1 * 1.04 * most, rw + 12 * c.u, (x) => <div style={{...anton(R1), lineHeight: 1.04, paddingTop: R1 * 1.04 * (most - rows(x).length), ...(dark ? {color: INK.navy, textShadow: 'none'} : {})}}>{rows(x).map((w) => <div key={w}>{w}</div>)}</div>)}
          <Thread k={go(c.since, 0.1, 0.5, 'io')} out={out} w={rw} h={LINE.hair * c.u} style={{margin: `${12 * c.u}px 0 ${10 * c.u}px`}} />
          {L.some((x) => x.line) ? roll(R2 * 1.04, rw + 12 * c.u, (x) => <div style={{...anton(R2), color: INK.goldLight}}>{x.line ?? ''}</div>) : null}
        </div>
      </div>
    </>
  );
};
/** HEIGHTS {items: [{id, text, z}]} : who is how tall. A short gold line at the top of every head (z in metres), the figure above it; one after the other from the left */
const Heights: React.FC<LayerProps> = ({a, c}) => {
  const L = a.items as {id: string; text: string; z: number}[], S = (a.px ?? 50) * c.u, out = leave(c);
  return (
    <>
      {L.map((x, i) => {
        const p = c.shot.px(c.shot.at(x.id, x.z)), k = go(c.since, i * 0.07, 0.35), w = antonWidth(x.text) * S + 14 * c.u;
        return (
          <div key={x.id} style={abs(p.x - w / 2, p.y - S * 1.5, {width: w, textAlign: 'center'})}>
            <div style={{overflow: 'hidden', height: S * 1.06}}><div style={{...anton(S), transform: `translateY(${((1 - k) + out) * 104}%)`}}>{x.text}</div></div>
            <Thread k={go(c.since, i * 0.07 + 0.05, 0.4, 'io')} out={out} from="center" w={w} h={LINE.hair * c.u} style={{margin: `${S * 0.14}px 0 0`}} />
          </div>
        );
      })}
    </>
  );
};
/** a figure tied to a player: value, unit, small line, leader */
const Tied: React.FC<{c: LayerCtx; id: string; value: string; unit: string; label: string; dx?: number; dy?: number; bar?: number; children?: React.ReactNode}> = ({c, id, value, unit, label, dx, dy, bar, children}) => {
  const S = TYPE.value * c.u, w = Math.max(value.length * S * 0.46 + unit.length * S * 0.24 + 20 * c.u, label.length * TYPE.small * c.u * 0.62), h = S * 1.75, p = c.shot.px(c.shot.at(id, 2.0)), f = floatAt(c, id, 2.0, dx, dy, w, h), right = f.x + w / 2 > p.x, out = leave(c);
  if (!p.visible) return null;
  return (
    <>
      <Leader p={p} q={{x: right ? f.x - 14 * c.u : f.x + w + 14 * c.u, y: f.y + S * 0.5}} k={go(c.since, 0, 0.42, 'io')} out={out} u={c.u} />
      <div style={abs(f.x, f.y, {width: w, opacity: go(c.since, 0.2, 0.3) * (1 - out)})}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: S * 0.1}}><Digits text={value} size={S} /><span style={anton(S * 0.42, {color: INK.goldLight})}>{unit}</span></div>
        {bar !== undefined ? <div style={{height: 5 * c.u, margin: `${8 * c.u}px 0`, background: 'rgba(250,250,247,.28)', width: w}}><div style={{height: '100%', width: `${Math.max(0, Math.min(1, bar)) * 100}%`, background: INK.goldLight}} /></div> : null}
        <div style={small(c, {letterSpacing: '.06em'})}>{label}</div>{children}
      </div>
    </>
  );
};
/** SPEED {id, max?: km/h of the full bar, peak?: true shows the highest value of the shot so far} : live, from the baked motion */
const Speed: React.FC<LayerProps> = ({a, c}) => {
  const id = a.id ?? 'O1', s = c.shot, v = a.peak ? peakOf(s.anim, id, Math.max(0, a.from ?? 0), s.pt).v : speedOf(s.anim, id, s.pt);
  return <Tied c={c} id={id} value={v.toFixed(1)} unit="km/h" label={(a.label ?? (a.peak ? 'TOP SPEED' : 'SPEED')).toUpperCase()} dx={a.dx} dy={a.dy} bar={v / (a.max ?? 28)} />;
};
/** DISTANCE {id, from?: play second} : metres covered since then, from the baked motion */
const Distance: React.FC<LayerProps> = ({a, c}) => {
  const id = a.id ?? 'O1', s = c.shot, v = distanceOf(s.anim, id, a.from ?? 0, Math.min(s.pt, a.to ?? 1e9));
  return <Tied c={c} id={id} value={v.toFixed(1)} unit="m" label={(a.label ?? 'COVERED').toUpperCase()} dx={a.dx} dy={a.dy} />;
};
/** POSSESSION {max?} : the chain of the ball, one dot per spell with its seconds, from the ball track of the baked file */
const Possession: React.FC<LayerProps> = ({a, c}) => {
  const s = c.shot, sp = spellsOf(s.anim, s.pt).slice(-(a.max ?? 4)), R = 44 * c.u, gap = 84 * c.u, out = leave(c), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 20 * c.u;
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k * 0.8} size={0.34} />
      <div style={abs(c.safe.x0, y, {opacity: go(c.since, 0, 0.3) * (1 - out)})}>
        <div style={small(c, {color: INK.goldLight, letterSpacing: '.14em', marginBottom: 18 * c.u})}>{(a.label ?? 'THE BALL').toUpperCase()}</div>
        <div style={{display: 'flex', alignItems: 'flex-start'}}>
          {sp.map((q, i) => {
            const last = i === sp.length - 1, k = go(s.pt, q.t0, 0.3);
            return (
              <React.Fragment key={`${q.id}${q.t0}`}>
                {i ? <div style={{width: gap, height: LINE.hair * c.u, marginTop: R, background: INK.gold, transform: `scaleX(${k})`, transformOrigin: 'left'}} /> : null}
                <div style={{width: 2 * R, textAlign: 'center', transform: `scale(${mix(0.6, 1, i ? k : 1)})`, opacity: i ? k : 1}}>
                  <div style={{width: 2 * R, height: 2 * R, borderRadius: '50%', border: `${3 * c.u}px solid ${last ? INK.goldLight : 'rgba(250,250,247,.7)'}`, background: last ? INK.goldLight : 'rgba(5,13,31,.35)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxSizing: 'border-box'}}><span style={anton(R * 0.98, {color: last ? INK.navy : INK.white, textShadow: 'none'})}>{s.num(q.id)}</span></div>
                  <div style={small(c, {marginTop: 10 * c.u, letterSpacing: 0, fontVariantNumeric: 'tabular-nums'})}>{(q.t1 - q.t0).toFixed(1)} s</div>
                </div>
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </>
  );
};
/** ADVANTAGE {event: 'advantage-4' | {type, players}} : five against the defenders who are still in the play, and the measured metres */
const Advantage: React.FC<LayerProps> = ({a, c}) => {
  const e = c.shot.event(a.event ?? 'advantage'), beat = e.players.filter((p) => p.startsWith('X')), out = leave(c), k = go(c.since, 0, 0.4), g = e.geometry ?? {}, m = g.side_m ?? g.distance_m, r = 15 * c.u, y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 10 * c.u, gone = go(c.since, 0.45, 0.45, 'io');
  const row = (n: number, col: string, dead: number) => <div style={{display: 'flex', gap: 15 * c.u}}>{Array.from({length: n}, (_, i) => { const d = i >= n - dead ? gone : 0; return <span key={i} style={{width: 2 * r, height: 2 * r, borderRadius: '50%', boxSizing: 'border-box', border: `${3.5 * c.u}px solid ${col}`, background: d > 0.5 ? 'transparent' : col, opacity: 1 - 0.6 * d, transform: `scale(${go(c.since, i * 0.05, 0.35) * (1 - 0.18 * d)})`}} />; })}</div>;
  return (
    <>
      <Scrim side="top" k={k * c.k * 0.9} size={0.36} />
      <div style={abs(c.safe.x0, y, {display: 'flex', alignItems: 'center', gap: 36 * c.u, opacity: 1 - out})}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 16 * c.u}}><Rise k={k} size={150 * c.u} color={INK.goldLight}>5</Rise><Rise k={k} size={54 * c.u} font={BODY} weight={600}>v</Rise>
          <div style={{overflow: 'hidden', height: 150 * c.u, position: 'relative', width: 82 * c.u}}><div style={anton(150 * c.u, {position: 'absolute', transform: `translateY(${((1 - k) - gone) * 104}%)`})}>5</div><div style={anton(150 * c.u, {position: 'absolute', transform: `translateY(${(1 - gone) * 104}%)`})}>{5 - beat.length}</div></div></div>
        <div style={{display: 'grid', gap: 16 * c.u}}>{row(5, INK.goldLight, 0)}{row(5, ICE, beat.length)}
          <div style={small(c, {letterSpacing: '.03em', fontSize: TYPE.small * c.u})}>{a.label ?? (m !== undefined && e.type === 'advantage' ? `${beat.map((p) => c.shot.num(p)).join(', ')} is ${Number(m).toFixed(1)} m off the line` : e.short)}</div></div>
      </div>
    </>
  );
};
const say = (c: LayerCtx, o: string) => o.replace(/\b[OX]\d\b/g, (id) => c.shot.num(id)).toUpperCase().replace(/^PASS (\d+)$/, 'PASS TO $1');
/** OPTIONS {event: 'decision-10', pick?: [i, j], title?} : two options of a decision with the value the engine measured (0 to 1); the one he takes locks in gold */
const Options: React.FC<LayerProps> = ({a, c}) => {
  const e = c.shot.event(a.event ?? 'decision'), all = (e.geometry?.options ?? []) as {option: string; value: number; why: string}[], taken = e.geometry?.taken as string, best = all.filter((o) => o.option !== taken), two = (a.pick as number[] | undefined)?.map((i) => all[i]) ?? [all.find((o) => o.option === taken) ?? all[0], best[0]].filter(Boolean);
  const W = c.safe.x1 - c.safe.x0, out = leave(c), lock = go(c.since, a.lock ?? 0.95, 0.35, 'io'), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 6 * c.u, w = (W - 48 * c.u) / 2, S = 108 * c.u;
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k} size={0.46} />
      <div style={abs(c.safe.x0, y, {width: W})}>
        <Rise k={go(c.since, 0, DUR.in)} out={out} size={TYPE.small * c.u} font={BODY} weight={700} color={INK.goldLight} track={0.14}>{(a.title ?? `Number ${c.shot.num(e.players[0])} reads`).toUpperCase()}</Rise>
        <div style={{display: 'flex', gap: 48 * c.u, marginTop: 14 * c.u}}>
          {two.map((o, i) => {
            const on = o.option === taken, k = go(c.since, 0.14 + i * 0.16, 0.5), v = o.value * go(c.since, 0.25 + i * 0.16, 0.7), col = on ? `color-mix(in srgb, ${INK.goldLight} ${lock * 100}%, ${INK.white})` : INK.white, dim = on ? 1 : 1 - 0.5 * lock, size = Math.min(TYPE.callout * c.u * 1.06, w / antonWidth(say(c, o.option)));
            return (
              <div key={i} style={{width: w, opacity: dim}}>
                <Rise k={k} out={out} size={size} color={col}>{say(c, o.option)}</Rise>
                <div style={{height: 7 * c.u, margin: `${12 * c.u}px 0 ${8 * c.u}px`, background: 'rgba(250,250,247,.25)', opacity: 1 - out}}><div style={{height: '100%', width: `${Math.min(1, v) * 100}%`, background: on ? INK.goldLight : INK.white}} /></div>
                <div style={{display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', opacity: k * (1 - out)}}><Digits text={v.toFixed(2)} size={S} color={col} /><span style={small(c, {color: on ? INK.goldLight : INK.white, opacity: on ? lock : 0.0})}>{on ? 'HIS CHOICE' : ''}</span></div>
              </div>
            );
          })}
        </div>
        {a.note === false ? null : <Rise k={go(c.since, 0.5, DUR.in)} out={out} size={TYPE.small * c.u} font={BODY} weight={500} track={0} style={{marginTop: 6 * c.u}}>{a.note ?? 'How open it is, from 0 to 1'}</Rise>}
      </div>
    </>
  );
};
/** STATS {title?, rows: [{label, value, max, text?}]} : up to four thin bars; the author's figures: name the source in `source` */
const Stats: React.FC<LayerProps> = ({a, c}) => {
  const rows = ((a.rows ?? []) as {label: string; value: number; max?: number; text?: string; gold?: boolean}[]).slice(0, 4), W = Math.min(c.safe.x1 - c.safe.x0, 936 * c.u), out = leave(c), top = Math.max(...rows.map((r) => r.max ?? r.value)), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 8 * c.u;
  return (
    <>
      <Scrim side="top" k={go(c.since, 0, 0.35) * c.k} size={0.3 + rows.length * 0.075} />
      <div style={abs(c.safe.x0, y, {width: W})}>
        {a.title ? <Rise k={go(c.since, 0, DUR.in)} out={out} size={TYPE.chapter * c.u} style={{marginBottom: 22 * c.u}}>{String(a.title).toUpperCase()}</Rise> : null}
        {rows.map((r, i) => {
          const k = go(c.since, 0.14 + i * 0.09, 0.7), gold = r.gold ?? i === 0;
          return (
            <div key={i} style={{marginBottom: 20 * c.u, opacity: go(c.since, 0.1 + i * 0.09, 0.25) * (1 - out)}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}><span style={small(c, {fontSize: TYPE.label * c.u, letterSpacing: '.02em', fontWeight: 600})}>{r.label}</span><span style={anton(58 * c.u, {color: gold ? INK.goldLight : INK.white})}>{r.text ?? r.value}</span></div>
              <div style={{height: 6 * c.u, marginTop: 6 * c.u, background: 'rgba(250,250,247,.22)'}}><div style={{height: '100%', width: `${k * Math.min(1, r.value / (r.max ?? top)) * 100}%`, background: gold ? INK.goldLight : INK.white}} /></div>
            </div>
          );
        })}
        {a.source ? <div style={small(c, {opacity: 0.85 * (1 - out), fontWeight: 500, letterSpacing: 0})}>{a.source}</div> : null}
      </div>
    </>
  );
};
/** REPLAY {label?, y?, speed?} : says that we see it again (capitals of 56 px and the sign that turns back), and at which speed (read from the time map of the shot, not typed). lint.ts asks for it.
 *  opt-in speed: false = no speed readout (a replay that holds a frame would read ×0.0), a number = that readout, fixed */
const Replay: React.FC<LayerProps> = ({a, c}) => {
  const v = typeof a.speed === 'number' ? a.speed : c.shot.speed(), txt = a.speed === false || (typeof a.speed !== 'number' && v > 0.5 && v < 1.15) ? '' : v.toFixed(v < 1 && Math.abs(v * 10 - Math.round(v * 10)) > 0.4 ? 2 : 1), S = 66 * c.u, R = 27 * c.u, k = go(c.since, 0, 0.3), out = leave(c), y = a.y !== undefined ? a.y * c.H : c.safe.y0 + 8 * c.u, P = 2 * Math.PI * R, th = c.since * 2.4;
  return (
    <div style={abs(c.safe.x0, y, {display: 'flex', alignItems: 'center', gap: 20 * c.u, opacity: 1 - out})}>
      <svg width={2 * R + 8 * c.u} height={2 * R + 8 * c.u} style={{overflow: 'visible', filter: 'drop-shadow(0 2px 6px rgba(3,8,20,.7))'}}><g transform={`translate(${R + 4 * c.u} ${R + 4 * c.u}) rotate(${(-th * 180) / Math.PI})`}><circle r={R} fill="none" stroke={INK.goldLight} strokeWidth={4.5 * c.u} strokeDasharray={`${P * 0.78 * k} ${P}`} strokeLinecap="round" /><path d={`M ${R - 11 * c.u} ${-1 * c.u} L ${R} ${-14 * c.u} L ${R + 11 * c.u} ${-1 * c.u} Z`} fill={INK.goldLight} opacity={k} /></g></svg>
      <Rise k={k} size={S}>{(a.label ?? 'REPLAY').toUpperCase()}</Rise>
      {txt ? <Rise k={go(c.since, 0.08, 0.3)} size={S} color={INK.goldLight}><span style={{fontFamily: BODY, fontWeight: 700, fontSize: '.8em', marginRight: '.06em'}}>×</span>{txt}</Rise> : null}
    </div>
  );
};
/** LOWER {title, sub, y?} : lower third for a person, a team or a source */
const Lower: React.FC<LayerProps> = ({a, c}) => {
  const out = leave(c), S = TYPE.chapter * c.u * (a.scale ?? 1), H = S + TYPE.label * c.u * 1.28 + 46 * c.u, y = a.y !== undefined ? a.y * c.H : c.safe.y1 - H;
  return (
    <>
      <Scrim side="bottom" k={go(c.since, 0, 0.35) * c.k * 0.95} size={0.44} />
      <div style={abs(c.safe.x0, y, {display: 'flex', gap: 26 * c.u})}>
        <div style={{width: LINE.bold * c.u, background: INK.gold, transform: `scaleY(${out > 0 ? 1 - out : go(c.since, 0, 0.5, 'io')})`, transformOrigin: 'bottom'}} />
        <div><Rise k={go(c.since, 0.14, DUR.in)} out={out} size={S}>{String(a.title ?? '').toUpperCase()}</Rise>
          <Rise k={go(c.since, 0.22, DUR.in)} out={out} size={TYPE.label * c.u} font={BODY} weight={600} track={0.01} style={{marginTop: 12 * c.u}}>{a.sub ?? ''}</Rise></div>
      </div>
    </>
  );
};
export const GRAPHICS: Record<string, React.FC<LayerProps>> = {score: Score, shotClock: ShotClock, player: Player, lineup: Lineup, heights: Heights, speed: Speed, distance: Distance, possession: Possession, advantage: Advantage, options: Options, stats: Stats, replay: Replay, lower: Lower};
