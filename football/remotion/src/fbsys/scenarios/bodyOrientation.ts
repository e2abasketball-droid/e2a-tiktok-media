// FB-20261204-body-orientation — TACTICAL SCENE SYSTEM data.
// Concept: "The importance of body orientation and first touch when playing out under pressure".
// Right-back (RB #2) receives from the right centre-back (CB #4); the opposing left winger (LW #11) jumps to press.
// Attack direction: +x (our own goal is at x = -52.5). The right touchline is y = -34.
//
// Every variant starts from the SAME positions, the SAME pass (time, speed, line) so that comparisons are valid;
// only the RB's body shape and the winger's pressing line change.
//   closed   RB square to the passer, eyes only on the ball, stops the ball, must turn -> winger arrives
//   open     RB opens hips/shoulders while the ball travels, scans, receives across the body (back foot)
//   outside  winger presses on a curved line that protects the outside (RB -> RW lane) -> first touch inside, drive
//   insideA  winger presses from inside (protects the inside lane) -> touch forward, pass outside to RW
//   insideB  same pressure -> first touch forward down the line, drive into space
import type {Actor, Contact, HeadKey, PathKey, Scenario, V2} from '../motion';
import {rad} from '../motion';

// shared geometry --------------------------------------------------------------------------------------
export const ATTACK_DIR = 0; // deg, +x
export const B0: V2 = [-35.6, -10.4]; // ball at the CB's feet
export const R: V2 = [-30.4, -26.3]; // reception point (ball centre) of the RB
export const T_PASS = 0.9;
export const T_RECV = 2.5;
export const RW0: V2 = [-13.6, -31.0];
const PASS_DIR = (Math.atan2(R[1] - B0[1], R[0] - B0[0]) * 180) / Math.PI; // about -72 deg

/** pelvis position that puts the ball at the front-right (right foot) or front-left of the body */
export const pelvisFor = (ball: V2, yawDeg: number, foot: 'R' | 'L', back = 0.13, side = 0.3): V2 => {
  const y = rad(yawDeg);
  const f: V2 = [Math.cos(y), Math.sin(y)];
  const l: V2 = [-Math.sin(y), Math.cos(y)];
  const s = foot === 'R' ? 1 : -1;
  return [ball[0] - f[0] * back + l[0] * side * s, ball[1] - f[1] * back + l[1] * side * s];
};
const at = (p: V2, dirDeg: number, d: number): V2 => [p[0] + Math.cos(rad(dirDeg)) * d, p[1] + Math.sin(rad(dirDeg)) * d];
const k = (t: number, p: V2): PathKey => [t, p[0], p[1]];

// CB: on the ball, passes with the right foot (inside), then steps up behind the play
const cbPelvis = pelvisFor(B0, PASS_DIR, 'R', 0.16, 0.3);
const CB = (): Actor => ({
  id: 'CB',
  team: 'navy',
  number: 4,
  role: 'RCB',
  skin: 1,
  path: [k(0, at(cbPelvis, PASS_DIR + 180, 0.25)), k(0.45, cbPelvis), k(0.9, cbPelvis), k(1.6, at(cbPelvis, -20, 0.9)), k(3.2, at(cbPelvis, -10, 2.6)), k(6, at(cbPelvis, -5, 4.2))],
  yaw: [[0, PASS_DIR + 6], [0.9, PASS_DIR], [1.5, PASS_DIR + 8], [3.5, -20]],
  head: [{t: 0, look: 'RB'}, {t: 0.45, look: 'ball'}, {t: 1.15, look: 'ball'}],
});
// context players (do not take part, only give the picture its meaning)
const DM = (): Actor => ({id: 'DM', team: 'navy', number: 6, role: 'DM', skin: 4, path: [k(0, [-30.6, -13.2]), k(1.2, [-30.6, -13.2]), k(3.4, [-29.6, -14.6]), k(6, [-28.2, -15.6])], yaw: [[0, 200], [1.2, 230], [3.4, 300], [6, 320]], head: [{t: 0, look: 'ball'}]});
const RW = (): Actor => ({id: 'RW', team: 'navy', number: 7, role: 'RW', skin: 5, path: [k(0, RW0), k(1.6, RW0), k(3.4, [-13.1, -31.1]), k(6, [-12.4, -31.2])], yaw: [[0, 170], [2.6, 175]], head: [{t: 0, look: 'ball'}]});
const ST = (): Actor => ({id: 'ST', team: 'white', number: 9, role: 'ST', skin: 2, path: [k(0, [-31.0, -9.2]), k(0.9, [-31.6, -9.4]), k(2.6, [-32.6, -11.2]), k(6, [-33.2, -12.4])], yaw: [[0, 195], [1.0, 205], [2.6, 240]], head: [{t: 0, look: 'ball'}], crouch: [[0, 0.03]]});
const CM = (): Actor => ({id: 'CM', team: 'white', number: 8, role: 'CM', skin: 6, path: [k(0, [-17.2, -14.4]), k(1.4, [-17.2, -14.4]), k(3.6, [-18.4, -16.0]), k(6, [-19.6, -17.4])], yaw: [[0, 200], [3, 215]], head: [{t: 0, look: 'ball'}]});

