// E2A Weekly V2 — editorial stats & text library. Every element is timed to the exact spoken word (episode anchors),
// lives in the graphics zone (y 300–1290) so it never collides with subtitles (1360–1530), and uses 3 type levels:
//   L1 display (Anton, 120–260 px, one idea) · L2 label (Inter 800, 30–44 px, caps) · L3 meta (Inter 600, 20–24 px).
// Brand: navy / gold / white; story accent only for small marks (bars, chips, lights). Red only for defence errors.
import React from 'react';
import {C, DISPLAY, BODY, W, clamp01, prog, easeOut, easeInOut} from '../kit';

export type Fx = {kind: string; at: number; until?: number; [k: string]: any};
type P = {fx: Fx; t: number; accent: string};

const shadow = '0 4px 18px rgba(0,0,0,0.55)';
const L2: React.CSSProperties = {fontFamily: BODY, fontWeight: 800, letterSpacing: 4, textTransform: 'uppercase'};
const L3: React.CSSProperties = {fontFamily: BODY, fontWeight: 600, letterSpacing: 1.5};

const local = (fx: Fx, t: number) => t - fx.at;
const out = (fx: Fx, t: number) => (fx.until != null ? 1 - prog(t, fx.until - 0.18, fx.until, easeInOut) : 1);

