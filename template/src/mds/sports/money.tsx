// MDS v1 · sports — money: MoneyMagnitude, ContractCard, TransferCard.
// Honesty rule: magnitude comparisons (unit squares, reference amounts) are drawn ONLY when the caller passes them.
import React from 'react';
import {DUR, FONT} from '../core/tokens';
import {clamp01, ramp, stagger} from '../core/motion';
import {Card, enterStyle, Footer, Lbl, Name, Num, SportsBase, Team, TeamMark, textOn, useSports} from './kit';
import {Currency, formatMoney} from './format';

// ------------------------------------------------------------------ MoneyMagnitude
export type MoneyMagnitudeProps = SportsBase & {
  amount: number;
  currency?: Currency;
  /** what the money is: "TOTAL CONTRACT VALUE" */
  label?: string;
  /** unit squares: each square = `unit.amount` (e.g. 1,000,000 = "€1M"). Drawn only when given. */
  unit?: {amount: number; label?: string};
  /** comparison bar against a reference amount (e.g. league salary cap). Drawn only when given. */
  reference?: {amount: number; label: string};
  /** frames for the count-up */
  countDur?: number;
};

/** Big money figure counting up; optional proportional unit squares or a reference bar for magnitude. */
export const MoneyMagnitude: React.FC<MoneyMagnitudeProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {amount, currency = 'EUR', label, unit, reference, countDur = 34} = p;
  const k = ramp(t, 6, countDur, 'enter');
  const v = amount * k;
  const squares = unit ? amount / unit.amount : 0;
  const n = Math.ceil(squares - 1e-9);
  const cols = n <= 20 ? 10 : n <= 60 ? 12 : 16;
  const gap = 8 * u;
  const sq = (width - 72 * u - gap * (cols - 1)) / cols;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        {label && <Lbl size={30 * u} color={pal.textSoft}>{label}</Lbl>}
        <div style={{marginTop: 10 * u}}>
          <Num size={150 * u} color={pal.accent} weight={800}>{formatMoney(k >= 1 ? amount : v, {currency})}</Num>
        </div>
        <div style={{marginTop: 6 * u, fontFamily: FONT.body, fontWeight: 500, fontSize: 26 * u, color: pal.textSoft, fontVariantNumeric: 'tabular-nums', opacity: ramp(t, 6 + countDur - 6, DUR.std)}}>
          {formatMoney(amount, {currency, style: 'full'})}
        </div>
        {unit && n > 0 && n <= 200 && (
          <div style={{marginTop: 28 * u}}>
            <div style={{display: 'flex', flexWrap: 'wrap', gap}}>
              {Array.from({length: n}, (_, i) => {
                const fill = clamp01(squares - i);
                const on = ramp(t, 14 + stagger(i, n, 1, 24), DUR.quick, 'settle');
                return (
                  <div key={i} style={{width: sq, height: sq, borderRadius: 4 * u, background: 'rgba(255,255,255,0.08)', overflow: 'hidden', transform: `scale(${on})`}}>
                    <div style={{width: `${fill * 100}%`, height: '100%', background: pal.accent}} />
                  </div>
                );
              })}
            </div>
            <div style={{marginTop: 14 * u, display: 'flex', alignItems: 'center', gap: 10 * u, opacity: ramp(t, 20, DUR.std)}}>
              <div style={{width: 18 * u, height: 18 * u, borderRadius: 3 * u, background: pal.accent}} />
              <Lbl size={25 * u} color={pal.textSoft} weight={600}>{`= ${unit.label ?? formatMoney(unit.amount, {currency})}`}</Lbl>
            </div>
          </div>
        )}
        {reference && (
          <div style={{marginTop: 30 * u}}>
            {[{lbl: label ?? 'AMOUNT', a: amount, c: pal.accent}, {lbl: reference.label, a: reference.amount, c: 'rgba(255,255,255,0.45)'}].map((r, i) => {
              const mx = Math.max(amount, reference.amount);
              const bk = ramp(t, 16 + i * 4, DUR.slow);
              return (
                <div key={i} style={{marginTop: i ? 16 * u : 0}}>
                  <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: 6 * u}}>
                    <Lbl size={25 * u} color={pal.textSoft} weight={600}>{r.lbl}</Lbl>
                    <Num size={30 * u} color={i ? pal.text : pal.accent}>{formatMoney(r.a, {currency})}</Num>
                  </div>
                  <div style={{height: 14 * u, background: 'rgba(255,255,255,0.07)', borderRadius: 7 * u}}>
                    <div style={{width: `${(r.a / mx) * 100 * bk}%`, height: '100%', background: r.c, borderRadius: 7 * u}} />
                  </div>
                </div>
              );
            })}
          </div>
        )}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ ContractCard
export type ContractCardProps = SportsBase & {
  player: string;
  team: Team;
  /** total value */
  amount: number;
  currency?: Currency;
  years: number;
  /** "2026–2029" */
  span?: string;
  /** "OFFICIAL", "REPORTED" (say which) */
  status?: string;
  /** extra clauses as short lines (only real) */
  details?: string[];
};

