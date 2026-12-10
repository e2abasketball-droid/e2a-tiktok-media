// EuroLeague new fouls (2026-12-05): LOCAL screen graphics for this video only (used by the local Tactical3DNF copy).
// Pure functions of age (seek-safe). Brand: navy #0B1C3D, gold #C9A24D, white; semantic orange = DISRUPTIVE,
// red = FLAGRANT. Display font Anton, body Inter. The official EuroLeague logo is shown as delivered (white plate, no
// recolour, no crop of the mark).
import React from 'react';
import {Img, staticFile} from 'remotion';

const NAVY = '#0B1C3D', GOLD = '#C9A24D', WHITE = '#FFFFFF';
export const ORANGE = '#F28C28', RED = '#E5483A';
const ANTON = 'Anton, Impact, sans-serif', INTER = 'Inter, sans-serif';
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const eio = (x: number) => {
  const u = clamp(x);
  return u * u * (3 - 2 * u);
};
const fade = (age: number, dur: number, fin = 0.2, fout = 0.22) => Math.min(eo(age / fin), eo((dur - age) / fout));
const TONE: Record<string, string> = {orange: ORANGE, red: RED, gold: GOLD, white: WHITE};
const EL_LOGO = {src: 'newfouls/euroleague.png', w: 792, h: 204};