/** L1 headline: per-line mask reveal (from below), optional kicker (L2) and gold words. */
const Headline: React.FC<P> = ({fx, t, accent}) => {
  const tt = local(fx, t); const o = out(fx, t);
  const size = fx.size ?? 150; const y = fx.y ?? 330; const hl: string[] = fx.hl ?? [];
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: y, textAlign: fx.align ?? 'left', opacity: o}}>
      {fx.kicker && (
        <div style={{...L2, fontSize: 30, color: fx.kickerColor ?? accent, opacity: prog(tt, 0, 0.2), marginBottom: 6, textShadow: shadow}}>{fx.kicker}</div>
      )}
      {(fx.lines as string[]).map((ln, i) => {
        const p = prog(tt, 0.05 + i * 0.09, 0.33 + i * 0.09);
        return (
          <div key={i} style={{overflow: 'hidden', lineHeight: 0.98}}>
            <div style={{fontFamily: DISPLAY, fontSize: size, color: C.white, transform: `translateY(${(1 - p) * 105}%)`, textShadow: shadow}}>
              {ln.split(' ').map((w, j) => (
                <span key={j} style={{color: hl.includes(w) ? C.gold : C.white}}>{w}{j < ln.split(' ').length - 1 ? ' ' : ''}</span>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** L1 number that counts up exactly while it is spoken (never overshoots), with prefix/suffix and an L2 label. */
const Count: React.FC<P> = ({fx, t, accent}) => {
  const tt = local(fx, t); const o = out(fx, t);
  const dur = fx.dur ?? 0.7; const v = fx.value as number;
  const p = easeOut(clamp01(tt / dur));
  const n = Math.round(v * p);
  const txt = fx.comma ? n.toLocaleString('en-US') : String(n);
  const e = prog(tt, 0, 0.18);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 420, textAlign: fx.align ?? 'left', opacity: o * e,
      transform: `translateY(${(1 - e) * 20}px)`}}>
      {fx.kicker && <div style={{...L2, fontSize: 30, color: accent, textShadow: shadow}}>{fx.kicker}</div>}
      <div style={{fontFamily: DISPLAY, fontSize: fx.size ?? 230, lineHeight: 0.95, color: fx.color ?? C.white, textShadow: shadow, whiteSpace: 'nowrap'}}>
        <span style={{color: C.gold}}>{fx.prefix ?? ''}</span>{txt}<span style={{color: C.gold}}>{fx.suffix ?? ''}</span>
      </div>
      {fx.label && <div style={{...L2, fontSize: fx.labelSize ?? 40, color: C.white, marginTop: 6, textShadow: shadow,
        opacity: prog(tt, dur * 0.6, dur * 0.6 + 0.25)}}>{fx.label}</div>}
    </div>
  );
};

/** Chips that appear one by one at their own spoken word (e.g. "2 FIRST-ROUND PICKS"). */
const Chips: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 760, display: 'flex', flexDirection: fx.dir ?? 'column', gap: 14,
      alignItems: 'flex-start', opacity: o}}>
      {(fx.items as any[]).map((it, i) => {
        const p = prog(t, it.at, it.at + 0.26);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 16, opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
            <div style={{width: 10, height: 54, background: it.color ?? accent}} />
            <div style={{fontFamily: DISPLAY, fontSize: it.size ?? 64, color: C.white, lineHeight: 1, textShadow: shadow}}>
              {it.big && <span style={{color: C.gold}}>{it.big} </span>}{it.text}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Real all-time ladder: the player row climbs rank by rank at the spoken words; other rows shift down. */
const Ladder: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t); const tt = local(fx, t);
  const rows: {name: string}[] = fx.rows;                          // order BEFORE the climb, top = best rank
  const first = fx.firstRank as number;                            // rank of rows[0]
  const me = fx.player as string; const steps: {at: number}[] = fx.steps;  // each step = one place up
  const meIdx0 = rows.findIndex((r) => r.name === me);
  let climbed = 0; steps.forEach((s) => { climbed += prog(t, s.at, s.at + 0.35, easeInOut); });
  const rowH = 104; const y0 = fx.y ?? 470;
  const e = prog(tt, 0, 0.3);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: y0, opacity: o * e}}>
      <div style={{...L2, fontSize: 28, color: C.white, marginBottom: 12, textShadow: shadow, borderLeft: `6px solid ${accent}`, paddingLeft: 12}}>{fx.title}</div>
      <div style={{position: 'relative', height: rows.length * rowH}}>
        {rows.map((r, i) => {
          const isMe = r.name === me;
          let pos = i;
          if (isMe) pos = meIdx0 - climbed;
          else if (i < meIdx0 && i >= meIdx0 - steps.length) pos = i + clamp01(climbed - (meIdx0 - 1 - i));
          const rank = first + Math.round(pos);
          const enter = prog(tt, 0.05 + i * 0.06, 0.35 + i * 0.06);
          return (
            <div key={r.name} style={{position: 'absolute', left: 0, right: 0, top: pos * rowH, height: rowH - 14, display: 'flex',
              alignItems: 'center', gap: 22, paddingLeft: 18, background: isMe ? 'rgba(201,162,77,0.95)' : 'rgba(6,18,42,0.72)',
              borderLeft: `6px solid ${isMe ? C.white : accent}`, opacity: enter, transform: `translateX(${(1 - enter) * -60}px)`,
              zIndex: isMe ? 2 : 1, boxShadow: isMe ? '0 10px 30px rgba(0,0,0,0.45)' : undefined}}>
              <div style={{fontFamily: DISPLAY, fontSize: 58, width: 96, color: isMe ? C.navy : C.gold}}>{rank}</div>
              <div style={{fontFamily: DISPLAY, fontSize: 54, color: isMe ? C.navy : C.white, letterSpacing: 1}}>{r.name}</div>
            </div>
          );
        })}
      </div>
      {fx.note && <div style={{...L3, fontSize: 22, color: 'rgba(255,255,255,0.75)', marginTop: 10, textShadow: shadow,
        opacity: fx.noteAt != null ? prog(t, fx.noteAt, fx.noteAt + 0.3) : 1}}>{fx.note}</div>}
    </div>
  );
};

