// E2A Weekly — shot library. Each shot type is a self-contained, data-driven graphic; episodes only pass data.
// Add a new type here + in SHOTS at the bottom; document it in template/weekly/README.md.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {C, DISPLAY, BODY, W, H, SAFE, Shot, Photo, Cutout, CourtPlate, Credit, ScoreBug, Reveal, prog, clamp01, fmt,
  easeOut, easeInOut, lerp, useLocal, src} from './kit';
import africa from './africa.json';
import {LOGO, LOGO_ASPECT} from '../brand';

type P = {shot: Shot; base: string; ep: any; stories: any[]};

const Title: React.FC<{t: number; title?: string; kicker?: string; accent: string; y?: number; size?: number; at?: number}> =
  ({t, title, kicker, accent, y = 860, size = 200, at = 0.05}) => (
  <div style={{position: 'absolute', left: SAFE.left, right: W - SAFE.right, top: y}}>
    {title && <Reveal t={t} at={at}><div style={{fontFamily: DISPLAY, fontSize: size, lineHeight: 0.95, color: C.white,
      textShadow: '0 6px 30px rgba(0,0,0,0.45)'}}>{title}</div></Reveal>}
    {kicker && <Reveal t={t} at={at + 0.12}><div style={{fontFamily: BODY, fontWeight: 800, fontSize: 46, letterSpacing: 4,
      color: accent, marginTop: 10}}>{kicker}</div></Reveal>}
  </div>
);