const PASS: Contact = {t: T_PASS, by: 'CB', foot: 'R', kind: 'pass', at: B0, out: PASS_DIR, note: 'CB inside of the right foot, firm ground pass (11.6 m/s) to the RB'};

// RB scanning: passer -> winger -> forward option -> winger -> ball (head turns are eased over 0.2 s)
const scanOpen = (after: HeadKey[]): HeadKey[] => [
  {t: 0, look: 'ball'},
  {t: 0.55, look: 'LW'},
  {t: 0.86, look: 'ball'},
  {t: 1.38, look: 'RW'},
  {t: 1.72, look: 'LW'},
  {t: 2.04, look: 'ball', dt: 0.16},
  ...after,
];

const rbOpenPelvis = pelvisFor(R, 40, 'R');
const rbStart: V2 = [-31.15, -26.95];

// winger start and the three pressing lines ---------------------------------------------------------------
const LW0: V2 = [-23.2, -21.0];

const base = (id: string, title: string, rb: Actor, lw: Actor, contacts: Contact[], extra: Actor[] = [], lastSpeed = 0): Scenario => ({
  id,
  title,
  duration: 5.6,
  actors: [CB(), rb, lw, RW(), DM(), ST(), CM(), ...extra],
  ballStart: B0,
  contacts: [PASS, ...contacts],
  lastSpeed,
});

// neutral pressing line (comparison scenes): straight at the RB
const lwNeutral = (): Actor => ({
  id: 'LW',
  team: 'white',
  number: 11,
  role: 'LW',
  skin: 3,
  path: [k(0, LW0), k(0.6, [-23.35, -21.2]), k(1.2, [-24.15, -22.25]), k(1.7, [-25.35, -23.5]), k(2.15, [-26.5, -24.6]), k(2.5, [-27.15, -25.15]), k(2.95, [-27.75, -25.6]), k(3.45, [-28.25, -25.9]), k(4.2, [-28.55, -26.05]), k(5.6, [-28.6, -26.1])],
  yaw: [[0, 195], [0.6, 205], [1.0, 225], [2.15, 222], [2.6, 205], [3.6, 200]],
  head: [{t: 0, look: 'ball'}, {t: 1.9, look: 'RB'}, {t: 2.35, look: 'ball'}],
  crouch: [[0, 0], [2.1, 0], [2.6, 0.07]],
  arms: [[0, 0], [2.2, 0], [2.7, 0.45]],
});

