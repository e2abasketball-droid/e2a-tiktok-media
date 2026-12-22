// E2A Weekly V3 scenes. Each scene gets local time t (s from its start; negative during its entry transition),
// local cues c (spoken-word anchors resolved by tools/weekly/build_v3.py), the asset table A and a variant.
// Families (owner §20): A Hero Player · B Editorial Split · D Data Hero · E Team Portrait · F Match Result ·
// G Magazine Cover · H Statistical Timeline. Scenes compose the kit3 primitives; data comes from props, never invented here.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {
  PAL, W, H, DISPLAY, BODY, Asset, Cues, p01, lerp, inOut, easeInOut, easeOut, clamp01,
  Bg, Vignette, Cut, Pic, FileTag, Kicker, Disp, Reveal, Swap, Line, Dot,
} from './kit3';
import {LOGO, LOGO_ASPECT} from '../../brand';

export type SceneProps = {t: number; c: Cues; A: Record<string, Asset>; v: string; d: any; len: number};

const abs = (s: React.CSSProperties = {}): React.CSSProperties => ({position: 'absolute', ...s});

// =================================================================== HOOK
// Segments shared by all hook variants: Milwaukee money beat and the "here's your week" montage + identity lock-up.
const HookMoney: React.FC<SceneProps & {style?: 'type' | 'collage'}> = ({t, c}) => {
  const m = p01(t, c.mil - 0.1, c.mil + 0.25);
  const f = p01(t, c.m15 - 0.04, c.m15 + 0.16);
  return (
    <AbsoluteFill>
      <Bg c1="#0A5A2A" c2={PAL.mil.ink} at="50% 40%" />
      <div style={abs({left: 64, top: 330})}>
        <Reveal p={m}><Disp size={170} color={PAL.mil.cream}>MILWAUKEE</Disp></Reveal>
        <Reveal p={m} style={{marginTop: 14}}><Kicker color={PAL.mil.cream} size={34} ls={8}>JUST LOST</Kicker></Reveal>
      </div>
      <div style={abs({left: 40, top: 640, transform: `scale(${lerp(1.18, 1, f)})`, transformOrigin: '20% 50%', opacity: f})}>
        <Disp size={450} color={PAL.mil.cream} lh={0.86}>$15M</Disp>
      </div>
    </AbsoluteFill>
  );
};

const LockUp: React.FC<{t: number; a: number; period: string; light?: number}> = ({t, a, period}) => {
  const p = p01(t, a, a + 0.35);
  const s = p01(t, a + 0.1, a + 0.7);
  return (
    <AbsoluteFill>
      <Bg c1={PAL.e2a.bg} c2={PAL.e2a.deep} at="50% 42%" />
      <AbsoluteFill style={{background: `linear-gradient(100deg, transparent ${lerp(-30, 110, s)}%, rgba(201,162,77,0.22) ${lerp(-20, 120, s)}%, transparent ${lerp(-10, 130, s)}%)`}} />
      <div style={abs({left: 0, right: 0, top: 560, display: 'flex', flexDirection: 'column', alignItems: 'center'})}>
        <Img src={staticFile(LOGO)} style={{width: 190 * LOGO_ASPECT, height: 190, opacity: p, transform: `translateY(${(1 - p) * 30}px)`}} />
        <Reveal p={p} style={{marginTop: 34}}><Disp size={176} color="#fff"><span style={{color: PAL.e2a.acc}}>E2A</span> WEEKLY</Disp></Reveal>
        <Reveal p={p01(t, a + 0.15, a + 0.45)} style={{marginTop: 18}}><Kicker color="rgba(255,255,255,0.85)" size={30} ls={9}>{period}</Kicker></Reveal>
      </div>
    </AbsoluteFill>
  );
};

/** Quick montage frames for "Here's your week in basketball": Giannis → Red Star → Al Ahly (events explained later). */
const MontageFrame: React.FC<{k: string; A: Record<string, Asset>; q: number}> = ({k, A, q}) => {
  if (k === 'giannis') return (
    <AbsoluteFill>
      <Bg c1="#3A0610" c2="#070203" />
      <div style={abs({left: 120, top: 180, opacity: 0.95})}><Disp size={700} color={PAL.mia.red}>33</Disp></div>
      <Cut a={A.giannis} w={1150} cx={560} bottom={1360} fade={160} scale={lerp(1.04, 1, q)} />
    </AbsoluteFill>
  );
  if (k === 'zvezda') return (
    <AbsoluteFill>
      <Bg c1={PAL.zvz.red} c2={PAL.zvz.deep} />
      <Pic a={A.zvezda_team} x={0} y={430} w={1080} h={720} push={0.04 * q} />
      <div style={abs({left: 64, top: 1180})}><Disp size={190} color="#fff">113–73</Disp></div>
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill>
      <Bg c1="#4A0A10" c2={PAL.ahly.deep} />
      <Pic a={A.ahly} x={220} y={300} w={640} h={800} focus={[0.5, 0.45]} push={0.05 * q} />
      <div style={abs({left: 0, right: 0, top: 1130, textAlign: 'center'})}><Disp size={120} color={PAL.ahly.gold}>CHAMPIONS</Disp></div>
    </AbsoluteFill>
  );
};

const HookTail: React.FC<SceneProps> = (P) => {
  const {t, c, A, d} = P;
  const seq = [['giannis', c.here], ['zvezda', c.here + 0.3], ['ahly', c.here + 0.58]] as const;
  const lock = c.here + 0.84;
  if (t >= lock) return <LockUp t={t} a={lock} period={d.period} />;
  let cur = 0; seq.forEach(([, a], i) => { if (t >= a) cur = i; });
  const [k, a] = seq[cur];
  const nxt = cur < 2 ? seq[cur + 1][1] : lock;
  const q = p01(t, a, nxt, (x) => x);
  const inP = p01(t, a, a + 0.12);
  return <AbsoluteFill style={{clipPath: `inset(0 0 ${(1 - inP) * 100}% 0)`}}><MontageFrame k={k} A={A} q={q} /></AbsoluteFill>;
};