// ───────────────────────────── photo: full-bleed image + title (optional text behind a cut-out)
const PhotoShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  return (
    <>
      <Photo base={base} img={shot.img} focus={shot.focus} drift={shot.drift} t={t} len={len} dim={shot.dim ?? 0.5} />
      {shot.behind && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 300, textAlign: 'center', fontFamily: DISPLAY, fontSize: 230,
          color: a, opacity: 0.95 * prog(t, 0.05, 0.3), transform: `translateY(${(1 - prog(t, 0.05, 0.4)) * 60}px)`, lineHeight: 1}}>{shot.behind}</div>
      )}
      {shot.cut && <Cutout base={base} cut={shot.cut} focus={shot.focus} drift={shot.drift} t={t} len={len} />}
      <Title t={t} title={shot.title} kicker={shot.kicker} accent={a} y={shot.behind ? 1050 : 860} size={shot.behind ? 0 : 200} />
      {shot.lines && (
        <div style={{position: 'absolute', left: SAFE.left, top: 1130, fontFamily: BODY, fontWeight: 600, fontSize: 34, color: C.white, lineHeight: 1.35}}>
          {shot.lines.map((l: string, i: number) => <div key={i} style={{opacity: prog(t, 0.35 + i * 0.15, 0.6 + i * 0.15)}}>{l}</div>)}
        </div>
      )}
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── counter: a number that races up to its value ($15,000,000)
const CounterShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const p = prog(t, 0.05, shot.countEnd ?? 1.3, (x) => 1 - Math.pow(1 - x, 3.2));
  const done = prog(t, (shot.countEnd ?? 1.3), (shot.countEnd ?? 1.3) + 0.25);
  const v = lerp(shot.from ?? 0, shot.to, p);
  const txt = (shot.prefix ?? '') + fmt(v);
  return (
    <>
      {shot.img ? <Photo base={base} img={shot.img} focus={shot.focus} t={t} len={len} dim={0.62} /> : <CourtPlate accent={a} t={t} />}
      <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center'}}>
        <div style={{fontFamily: DISPLAY, fontSize: 158, color: done > 0 ? a : C.white, lineHeight: 1,
          transform: `scale(${1 + 0.06 * Math.sin(done * Math.PI)})`, textShadow: '0 8px 40px rgba(0,0,0,0.6)', fontVariantNumeric: 'tabular-nums'}}>{txt}</div>
        <div style={{height: 8, margin: '22px auto 0', width: 760 * done, background: a}} />
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 54, letterSpacing: 6, color: C.white, marginTop: 24, opacity: prog(t, 0.25, 0.5)}}>{shot.label}</div>
      </div>
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── title: series wordmark integrated in the edit (no 5 s logo)
const TitleShot: React.FC<P> = ({shot, base, ep}) => {
  const {t, len} = useLocal(shot);
  const strip: string[] = shot.strip ?? [];
  const x = -((t / len) * 900);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: C.navyDeep}} />
      <div style={{position: 'absolute', top: 300, left: x, display: 'flex', gap: 18, opacity: 0.32}}>
        {[...strip, ...strip].map((s, i) => (
          <Img key={i} src={src(base, s)} style={{width: 330, height: 1180, objectFit: 'cover', filter: 'grayscale(0.5) brightness(0.8)'}} />
        ))}
      </div>
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${C.navyDeep} 8%, rgba(6,18,42,0.35) 45%, ${C.navyDeep} 92%)`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center'}}>
        <Img src={staticFile(LOGO)} style={{width: 190, height: 190 / LOGO_ASPECT, opacity: prog(t, 0, 0.2), transform: `scale(${lerp(0.7, 1, prog(t, 0, 0.3))})`}} />
        <div style={{display: 'flex', justifyContent: 'center', gap: 26, marginTop: 10}}>
          <Reveal t={t} at={0.02}><span style={{fontFamily: DISPLAY, fontSize: 210, color: C.gold, lineHeight: 1}}>E2A</span></Reveal>
          <Reveal t={t} at={0.1}><span style={{fontFamily: DISPLAY, fontSize: 210, color: C.white, lineHeight: 1}}>WEEKLY</span></Reveal>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 38, letterSpacing: 8, color: C.white, opacity: prog(t, 0.3, 0.55), marginTop: 6}}>
          EP {ep.number} <span style={{color: C.gold}}>·</span> {ep.period}
        </div>
      </div>
    </>
  );
};

// ───────────────────────────── index: story opener (number slam + league + team), ~0.7 s
const IndexShot: React.FC<P> = ({shot, stories, ep}) => {
  const {t} = useLocal(shot);
  const s = stories.find((x) => x.n === shot.story) ?? {};
  const a = s.accent ?? C.gold;
  const wipe = prog(t, 0, 0.22, easeInOut);
  const num = String(shot.story).padStart(2, '0');
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: C.navyDeep}} />
      <div style={{position: 'absolute', left: -200, top: 0, bottom: 0, width: (W + 400) * wipe, background: a, transform: 'skewX(-12deg)', opacity: 0.92}} />
      <div style={{position: 'absolute', left: -200, top: 0, bottom: 0, width: (W + 400) * prog(t, 0.08, 0.34, easeInOut), background: C.navy, transform: 'skewX(-12deg)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 520, textAlign: 'center'}}>
        <div style={{fontFamily: DISPLAY, fontSize: 470, lineHeight: 0.9, color: 'transparent', WebkitTextStroke: `6px ${a}`,
          transform: `scale(${lerp(1.35, 1, prog(t, 0.12, 0.36))})`, opacity: prog(t, 0.12, 0.22)}}>{num}</div>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, letterSpacing: 10, color: a, marginTop: 10, opacity: prog(t, 0.22, 0.4)}}>{s.league}</div>
        <Reveal t={t} at={0.25}><div style={{fontFamily: DISPLAY, fontSize: 92, color: C.white, lineHeight: 1.05}}>{s.team}</div></Reveal>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 26, letterSpacing: 6, color: C.grey, marginTop: 8, opacity: prog(t, 0.3, 0.5)}}>{num} / {String(ep.total).padStart(2, '0')}</div>
      </div>
    </>
  );
};

// ───────────────────────────── picks: two draft-pick cards that are forfeited
const PicksShot: React.FC<P> = ({shot}) => {
  const {t} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const van = (shot.vanishAt ?? shot.end) - shot.start;
  return (
    <>
      <CourtPlate accent={a} t={t} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, textAlign: 'center', fontFamily: BODY, fontWeight: 800, fontSize: 40, letterSpacing: 8, color: C.white, opacity: prog(t, 0, 0.25)}}>
        2 FIRST-ROUND PICKS
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 590, display: 'flex', justifyContent: 'center', gap: 60}}>
        {shot.years.map((y: number, i: number) => {
          const pin = prog(t, 0.05 + i * 0.18, 0.4 + i * 0.18);
          const v = prog(t, van + i * 0.12, van + 0.55 + i * 0.12, easeInOut);
          const strike = prog(t, van - 0.35 + i * 0.1, van - 0.12 + i * 0.1);
          return (
            <div key={y} style={{width: 360, height: 500, border: `4px solid ${a}`, background: 'rgba(6,18,42,0.82)', position: 'relative',
              transform: `translateY(${(1 - pin) * 140 + v * 520}px) rotate(${v * (i ? 14 : -14)}deg)`, opacity: pin * (1 - v),
              display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 30, letterSpacing: 5, color: a}}>NBA DRAFT</div>
              <div style={{fontFamily: DISPLAY, fontSize: 150, color: C.white, lineHeight: 1.05}}>{y}</div>
              <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, letterSpacing: 3, color: C.white}}>1ST ROUND</div>
              <div style={{position: 'absolute', left: -20, right: -20, top: 228, height: 14, background: C.red, transform: `rotate(-18deg) scaleX(${strike})`, transformOrigin: 'left'}} />
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1150, textAlign: 'center', fontFamily: DISPLAY, fontSize: 110, color: C.red,
        opacity: prog(t, van - 0.2, van + 0.05), transform: `scale(${lerp(1.3, 1, prog(t, van - 0.2, van + 0.1))})`}}>FORFEITED</div>
    </>
  );
};

// ───────────────────────────── rule: what was broken + key facts + source
const RuleShot: React.FC<P> = ({shot}) => {
  const {t} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  return (
    <>
      <CourtPlate accent={a} t={t} />
      <Title t={t} title={shot.title} kicker={shot.kicker} accent={a} y={600} size={170} />
      <div style={{position: 'absolute', left: SAFE.left, top: 900, fontFamily: BODY, fontWeight: 600, fontSize: 38, color: C.white, lineHeight: 1.45}}>
        {shot.lines.map((l: string, i: number) => (
          <div key={i} style={{opacity: prog(t, 0.45 + i * 0.35, 0.7 + i * 0.35), transform: `translateX(${(1 - prog(t, 0.45 + i * 0.35, 0.75 + i * 0.35)) * -30}px)`}}>
            <span style={{color: a}}>—</span> {l}</div>
        ))}
      </div>
      <div style={{position: 'absolute', left: SAFE.left, top: 1150, fontFamily: BODY, fontWeight: 500, fontSize: 24, letterSpacing: 2, color: C.grey, opacity: prog(t, 0.9, 1.2)}}>
        SOURCE: {shot.source}
      </div>
    </>
  );
};

// ───────────────────────────── ladder: all-time ranking climb (no other names invented)
const LadderShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const climb = prog(t, (shot.climbAt ?? shot.start + 0.8) - shot.start - 0.5, (shot.climbAt ?? shot.start + 0.8) - shot.start + 0.15, easeInOut);
  const ranks: number[] = [];
  for (let r = shot.to - 1; r <= shot.from + 1; r++) ranks.push(r);
  const rowH = 96, top0 = 560;
  const pos = lerp(shot.from, shot.to, climb);
  const yOf = (r: number) => top0 + (r - (shot.to - 1)) * rowH;
  return (
    <>
      <CourtPlate accent={a} t={t} />
      <div style={{position: 'absolute', left: 560, width: 440, top: 1170, textAlign: 'center', fontFamily: DISPLAY, fontSize: 130, color: a,
        opacity: climb, lineHeight: 1}}>{shot.big}</div>
      <Cutout base={base} cut={shot.cut} focus={[0.5, 0.25]} t={t} len={len} style={{transform: 'translateX(-250px)'}} />
      <div style={{position: 'absolute', left: 560, width: 440, top: 470, fontFamily: BODY, fontWeight: 800, fontSize: 24, letterSpacing: 4, color: C.white}}>NBA ALL-TIME SCORING</div>
      {ranks.map((r) => (
        <div key={r} style={{position: 'absolute', left: 560, width: 440, top: yOf(r), height: rowH - 14, display: 'flex', alignItems: 'center',
          borderBottom: '1px solid rgba(255,255,255,0.22)', opacity: prog(t, 0.05, 0.3)}}>
          <span style={{fontFamily: DISPLAY, fontSize: 48, color: C.grey, width: 110}}>#{r}</span>
          <div style={{height: 10, flex: 1, background: 'rgba(255,255,255,0.12)'}} />
        </div>
      ))}
      <div style={{position: 'absolute', left: 545, width: 470, top: yOf(pos) - 6, height: rowH - 2, background: a, display: 'flex', alignItems: 'center',
        boxShadow: `0 10px 40px ${a}66`, opacity: prog(t, 0.1, 0.35)}}>
        <span style={{fontFamily: DISPLAY, fontSize: 52, color: C.navy, width: 125, paddingLeft: 15}}>#{Math.round(pos)}</span>
        <span style={{fontFamily: DISPLAY, fontSize: 46, color: C.navy}}>{shot.name}</span>
      </div>
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── headline: photo + cut-out with the headline BEHIND the player
const HeadlineShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const words: string[] = shot.text.split(' ');
  const dimPhoto = shot.cut ? 0.62 : 0.55;
  return (
    <>
      <Photo base={base} img={shot.img} focus={shot.focus} drift="up" t={t} len={len} dim={dimPhoto} grade="blur(6px) brightness(0.8)" />
      {shot.cut && <Cutout base={base} cut={shot.cut} focus={shot.focus} drift="up" t={t} len={len} />}
      {shot.cut && <div style={{position: 'absolute', left: 0, width: 1080, top: 590, height: 730, opacity: prog(t, 0, 0.3),
        background: 'linear-gradient(90deg, rgba(6,18,42,0.85) 0%, rgba(6,18,42,0.6) 50%, rgba(6,18,42,0.15) 100%)',
        WebkitMaskImage: 'linear-gradient(180deg, transparent 0%, black 22%, black 80%, transparent 100%)', maskImage: 'linear-gradient(180deg, transparent 0%, black 22%, black 80%, transparent 100%)'}} />}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1240, height: 680, background: `linear-gradient(180deg, rgba(6,18,42,0) 0%, rgba(6,18,42,0.9) 40%)`}} />
      <div style={{position: 'absolute', left: SAFE.left, right: W - SAFE.right, top: 760}}>
        {words.map((w, i) => (
          <Reveal key={i} t={t} at={0.04 + i * 0.1}><div style={{fontFamily: DISPLAY, fontSize: 150, lineHeight: 0.98, color: i === words.length - 1 ? (shot.hl ?? a) : C.white,
            textShadow: '0 6px 30px rgba(0,0,0,0.75)'}}>{w}</div></Reveal>
        ))}
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 32, letterSpacing: 4, color: C.white, marginTop: 12, opacity: prog(t, 0.4, 0.7),
          textShadow: '0 2px 12px rgba(0,0,0,0.9)'}}>{shot.sub}</div>
      </div>
      <ScoreBug s={shot.score} t={t} accent={shot.hl ?? a} delay={0.7} y={640} />
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── statBig: one giant stat (31 PTS) + optional arc / player / score
const StatBigShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const p = prog(t, 0.02, 0.6, (x) => 1 - Math.pow(1 - x, 3));
  const arc = prog(t, 0.0, 0.7, easeInOut);
  return (
    <>
      {shot.img && !shot.cut ? <Photo base={base} img={shot.img} focus={shot.focus} t={t} len={len} dim={0.72} /> : <CourtPlate accent={a} t={t} />}
      {shot.cut && <Cutout base={base} cut={shot.cut} focus={shot.focus} t={t} len={len} style={{transform: 'translateX(-300px)'}} />}
      {shot.arc && (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
          <path d="M 90 380 L 90 560 Q 540 1150 990 560 L 990 380" fill="none" stroke={a} strokeWidth={8} strokeDasharray={2000} strokeDashoffset={2000 * (1 - arc)} opacity={0.85} />
        </svg>
      )}
      <div style={{position: 'absolute', left: shot.cut ? 540 : 0, right: shot.cut ? 40 : 0, top: shot.cut ? 470 : 500, textAlign: 'center', textShadow: '0 6px 30px rgba(0,0,0,0.6)'}}>
        <div style={{fontFamily: DISPLAY, fontSize: shot.cut ? 330 : 420, color: C.white, lineHeight: 0.92, fontVariantNumeric: 'tabular-nums'}}>{Math.round(shot.value * p)}</div>
        <div style={{fontFamily: DISPLAY, fontSize: shot.cut ? 110 : 130, color: a, lineHeight: 1, opacity: prog(t, 0.2, 0.4)}}>{shot.unit}</div>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 34, letterSpacing: 4, color: C.white, marginTop: 16, opacity: prog(t, 0.35, 0.6)}}>{shot.sub}</div>
      </div>
      <ScoreBug s={shot.score} t={t} accent={a} delay={0.6} y={1150} />
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── streak: N indicators light up one by one (+ optional rising line)
const StreakShot: React.FC<P> = ({shot}) => {
  const {t} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const l0 = Math.max(0.1, (shot.lightAt ?? shot.start) - shot.start);
  const n = shot.n, per = Math.min(0.11, 0.9 / n);
  const lit = (i: number) => prog(t, l0 + i * per, l0 + i * per + 0.12);
  const size = n > 8 ? 92 : 110;
  const pts = Array.from({length: n}, (_, i) => [110 + i * (860 / (n - 1)), 1250 - i * (230 / (n - 1))]);
  return (
    <>
      <CourtPlate accent={a} t={t} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, textAlign: 'center'}}>
        <div style={{fontFamily: DISPLAY, fontSize: 300, color: a, lineHeight: 1, transform: `scale(${lerp(0.8, 1, lit(n - 1))})`, opacity: 0.25 + 0.75 * lit(n - 1)}}>{n}</div>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 44, letterSpacing: 6, color: C.white}}>{shot.label}</div>
      </div>
      {shot.line ? (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
          <polyline points={pts.map((p) => p.join(',')).join(' ')} fill="none" stroke={a} strokeWidth={6}
            strokeDasharray={1400} strokeDashoffset={1400 * (1 - prog(t, l0, l0 + n * per + 0.1))} />
          {pts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={30} fill={lit(i) > 0.5 ? a : 'rgba(255,255,255,0.12)'} stroke={a} strokeWidth={3} transform={`translate(0 0)`} />)}
          {pts.map(([x, y], i) => <text key={'t' + i} x={x} y={y + 12} textAnchor="middle" fontFamily="Anton" fontSize={34} fill={lit(i) > 0.5 ? C.navy : C.grey}>{i + 1}</text>)}
        </svg>
      ) : (
        <div style={{position: 'absolute', left: 0, right: 0, top: 960, display: 'flex', justifyContent: 'center', gap: 10, flexWrap: 'wrap', padding: '0 60px'}}>
          {Array.from({length: n}).map((_, i) => (
            <div key={i} style={{width: size, height: size, borderRadius: size / 2, border: `4px solid ${a}`, background: lit(i) > 0 ? a : 'transparent',
              opacity: 0.3 + 0.7 * lit(i), transform: `scale(${1 + 0.18 * Math.sin(lit(i) * Math.PI)})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontFamily: DISPLAY, fontSize: 46, color: lit(i) > 0.5 ? C.navy : C.grey}}>W</div>
          ))}
        </div>
      )}
    </>
  );
};