// ---------------------------------------------------------------------------------------- CLOSED
const rbClosedPelvis = pelvisFor(R, 108, 'R', 0.16, 0.22);
const stopAt = at(R, PASS_DIR, 0.32);
export const CLOSED: Scenario = base(
  'bo-closed',
  'Closed body shape (square to the passer)',
  {
    id: 'RB',
    team: 'navy',
    number: 2,
    role: 'RB',
    skin: 0,
    path: [k(0, rbStart), k(0.9, rbStart), k(2.2, rbClosedPelvis), k(2.5, rbClosedPelvis), k(2.95, at(rbClosedPelvis, PASS_DIR, 0.22)), k(3.45, at(rbClosedPelvis, -40, 0.42)), k(5.6, at(rbClosedPelvis, -40, 0.5))],
    yaw: [[0, 100], [1.0, 108], [2.62, 108], [3.0, 70], [3.5, 15], [5.6, 5]],
    torso: [[0, 0], [2.6, 0], [3.1, -15], [3.6, 0]],
    head: [{t: 0, look: 'ball'}, {t: 2.75, look: 'LW', dt: 0.2}, {t: 3.25, look: 'ball'}],
    crouch: [[0, 0.02], [2.2, 0.05], [2.7, 0.06], [3.6, 0.04]],
  },
  lwNeutral(),
  [
    {t: T_RECV, by: 'RB', foot: 'R', kind: 'receive', at: R, out: PASS_DIR, note: 'stops the ball facing the passer: it stays at his feet, nothing gained'},
    {t: 3.4, by: 'RB', foot: 'R', kind: 'touch', at: stopAt, out: -8, note: 'second touch needed to set the ball forward, after turning the body'},
  ],
  [],
  1.1,
);

// ---------------------------------------------------------------------------------------- OPEN (neutral press)
const o1 = at(R, 18, 1.15);
const o2 = at(o1, 30, 1.6);
const o3 = at(o2, 32, 1.9);
const o4 = at(o3, 32, 2.1);
export const OPEN: Scenario = base(
  'bo-open',
  'Open body shape (hips and shoulders open to the pitch)',
  {
    id: 'RB',
    team: 'navy',
    number: 2,
    role: 'RB',
    skin: 0,
    path: [k(0, rbStart), k(0.9, rbStart), k(2.25, rbOpenPelvis), k(2.5, at(rbOpenPelvis, 18, 0.08)), k(3.12, pelvisFor(o1, 24, 'R', 0.3, 0.28)), k(3.7, pelvisFor(o2, 30, 'R', 0.4, 0.28)), k(4.3, pelvisFor(o3, 32, 'R', 0.42, 0.28)), k(4.95, pelvisFor(o4, 32, 'R', 0.45, 0.28)), k(5.6, at(pelvisFor(o4, 32, 'R', 0.45, 0.28), 32, 2.3))],
    yaw: [[0, 100], [1.0, 104], [2.15, 40], [2.5, 40], [3.0, 24], [3.6, 30]],
    torso: [[0, 0], [1.2, 0], [2.2, 12], [2.55, 0]],
    head: scanOpen([{t: 2.68, look: 24}, {t: 3.2, look: 'ball'}, {t: 3.5, look: 30}]),
    crouch: [[0, 0.02], [2.1, 0.05], [2.6, 0.05], [3.2, 0.02]],
  },
  lwNeutral(),
  [
    {t: T_RECV, by: 'RB', foot: 'R', kind: 'receive', at: R, out: 18, note: 'back foot (right), across the body, ball pushed forward-inside: both options still open'},
    {t: 3.12, by: 'RB', foot: 'R', kind: 'touch', at: o1, out: 30},
    {t: 3.7, by: 'RB', foot: 'R', kind: 'touch', at: o2, out: 32},
    {t: 4.3, by: 'RB', foot: 'R', kind: 'touch', at: o3, out: 32},
    {t: 4.95, by: 'RB', foot: 'R', kind: 'touch', at: o4, out: 32},
  ],
  [],
  3.4,
);