export const ELPlate: React.FC<{h: number; u?: number}> = ({h, u = 1}) => {
  const ih = h - 18;
  const iw = (EL_LOGO.w / EL_LOGO.h) * ih;
  return (
    <div data-qc="logo" style={{height: h, padding: '9px 16px', boxSizing: 'border-box', borderRadius: 14, background: '#FFFFFF', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 10px 28px rgba(0,0,0,0.45)', transform: `scale(${(0.9 + 0.1 * u).toFixed(4)})`}}>
      <Img src={staticFile(EL_LOGO.src)} style={{height: ih, width: iw, objectFit: 'contain'}} />
    </div>
  );
};

/** HOOK: "UNSPORTSMANLIKE FOUL" label, struck through at strikeAt (red line drawn left -> right, text dims) */
export const NFStrike: React.FC<{age: number; dur: number; y: number; strikeAt: number}> = ({age, dur, y, strikeAt}) => {
  const u = eo(age / 0.18);
  const s = eio((age - strikeAt) / 0.22);
  const k = 0.9 + 0.1 * u + 0.04 * Math.max(0, 1 - Math.abs(age - strikeAt - 0.22) / 0.12);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: fade(age, dur, 0.12)}}>
      <div data-qc="stamp" style={{position: 'relative', transform: `scale(${k.toFixed(3)})`, padding: '14px 34px 10px', borderRadius: 18, background: 'rgba(11,28,61,0.9)', border: `3px solid ${GOLD}`, boxShadow: '0 14px 36px rgba(0,0,0,0.5)'}}>
        <div style={{font: `800 30px ${INTER}`, color: GOLD, letterSpacing: 6, textAlign: 'center', opacity: 1 - 0.5 * s}}>THE OLD RULE</div>
        <div style={{font: `400 92px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.05, paddingTop: 2, opacity: 1 - 0.45 * s}}>UNSPORTSMANLIKE FOUL</div>
        <div style={{position: 'absolute', left: 18, top: '58%', height: 12, borderRadius: 6, width: `calc(${(s * 100).toFixed(1)}% - 36px)`, background: RED, boxShadow: `0 0 22px ${RED}`, transform: 'rotate(-4deg)', transformOrigin: 'left center'}} />
      </div>
    </div>
  );
};

/** season tag: EuroLeague logo plate + "2026-27 RULES"; optional small date chip under it (FIBA rulebook date) */
export const NFSeason: React.FC<{age: number; dur: number; y: number; text?: string; date?: string; dateAt?: number}> = ({age, dur, y, text = '2026–27 SEASON', date, dateAt = 0.5}) => {
  const u = eo(age / 0.3);
  const d = date ? eo((age - dateAt) / 0.3) : 0;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: fade(age, dur)}}>
      <div data-qc="stamp" style={{display: 'flex', alignItems: 'center', gap: 22, padding: '10px 28px 10px 10px', borderRadius: 18, background: 'rgba(11,28,61,0.9)', border: `2px solid ${GOLD}`, boxShadow: '0 12px 30px rgba(0,0,0,0.45)', clipPath: `inset(0 ${((1 - u) * 100).toFixed(1)}% 0 0 round 18px)`}}>
        <ELPlate h={84} u={u} />
        <span style={{font: `400 64px ${ANTON}`, color: WHITE, letterSpacing: 3, paddingTop: 4}}>{text}</span>
      </div>
      {date && d > 0 && (
        <div data-qc="stamp" style={{opacity: d, transform: `translateY(${((1 - d) * 14).toFixed(1)}px)`, padding: '7px 18px', borderRadius: 10, background: 'rgba(11,28,61,0.82)', border: '1px solid rgba(255,255,255,0.25)', font: `800 30px ${INTER}`, color: WHITE, letterSpacing: 1.5}}>
          {date}
        </div>
      )}
    </div>
  );
};

/** the two new categories: left DISRUPTIVE (orange), right FLAGRANT (red); each card enters at its own time */
export const NFCats: React.FC<{age: number; dur: number; y: number; leftAt: number; rightAt: number}> = ({age, dur, y, leftAt, rightAt}) => {
  const card = (text: string, col: string, at: number, i: number) => {
    const v = age - at;
    if (v < 0) return <div key={i} style={{width: 470}} />;
    const k = 0.8 + 0.2 * eo(v / 0.16) + 0.04 * Math.max(0, 1 - Math.abs(v - 0.18) / 0.1);
    return (
      <div key={i} style={{width: 470, display: 'flex', justifyContent: 'center', opacity: eo(v / 0.12)}}>
        <div data-qc="stamp" style={{transform: `scale(${k.toFixed(3)}) translateY(${((1 - eo(v / 0.2)) * 30).toFixed(1)}px)`, padding: '12px 26px 8px', borderRadius: 16, background: 'rgba(11,28,61,0.92)', border: `4px solid ${col}`, boxShadow: `0 0 30px ${col}77, 0 14px 30px rgba(0,0,0,0.5)`, textAlign: 'center'}}>
          <div style={{font: `800 26px ${INTER}`, color: col, letterSpacing: 5}}>{i === 0 ? 'CATEGORY 1' : 'CATEGORY 2'}</div>
          <div style={{font: `400 80px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.05}}>{text}</div>
        </div>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: y, display: 'flex', justifyContent: 'space-between', opacity: fade(age, dur)}}>
      {[card('DISRUPTIVE', ORANGE, leftAt, 0), card('FLAGRANT', RED, rightAt, 1)]}
    </div>
  );
};