/** Week of real results as a vertical streak: each row lights in at its time; badge with the streak count. */
const Results: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t); const tt = local(fx, t);
  const games: any[] = fx.games;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 520, opacity: o}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 18, opacity: prog(tt, 0, 0.25)}}>
        <div style={{fontFamily: DISPLAY, fontSize: 200, lineHeight: 0.9, color: C.white, textShadow: shadow}}>{fx.big}</div>
        <div style={{...L2, fontSize: 40, color: C.gold, textShadow: shadow, lineHeight: 1.1}}>{fx.bigLabel}</div>
      </div>
      <div style={{display: 'flex', gap: 8, margin: '14px 0 18px'}}>
        {Array.from({length: fx.lights ?? 0}).map((_, i) => {
          const p = prog(t, (fx.lightsAt ?? fx.at) + i * 0.05, (fx.lightsAt ?? fx.at) + i * 0.05 + 0.15);
          return <div key={i} style={{flex: 1, height: 14, background: p > 0.5 ? accent : 'rgba(255,255,255,0.22)', boxShadow: p > 0.5 ? `0 0 14px ${accent}` : undefined}} />;
        })}
      </div>
      <div style={{...L3, fontSize: 22, color: 'rgba(255,255,255,0.75)', marginBottom: 8, opacity: prog(t, games[0].at - 0.1, games[0].at + 0.2)}}>{fx.title}</div>
      {games.map((g, i) => {
        const p = prog(t, g.at, g.at + 0.25);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 16, height: 66, marginBottom: 6, paddingLeft: 16,
            background: g.hl ? 'rgba(201,162,77,0.92)' : 'rgba(6,18,42,0.74)', opacity: p, transform: `translateX(${(1 - p) * 50}px)`}}>
            <div style={{fontFamily: DISPLAY, fontSize: 40, width: 46, color: g.hl ? C.navy : accent}}>W</div>
            <div style={{fontFamily: DISPLAY, fontSize: 40, color: g.hl ? C.navy : C.white, flex: 1}}>{g.text}</div>
            <div style={{...L3, fontSize: 22, color: g.hl ? C.navy : 'rgba(255,255,255,0.7)', paddingRight: 18}}>{g.date}</div>
          </div>
        );
      })}
    </div>
  );
};