// ---------------------------------------------------------------------------------------- OUTSIDE BLOCKED -> inside
const i1 = at(R, 60, 1.25);
const i2 = at(i1, 52, 1.6);
const i3 = at(i2, 46, 2.0);
const i4 = at(i3, 42, 2.3);
export const OUTSIDE: Scenario = base(
  'bo-outside',
  'Winger closes the outside: first touch inside, drive',
  {
    id: 'RB',
    team: 'navy',
    number: 2,
    role: 'RB',
    skin: 0,
    path: [
      k(0, rbStart),
      k(0.9, rbStart),
      k(2.25, rbOpenPelvis),
      k(2.5, at(rbOpenPelvis, 55, 0.08)),
      k(3.15, pelvisFor(i1, 55, 'R', 0.3, 0.28)),
      k(3.7, pelvisFor(i2, 50, 'R', 0.38, 0.28)),
      k(4.25, pelvisFor(i3, 45, 'R', 0.42, 0.28)),
      k(4.85, pelvisFor(i4, 42, 'R', 0.45, 0.28)),
      k(5.6, at(pelvisFor(i4, 42, 'R', 0.45, 0.28), 42, 4.3)),
    ],
    yaw: [[0, 100], [1.0, 104], [2.15, 40], [2.5, 44], [2.95, 56], [3.6, 50], [4.2, 45], [5.6, 42]],
    torso: [[0, 0], [1.2, 0], [2.2, 12], [2.55, 0]],
    head: scanOpen([{t: 2.62, look: 'LW', dt: 0.14}, {t: 2.86, look: 55}, {t: 3.4, look: 'ball'}, {t: 3.7, look: 48}, {t: 4.3, look: 'ball'}, {t: 4.6, look: 42}]),
    crouch: [[0, 0.02], [2.1, 0.05], [2.6, 0.06], [3.3, 0.02]],
  },
  {
    id: 'LW',
    team: 'white',
    number: 11,
    role: 'LW',
    skin: 3,
    // curved run: out towards the RB -> RW lane first, then squares up on it (protects the outside)
    path: [k(0, LW0), k(0.6, [-23.35, -21.2]), k(1.2, [-24.15, -22.6]), k(1.7, [-25.1, -24.4]), k(2.15, [-26.25, -25.95]), k(2.5, [-26.95, -26.75]), k(2.9, [-27.3, -27.05]), k(3.35, [-27.6, -26.55]), k(3.9, [-27.45, -25.4]), k(4.5, [-26.5, -24.05]), k(5.1, [-25.3, -22.85]), k(5.6, [-24.3, -21.95])],
    yaw: [[0, 195], [0.6, 205], [1.0, 240], [1.9, 238], [2.55, 172], [2.95, 160], [3.35, 110], [3.9, 70], [4.5, 48], [5.6, 42]],
    head: [{t: 0, look: 'ball'}, {t: 1.95, look: 'RB'}, {t: 2.3, look: 'ball'}],
    crouch: [[0, 0], [2.1, 0], [2.6, 0.08], [3.3, 0.06], [3.9, 0.02]],
    arms: [[0, 0], [2.2, 0], [2.7, 0.5], [3.4, 0.2]],
  },
  [
    {t: T_RECV, by: 'RB', foot: 'R', kind: 'receive', at: R, out: 60, note: 'back foot, inside of the right foot, ball taken inside and away from the winger'},
    {t: 3.15, by: 'RB', foot: 'R', kind: 'touch', at: i1, out: 52},
    {t: 3.7, by: 'RB', foot: 'R', kind: 'touch', at: i2, out: 46},
    {t: 4.25, by: 'RB', foot: 'R', kind: 'touch', at: i3, out: 42},
    {t: 4.85, by: 'RB', foot: 'R', kind: 'touch', at: i4, out: 42},
  ],
  [],
  4.0,
);