/** classification label of a contact: big word in the semantic colour + optional secondary line */
export const NFLabel: React.FC<{age: number; dur: number; y: number; text: string; tone: 'orange' | 'red'; sub?: string; subAt?: number}> = ({age, dur, y, text, tone, sub, subAt = 0.3}) => {
  const col = TONE[tone];
  const k = 0.82 + 0.18 * eo(age / 0.16) + 0.05 * Math.max(0, 1 - Math.abs(age - 0.2) / 0.1);
  const s = sub ? eo((age - subAt) / 0.25) : 0;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: fade(age, dur, 0.1)}}>
      <div data-qc="stamp" style={{transform: `scale(${k.toFixed(3)})`, padding: '8px 30px 4px', borderRadius: 16, background: col, boxShadow: `0 0 34px ${col}88, 0 12px 28px rgba(0,0,0,0.45)`}}>
        <span style={{font: `400 96px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.08}}>{text}</span>
      </div>
      {sub && s > 0 && (
        <div data-qc="stamp" style={{marginTop: 14, opacity: s, padding: '8px 22px', borderRadius: 12, background: 'rgba(11,28,61,0.9)', border: `2px solid ${col}`, color: WHITE, font: `900 38px ${INTER}`, letterSpacing: 2}}>{sub}</div>
      )}
    </div>
  );
};

/** split-screen heads: DISRUPTIVE (left) / FLAGRANT (right), then the shared penalty banner and the GD row */
export const NFPenalty: React.FC<{age: number; dur: number; y: number; ftAt: number; gdAt: number; gdY: number; note?: string; noteAt?: number}> = ({age, dur, y, ftAt, gdAt, gdY, note, noteAt = 0}) => {
  const a = fade(age, dur, 0.22);
  const head = (text: string, col: string, i: number) => (
    <div key={i} style={{width: 540, display: 'flex', justifyContent: 'center'}}>
      <div data-qc="stamp" style={{padding: '8px 22px 4px', borderRadius: 14, background: 'rgba(11,28,61,0.92)', border: `4px solid ${col}`, boxShadow: `0 0 24px ${col}66`, font: `400 66px ${ANTON}`, color: WHITE, letterSpacing: 2, transform: `translateY(${((1 - eo((age - 0.08 * i) / 0.3)) * -30).toFixed(1)}px)`}}>{text}</div>
    </div>
  );
  const f = age - ftAt;
  const fk = f < 0 ? 0 : 0.86 + 0.14 * eo(f / 0.18);
  const g = age - gdAt;
  const gd = (yes: boolean, col: string, i: number) => {
    const v = g - 0.12 * i;
    const k = v < 0 ? 0 : 0.85 + 0.15 * eo(v / 0.16) + 0.05 * Math.max(0, 1 - Math.abs(v - 0.18) / 0.1);
    return (
      <div key={i} style={{width: 540, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: v < 0 ? 0 : eo(v / 0.12)}}>
        <div data-qc="stamp" style={{transform: `scale(${k.toFixed(3)})`, display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '10px 18px 8px', borderRadius: 16, background: yes ? col : 'rgba(11,28,61,0.92)', border: `3px solid ${yes ? '#FFFFFF' : 'rgba(255,255,255,0.45)'}`, boxShadow: yes ? `0 0 34px ${col}99` : '0 10px 24px rgba(0,0,0,0.45)'}}>
          <div style={{font: `900 25px ${INTER}`, color: WHITE, letterSpacing: 1.5, textAlign: 'center', lineHeight: 1.2}}>COUNTS TOWARD<br />DISQUALIFICATION</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 4}}>
            <svg width={56} height={56} viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="#FFFFFF" />
              {yes ? <path d="M11 21 L17.5 27 L29 14" stroke={col} strokeWidth="5" fill="none" strokeLinecap="round" strokeLinejoin="round" /> : <path d="M13 13 L27 27 M27 13 L13 27" stroke={NAVY} strokeWidth="5" strokeLinecap="round" />}
            </svg>
            <span style={{font: `400 74px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.05, paddingTop: 4}}>{yes ? 'YES' : 'NO'}</span>
          </div>
        </div>
      </div>
    );
  };
  const n = note ? eo((age - noteAt) / 0.3) : 0;
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', opacity: a}}>{[head('DISRUPTIVE', ORANGE, 0), head('FLAGRANT', RED, 1)]}</div>
      {f >= 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: y + 150, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a * (g > 0 ? 1 - 0.0 * eo(g / 0.3) : 1)}}>
          <div data-qc="stamp" style={{transform: `scale(${fk.toFixed(3)})`, display: 'flex', alignItems: 'center', gap: 20, padding: '12px 30px 8px', borderRadius: 18, background: GOLD, boxShadow: `0 0 30px ${GOLD}88, 0 14px 30px rgba(0,0,0,0.5)`}}>
            <svg width={66} height={66} viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill={NAVY} /><text x="20" y="27.5" textAnchor="middle" fontFamily="Anton, Impact, sans-serif" fontSize="22" fill="#FFFFFF">FT</text></svg>
            <span style={{font: `400 58px ${ANTON}`, color: NAVY, letterSpacing: 1.5, lineHeight: 1.05}}>2 FREE THROWS + POSSESSION</span>
          </div>
        </div>
      )}
      {g >= 0 && <div style={{position: 'absolute', left: 0, right: 0, top: gdY, display: 'flex', opacity: a}}>{[gd(false, ORANGE, 0), gd(true, RED, 1)]}</div>}
      {note && n > 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: gdY + 196, display: 'flex', justifyContent: 'center', opacity: a * n}}>
          <div data-qc="stamp" style={{padding: '6px 16px', borderRadius: 10, background: 'rgba(11,28,61,0.85)', font: `700 26px ${INTER}`, color: 'rgba(255,255,255,0.92)', letterSpacing: 0.5, textAlign: 'center', maxWidth: 940}}>{note}</div>
        </div>
      )}
    </>
  );
};