/** Three stats in a row, each one appearing exactly on its spoken number. */
const TriStat: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t);
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: fx.y ?? 760, display: 'flex', justifyContent: 'space-between', opacity: o}}>
      {(fx.stats as any[]).map((s, i) => {
        const p = prog(t, s.at, s.at + 0.22);
        const n = Math.round(s.v * easeOut(clamp01((t - s.at) / 0.45)));
        const pulse = s.pulseAt != null ? 1 + 0.08 * Math.sin(Math.PI * clamp01((t - s.pulseAt) / 0.35)) : 1;
        return (
          <div key={i} style={{width: 300, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 30}px) scale(${pulse})`}}>
            <div style={{fontFamily: DISPLAY, fontSize: 200, lineHeight: 0.95, color: s.gold ? C.gold : C.white, textShadow: shadow}}>{n}</div>
            <div style={{height: 6, background: accent, margin: '6px 40px 10px'}} />
            <div style={{...L2, fontSize: 36, color: C.white, textShadow: shadow}}>{s.l}</div>
          </div>
        );
      })}
    </div>
  );
};

/** Universal scoreboard (any league): rolling scores, winner bright, status + competition line. */
const Score: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t); const tt = local(fx, t);
  const e = prog(tt, 0, 0.3); const roll = easeOut(clamp01((tt - 0.1) / 0.7));
  const rows = [fx.a, fx.b];
  const winner = fx.a.s > fx.b.s ? 0 : 1;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 560, opacity: o * e, transform: `translateY(${(1 - e) * 24}px)`}}>
      <div style={{...L2, fontSize: 26, color: accent, marginBottom: 10, textShadow: shadow}}>{fx.comp}</div>
      {rows.map((r, i) => (
        <div key={i} style={{display: 'flex', alignItems: 'center', height: 112, marginBottom: 8, paddingLeft: 22,
          background: i === winner ? 'rgba(6,18,42,0.86)' : 'rgba(6,18,42,0.6)', borderLeft: `8px solid ${i === winner ? C.gold : 'rgba(255,255,255,0.25)'}`}}>
          <div style={{fontFamily: DISPLAY, fontSize: 60, flex: 1, color: i === winner ? C.white : 'rgba(255,255,255,0.6)'}}>{r.name}</div>
          <div style={{fontFamily: DISPLAY, fontSize: 96, width: 220, textAlign: 'right', paddingRight: 26, color: i === winner ? C.gold : 'rgba(255,255,255,0.6)'}}>
            {Math.round(r.s * roll)}
          </div>
        </div>
      ))}
      <div style={{...L3, fontSize: 22, color: 'rgba(255,255,255,0.75)', marginTop: 6}}>{fx.status}</div>
      {fx.badge && (
        <div style={{display: 'inline-block', marginTop: 16, padding: '8px 18px', background: C.gold, color: C.navy, fontFamily: DISPLAY, fontSize: 48,
          opacity: prog(t, fx.badgeAt ?? fx.at + 0.6, (fx.badgeAt ?? fx.at + 0.6) + 0.2),
          transform: `scale(${0.9 + 0.1 * prog(t, fx.badgeAt ?? fx.at + 0.6, (fx.badgeAt ?? fx.at + 0.6) + 0.25)})`, transformOrigin: 'left center'}}>
          {fx.badge}
        </div>
      )}
    </div>
  );
};

/** Value racing a record marker (e.g. 37 assists vs the EuroLeague record 38). */
const RecordBar: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t); const tt = local(fx, t);
  const max = fx.max ?? fx.record * 1.1; const wpx = W - 140;
  const fill = easeOut(clamp01((tt - 0.1) / 0.8)) * fx.value / max;
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 900, opacity: o * prog(tt, 0, 0.2)}}>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 16}}>
        <div style={{fontFamily: DISPLAY, fontSize: 150, lineHeight: 0.95, color: C.white, textShadow: shadow}}>{Math.round(fx.value * fill * max / fx.value)}</div>
        <div style={{...L2, fontSize: 40, color: C.white, textShadow: shadow}}>{fx.label}</div>
      </div>
      <div style={{position: 'relative', height: 30, marginTop: 10, background: 'rgba(255,255,255,0.18)'}}>
        <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: wpx * fill, background: accent}} />
        <div style={{position: 'absolute', left: wpx * fx.record / max - 3, top: -16, width: 6, height: 62, background: C.gold,
          opacity: prog(t, fx.recordAt ?? fx.at + 0.5, (fx.recordAt ?? fx.at + 0.5) + 0.2)}} />
      </div>
      <div style={{...L3, fontSize: 24, color: C.gold, marginTop: 14, textAlign: 'right', textShadow: shadow,
        opacity: prog(t, fx.recordAt ?? fx.at + 0.5, (fx.recordAt ?? fx.at + 0.5) + 0.25)}}>{fx.recordLabel}</div>
    </div>
  );
};

/** Season turnaround: from record A, N lights (real wins) to record B. */
const Turnaround: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t); const tt = local(fx, t);
  const lit = (fx.wins as number);
  const toP = prog(t, fx.toAt, fx.toAt + 0.3);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 470, opacity: o}}>
      <div style={{...L2, fontSize: 28, color: accent, opacity: prog(tt, 0, 0.2), textShadow: shadow}}>{fx.kicker}</div>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 26}}>
        <div style={{fontFamily: DISPLAY, fontSize: 210, lineHeight: 0.95, color: toP > 0.5 ? 'rgba(255,255,255,0.4)' : C.white, textShadow: shadow,
          opacity: prog(tt, 0, 0.25), textDecoration: toP > 0.5 ? 'line-through' : 'none', textDecorationThickness: 10}}>{fx.from}</div>
        <div style={{...L3, fontSize: 26, color: 'rgba(255,255,255,0.8)'}}>{fx.fromLabel}</div>
      </div>
      <div style={{display: 'flex', gap: 10, margin: '18px 0'}}>
        {(fx.games as string[]).map((g, i) => {
          const p = prog(t, fx.lightsAt + i * 0.1, fx.lightsAt + i * 0.1 + 0.18);
          return (
            <div key={i} style={{flex: 1, height: 96, background: p > 0.5 ? C.gold : 'rgba(255,255,255,0.15)', display: 'flex', alignItems: 'center',
              justifyContent: 'center', transform: `scaleY(${0.6 + 0.4 * p})`}}>
              <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 20, color: C.navy, opacity: p}}>{g}</div>
            </div>
          );
        })}
      </div>
      <div style={{...L3, fontSize: 24, color: C.white, opacity: prog(t, fx.lightsAt, fx.lightsAt + 0.3), textShadow: shadow}}>{lit} STRAIGHT WINS</div>
      <div style={{display: 'flex', alignItems: 'baseline', gap: 26, marginTop: 8, opacity: toP, transform: `translateY(${(1 - toP) * 30}px)`}}>
        <div style={{fontFamily: DISPLAY, fontSize: 210, lineHeight: 0.95, color: C.gold, textShadow: shadow}}>{fx.to}</div>
        <div style={{...L3, fontSize: 26, color: 'rgba(255,255,255,0.8)'}}>{fx.toLabel}</div>
      </div>
    </div>
  );
};

/** Announcement card (future events clearly labelled): stacked facts, each at its spoken word. */
const Facts: React.FC<P> = ({fx, t, accent}) => {
  const o = out(fx, t); const tt = local(fx, t);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: fx.y ?? 420, opacity: o}}>
      {fx.kicker && <div style={{display: 'inline-block', padding: '6px 14px', background: accent, ...L2, fontSize: 26, color: C.navy,
        opacity: prog(tt, 0, 0.2)}}>{fx.kicker}</div>}
      {(fx.items as any[]).map((it, i) => {
        const p = prog(t, it.at, it.at + 0.28);
        return (
          <div key={i} style={{display: 'flex', alignItems: 'baseline', gap: 20, marginTop: 24, opacity: p, transform: `translateY(${(1 - p) * 26}px)`,
            borderBottom: '2px solid rgba(255,255,255,0.18)', paddingBottom: 8}}>
            <div style={{fontFamily: DISPLAY, fontSize: it.size ?? 150, lineHeight: 0.95, color: it.gold ? C.gold : C.white, textShadow: shadow, minWidth: it.w ?? 0}}>{it.big}</div>
            <div style={{...L2, fontSize: it.labelSize ?? 36, color: C.white, textShadow: shadow, lineHeight: 1.1}}>{it.text}</div>
          </div>
        );
      })}
      {fx.note && <div style={{...L3, fontSize: 22, color: 'rgba(255,255,255,0.72)', marginTop: 12, opacity: prog(tt, 0.3, 0.6)}}>{fx.note}</div>}
    </div>
  );
};

/** Discreet competition / context label (L3) — top-left under the series bug. */
const Label: React.FC<P> = ({fx, t, accent}) => {
  const p = prog(local(fx, t), 0, 0.25) * out(fx, t);
  return (
    <div style={{position: 'absolute', left: 70, top: fx.y ?? 262, display: 'flex', alignItems: 'center', gap: 12, opacity: p,
      transform: `translateX(${(1 - p) * -20}px)`}}>
      <div style={{width: 6, height: 30, background: accent}} />
      <div style={{...L2, fontSize: 24, color: C.white, textShadow: shadow}}>{fx.text}</div>
    </div>
  );
};

/** Source line (L3). */
const Source: React.FC<P> = ({fx, t}) => (
  <div style={{position: 'absolute', left: 70, top: 1318, ...L3, fontSize: 18, color: 'rgba(255,255,255,0.62)', textShadow: '0 1px 4px rgba(0,0,0,0.9)',
    opacity: prog(local(fx, t), 0.1, 0.4) * out(fx, t)}}>{fx.text}</div>
);

export const FX: Record<string, React.FC<P>> = {
  headline: Headline, count: Count, chips: Chips, ladder: Ladder, results: Results, tristat: TriStat, score: Score,
  recordbar: RecordBar, turnaround: Turnaround, facts: Facts, label: Label, source: Source,
};