// ---------------------------------------------------------------------------------------- INSIDE BLOCKED
const lwInside = (react: 'pass' | 'drive'): Actor => ({
  id: 'LW',
  team: 'white',
  number: 11,
  role: 'LW',
  skin: 3,
  // straight line from inside: shows the RB the touchline, protects the inside lane
  path:
    react === 'pass'
      ? [k(0, LW0), k(0.6, [-23.35, -21.15]), k(1.2, [-24.25, -21.9]), k(1.7, [-25.55, -22.75]), k(2.15, [-26.8, -23.55]), k(2.5, [-27.55, -24.0]), k(2.95, [-28.15, -24.6]), k(3.4, [-28.4, -24.95]), k(4.2, [-28.0, -25.2]), k(5.6, [-26.4, -25.6])]
      : [k(0, LW0), k(0.6, [-23.35, -21.15]), k(1.2, [-24.25, -21.9]), k(1.7, [-25.55, -22.75]), k(2.15, [-26.8, -23.55]), k(2.5, [-27.55, -24.0]), k(2.95, [-27.95, -24.45]), k(3.45, [-27.4, -24.98]), k(4.05, [-26.05, -25.45]), k(4.7, [-24.5, -25.9]), k(5.6, [-22.5, -26.4])],
  yaw:
    react === 'pass'
      ? [[0, 195], [0.6, 205], [1.0, 214], [2.15, 214], [2.6, 222], [3.0, 230], [3.6, 300], [4.4, 340], [5.6, 350]]
      : [[0, 195], [0.6, 205], [1.0, 214], [2.15, 214], [2.6, 222], [2.95, 250], [3.45, 320], [4.0, 345], [5.6, 352]],
  head: [{t: 0, look: 'ball'}, {t: 1.95, look: 'RB'}, {t: 2.3, look: 'ball'}],
  crouch: [[0, 0], [2.1, 0], [2.6, 0.08], [3.3, 0.05], [3.9, 0.02]],
  arms: [[0, 0], [2.2, 0], [2.7, 0.5], [3.4, 0.15]],
});

const f1 = at(R, -8, 0.95);
const RW_RECV: V2 = [-13.05, -30.75];
const rwA = (): Actor => ({
  id: 'RW',
  team: 'navy',
  number: 7,
  role: 'RW',
  skin: 5,
  path: [k(0, RW0), k(2.0, RW0), k(2.9, [-13.75, -31.15]), k(3.7, pelvisFor(RW_RECV, -10, 'R', 0.55, 0.3)), k(4.45, pelvisFor(RW_RECV, -10, 'R', 0.15, 0.3)), k(4.8, pelvisFor(RW_RECV, -8, 'R', 0.3, 0.32)), k(5.2, pelvisFor(at(RW_RECV, -6, 0.88), -6, 'R', 0.6, 0.36)), k(5.6, pelvisFor(at(RW_RECV, -6, 1.76), -6, 'R', 0.62, 0.36))],
  yaw: [[0, 170], [2.4, 175], [3.1, 120], [3.9, 60], [4.45, 20], [4.9, -6]],
  head: [{t: 0, look: 'ball'}, {t: 4.3, look: -6, dt: 0.3}, {t: 5.1, look: 'ball'}],
});
export const INSIDE_PASS: Scenario = withRW(
      base(
        'bo-inside-pass',
        'Winger closes the inside: play forward outside',
        {
          id: 'RB',
          team: 'navy',
          number: 2,
          role: 'RB',
          skin: 0,
          path: [k(0, rbStart), k(0.9, rbStart), k(2.25, rbOpenPelvis), k(2.5, at(rbOpenPelvis, -10, 0.06)), k(3.05, pelvisFor(f1, -14, 'R', 0.34, 0.3)), k(3.3, pelvisFor(f1, -14, 'R', 0.28, 0.3)), k(3.85, at(pelvisFor(f1, -14, 'R', 0.28, 0.3), -15, 0.6)), k(5.6, at(pelvisFor(f1, -14, 'R', 0.28, 0.3), -10, 2.4))],
          yaw: [[0, 100], [1.0, 104], [2.15, 40], [2.5, 34], [3.0, -14], [3.8, -10]],
          torso: [[0, 0], [1.2, 0], [2.2, 12], [2.55, 0]],
          head: scanOpen([{t: 2.6, look: 'LW', dt: 0.14}, {t: 2.76, look: 'RW', dt: 0.12}, {t: 2.95, look: 'ball', dt: 0.1}, {t: 3.35, look: 'RW'}]),
          crouch: [[0, 0.02], [2.1, 0.05], [2.6, 0.06], [3.4, 0.02]],
        },
        lwInside('pass'),
        [
          {t: T_RECV, by: 'RB', foot: 'R', kind: 'receive', at: R, out: -8, note: 'back foot, ball set 0.95 m forward and outside the winger: ready to pass'},
          {t: 3.3, by: 'RB', foot: 'R', kind: 'pass', at: f1, out: (Math.atan2(RW_RECV[1] - f1[1], RW_RECV[0] - f1[0]) * 180) / Math.PI, note: 'inside of the right foot, ground pass down the line'},
          {t: 4.85, by: 'RW', foot: 'R', kind: 'receive', at: RW_RECV, out: -6, note: 'RW first touch forward'},
        ],
        [],
        2.6,
      ),
      rwA(),
    );