/** disqualification counter: a player silhouette with two flagrant markers; at outAt the silhouette fades and
 *  DISQUALIFIED lands. ticks = ages of FLAGRANT 1 / FLAGRANT 2. */
export const NFCounter: React.FC<{age: number; dur: number; y: number; ticks: [number, number]; outAt: number; rule?: string}> = ({age, dur, y, ticks, outAt, rule}) => {
  const a = fade(age, dur, 0.2);
  const o = age - outAt;
  const sil = 1 - 0.75 * eio(o / 0.45);
  const chip = (n: number, at: number) => {
    const v = age - at;
    if (v < 0) return <div key={n} style={{width: 300, height: 110}} />;
    const k = 0.8 + 0.2 * eo(v / 0.14) + 0.06 * Math.max(0, 1 - Math.abs(v - 0.16) / 0.1);
    return (
      <div key={n} data-qc="stamp" style={{width: 300, height: 110, boxSizing: 'border-box', transform: `scale(${k.toFixed(3)})`, opacity: eo(v / 0.1), display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, borderRadius: 16, background: RED, boxShadow: `0 0 30px ${RED}99`, border: '3px solid #FFFFFF'}}>
        <span style={{font: `400 62px ${ANTON}`, color: WHITE, letterSpacing: 2, paddingTop: 4}}>FLAGRANT {n}</span>
      </div>
    );
  };
  const dk = o < 0 ? 0 : 0.78 + 0.22 * eo(o / 0.16) + 0.06 * Math.max(0, 1 - Math.abs(o - 0.2) / 0.1);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a}}>
      {/* silhouette (generic player icon, E2A navy/gold) */}
      <svg width={300} height={360} viewBox="0 0 100 120" style={{opacity: sil, filter: o > 0 ? `grayscale(${eio(o / 0.4).toFixed(2)})` : undefined}}>
        <defs><linearGradient id="nfsil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1C3566" /><stop offset="1" stopColor={NAVY} /></linearGradient></defs>
        <circle cx="50" cy="17" r="11" fill="url(#nfsil)" stroke={GOLD} strokeWidth="1.6" />
        <path d="M30 34 Q50 28 70 34 L76 70 L66 72 L64 50 L62 118 L52 118 L50 80 L48 118 L38 118 L36 50 L34 72 L24 70 Z" fill="url(#nfsil)" stroke={GOLD} strokeWidth="1.6" strokeLinejoin="round" />
      </svg>
      <div style={{display: 'flex', gap: 40, marginTop: 18}}>{[chip(1, ticks[0]), chip(2, ticks[1])]}</div>
      {o >= 0 && (
        <div data-qc="stamp" style={{position: 'absolute', top: 120, transform: `scale(${dk.toFixed(3)}) rotate(-6deg)`, padding: '10px 36px 4px', borderRadius: 14, background: 'rgba(11,28,61,0.94)', border: `5px solid ${RED}`, boxShadow: `0 0 40px ${RED}aa, 0 16px 34px rgba(0,0,0,0.55)`}}>
          <span style={{font: `400 108px ${ANTON}`, color: WHITE, letterSpacing: 3, lineHeight: 1.05}}>DISQUALIFIED</span>
        </div>
      )}
      {rule && o > 0.35 && (
        <div data-qc="stamp" style={{marginTop: 26, opacity: eo((o - 0.35) / 0.3), padding: '8px 20px', borderRadius: 12, background: 'rgba(11,28,61,0.88)', border: `2px solid ${GOLD}`, font: `900 34px ${INTER}`, color: WHITE, letterSpacing: 1.5}}>{rule}</div>
      )}
    </div>
  );
};

