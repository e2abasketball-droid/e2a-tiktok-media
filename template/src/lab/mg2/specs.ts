// E2A MG2: machine-readable props schema of every MG2 component (used by the selftest and by generators that write props JSON).
// type: 'pt' = [x,y] px, 'track' = pt | {t,p}[] | (t)=>pt, 'node' = React node, 'pts' = pt[], 'fn' = function.
export type PropType = 'number' | 'string' | 'boolean' | 'pt' | 'pts' | 'track' | 'tracks' | 'node' | 'nodes' | 'object' | 'array' | 'fn';
export type Family = 'FOCUS' | 'COURT' | 'COMPARE' | 'TIME' | 'TRANSITION' | 'BROADCAST' | 'PARTICLES';
export type Spec = {name: string; family: Family; origin: 'NEW' | 'EXTEND' | 'IMPROVED'; required: Record<string, PropType>; optional: Record<string, PropType>;
  /** renders its children / a,b more than once -> not for a live Tactical3D plate */ multiRender?: boolean; note?: string};

export const MG2_SPECS: Spec[] = [
  {name: 'PlayerHighlight', family: 'FOCUS', origin: 'EXTEND', required: {at: 'track'}, optional: {team: 'string', error: 'boolean', label: 'string', radius: 'number', squash: 'number', delay: 'number', lift: 'number', duration: 'number'}, note: 'extends T04 anchored ring / tactical Ring: follows a track'},
  {name: 'BallHighlight', family: 'FOCUS', origin: 'NEW', required: {track: 'track'}, optional: {trail: 'number', radius: 'number', color: 'string', delay: 'number', duration: 'number'}},
  {name: 'ScreenPulse', family: 'FOCUS', origin: 'NEW', required: {}, optional: {beats: 'array', color: 'string', strength: 'number', width: 'number', decay: 'number', duration: 'number'}},
  {name: 'PlayerSpotlight', family: 'FOCUS', origin: 'EXTEND', required: {at: 'track'}, optional: {radius: 'number', squash: 'number', dim: 'number', beam: 'boolean', label: 'string', team: 'string', delay: 'number', duration: 'number'}, note: 'extends screen3d FocusVignette / ewKit Spotlight card'},
  {name: 'PlayerIsolation', family: 'FOCUS', origin: 'NEW', required: {at: 'track'}, optional: {children: 'node', radius: 'number', squash: 'number', desat: 'number', dim: 'number', blur: 'number', delay: 'number', ring: 'boolean', duration: 'number'}, multiRender: true},
  {name: 'PlayerTag', family: 'FOCUS', origin: 'EXTEND', required: {at: 'track'}, optional: {number: 'string', name: 'string', team: 'string', error: 'boolean', lift: 'number', delay: 'number', duration: 'number'}, note: 'extends screen3d PinLabel: auto side flip in the safe area'},
  {name: 'MovementArrow', family: 'COURT', origin: 'EXTEND', required: {points: 'pts'}, optional: {kind: 'string', at: 'number', draw: 'number', color: 'string', width: 'number', flow: 'boolean', label: 'string', duration: 'number'}, note: 'PathReveal = notation; this = tapered telestrator ribbon with flowing chevrons'},
  {name: 'PassLine', family: 'COURT', origin: 'EXTEND', required: {from: 'track', to: 'track'}, optional: {at: 'number', flight: 'number', kind: 'string', defenders: 'tracks', laneHalf: 'number', showLane: 'boolean', label: 'string', duration: 'number'}, note: 'extends tactical PassLane / T05 (play-bound): measured lane from px'},
  {name: 'BallTrajectory', family: 'COURT', origin: 'NEW', required: {from: 'pt', to: 'pt'}, optional: {lift: 'number', path: 'pts', floor: 'pts', at: 'number', flight: 'number', result: 'string', label: 'string', duration: 'number'}},
  {name: 'DistanceIndicator', family: 'COURT', origin: 'EXTEND', required: {a: 'track', b: 'track'}, optional: {pxPerMetre: 'number', metres: 'fn', tone: 'string', label: 'string', at: 'number', decimals: 'number', duration: 'number'}, note: 'extends tactical Separation / T11 (play-bound)'},
  {name: 'AdvantageMeter', family: 'COURT', origin: 'NEW', required: {}, optional: {from: 'number', to: 'number', at: 'number', move: 'number', label: 'string', offence: 'string', defence: 'string', y: 'number', duration: 'number'}},
  {name: 'NumbersAdvantage', family: 'COURT', origin: 'NEW', required: {zone: 'pts', offence: 'pts', defence: 'pts'}, optional: {at: 'number', label: 'string', chipY: 'number', duration: 'number'}},
  {name: 'CourtZone', family: 'COURT', origin: 'EXTEND', required: {shape: 'object'}, optional: {style: 'string', color: 'string', label: 'string', at: 'number', sweep: 'number', duration: 'number'}, note: 'extends tactical OpenSpace (play-bound)'},
  {name: 'MatchupLinks', family: 'COURT', origin: 'NEW', required: {pairs: 'array'}, optional: {maxGapM: 'number', pxPerMetre: 'number', at: 'number', duration: 'number'}},
  {name: 'GhostCompare', family: 'COMPARE', origin: 'NEW', required: {a: 'node', b: 'node'}, optional: {switchAt: 'number', rewind: 'number', ghost: 'number', labels: 'array', ghostLayer: 'node', duration: 'number'}, multiRender: true},
  {name: 'CorrectWrong', family: 'COMPARE', origin: 'EXTEND', required: {wrong: 'node', right: 'node'}, optional: {switchAt: 'number', hold: 'number', rewind: 'number', defensive: 'boolean', wrongLabel: 'string', rightLabel: 'string', why: 'string', duration: 'number'}, note: 'MistakeVsCorrection = text intro card; this wraps the two real clips'},
  {name: 'SlowMoTreatment', family: 'TIME', origin: 'EXTEND', required: {}, optional: {children: 'node', rate: 'number', echo: 'number', echoGap: 'number', bars: 'boolean', tag: 'string', grade: 'boolean', duration: 'number'}, multiRender: true, note: 'SlowMoRamp = speed ramp; this = constant-rate slow-mo look'},
  {name: 'TacticalZoom', family: 'TIME', origin: 'NEW', required: {focus: 'track'}, optional: {children: 'node', scale: 'number', at: 'number', zin: 'number', hold: 'number', zout: 'number', reticle: 'boolean', label: 'string', duration: 'number'}},
  {name: 'DepthOfField', family: 'TIME', origin: 'NEW', required: {}, optional: {children: 'node', focusY: 'number', rackTo: 'number', rackAt: 'number', rack: 'number', band: 'number', blur: 'number', duration: 'number'}, multiRender: true},
  {name: 'ParallaxStack', family: 'TIME', origin: 'NEW', required: {layers: 'array'}, optional: {drift: 'pt', zoom: 'number', at: 'number', move: 'number', duration: 'number'}},
  {name: 'StreakWipe', family: 'TRANSITION', origin: 'NEW', required: {a: 'node', b: 'node'}, optional: {at: 'number', len: 'number', angle: 'number', duration: 'number'}},
  {name: 'ChevronWipe', family: 'TRANSITION', origin: 'NEW', required: {a: 'node', b: 'node'}, optional: {at: 'number', len: 'number', dir: 'string', duration: 'number'}},
  {name: 'BloomDissolve', family: 'TRANSITION', origin: 'NEW', required: {a: 'node', b: 'node'}, optional: {at: 'number', len: 'number', warmth: 'number', duration: 'number'}},
  {name: 'LetterboxSlit', family: 'TRANSITION', origin: 'EXTEND', required: {a: 'node', b: 'node'}, optional: {at: 'number', len: 'number', title: 'string', duration: 'number'}, note: 'extends E2ACinematic iris/bars (one composition)'},
  {name: 'RealToAnimation', family: 'TRANSITION', origin: 'NEW', required: {real: 'node', anim: 'node'}, optional: {at: 'number', len: 'number', dir: 'string', anchors: 'array', tag: 'string', duration: 'number'}},
  {name: 'SportsLowerThird', family: 'BROADCAST', origin: 'EXTEND', required: {title: 'string'}, optional: {variant: 'string', kicker: 'string', sub: 'string', y: 'number', duration: 'number'}, note: 'PlayerLowerThird = player ID; this = topic / coach / quote'},
  {name: 'ScoreBug', family: 'BROADCAST', origin: 'EXTEND', required: {home: 'object', away: 'object'}, optional: {period: 'string', clock: 'number', running: 'boolean', shotClock: 'number', possession: 'string', x: 'number', y: 'number', duration: 'number'}, note: 'pro Scoreboard = full-screen card; this = compact live bug'},
  {name: 'ParticleField', family: 'PARTICLES', origin: 'NEW', required: {}, optional: {kind: 'string', count: 'number', seed: 'number', area: 'object', color: 'string', opacity: 'number', duration: 'number'}},
  {name: 'ParticleBurst', family: 'PARTICLES', origin: 'EXTEND', required: {at: 'track'}, optional: {time: 'number', count: 'number', seed: 'number', spread: 'number', color: 'string', life: 'number', duration: 'number'}, note: 'extends pro Burst (fixed) with seeded physics'},
  {name: 'FreezeWrap', family: 'TIME', origin: 'IMPROVED', required: {freezeAt: 'number'}, optional: {children: 'node', hold: 'number', focus: 'pt', radius: 'number', dim: 'number', label: 'string', corners: 'boolean', push: 'number', flash: 'boolean', desaturate: 'number', duration: 'number'}, note: 'lib ../mg: + push / flash / desaturate (opt-in)'},
  {name: 'TwoReadsIntro', family: 'COMPARE', origin: 'IMPROVED', required: {}, optional: {title: 'string', left: 'string', right: 'string', leftContent: 'node', rightContent: 'node', mode: 'string', switchAt: 'number', contentFade: 'boolean', duration: 'number'}, note: 'lib ../mg: default split (session 1, unchanged); mode="sequential" is the explicit opt-in for gameplay (no split-screen gameplay)'},
];