function withRW(sc: Scenario, rw: Actor): Scenario {
  return {...sc, actors: sc.actors.map((a) => (a.id === 'RW' ? rw : a))};
}

const d1 = at(R, -4, 1.75);
const d2 = at(d1, -4, 2.1);
const d3 = at(d2, -3, 2.5);
export const INSIDE_DRIVE: Scenario = base(
  'bo-inside-drive',
  'Winger closes the inside: drive into space down the line',
  {
    id: 'RB',
    team: 'navy',
    number: 2,
    role: 'RB',
    skin: 0,
    path: [
      k(0, rbStart),
      k(0.9, rbStart),
      k(2.25, rbOpenPelvis),
      k(2.5, at(rbOpenPelvis, -4, 0.08)),
      k(3.3, pelvisFor(d1, -4, 'R', 0.34, 0.25)),
      k(3.85, pelvisFor(d2, -4, 'R', 0.42, 0.25)),
      k(4.4, pelvisFor(d3, -3, 'R', 0.45, 0.25)),
      k(5.6, at(pelvisFor(d3, -3, 'R', 0.45, 0.25), -3, 6.6)),
    ],
    yaw: [[0, 100], [1.0, 104], [2.15, 40], [2.5, 30], [2.9, -2], [3.6, -4], [5.6, -3]],
    torso: [[0, 0], [1.2, 0], [2.2, 12], [2.55, 0]],
    head: scanOpen([{t: 2.62, look: 'LW', dt: 0.14}, {t: 2.85, look: -4}, {t: 3.45, look: 'ball'}, {t: 3.75, look: -2}]),
    crouch: [[0, 0.02], [2.1, 0.05], [2.6, 0.06], [3.2, 0.02]],
  },
  lwInside('drive'),
  [
    {t: T_RECV, by: 'RB', foot: 'R', kind: 'receive', at: R, out: -4, note: 'back foot, first touch 2 m forward down the line, accelerates onto it'},
    {t: 3.3, by: 'RB', foot: 'R', kind: 'touch', at: d1, out: -4, surface: 'laces'},
    {t: 3.85, by: 'RB', foot: 'R', kind: 'touch', at: d2, out: -3, surface: 'laces'},
    {t: 4.4, by: 'RB', foot: 'R', kind: 'touch', at: d3, out: -3, surface: 'laces'},
  ],
  [],
  4.6,
);

export const SCENARIOS = {CLOSED, OPEN, OUTSIDE, INSIDE_PASS, INSIDE_DRIVE};
export const GEOM = {B0, R, RW0, RW_RECV, PASS_DIR, T_PASS, T_RECV, LW0};