/** closing question + logo plate */
export const NFEnd: React.FC<{age: number; dur: number; y: number; text: string}> = ({age, dur, y, text}) => {
  const u = eo(age / 0.35);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, opacity: fade(age, dur, 0.25, 0.01)}}>
      <ELPlate h={96} u={u} />
      <div data-qc="stamp" style={{transform: `translateY(${((1 - u) * 24).toFixed(1)}px)`, padding: '10px 30px 4px', borderRadius: 16, background: 'rgba(11,28,61,0.9)', border: `3px solid ${GOLD}`, textAlign: 'center', maxWidth: 900}}>
        <span style={{font: `400 84px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.1}}>{text}</span>
      </div>
    </div>
  );
};

// ============================================================ V02 (repair brief 2026-12-05): light graphics, no big opaque boxes
const shadowTxt = '0 4px 18px rgba(0,0,0,0.75), 0 0 2px rgba(0,0,0,0.9)';

/** V02 HOOK: "THE OLD RULE / UNSPORTSMANLIKE FOUL" (outlined, translucent), struck at strikeAt, then it SPLITS at splitAt:
 *  the old word collapses and DISRUPTIVE (orange, left) + FLAGRANT (red, right) fly out of its centre */
export const NFMorph: React.FC<{age: number; dur: number; y: number; strikeAt: number; splitAt: number}> = ({age, dur, y, strikeAt, splitAt}) => {
  const a = fade(age, dur, 0.12);
  const u = eo(age / 0.18);
  const s = eio((age - strikeAt) / 0.2);
  const v = age - splitAt;
  const gone = eio(v / 0.16);
  const out = (i: number) => eo((v - 0.04 * i) / 0.24);
  const chip = (text: string, col: string, i: number) => {
    const k = out(i);
    if (k <= 0) return null;
    const dx = (i === 0 ? -1 : 1) * 250 * k;
    const pop = 0.6 + 0.4 * k + 0.06 * Math.max(0, 1 - Math.abs(v - 0.3 - 0.04 * i) / 0.1);
    return (
      <div key={i} style={{position: 'absolute', left: '50%', top: 18, transform: `translateX(calc(-50% + ${dx.toFixed(1)}px)) scale(${pop.toFixed(3)})`, opacity: Math.min(1, k * 1.6)}}>
        <div data-qc="stamp" style={{padding: '6px 22px 2px', borderRadius: 14, border: `4px solid ${col}`, background: 'rgba(11,28,61,0.55)', boxShadow: `0 0 26px ${col}88`, font: `400 84px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.08, textShadow: shadowTxt}}>{text}</div>
      </div>
    );
  };
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 200, opacity: a}}>
      {gone < 1 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 0, display: 'flex', justifyContent: 'center', opacity: 1 - gone, transform: `scale(${((0.9 + 0.1 * u) * (1 - 0.35 * gone)).toFixed(3)})`}}>
          <div data-qc="stamp" style={{position: 'relative', padding: '8px 30px 6px', textAlign: 'center'}}>
            <div style={{font: `800 30px ${INTER}`, color: GOLD, letterSpacing: 6, textShadow: shadowTxt, opacity: 1 - 0.4 * s}}>THE OLD RULE</div>
            <div style={{font: `400 96px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.05, textShadow: shadowTxt, opacity: 1 - 0.35 * s}}>UNSPORTSMANLIKE FOUL</div>
            <div style={{position: 'absolute', left: 18, top: '60%', height: 11, borderRadius: 6, width: `calc(${(s * 100).toFixed(1)}% - 36px)`, background: RED, boxShadow: `0 0 20px ${RED}`, transform: 'rotate(-4deg)', transformOrigin: 'left center'}} />
          </div>
        </div>
      )}
      {v >= 0 && [chip('DISRUPTIVE', ORANGE, 0), chip('FLAGRANT', RED, 1)]}
    </div>
  );
};

/** V02 COMPARISON (left/right split): heads over each half; at ftAt both get "2 FT + POSSESSION" (icons); at gdAt each
 *  half gets its disqualification counter (DIS: 0 of 2, does not count; FLA: 1 of 2, counts); note at noteAt */
export const NFCompare: React.FC<{age: number; dur: number; y: number; ftAt: number; gdAt: number; gdY: number; note?: string; noteAt?: number}> = ({age, dur, y, ftAt, gdAt, gdY, note, noteAt = 0}) => {
  const a = fade(age, dur, 0.2);
  const half = (i: number, el: React.ReactNode) => <div key={i} style={{width: 540, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>{el}</div>;
  const head = (text: string, col: string, i: number) => {
    const k = eo((age - 0.06 * i) / 0.28);
    return half(i, (
      <div data-qc="stamp" style={{textAlign: 'center', transform: `translateY(${((1 - k) * -26).toFixed(1)}px)`, opacity: k}}>
        <div style={{font: `400 78px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.0, textShadow: shadowTxt}}>{text}</div>
        <div style={{height: 7, marginTop: 6, borderRadius: 4, background: col, boxShadow: `0 0 16px ${col}`}} />
      </div>
    ));
  };
  const f = age - ftAt;
  const ft = (i: number) => {
    const v = f - 0.08 * i;
    if (v < 0) return half(i, null);
    const k = 0.85 + 0.15 * eo(v / 0.16) + 0.05 * Math.max(0, 1 - Math.abs(v - 0.18) / 0.1);
    return half(i, (
      <div data-qc="stamp" style={{transform: `scale(${k.toFixed(3)})`, opacity: eo(v / 0.12), display: 'flex', alignItems: 'center', gap: 10, padding: '6px 14px 4px 8px', borderRadius: 40, background: 'rgba(11,28,61,0.62)', border: `2px solid ${GOLD}`}}>
        <svg width={50} height={50} viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill={GOLD} /><text x="20" y="27" textAnchor="middle" fontFamily="Anton, Impact, sans-serif" fontSize="19" fill={NAVY}>2 FT</text></svg>
        <span style={{font: `400 40px ${ANTON}`, color: WHITE, letterSpacing: 1, paddingTop: 3, textShadow: shadowTxt}}>+</span>
        <svg width={50} height={50} viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="none" stroke={GOLD} strokeWidth="3" /><path d="M11 20 H27 M21 13 L28 20 L21 27" stroke={WHITE} strokeWidth="3.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
        <span style={{font: `400 36px ${ANTON}`, color: WHITE, letterSpacing: 1.2, paddingTop: 3, textShadow: shadowTxt}}>BALL</span>
      </div>
    ));
  };
  const g = age - gdAt;
  const gd = (yes: boolean, col: string, i: number) => {
    const v = g - 0.14 * i;
    if (v < 0) return half(i, null);
    const k = 0.85 + 0.15 * eo(v / 0.16);
    const fill = yes ? eo((v - 0.25) / 0.2) : 0;
    const pip = (n: number) => {
      const on = yes && n === 0 ? fill : 0;
      return (
        <div key={n} style={{width: 58, height: 58, borderRadius: 29, border: `4px solid ${yes ? col : 'rgba(255,255,255,0.55)'}`, background: on > 0 ? col : 'rgba(11,28,61,0.35)', boxShadow: on > 0 ? `0 0 ${(22 * on).toFixed(0)}px ${col}` : undefined, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${(1 + 0.18 * on * Math.max(0, 1 - (v - 0.45) / 0.25)).toFixed(3)})`}}>
          <span style={{font: `400 30px ${ANTON}`, color: WHITE, opacity: yes ? 1 : 0.55, paddingTop: 2}}>{n + 1}</span>
        </div>
      );
    };
    return half(i, (
      <div data-qc="stamp" style={{transform: `scale(${k.toFixed(3)})`, opacity: eo(v / 0.12), display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
        <div style={{font: `900 25px ${INTER}`, color: WHITE, letterSpacing: 2, textShadow: shadowTxt}}>DISQUALIFICATION COUNT</div>
        <div style={{display: 'flex', gap: 16, opacity: yes ? 1 : 0.7}}>{[pip(0), pip(1)]}</div>
        <div style={{padding: '4px 16px 2px', borderRadius: 10, background: yes ? col : 'rgba(11,28,61,0.6)', border: yes ? '2px solid #FFFFFF' : '2px solid rgba(255,255,255,0.4)', font: `400 40px ${ANTON}`, color: WHITE, letterSpacing: 1.5}}>{yes ? 'COUNTS' : 'DOES NOT COUNT'}</div>
      </div>
    ));
  };
  const n = note ? eo((age - noteAt) / 0.3) : 0;
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', opacity: a}}>{[head('DISRUPTIVE', ORANGE, 0), head('FLAGRANT', RED, 1)]}</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: y + 128, display: 'flex', opacity: a}}>{[ft(0), ft(1)]}</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: gdY, display: 'flex', opacity: a}}>{[gd(false, ORANGE, 0), gd(true, RED, 1)]}</div>
      {note && n > 0 && (
        <div style={{position: 'absolute', left: 0, right: 0, top: gdY + 200, display: 'flex', justifyContent: 'center', opacity: a * n}}>
          <div data-qc="stamp" style={{padding: '5px 16px', borderRadius: 10, background: 'rgba(11,28,61,0.6)', font: `700 27px ${INTER}`, color: 'rgba(255,255,255,0.95)', letterSpacing: 0.5, textAlign: 'center', maxWidth: 960, textShadow: shadowTxt}}>{note}</div>
        </div>
      )}
    </>
  );
};

/** V02 END: both classifications (outlined chips), then DIFFERENT FOULS. / DIFFERENT CONSEQUENCES. (the E2A logo is
 *  the episode's 'logo' item, timed after this) */
export const NFEnd2: React.FC<{age: number; dur: number; y: number; lineAt: number}> = ({age, dur, y, lineAt}) => {
  const a = fade(age, dur, 0.2, 0.01);
  const chip = (text: string, col: string, i: number) => {
    const k = eo((age - 0.1 * i) / 0.26);
    return <div key={i} data-qc="stamp" style={{opacity: k, transform: `translateY(${((1 - k) * 20).toFixed(1)}px)`, padding: '4px 20px 0', borderRadius: 12, border: `4px solid ${col}`, background: 'rgba(11,28,61,0.5)', boxShadow: `0 0 22px ${col}77`, font: `400 66px ${ANTON}`, color: WHITE, letterSpacing: 2, lineHeight: 1.1, textShadow: shadowTxt}}>{text}</div>;
  };
  const l = (i: number) => eo((age - lineAt - 0.35 * i) / 0.3);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a}}>
      <ELPlate h={76} u={eo(age / 0.3)} />
      <div style={{display: 'flex', gap: 34, marginTop: 30}}>{[chip('DISRUPTIVE', ORANGE, 0), chip('FLAGRANT', RED, 1)]}</div>
      <div data-qc="stamp" style={{marginTop: 40, textAlign: 'center'}}>
        {['DIFFERENT FOULS.', 'DIFFERENT CONSEQUENCES.'].map((s, i) => (
          <div key={i} style={{opacity: l(i), transform: `translateY(${((1 - l(i)) * 18).toFixed(1)}px)`, font: `400 ${i ? 86 : 96}px ${ANTON}`, color: i ? GOLD : WHITE, letterSpacing: 2, lineHeight: 1.08, textShadow: shadowTxt}}>{s}</div>
        ))}
      </div>
    </div>
  );
};