/** Contract: team-colour band, player, total value count-up, years and the computed average per year. */
export const ContractCard: React.FC<ContractCardProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {player, team, amount, currency = 'EUR', years, span, status = 'OFFICIAL', details = []} = p;
  const tc = team.color ?? pal.accentDeep;
  const band = ramp(t, 0, DUR.slow);
  const k = ramp(t, 10, 30, 'enter');
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width} pad={0} style={{overflow: 'hidden'}}>
        <div style={{height: 112 * u, background: tc, display: 'flex', alignItems: 'center', gap: 20 * u, padding: `0 ${36 * u}px`, clipPath: `inset(0 ${(1 - band) * 100}% 0 0)`}}>
          <TeamMark team={team} size={64 * u} pal={pal} />
          <Name size={40 * u} color={textOn(tc)} style={{flex: 1}}>{team.name}</Name>
          <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 26 * u, letterSpacing: '0.12em', color: textOn(tc), border: `${1.5 * u}px solid ${textOn(tc)}`, borderRadius: 4 * u, padding: `${4 * u}px ${10 * u}px`}}>{status}</span>
        </div>
        <div style={{padding: 36 * u}}>
          <div style={{opacity: ramp(t, 6, DUR.std)}}><Name size={64 * u} color={pal.text}>{player}</Name></div>
          <div style={{display: 'flex', alignItems: 'flex-end', gap: 36 * u, marginTop: 26 * u}}>
            <div style={{flex: 1}}>
              <Lbl size={25 * u} color={pal.textSoft}>TOTAL VALUE</Lbl>
              <div style={{marginTop: 8 * u}}><Num size={110 * u} color={pal.accent} weight={800}>{formatMoney(k >= 1 ? amount : amount * k, {currency})}</Num></div>
            </div>
            <div style={{textAlign: 'right'}}>
              <Lbl size={25 * u} color={pal.textSoft}>YEARS</Lbl>
              <div style={{marginTop: 8 * u}}><Num size={80 * u} color={pal.text}>{years}</Num></div>
            </div>
          </div>
          <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 22 * u, paddingTop: 18 * u, borderTop: `1px solid ${pal.line}`, opacity: ramp(t, 30, DUR.std)}}>
            <Lbl size={28 * u} color={pal.textSoft} weight={600}>{span ?? ''}</Lbl>
            <Lbl size={28 * u} color={pal.text} weight={600}>{`AVG ${formatMoney(amount / Math.max(1, years), {currency})} / YEAR`}</Lbl>
          </div>
          {details.map((d, i) => (
            <div key={i} style={{marginTop: 10 * u, fontFamily: FONT.body, fontSize: 29 * u, color: pal.textSoft, opacity: ramp(t, 34 + i * 3, DUR.std)}}>{d}</div>
          ))}
          <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
        </div>
      </Card>
    </div>
  );
};

// ------------------------------------------------------------------ TransferCard
export type TransferCardProps = SportsBase & {
  player: string;
  from: Team;
  to: Team;
  /** optional fee; omitted = not shown (never guessed) */
  fee?: number;
  currency?: Currency;
  /** "OFFICIAL", "LOAN", "FREE AGENT" */
  status?: string;
  date?: string;
};

/** Transfer: from-club and to-club colour blocks, a travelling arrow between them, player name and optional fee. */
export const TransferCard: React.FC<TransferCardProps> = (p) => {
  const {pal, width, u, L, t} = useSports(p, 820, DUR.std);
  const {player, from, to, fee, currency = 'EUR', status, date} = p;
  const fc = from.color ?? pal.surface, tc = to.color ?? pal.accentDeep;
  const aK = ramp(t, 8, DUR.std);
  const bK = ramp(t, 22, DUR.std);
  const arrow = ramp(t, 12, DUR.slow, 'move');
  const block = (tm: Team, col: string, kk: number, right: boolean) => (
    <div style={{flex: 1, height: 230 * u, borderRadius: 12 * u, background: col, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 14 * u, opacity: right ? kk : 0.55 + 0.45 * kk,
      transform: `translateX(${(1 - kk) * (right ? 40 : -40) * u}px)`, border: `${1.5 * u}px solid rgba(255,255,255,0.16)`}}>
      <TeamMark team={{...tm, color: col}} size={76 * u} pal={pal} shape="circle" />
      <Name size={34 * u} color={textOn(col)} style={{textAlign: 'center', padding: `0 ${12 * u}px`, lineHeight: 1.05}}>{tm.name}</Name>
      <Lbl size={22 * u} color={textOn(col)} style={{opacity: 0.8}}>{right ? 'TO' : 'FROM'}</Lbl>
    </div>
  );
  const aw = 120 * u;
  return (
    <div style={{...enterStyle(L, u), ...p.style}}>
      <Card u={u} pal={pal} width={width}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          {status ? <Lbl size={30 * u} color={pal.accent}>{status}</Lbl> : <span />}
          {date && <Lbl size={25 * u} color={pal.textSoft} weight={600}>{date}</Lbl>}
        </div>
        <div style={{margin: `${12 * u}px 0 ${26 * u}px`, opacity: ramp(t, 4, DUR.std)}}><Name size={66 * u} color={pal.text}>{player}</Name></div>
        <div style={{display: 'flex', alignItems: 'center'}}>
          {block(from, fc, aK, false)}
          <div style={{width: aw, flex: 'none', display: 'flex', justifyContent: 'center'}}>
            <svg width={aw} height={60 * u} viewBox="0 0 120 60" style={{overflow: 'visible'}}>
              <line x1={14} y1={30} x2={14 + 84 * arrow} y2={30} stroke={pal.accent} strokeWidth={6} strokeLinecap="round" />
              <path d="M -16 -16 L 0 0 L -16 16" transform={`translate(${14 + 90 * arrow} 30)`} fill="none" stroke={pal.accent} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={clamp01(arrow * 3)} />
            </svg>
          </div>
          {block(to, tc, bK, true)}
        </div>
        {fee !== undefined && (
          <div style={{marginTop: 26 * u, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', opacity: ramp(t, 30, DUR.std)}}>
            <Lbl size={28 * u} color={pal.textSoft}>FEE</Lbl>
            <Num size={64 * u} color={pal.accent}>{formatMoney(fee * ramp(t, 30, 24), {currency})}</Num>
          </div>
        )}
        <Footer u={u} pal={pal} source={p.source} sample={p.sample} />
      </Card>
    </div>
  );
};