// ───────────────────────────── trio: three stats on their spoken words; the last can hit with an impact
const TrioShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const stats = shot.stats as {v: number; u: string; at: number; impact?: boolean}[];
  const last = stats[stats.length - 1];
  const hit = last.impact ? prog(t, last.at - shot.start, last.at - shot.start + 0.12) : 0;
  const shake = last.impact && t > last.at - shot.start && t < last.at - shot.start + 0.25 ? Math.sin(t * 90) * 10 * (1 - (t - (last.at - shot.start)) / 0.25) : 0;
  return (
    <div style={{position: 'absolute', inset: 0, transform: `translate(${shake}px, ${shake * 0.4}px)`}}>
      <CourtPlate accent={a} t={t} />
      {shot.cut && (() => {
        // head-and-shoulders crop: shows the face only, fades out above any jersey lettering (file photos of other clubs)
        const hc = shot.headCrop ?? {w: 900, x: 0, y: 0, h: 900, fade: [52, 61]};
        return (
          <div style={{position: 'absolute', left: 20, top: 380, width: 540, height: hc.h, overflow: 'hidden',
            WebkitMaskImage: `linear-gradient(180deg, #000 0%, #000 ${hc.fade[0]}%, transparent ${hc.fade[1]}%)`}}>
            <Img src={src(base, shot.cut)} style={{position: 'absolute', width: hc.w, left: hc.x, top: hc.y - 10 * clamp01(t / len),
              filter: 'drop-shadow(0 18px 40px rgba(0,0,0,0.6)) contrast(1.06)'}} />
          </div>
        );
      })()}
      <div style={{position: 'absolute', left: 560, top: 360, display: 'flex', flexDirection: 'column', gap: 6}}>
        {stats.map((s, i) => {
          const at = s.at - shot.start;
          const p = prog(t, at - 0.08, at + 0.2);
          const isHit = s.impact;
          return (
            <div key={i} style={{display: 'flex', alignItems: 'baseline', gap: 16, opacity: p, transform: `translateX(${(1 - p) * 80}px) scale(${isHit ? 1 + 0.25 * Math.sin(hit * Math.PI) : 1})`, transformOrigin: 'left'}}>
              <span style={{fontFamily: DISPLAY, fontSize: 250, lineHeight: 0.95, color: isHit && hit > 0 ? a : C.white, fontVariantNumeric: 'tabular-nums'}}>{s.v}</span>
              <span style={{fontFamily: DISPLAY, fontSize: 90, color: a}}>{s.u}</span>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: SAFE.left, top: 1180, fontFamily: BODY, fontWeight: 800, fontSize: 40, letterSpacing: 6, color: a, opacity: prog(t, 0.2, 0.45)}}>{shot.tag}</div>
      {hit > 0 && <div style={{position: 'absolute', inset: 0, background: a, opacity: 0.22 * (1 - prog(t, last.at - shot.start, last.at - shot.start + 0.3))}} />}
      <Credit text={shot.credit} t={t} />
    </div>
  );
};

// ───────────────────────────── stamp: a short humorous beat
const StampShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const p = prog(t, 0.02, 0.2);
  return (
    <>
      <Photo base={base} img={shot.img} focus={[0.5, 0.5]} t={t} len={len} dim={0.72} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <ellipse cx={540} cy={470} rx={190} ry={52} fill="none" stroke={C.white} strokeWidth={12} opacity={0.9 * p} />
        <line x1={380} y1={330} x2={700} y2={610} stroke={a} strokeWidth={18} strokeLinecap="round" strokeDasharray={430} strokeDashoffset={430 * (1 - prog(t, 0.15, 0.4))} />
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 650, textAlign: 'center', transform: `rotate(-5deg) scale(${lerp(1.6, 1, p)})`, opacity: p}}>
        <div style={{fontFamily: DISPLAY, fontSize: 210, color: C.white, lineHeight: 1}}>{shot.text}</div>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 46, letterSpacing: 5, color: a}}>{shot.sub}</div>
      </div>
      <ScoreBug s={shot.score} t={t} accent={a} delay={0.4} y={1100} />
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── score: final score with count-up, winner highlight, badge (+40), optional trophy
const ScoreShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const p = prog(t, 0.1, 0.9, (x) => 1 - Math.pow(1 - x, 3));
  const badgeT = (shot.badgeAt ?? shot.start + 1) - shot.start;
  const row = (name: string, sc: number, win: boolean, i: number) => (
    <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: 900, padding: '10px 0',
      borderBottom: i === 0 ? '2px solid rgba(255,255,255,0.25)' : 'none', opacity: prog(t, 0.05 + i * 0.1, 0.3 + i * 0.1),
      transform: `translateX(${(1 - prog(t, 0.05 + i * 0.1, 0.35 + i * 0.1)) * (i ? 60 : -60)}px)`}}>
      <span style={{fontFamily: DISPLAY, fontSize: name.length > 12 ? 74 : 92, color: win ? C.white : C.grey}}>{name}</span>
      <span style={{fontFamily: DISPLAY, fontSize: 170, color: win ? a : C.grey, fontVariantNumeric: 'tabular-nums', lineHeight: 1}}>{Math.round(sc * p)}</span>
    </div>
  );
  return (
    <>
      {shot.img ? <Photo base={base} img={shot.img} focus={shot.focus} t={t} len={len} dim={shot.dim ?? 0.66} drift="left" /> : <CourtPlate accent={a} t={t} />}
      <div style={{position: 'absolute', left: 90, top: 560}}>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 28, letterSpacing: 6, color: a, marginBottom: 10, opacity: prog(t, 0, 0.25)}}>FINAL</div>
        {row(shot.a, shot.as, shot.as > shot.bs, 0)}
        {row(shot.b, shot.bs, shot.bs > shot.as, 1)}
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 26, letterSpacing: 4, color: C.grey, marginTop: 14, opacity: prog(t, 0.4, 0.7)}}>{shot.note}</div>
      </div>
      {shot.badge && (
        <div style={{position: 'absolute', right: 140, top: 380, fontFamily: DISPLAY, fontSize: 170, color: a, opacity: prog(t, badgeT - 0.05, badgeT + 0.1),
          transform: `rotate(-8deg) scale(${lerp(1.7, 1, prog(t, badgeT - 0.05, badgeT + 0.18))})`}}>{shot.badge}</div>
      )}
      {shot.trophy && (
        <svg width={260} height={300} viewBox="0 0 260 300" style={{position: 'absolute', left: 410, top: 230, opacity: prog(t, 0.6, 0.9),
          transform: `translateY(${(1 - prog(t, 0.6, 1)) * 40}px)`}}>
          <path d="M60 20 H200 V90 Q200 170 130 185 Q60 170 60 90 Z" fill={a} />
          <path d="M60 40 Q10 40 15 85 Q22 125 70 130" fill="none" stroke={a} strokeWidth={14} />
          <path d="M200 40 Q250 40 245 85 Q238 125 190 130" fill="none" stroke={a} strokeWidth={14} />
          <rect x={115} y={185} width={30} height={50} fill={a} /><rect x={70} y={235} width={120} height={30} fill={a} />
        </svg>
      )}
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── passes: ILLUSTRATION of ball movement (not a real possession) + assist counter
const PassesShot: React.FC<P> = ({shot}) => {
  const {t} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const nodes = [[540, 560], [230, 700], [850, 700], [170, 1010], [910, 1010]];
  const order = [0, 1, 3, 4, 2, 0, 4, 1, 2, 3, 0, 2, 1, 4, 3, 0];
  const pc = prog(t, 0.05, shot.countEnd ?? 1.4, (x) => 1 - Math.pow(1 - x, 2.2));
  const k = pc * (order.length - 1);
  return (
    <>
      <CourtPlate accent={a} t={t} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        {order.slice(0, -1).map((n, i) => {
          const [x1, y1] = nodes[n], [x2, y2] = nodes[order[i + 1]];
          const seg = clamp01(k - i);
          return seg > 0 ? <line key={i} x1={x1} y1={y1} x2={x1 + (x2 - x1) * seg} y2={y1 + (y2 - y1) * seg} stroke={a} strokeWidth={5} opacity={0.35 + 0.65 * seg} /> : null;
        })}
        {nodes.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={34} fill={C.navy} stroke={C.white} strokeWidth={6} />)}
        {(() => { const i = Math.min(order.length - 2, Math.floor(k)); const s = k - i; const [x1, y1] = nodes[order[i]], [x2, y2] = nodes[order[i + 1]];
          return <circle cx={x1 + (x2 - x1) * s} cy={y1 + (y2 - y1) * s} r={20} fill={C.gold} />; })()}
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1090, textAlign: 'center'}}>
        <span style={{fontFamily: DISPLAY, fontSize: 230, color: C.white, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>{Math.round(shot.count * pc)}</span>
        <span style={{fontFamily: DISPLAY, fontSize: 100, color: a, marginLeft: 22}}>{shot.label}</span>
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 400, textAlign: 'center', fontFamily: BODY, fontWeight: 700, fontSize: 22, letterSpacing: 4, color: C.grey}}>
        E2A ILLUSTRATION · BALL MOVEMENT CONCEPT · NOT GAME FOOTAGE
      </div>
    </>
  );
};