const isPt = (v: unknown) => Array.isArray(v) && v.length === 2 && v.every((n) => typeof n === 'number' && Number.isFinite(n));
const isKeys = (v: unknown) => Array.isArray(v) && v.length > 0 && v.every((k) => k && typeof k === 'object' && typeof (k as {t: unknown}).t === 'number' && isPt((k as {p: unknown}).p));
export const checkType = (v: unknown, ty: PropType): boolean => {
  switch (ty) {
    case 'number': return typeof v === 'number' && Number.isFinite(v);
    case 'string': return typeof v === 'string';
    case 'boolean': return typeof v === 'boolean';
    case 'pt': return isPt(v);
    case 'pts': return Array.isArray(v) && v.length >= 2 && v.every(isPt);
    case 'track': return isPt(v) || isKeys(v) || typeof v === 'function';
    case 'tracks': return Array.isArray(v) && v.every((x) => isPt(x) || isKeys(x) || typeof x === 'function');
    case 'node': return v !== undefined;
    case 'nodes': return Array.isArray(v);
    case 'object': return !!v && typeof v === 'object' && !Array.isArray(v);
    case 'array': return Array.isArray(v);
    case 'fn': return typeof v === 'function';
  }
};
/** list of problems with a props object for a component (empty = valid) */
export const validateProps = (name: string, props: Record<string, unknown>): string[] => {
  const s = MG2_SPECS.find((x) => x.name === name);
  if (!s) return [`unknown component ${name}`];
  const errs: string[] = [];
  for (const [k, ty] of Object.entries(s.required)) if (!(k in props) || !checkType(props[k], ty)) errs.push(`${name}.${k} required ${ty}`);
  for (const [k, v] of Object.entries(props)) {
    const ty = s.required[k] ?? s.optional[k];
    if (!ty) errs.push(`${name}.${k} unknown prop`);
    else if (v !== undefined && !checkType(v, ty)) errs.push(`${name}.${k} expected ${ty}`);
  }
  return errs;
};