// ---- Variant B: Curry + kinetic type behind him (frame 0 = full impact).
const HookCurryType: React.FC<SceneProps> = ({t, c, A}) => {
  const sw = p01(t, c.olaj - 0.05, c.olaj + 0.22, easeInOut);
  const settle = p01(t, 0, 0.6);
  return (
    <AbsoluteFill>
      <Bg c1="#13306A" c2="#03081A" at="55% 38%" />
      <div style={abs({left: 64, top: 214})}>
        <Kicker color={PAL.e2a.acc} size={32} ls={7}>{t < c.olaj ? 'STEPH CURRY' : 'JUST PASSED · ALL-TIME SCORING'}</Kicker>
      </div>
      <Swap p={sw} style={{position: 'absolute', left: 52, top: 262, height: 300, width: 1000}}
        a={<Disp size={300} color="#fff">CURRY</Disp>}
        b={<Disp size={252} color="#fff" style={{marginTop: 20}}>OLAJUWON</Disp>} />
      <Cut a={A.curry_celebrate} h={900} cx={610} bottom={1350} fade={210} scale={lerp(1.06, 1, settle)} />
      <Vignette o={0.45} />
    </AbsoluteFill>
  );
};

// ---- Variant A: ultrafast montage — one word, one screen.
const HookFast: React.FC<SceneProps> = ({t, c, A}) => {
  const beats = [
    {a: 0, w: 'STEPH', col: PAL.gsw.yellow, bg: PAL.gsw.blue},
    {a: c.curry, w: 'CURRY', col: '#fff', bg: '#0A1A3A'},
    {a: c.passed, w: 'PASSED', col: PAL.gsw.yellow, bg: PAL.gsw.blue},
    {a: c.olaj, w: 'OLAJUWON', col: '#fff', bg: '#0A1A3A'},
  ];
  let i = 0; beats.forEach((b, k) => { if (t >= b.a) i = k; });
  const b = beats[i];
  const q = p01(t, b.a, b.a + 0.18);
  const big = b.w.length > 6 ? 250 : 330;
  return (
    <AbsoluteFill>
      <Bg c1={b.bg} />
      <div style={abs({left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center', transform: `scale(${lerp(1.15, 1, q)})`})}>
        <Disp size={big} color={b.col}>{b.w}</Disp>
      </div>
      <Cut a={A.curry_celebrate} h={i % 2 ? 880 : 820} cx={i % 2 ? 640 : 460} bottom={1360} fade={200} flip={false} scale={lerp(1.08, 1, q)} />
    </AbsoluteFill>
  );
};

// ---- Variant C: animated editorial collage (magazine grid).
const HookCollage: React.FC<SceneProps> = ({t, c, A}) => {
  const a = p01(t, 0, 0.35), b = p01(t, c.olaj, c.olaj + 0.3);
  return (
    <AbsoluteFill>
      <Bg c1="#F2EEE6" />
      <div style={abs({left: 40, top: 230, width: 640, height: 900, background: PAL.gsw.blue, overflow: 'hidden', transform: `translateY(${(1 - a) * 60}px)`})}>
        <div style={abs({left: 28, top: 20})}><Disp size={150} color={PAL.gsw.yellow}>CURRY</Disp></div>
        <Cut a={A.curry_celebrate} h={760} cx={330} bottom={900} shadow={false} />
      </div>
      <div style={abs({left: 700, top: 230, width: 340, height: 430, overflow: 'hidden', background: '#0B1C3D', opacity: b, transform: `translateY(${(1 - b) * 40}px)`})}>
        <div style={abs({left: 22, top: 30})}><Kicker color={PAL.e2a.acc} size={24} ls={4}>JUST PASSED</Kicker></div>
        <div style={abs({left: 18, top: 80})}><Disp size={86} color="#fff" lh={1}>HAKEEM<br />OLAJUWON</Disp></div>
      </div>
      <div style={abs({left: 700, top: 680, width: 340, height: 450, background: PAL.gsw.yellow, opacity: b})}>
        <div style={abs({left: 22, top: 26})}><Kicker color={PAL.gsw.ink} size={22} ls={4}>ALL-TIME LIST</Kicker></div>
        <div style={abs({left: 18, top: 70})}><Disp size={300} color={PAL.gsw.ink}>15</Disp></div>
      </div>
    </AbsoluteFill>
  );
};

export const Hook: React.FC<SceneProps> = (P) => {
  const {t, c, v} = P;
  const moneyIn = c.mil - 0.18;
  const tailIn = c.here - 0.02;
  if (t >= tailIn) return <HookTail {...P} />;
  const first = v === 'A' ? <HookFast {...P} /> : v === 'C' ? <HookCollage {...P} /> : <HookCurryType {...P} />;
  if (t < moneyIn) return first;
  // green panel wipe into the money beat
  const p = p01(t, moneyIn, moneyIn + 0.3, easeInOut);
  const x0 = lerp(-260, W, p);
  return (
    <AbsoluteFill>
      {p < 1 && first}
      <AbsoluteFill style={{clipPath: `polygon(0 0, ${x0}px 0, ${x0}px 100%, 0 100%)`}}><HookMoney {...P} /></AbsoluteFill>
      {p < 1 && <div style={abs({left: x0, top: 0, width: 260, height: H, background: PAL.mil.cream})} />}
    </AbsoluteFill>
  );
};

// =================================================================== BUCKS (Editorial split, cream)
export const Bucks: React.FC<SceneProps> = ({t, c, A}) => {
  const ph = p01(t, 0, 0.45);
  const fine = p01(t, c.fined - 0.05, c.fined + 0.15);
  const r1 = p01(t, c.two - 0.05, c.two + 0.3), r2 = p01(t, c.cap - 0.1, c.cap + 0.25);
  const ink = PAL.mil.green;
  return (
    <AbsoluteFill>
      <Bg c1={PAL.mil.cream} />
      <Reveal p={ph} style={abs({left: 64, top: 236})}><Kicker color={ink} size={30} ls={7}>MILWAUKEE BUCKS · NBA RULING</Kicker></Reveal>
      <div style={abs({left: 64, top: 300, width: 952, height: 520, clipPath: `inset(${(1 - ph) * 100}% 0 0 0)`})}>
        <Pic a={A.bucks} x={0} y={0} w={952} h={520} focus={[0.3, 0.3]} push={0.03 * p01(t, 0, 7, (x) => x)} />
        <FileTag x={18} y={18} />
      </div>
      <div style={abs({left: 50, top: 850, transformOrigin: '10% 60%', transform: `scale(${lerp(1.2, 1, fine)})`, opacity: fine})}>
        <Disp size={300} color={ink} lh={0.9}>$15M</Disp>
      </div>
      <div style={abs({left: 700, top: 900, opacity: fine})}>
        <Disp size={86} color={ink} lh={0.95}>FINE</Disp>
        <Kicker color={ink} size={22} ls={3} style={{marginTop: 10, opacity: 0.8}}>SALARY CAP<br />CIRCUMVENTION</Kicker>
      </div>
      <div style={abs({left: 64, top: 1150, right: 64})}>
        <Reveal p={r1} dir="left" dist={0.4}>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 18}}>
            <Disp size={64} color={ink}>2 FIRST-ROUND PICKS</Disp>
            <Kicker color={ink} size={24} ls={3} style={{opacity: 0.75}}>2031 · 2032</Kicker>
          </div>
        </Reveal>
        <Reveal p={r2} dir="left" dist={0.4} style={{marginTop: 12}}>
          <div style={{display: 'flex', alignItems: 'baseline', gap: 18}}>
            <Disp size={64} color={ink}>GM SUSPENDED</Disp>
            <Kicker color={ink} size={24} ls={3} style={{opacity: 0.75}}>JON HORST · UNTIL AUG 31, 2027</Kicker>
          </div>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== CURRY A (Hero on dark, vertical type)
export const CurryDark: React.FC<SceneProps> = ({t, c, A}) => {
  const a = p01(t, 0, 0.4), tor = p01(t, c.toronto - 0.05, c.toronto + 0.35);
  return (
    <AbsoluteFill>
      <Bg c1="#163A7A" c2="#020612" at="62% 40%" />
      <div style={abs({left: 64, top: 1300, transformOrigin: '0 0', transform: 'rotate(-90deg)'})}>
        <Reveal p={tor} dir="right"><Disp size={300} color={PAL.gsw.yellow}>TORONTO</Disp></Reveal>
      </div>
      <div style={abs({right: 64, top: 232, textAlign: 'right', opacity: p01(t, c.night - 0.25, c.night + 0.1)})}>
        <Kicker color="#fff" size={40} ls={8}>IN ONE NIGHT</Kicker>
      </div>
      <Cut a={A.curry_celebrate} h={1000} cx={700} bottom={1350} fade={220} scale={lerp(1.05, 1, a)} />
      <Vignette o={0.5} />
    </AbsoluteFill>
  );
};

// =================================================================== CURRY B (light, compact live ranking)
type Row = {rank: number; name: string; pts?: string};
export const CurryRank: React.FC<SceneProps> = ({t, c, A, v}) => {
  const right = v === 'R';
  const s1 = p01(t, c.olaj - 0.05, c.olaj + 0.4, easeInOut);   // passes Olajuwon: 17 → 16
  const s2 = p01(t, c.der - 0.05, c.der + 0.4, easeInOut);     // passes DeRozan: 16 → 15
  const pos = 3 - s1 - s2;                                      // Curry's slot (0 = #14 … 3 = #17)
  const out = p01(t, c.two - 0.1, c.two + 0.35, easeInOut);
  const big15 = p01(t, c.fifteen - 0.05, c.fifteen + 0.3) * (1 - out);
  const p31 = p01(t, c.p31 - 0.06, c.p31 + 0.2);
  const tx = right ? 64 : 596;
  const others: (Row & {slot: number})[] = [
    {rank: 14, name: 'WESTBROOK', pts: '27,176', slot: 0},
    {rank: 0, name: 'DEROZAN', pts: '26,952', slot: 1 + s2},
    {rank: 0, name: 'OLAJUWON', pts: '26,946', slot: 2 + s1},
  ];
  const y0 = 470, rh = 104;
  const intro = p01(t, -0.1, 0.4);
  return (
    <AbsoluteFill>
      <Bg c1={PAL.gsw.cream} />
      <div style={abs({left: right ? undefined : 52, right: right ? 52 : undefined, top: 214, opacity: big15})}>
        <Disp size={300} color={PAL.e2a.acc}>15TH</Disp>
      </div>
      <div style={abs({left: right ? undefined : 64, right: right ? 64 : undefined, top: 232, opacity: (1 - big15) * (1 - p31) * intro})}>
        <Disp size={104} color={PAL.gsw.blue}>STEPH CURRY</Disp>
      </div>
      <Cut a={A.curry_dribble} h={880} cx={right ? 760 : 300} bottom={1330} scale={lerp(1.04, 1, intro)} />
      {/* ranking */}
      <div style={abs({left: tx, top: 0, width: 420, height: H, transform: `translateX(${out * (right ? -600 : 600)}px)`, opacity: 1 - out})}>
        <div style={abs({left: 0, top: y0 - 62, opacity: intro})}><Kicker color={PAL.gsw.blue} size={24} ls={5}>NBA ALL-TIME SCORING</Kicker></div>
        {[0, 1, 2, 3].map((k) => (
          <div key={k} style={abs({left: 0, top: y0 + k * rh + 10, opacity: intro})}><Disp size={54} color="rgba(14,30,63,0.35)">{14 + k}</Disp></div>
        ))}
        {others.map((r) => (
          <div key={r.name} style={abs({left: 92, top: y0 + r.slot * rh, opacity: intro})}>
            <Disp size={60} color={PAL.gsw.ink}>{r.name}</Disp>
            <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 20, color: 'rgba(14,30,63,0.6)', letterSpacing: 2, marginTop: 2}}>{r.pts}</div>
          </div>
        ))}
        <div style={abs({left: 76, top: y0 + pos * rh - 10, width: 344, height: 92, background: PAL.gsw.blue, borderRadius: 6,
          boxShadow: '0 12px 28px rgba(29,66,138,0.28)', opacity: intro})}>
          <div style={abs({left: 16, top: 8})}><Disp size={60} color="#fff">CURRY</Disp></div>
          <div style={abs({right: 16, top: 30, opacity: s2})}><Kicker color={PAL.gsw.yellow} size={22} ls={2}>26,959</Kicker></div>
        </div>
      </div>
      {/* two days later: 31 */}
      <div style={abs({left: tx, top: 380, opacity: p01(t, c.two - 0.05, c.two + 0.25)})}>
        <Kicker color={PAL.e2a.acc2} size={28} ls={6}>TWO DAYS LATER</Kicker>
      </div>
      <div style={abs({left: tx - 8, top: 430, transformOrigin: '0 50%', transform: `scale(${lerp(1.15, 1, p31)})`, opacity: p31})}>
        <Disp size={470} color={PAL.gsw.blue}>31</Disp>
      </div>
      <div style={abs({left: tx, top: 880, opacity: p01(t, c.p31 + 0.25, c.p31 + 0.55)})}>
        <Disp size={84} color={PAL.e2a.acc2}>POINTS</Disp>
        <Kicker color={PAL.gsw.ink} size={24} ls={3} style={{marginTop: 14, lineHeight: 1.5}}>6 THREES<br />W 116–101 AT MILWAUKEE</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== BOSTON (Data hero: 9 → 35)
export const Boston: React.FC<SceneProps> = ({t, c, A, v}) => {
  const light = v === 'light';
  const bg = light ? '#F4F6F2' : undefined;
  const ink = light ? PAL.bos.green : '#fff';
  const words = 1 - p01(t, c.nine - 0.2, c.nine + 0.05);
  const nine = p01(t, c.nine - 0.05, c.nine + 0.2);
  const sw = p01(t, c.p35 - 0.06, c.p35 + 0.22, easeInOut);
  const intro = p01(t, -0.05, 0.45);
  const side = light ? -1 : 1;
  const tcx = light ? 280 : 810;
  const numLeft = light ? 480 : 64;
  return (
    <AbsoluteFill>
      {light ? <Bg c1={bg!} /> : <Bg c1="#0B6A35" c2={PAL.bos.ink} at="65% 35%" />}
      <div style={abs({left: numLeft, top: 300, opacity: words})}>
        <Reveal p={p01(t, c.nobody - 0.1, c.nobody + 0.2)}><Disp size={150} color={ink}>NOBODY</Disp></Reveal>
        <Reveal p={p01(t, c.stop - 0.3, c.stop)}><Disp size={150} color={ink}>CAN STOP</Disp></Reveal>
        <Reveal p={p01(t, c.boston - 0.1, c.boston + 0.2)}><Disp size={150} color={light ? PAL.e2a.acc2 : PAL.e2a.acc}>BOSTON</Disp></Reveal>
      </div>
      <Swap p={sw} style={{position: 'absolute', left: numLeft - 10, top: 170, height: 1060, width: 900, opacity: nine}}
        a={<Disp size={1040} color={ink} lh={0.92} style={{transform: `scale(${lerp(1.12, 1, nine)})`, transformOrigin: '0 50%'}}>9</Disp>}
        b={<Disp size={600} color={light ? PAL.e2a.acc2 : PAL.e2a.acc} lh={1.25} style={{marginTop: 150}}>35</Disp>} />
      <Cut a={A.tatum} h={1090} cx={tcx} bottom={1336} fade={110} scale={lerp(1.04, 1, intro)} dx={side * (1 - intro) * 40} />
      <div style={abs({left: light ? 480 : 64, top: 232, opacity: p01(t, c.tatum - 0.1, c.tatum + 0.2)})}>
        <Kicker color={ink} size={32} ls={7}>JAYSON TATUM</Kicker>
      </div>
      <div style={abs({left: numLeft, top: 1212, opacity: nine})}>
        <Swap p={sw} style={{height: 50, width: 640}}
          a={<Kicker color={ink} size={40} ls={6}>STRAIGHT WINS</Kicker>}
          b={<Kicker color={ink} size={34} ls={4}>PTS · W 118–115 vs DET</Kicker>} />
        <div style={{display: 'flex', gap: 10, marginTop: 22, alignItems: 'center'}}>
          {Array.from({length: 9}).map((_, i) => (
            <div key={i} style={{width: 30, height: 30, borderRadius: 4, background: light ? PAL.bos.green : PAL.e2a.acc,
              opacity: p01(t, c.nine + i * 0.05, c.nine + i * 0.05 + 0.12)}} />
          ))}
          <Kicker color={ink} size={22} ls={3} style={{marginLeft: 12, opacity: sw}}>9 STRAIGHT</Kicker>
        </div>
      </div>
      {!light && <Vignette o={0.4} />}
    </AbsoluteFill>
  );
};

// =================================================================== GIANNIS (Hero with spatial stats)
export const Giannis: React.FC<SceneProps> = ({t, c, A, v}) => {
  const p33 = p01(t, c.p33 - 0.06, c.p33 + 0.25), reb = p01(t, c.reb - 0.05, c.reb + 0.25), blk = p01(t, c.blk - 0.05, c.blk + 0.25);
  const intro = p01(t, -0.05, 0.5);
  if (v === 'band') {
    return (
      <AbsoluteFill>
        <Bg c1="#0B0B0C" />
        <div style={abs({left: 64, top: 232})}><Kicker color="#fff" size={30} ls={7}>GIANNIS · MIAMI HEAT</Kicker></div>
        <Pic a={A.giannis_photo} x={0} y={300} w={1080} h={720} focus={[0.5, 0.35]} push={0.03 * intro} />
        <div style={abs({left: 64, top: 1060, display: 'flex', gap: 60})}>
          {[['33', 'PTS', p33], ['10', 'REB', reb], ['6', 'BLK', blk]].map(([n, l, p]: any) => (
            <div key={l} style={{opacity: p, transform: `translateY(${(1 - p) * 30}px)`}}>
              <Disp size={190} color={l === 'BLK' ? PAL.mia.yellow : '#fff'}>{n}</Disp>
              <Kicker color={PAL.mia.red} size={30} ls={6}>{l}</Kicker>
            </div>
          ))}
        </div>
      </AbsoluteFill>
    );
  }
  const light = v === 'light';
  const ink = light ? PAL.mia.black : '#fff';
  return (
    <AbsoluteFill>
      {light ? <Bg c1="#F5F2EE" /> : <Bg c1="#4A0812" c2="#050102" at="45% 30%" />}
      <div style={abs({left: 0, right: 0, top: 236, display: 'flex', justifyContent: 'center', opacity: p33, transform: `scale(${lerp(1.1, 1, p33)})`, transformOrigin: '50% 60%'})}>
        <Disp size={700} color={PAL.mia.red}>33</Disp>
      </div>
      <div style={abs({right: 64, top: 236, textAlign: 'right', opacity: p33})}><Kicker color={ink} size={40} ls={8}>PTS</Kicker></div>
      <div style={abs({left: 64, top: 232, opacity: intro})}><Kicker color={ink} size={30} ls={7}>GIANNIS · MIAMI HEAT</Kicker></div>
      <Cut a={A.giannis} w={1010} cx={560} bottom={1330} fade={150} scale={lerp(1.04, 1, intro)} />
      {!light && <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(5,1,2,0.92) 0px, rgba(5,1,2,0.0) 420px)', top: 'auto', height: 1920}} />}
      {/* secondary zones */}
      <div style={abs({left: 64, top: 1080, opacity: reb})}>
        <Disp size={170} color={ink}>10</Disp>
        <Kicker color={ink} size={28} ls={6}>REBOUNDS</Kicker>
      </div>
      <Line x1={250} y1={1150} x2={330} y2={1020} p={reb} color={light ? 'rgba(0,0,0,0.45)' : 'rgba(255,255,255,0.6)'} />
      <div style={abs({left: 690, top: 1080, opacity: blk})}>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 16}}>
          <Disp size={170} color={PAL.mia.yellow}>6</Disp>
          <div style={{paddingBottom: 18}}><Kicker color={PAL.mia.yellow} size={20} ls={3}>SEASON<br />HIGH</Kicker></div>
        </div>
        <Kicker color={ink} size={28} ls={6}>BLOCKS</Kicker>
      </div>
      <Line x1={700} y1={1100} x2={640} y2={960} p={blk} color={PAL.mia.yellow} />
      <div style={abs({left: 64, top: 1268, opacity: p01(t, c.rim - 0.2, c.rim + 0.2)})}>
        <Kicker color={light ? 'rgba(0,0,0,0.6)' : 'rgba(255,255,255,0.75)'} size={22} ls={4}>W 119–107 vs SACRAMENTO · 20 DEC</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== ZVEZDA team + scoreboard (Match result)
export const ZvezdaScore: React.FC<SceneProps> = ({t, c, A, v}) => {
  const top = v === 'top';
  const intro = p01(t, -0.05, 0.45);
  const s1 = p01(t, c.red - 0.05, c.red + 0.25), s2 = p01(t, c.beat - 0.05, c.beat + 0.25);
  const m40 = p01(t, c.by40 - 0.05, c.by40 + 0.2);
  const hist = p01(t, c.biggest - 0.1, c.biggest + 0.2);
  const photoY = top ? 900 : 300;
  const scoreY = top ? 380 : 1062;
  return (
    <AbsoluteFill>
      <Bg c1={top ? PAL.zvz.red : PAL.zvz.black} c2={top ? PAL.zvz.deep : undefined} />
      <div style={abs({left: 0, top: photoY, width: W, height: 720, clipPath: `inset(0 ${(1 - intro) * 100}% 0 0)`})}>
        <Pic a={A.zvezda_team} x={0} y={0} w={1080} h={720} push={0.035 * p01(t, 0, 6, (x) => x)} />
        {!top && <div style={abs({left: 0, right: 0, bottom: 0, height: 220, background: `linear-gradient(to top, ${PAL.zvz.black}, transparent)`})} />}
      </div>
      <div style={abs({left: 64, top: 232, right: 64, height: 44})}>
        <Swap p={hist} style={{height: 44}}
          a={<Kicker color="#fff" size={30} ls={7}>EUROLEAGUE · ROUND 18 · BELGRADE</Kicker>}
          b={<Kicker color="#fff" size={30} ls={3}>BIGGEST EUROLEAGUE WIN IN CLUB HISTORY</Kicker>} />
      </div>
      <div style={abs({left: 64, top: scoreY})}>
        <Reveal p={s1}><Disp size={230} color="#fff">113</Disp></Reveal>
        <Kicker color="#fff" size={24} ls={5} style={{opacity: s1, marginTop: 6}}>CRVENA ZVEZDA</Kicker>
      </div>
      <div style={abs({right: 64, top: scoreY, textAlign: 'right'})}>
        <Reveal p={s2}><Disp size={230} color={top ? 'rgba(255,255,255,0.55)' : '#8C8C90'}>73</Disp></Reveal>
        <Kicker color={top ? 'rgba(255,255,255,0.8)' : '#8C8C90'} size={24} ls={5} style={{opacity: s2, marginTop: 6}}>BEŞIKTAŞ</Kicker>
      </div>
      <div style={abs({left: 540 - 105, top: scoreY + 50, width: 210, height: 130, background: top ? '#fff' : PAL.zvz.red, borderRadius: 8,
        display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${lerp(0.6, 1, m40)})`, opacity: m40})}>
        <Disp size={104} color={top ? PAL.zvz.red : '#fff'}>+40</Disp>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== ZVEZDA player: 37 TEAM assists vs individual line
export const ZvezdaAssists: React.FC<SceneProps> = ({t, c, A}) => {
  const intro = p01(t, -0.05, 0.4);
  const n = p01(t, c.ast37 - 0.12, c.ast37 + 0.2);
  const rec = p01(t, c.short - 0.08, c.short + 0.3);
  return (
    <AbsoluteFill>
      <Bg c1="#E0182F" c2={PAL.zvz.deep} at="50% 30%" />
      <div style={abs({left: 0, right: 0, top: 190, display: 'flex', justifyContent: 'center', opacity: n, transform: `scale(${lerp(1.12, 1, n)})`})}>
        <Disp size={640} color="#fff">37</Disp>
      </div>
      <Cut a={A.zvezda_player} w={1020} cx={560} bottom={1200} fade={170} scale={lerp(1.05, 1, intro)} />
      <div style={abs({left: 64, top: 1080, opacity: n})}><Kicker color="#fff" size={36} ls={7} style={{textShadow: '0 2px 12px rgba(0,0,0,0.35)'}}>TEAM ASSISTS</Kicker></div>
      <div style={abs({left: 64, top: 1140, opacity: rec})}>
        <div style={{display: 'flex', gap: 4}}>
          {Array.from({length: 38}).map((_, i) => (
            <div key={i} style={{width: 20, height: 34, borderRadius: 2, background: i < 37 ? '#fff' : 'transparent', border: i < 37 ? 'none' : '2px solid #fff',
              boxSizing: 'border-box', opacity: p01(t, c.short + i * 0.008, c.short + i * 0.008 + 0.1)}} />
          ))}
        </div>
        <Kicker color="#fff" size={24} ls={3} style={{marginTop: 14}}>ONE SHORT OF THE EUROLEAGUE RECORD (38)</Kicker>
      </div>
      <div style={abs({left: 64, top: 1262, opacity: p01(t, c.short + 0.4, c.short + 0.7)})}>
        <Kicker color="rgba(255,255,255,0.85)" size={20} ls={2.5}>INDIVIDUAL · CHRIS JONES #1 · 19 PTS · 12 AST · ROUND 18 MVP</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== MILANO (Team portrait + statistical timeline)
const MIL_WINS = ['RED', 'ULK', 'ASV', 'HTA', 'MUN', 'BES', 'IST'];
export const Milano: React.FC<SceneProps> = ({t, c, A, v}) => {
  const dark = v === 'dark';
  const ink = dark ? '#fff' : PAL.emi.ink;
  const intro = p01(t, -0.05, 0.4);
  const r = p01(t, c.onet - 0.1, c.onet + 0.2);
  const k = MIL_WINS.map((_, i) => p01(t, c.seven + i * 0.14, c.seven + i * 0.14 + 0.12));
  const wins = 1 + k.filter((x) => x >= 0.5).length;
  return (
    <AbsoluteFill>
      <Bg c1={dark ? '#111' : PAL.emi.paper} />
      <Reveal p={intro} style={abs({left: 64, top: 236})}><Disp size={128} color={PAL.emi.red}>OLIMPIA MILANO</Disp></Reveal>
      <div style={abs({left: 0, top: 420, width: W, height: 608, clipPath: `inset(0 0 ${(1 - intro) * 100}% 0)`})}>
        <Pic a={A.milano} x={0} y={0} w={1080} h={608} />
      </div>
      <div style={abs({left: 64, top: 1058, opacity: r})}>
        <Disp size={190} color={ink}>{wins}–10</Disp>
        <Kicker color={dark ? 'rgba(255,255,255,0.6)' : PAL.emi.grey} size={20} ls={3} style={{marginTop: 8}}>
          {wins === 1 ? 'AFTER ROUND 11 · 12 NOV' : 'EUROLEAGUE RECORD NOW'}</Kicker>
      </div>
      <div style={abs({left: 520, top: 1072, width: 496, display: 'flex', flexWrap: 'wrap', gap: 10})}>
        {MIL_WINS.map((code, i) => (
          <div key={code} style={{width: 114, height: 62, borderRadius: 6, background: k[i] > 0 ? PAL.emi.red : dark ? '#2a2a2a' : '#E4E0DA',
            display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: lerp(0.5, 1, r), transform: `scale(${lerp(0.85, 1, k[i])})`}}>
            <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: k[i] > 0 ? '#fff' : dark ? '#666' : '#9C978F'}}>{code}</span>
          </div>
        ))}
      </div>
      <div style={abs({left: 520, top: 1232, opacity: p01(t, c.wins - 0.1, c.wins + 0.2)})}>
        <Kicker color={PAL.emi.red} size={26} ls={4}>7 STRAIGHT WINS</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== WNBA / HOUSTON (Editorial split → graphic object)
export const Wnba: React.FC<SceneProps> = ({t, c, A, v}) => {
  const light = v === 'light';
  const bg = light ? '#F3F5F8' : undefined;
  const ink = light ? PAL.wnba.navy : '#fff';
  const intro = p01(t, -0.05, 0.4);
  const sch = p01(t, c.sched - 0.1, c.sched + 0.25), tm = p01(t, c.teams - 0.08, c.teams + 0.22);
  const L2 = p01(t, c.comets - 0.35, c.comets + 0.05, easeInOut);
  const card = p01(t, c.comets - 0.2, c.comets + 0.35);
  const rec = p01(t, c.record - 0.08, c.record + 0.25);
  return (
    <AbsoluteFill>
      {light ? <Bg c1={bg!} /> : <Bg c1="#123766" c2={PAL.wnba.deep} at="50% 30%" />}
      {/* L1 */}
      <div style={abs({left: 0, top: 0, width: W, height: H, opacity: 1 - L2, transform: `translateY(${-L2 * 80}px)`})}>
        <div style={abs({left: 0, top: 230, width: W, height: 608, clipPath: `inset(0 0 ${(1 - intro) * 100}% 0)`})}>
          <Pic a={A.wnba} x={0} y={0} w={1080} h={608} />
          <FileTag x={20} y={20} />
        </div>
        <div style={abs({left: 64, top: 880})}>
          <Reveal p={intro}><Kicker color={PAL.wnba.orange} size={30} ls={7}>WNBA · OUT NOW</Kicker></Reveal>
          <Reveal p={sch} style={{marginTop: 14}}><Disp size={150} color={ink}>2027 SCHEDULE</Disp></Reveal>
          <Reveal p={tm} style={{marginTop: 10}}><Disp size={150} color={PAL.wnba.red}>15 TEAMS</Disp></Reveal>
        </div>
      </div>
      {/* L2: Comets graphic as an object, then the record */}
      <div style={abs({left: 64, top: 300, width: 440, height: 552, borderRadius: 10, overflow: 'hidden', boxShadow: '0 30px 60px rgba(0,0,0,0.45)',
        opacity: card, transform: `translateY(${(1 - card) * 120}px) rotate(${(1 - card) * -3}deg)`})}>
        <Img src={staticFile(A.comets.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </div>
      <div style={abs({left: 548, top: 330, opacity: card})}>
        <Reveal p={card}><Disp size={112} color={ink}>HOUSTON</Disp></Reveal>
        <Reveal p={p01(t, c.comets + 0.1, c.comets + 0.4)}><Disp size={112} color={PAL.wnba.red}>COMETS</Disp></Reveal>
        <Reveal p={p01(t, c.back - 0.05, c.back + 0.25)} style={{marginTop: 18}}><Kicker color={ink} size={44} ls={6}>ARE BACK</Kicker></Reveal>
      </div>
      <div style={abs({left: 64, top: 930, opacity: rec})}>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 30}}>
          <Disp size={300} color={ink} style={{transform: `scale(${lerp(1.12, 1, rec)})`, transformOrigin: '0 100%'}}>50</Disp>
          <div style={{paddingBottom: 30}}>
            <Disp size={84} color={ink}>GAMES EACH</Disp>
            <Kicker color={PAL.wnba.orange} size={28} ls={5} style={{marginTop: 10}}>A LEAGUE RECORD</Kicker>
            <Kicker color={light ? 'rgba(12,35,64,0.65)' : 'rgba(255,255,255,0.7)'} size={20} ls={3} style={{marginTop: 10}}>COMETS OPEN MAY 7 vs NEW YORK</Kicker>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== AL AHLY (Magazine cover, gold detail)
export const Ahly: React.FC<SceneProps> = ({t, c, A, v}) => {
  const split = v === 'split';
  const intro = p01(t, -0.05, 0.5);
  const ch = p01(t, c.champs - 0.1, c.champs + 0.25), b2b = p01(t, c.b2b - 0.08, c.b2b + 0.25), sc = p01(t, c.pts - 0.05, c.pts + 0.3);
  const push = 0.04 * p01(t, 0, 6.2, (x) => x);
  const ph = split ? {x: 64, y: 300, w: 520, h: 650} : {x: 220, y: 290, w: 640, h: 800};
  const G = PAL.ahly.gold;
  return (
    <AbsoluteFill>
      <Bg c1="#5A0C12" c2={PAL.ahly.deep} at="50% 35%" />
      <div style={abs({left: 64, right: 64, top: 230, textAlign: split ? 'left' : 'center', opacity: intro})}>
        <Kicker color={G} size={24} ls={4}>FIBA WOMEN'S BASKETBALL LEAGUE AFRICA</Kicker>
      </div>
      <div style={abs({left: ph.x, top: ph.y, width: ph.w, height: ph.h, opacity: intro, transform: `translateY(${(1 - intro) * 40}px)`,
        boxShadow: '0 40px 80px rgba(0,0,0,0.5)'})}>
        <Pic a={A.ahly} x={0} y={0} w={ph.w} h={ph.h} push={push} focus={[0.5, 0.55]} />
        <FileTag x={16} y={16} />
        {/* subtle gold corner detail */}
        <div style={abs({left: -14, top: -14, width: 60, height: 3, background: G})} /><div style={abs({left: -14, top: -14, width: 3, height: 60, background: G})} />
        <div style={abs({right: -14, bottom: -14, width: 60, height: 3, background: G})} /><div style={abs({right: -14, bottom: -14, width: 3, height: 60, background: G})} />
      </div>
      {split ? (
        <div style={abs({left: 620, top: 330})}>
          <Reveal p={ch}><Disp size={100} color="#fff" lh={0.95}>AFRICAN<br />CHAMPIONS</Disp></Reveal>
          <Reveal p={b2b} style={{marginTop: 30}}><Disp size={76} color={G}>BACK-TO-BACK</Disp></Reveal>
        </div>
      ) : (
        <div style={abs({left: 0, right: 0, top: 1112, textAlign: 'center'})}>
          <Reveal p={ch}><Disp size={104} color="#fff">AFRICAN CHAMPIONS</Disp></Reveal>
        </div>
      )}
      <div style={abs({left: split ? 64 : 64, right: 64, top: split ? 1010 : 1216, display: 'flex', justifyContent: split ? 'flex-start' : 'space-between',
        alignItems: 'baseline', gap: 40})}>
        {!split && <div style={{opacity: b2b}}><Disp size={82} color={G}>BACK-TO-BACK</Disp></div>}
        <div style={{opacity: sc, transform: `translateY(${(1 - sc) * 20}px)`}}><Disp size={split ? 220 : 82} color="#fff">111–82</Disp></div>
      </div>
      <div style={abs({left: 64, right: 64, top: split ? 1236 : 1300 - 6, textAlign: split ? 'left' : 'right', opacity: sc})}>
        <Kicker color="rgba(255,255,255,0.75)" size={19} ls={3}>FINAL vs FERROVIÁRIO DE MAPUTO · CAIRO</Kicker>
      </div>
    </AbsoluteFill>
  );
};

// =================================================================== CLOSE
export const Close: React.FC<SceneProps> = ({t, c, A, v, d}) => {
  if (v === 'A') {
    const cards: [string, number, number, number, number][] = [
      ['curry_celebrate_photo', 64, 250, 460, 578], ['giannis_photo', 556, 250, 460, 307], ['zvezda_team', 556, 589, 460, 307],
      ['tatum_photo', 64, 860, 300, 560], ['ahly', 396, 920, 400, 500],
    ];
    const col = p01(t, c.follow - 0.15, c.follow + 0.15, easeInOut);
    const word = p01(t, c.follow, c.follow + 0.3);
    return (
      <AbsoluteFill>
        <Bg c1={PAL.e2a.bg} c2={PAL.e2a.deep} />
        {cards.map(([k, x, y, w, h], i) => {
          const a = p01(t, -0.1 + i * 0.07, 0.25 + i * 0.07);
          const cx = x + w / 2, cy = y + h / 2;
          return (
            <div key={k} style={abs({left: lerp(x, 540 - w / 2, col), top: lerp(y, 700 - h / 2, col), width: w, height: h, overflow: 'hidden',
              opacity: a * (1 - col), transform: `scale(${lerp(1, 0.4, col)})`})}>
              <Img src={staticFile(A[k].src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 30%'}} />
            </div>
          );
        })}
        <div style={abs({left: 0, right: 0, top: 560, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: word, transform: `scale(${lerp(1.06, 1, word)})`})}>
          <Img src={staticFile(LOGO)} style={{width: 170 * LOGO_ASPECT, height: 170}} />
          <Disp size={170} color="#fff" style={{marginTop: 30}}><span style={{color: PAL.e2a.acc}}>E2A</span> WEEKLY</Disp>
          <Reveal p={p01(t, c.miss - 0.2, c.miss + 0.15)} style={{marginTop: 22}}><Kicker color={PAL.e2a.acc} size={36} ls={9}>SEE YOU NEXT WEEK</Kicker></Reveal>
        </div>
      </AbsoluteFill>
    );
  }
  const a = p01(t, -0.05, 0.5), s = p01(t, 0.1, 1.6, easeInOut);
  return (
    <AbsoluteFill>
      <Bg c1={PAL.e2a.bg} c2={PAL.e2a.deep} />
      <AbsoluteFill style={{background: `linear-gradient(105deg, transparent ${lerp(-40, 100, s)}%, rgba(255,255,255,0.10) ${lerp(-30, 110, s)}%, transparent ${lerp(-20, 120, s)}%)`}} />
      <div style={abs({left: 0, right: 0, top: 600, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a})}>
        <Img src={staticFile(LOGO)} style={{width: 150 * LOGO_ASPECT, height: 150}} />
        <Disp size={190} color="#fff" style={{marginTop: 30}}><span style={{color: PAL.e2a.acc}}>E2A</span> WEEKLY</Disp>
        <Reveal p={p01(t, c.follow - 0.1, c.follow + 0.25)} style={{marginTop: 30}}>
          <Kicker color="#fff" size={30} ls={4}>FOLLOW FOR YOUR WEEKLY BASKETBALL UPDATE</Kicker>
        </Reveal>
      </div>
    </AbsoluteFill>
  );
};

export const SCENES: Record<string, React.FC<SceneProps>> = {
  hook: Hook, bucks: Bucks, curryDark: CurryDark, curryRank: CurryRank, boston: Boston, giannis: Giannis,
  zvezdaScore: ZvezdaScore, zvezdaAssists: ZvezdaAssists, milano: Milano, wnba: Wnba, ahly: Ahly, close: Close,
};