// ───────────────────────────── record: value vs record bars (37 vs 38) + player line
const RecordShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const p = prog(t, 0.05, 0.6, easeInOut);
  const bw = 720;
  return (
    <>
      <CourtPlate accent={a} t={t} />
      {shot.cut && (
        <div style={{position: 'absolute', left: 560, top: 840, width: 440, height: 440, overflow: 'hidden', opacity: prog(t, 0.4, 0.7),
          WebkitMaskImage: shot.cutFade ? `linear-gradient(180deg, #000 ${shot.cutFade[0]}%, transparent ${shot.cutFade[1]}%)` : undefined}}>
          <Img src={src(base, shot.cut)} style={{width: 440, height: 454, objectFit: 'cover', objectPosition: '50% 0%', filter: 'drop-shadow(0 10px 30px rgba(0,0,0,0.6))'}} />
        </div>
      )}
      <div style={{position: 'absolute', left: SAFE.left + 20, top: 430}}>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, letterSpacing: 5, color: C.grey}}>EUROLEAGUE RECORD</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 8}}>
          <div style={{width: bw * p, height: 70, border: `4px solid ${C.white}`}} />
          <span style={{fontFamily: DISPLAY, fontSize: 90, color: C.white}}>{shot.record}</span>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, letterSpacing: 5, color: a, marginTop: 34}}>CRVENA ZVEZDA</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 8}}>
          <div style={{width: bw * p * (shot.value / shot.record), height: 70, background: a}} />
          <span style={{fontFamily: DISPLAY, fontSize: 90, color: a}}>{shot.value}</span>
        </div>
        <Reveal t={t} at={0.5}><div style={{fontFamily: DISPLAY, fontSize: 130, color: C.white, marginTop: 40, lineHeight: 1}}>ONE SHORT</div></Reveal>
        <div style={{marginTop: 30, opacity: prog(t, 0.8, 1.1)}}>
          <div style={{fontFamily: DISPLAY, fontSize: 64, color: C.white}}>{shot.player}</div>
          <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 36, letterSpacing: 3, color: a}}>{shot.line}</div>
        </div>
      </div>
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── bigNum: one number + unit (15 TEAMS, 50 GAMES)
const BigNumShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const p = prog(t, 0.02, 0.5, (x) => 1 - Math.pow(1 - x, 3));
  return (
    <>
      {shot.img ? <Photo base={base} img={shot.img} focus={[0.5, 0.5]} t={t} len={len} dim={0.75} /> : <CourtPlate accent={a} t={t} />}
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, textAlign: 'center'}}>
        <div style={{fontFamily: DISPLAY, fontSize: 470, color: C.white, lineHeight: 0.92, transform: `scale(${lerp(1.25, 1, p)})`, fontVariantNumeric: 'tabular-nums'}}>{Math.round(shot.value * p)}</div>
        <Reveal t={t} at={0.12}><div style={{fontFamily: DISPLAY, fontSize: 120, color: a, lineHeight: 1.05}}>{shot.unit}</div></Reveal>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 36, letterSpacing: 5, color: C.white, marginTop: 14, opacity: prog(t, 0.3, 0.55)}}>{shot.sub}</div>
      </div>
      <Credit text={shot.credit} t={t} />
    </>
  );
};

// ───────────────────────────── map: country-to-country transition (Africa, from bundled Natural-Earth-derived outlines)
const MapShot: React.FC<P> = ({shot}) => {
  const {t} = useLocal(shot);
  const a = shot.accent ?? C.gold;
  const m: any = africa;
  const z = lerp(1.25, 1, prog(t, 0, 0.8, easeInOut));
  const [fx, fy] = m.cities[shot.fromCity], [tx, ty] = m.cities[shot.toCity];
  const arcP = prog(t, 0.35, 1.2, easeInOut);
  const mx = (fx + tx) / 2 + 260, my = (fy + ty) / 2;
  const sc = 0.86;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(90% 60% at 50% 45%, ${C.navy} 0%, ${C.navyDeep} 100%)`}} />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <g transform={`translate(${540 - (m.w * sc * z) / 2} ${360 + (1 - z) * 200}) scale(${sc * z})`}>
          {m.countries.map((c: any) => {
            const hl = c.id === shot.from || c.id === shot.to;
            return <path key={c.id} d={c.d} fill={hl ? a : 'rgba(255,255,255,0.10)'} stroke="rgba(255,255,255,0.35)" strokeWidth={1.4}
              opacity={hl ? 0.4 + 0.6 * prog(t, c.id === shot.to ? 0.9 : 0.2, c.id === shot.to ? 1.3 : 0.5) : 1} />;
          })}
          <path d={`M ${fx} ${fy} Q ${mx} ${my} ${tx} ${ty}`} fill="none" stroke={C.white} strokeWidth={5} strokeDasharray={1600} strokeDashoffset={1600 * (1 - arcP)} />
          <circle cx={fx} cy={fy} r={12} fill={C.white} /><circle cx={tx} cy={ty} r={12 + 6 * prog(t, 1.1, 1.4)} fill={C.white} />
          <text x={fx - 24} y={fy + 10} textAnchor="end" fontFamily="Inter" fontWeight={800} fontSize={34} fill={C.white}>MOZAMBIQUE · {shot.fromCity.toUpperCase()}</text>
          <text x={tx - 24} y={ty + 46} textAnchor="end" fontFamily="Inter" fontWeight={800} fontSize={34} fill={C.white} opacity={prog(t, 1.0, 1.3)}>EGYPT · {shot.toCity.toUpperCase()}</text>
        </g>
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1170, textAlign: 'center'}}>
        <Reveal t={t} at={0.9}><div style={{fontFamily: DISPLAY, fontSize: 150, color: C.white, lineHeight: 1}}>{shot.title}</div></Reveal>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 40, letterSpacing: 6, color: a, opacity: prog(t, 1.1, 1.4)}}>{shot.kicker}</div>
      </div>
    </>
  );
};

// ───────────────────────────── montage: fast recap of the episode's images
const MontageShot: React.FC<P> = ({shot, base}) => {
  const {t, len} = useLocal(shot);
  const imgs: string[] = shot.imgs;
  const i = Math.min(imgs.length - 1, Math.floor((t / len) * imgs.length));
  const local = t - (i * len) / imgs.length;
  return (
    <>
      <Photo base={base} img={imgs[i]} focus={[0.5, 0.35]} t={local} len={len / imgs.length} dim={0.35} />
      <div style={{position: 'absolute', inset: 0, background: C.white, opacity: 0.35 * (1 - prog(local, 0, 0.08, (x) => x))}} />
    </>
  );
};

// ───────────────────────────── end: logo + EVERY WEEK + follow
const EndShot: React.FC<P> = ({shot, ep}) => {
  const {t} = useLocal(shot);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(90% 55% at 50% 42%, ${C.navy} 0%, ${C.navyDeep} 100%)`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 520, textAlign: 'center'}}>
        <Img src={staticFile(LOGO)} style={{width: 300, height: 300 / LOGO_ASPECT, opacity: prog(t, 0, 0.25), transform: `scale(${lerp(0.8, 1, prog(t, 0, 0.4))})`}} />
        <div style={{display: 'flex', justifyContent: 'center', gap: 22, marginTop: 20}}>
          <Reveal t={t} at={0.1}><span style={{fontFamily: DISPLAY, fontSize: 170, color: C.gold, lineHeight: 1}}>E2A</span></Reveal>
          <Reveal t={t} at={0.18}><span style={{fontFamily: DISPLAY, fontSize: 170, color: C.white, lineHeight: 1}}>WEEKLY</span></Reveal>
        </div>
        <div style={{height: 6, width: 560 * prog(t, 0.35, 0.8), background: C.gold, margin: '18px auto'}} />
        <Reveal t={t} at={0.5}><div style={{fontFamily: DISPLAY, fontSize: 110, color: C.white, letterSpacing: 6}}>EVERY WEEK</div></Reveal>
        <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 40, letterSpacing: 4, color: C.gold, marginTop: 20, opacity: prog(t, 0.9, 1.2)}}>FOLLOW {ep.handle?.toUpperCase()}</div>
      </div>
    </>
  );
};

export const SHOTS: Record<string, React.FC<P>> = {
  photo: PhotoShot, counter: CounterShot, title: TitleShot, index: IndexShot, picks: PicksShot, rule: RuleShot, ladder: LadderShot,
  headline: HeadlineShot, statBig: StatBigShot, streak: StreakShot, trio: TrioShot, stamp: StampShot, score: ScoreShot,
  passes: PassesShot, record: RecordShot, bigNum: BigNumShot, map: MapShot, montage: MontageShot, end: EndShot,
};
