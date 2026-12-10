// E2A basketball HAND POSE LIBRARY (2026-12-02, Defensive Masterclass V2; opt-in via episode.athleteFix.hands).
// The V3.2 player hand has 3 finger bones per side: fingers1 (MCP of the four fingers), fingers2 (PIP + DIP, the extra
// curl on top of fingers1) and thumb. The fingers of one hand therefore move together: the library is built on that
// (a small set of anatomically plausible poses with smooth blends), not on per-finger animation.
//   neutral   athletic stance, relaxed hand: gentle cascade curl (MCP < PIP), thumb resting alongside
//   open      open defensive hand ("show your hands"): fingers long and almost straight, slight wrist extension
//   lane      contested passing lane: like open, palm turned toward the lane, fingers a touch more extended
//   contest   legal vertical contest: fingers up and straight, wrist extended, thumb open
//   reach     controlled reach / poke: fingers slightly curled, wrist neutral
//   grip      ball control: the V3 wrap solver (only for the ball holder), clamped by the same joint limits
// Anatomical limits (radians, positive = flexion toward the palm): MCP -0.05..1.45 (no hyperextension past ~3 deg),
// PIP+DIP extra 0..1.6 and never more than 1.25 x MCP + 0.3 (a bent PIP on a straight / extended MCP is the "claw"),
// thumb 0..1.0. Asymmetry: the two hands are offset by a few degrees so they never look mirrored-rigid.
export type HandPose = {f1: number; f2: number; th: number; wrist: number};
export const HAND_POSES: Record<'neutral' | 'open' | 'lane' | 'contest' | 'reach', HandPose> = {
  neutral: {f1: 0.3, f2: 0.34, th: 0.24, wrist: 0.0},
  open: {f1: 0.1, f2: 0.12, th: 0.1, wrist: -0.18},
  lane: {f1: 0.06, f2: 0.08, th: 0.08, wrist: -0.22},
  contest: {f1: 0.04, f2: 0.06, th: 0.14, wrist: -0.32},
  reach: {f1: 0.18, f2: 0.2, th: 0.16, wrist: -0.06},
};
export const HAND_LIMITS = {f1: [-0.05, 1.45], f2: [0, 1.6], th: [0, 1.0], couple: [1.25, 0.3]} as const;

const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
const smooth = (x: number) => {
  const u = clamp(x, 0, 1);
  return u * u * (3 - 2 * u);
};
const mix = (a: HandPose, b: HandPose, w: number): HandPose => ({f1: a.f1 + (b.f1 - a.f1) * w, f2: a.f2 + (b.f2 - a.f2) * w, th: a.th + (b.th - a.th) * w, wrist: a.wrist + (b.wrist - a.wrist) * w});

/** anatomical clamp of any finger state (also applied to the grip solver's result) */
export const limitHand = (p: HandPose): HandPose => {
  const f1 = clamp(p.f1, HAND_LIMITS.f1[0], HAND_LIMITS.f1[1]);
  const f2 = clamp(Math.min(p.f2, HAND_LIMITS.couple[0] * Math.max(0, f1) + HAND_LIMITS.couple[1]), HAND_LIMITS.f2[0], HAND_LIMITS.f2[1]);
  return {f1, f2, th: clamp(p.th, HAND_LIMITS.th[0], HAND_LIMITS.th[1]), wrist: clamp(p.wrist, -0.45, 0.35)};
};

/** pose of a free hand (not holding the ball) from the arm, continuous (no pops):
 *  ext  = shoulder-to-wrist distance / arm length (0 folded .. 1 straight)
 *  elev = (wrist z - shoulder z) / arm length (> 0 hand above the shoulder)
 *  fwd  = how far in front of the chest the wrist is / arm length */
export const freeHandPose = (ext: number, elev: number, fwd: number, side: 0 | 1): HandPose => {
  const active = smooth((ext - 0.5) / 0.3);                  // arm out: open defensive hand
  const up = smooth((elev + 0.05) / 0.4);                    // above the shoulder: contest
  const reach = active * smooth((fwd - 0.55) / 0.25) * (1 - up); // long low forward arm: controlled reach
  let p = mix(HAND_POSES.neutral, HAND_POSES.open, active);
  p = mix(p, HAND_POSES.lane, active * smooth((-elev - 0.1) / 0.3) * 0.6 * (1 - up));
  p = mix(p, HAND_POSES.reach, reach * 0.7);
  p = mix(p, HAND_POSES.contest, up);
  // natural asymmetry: the right hand a few degrees more relaxed than the left
  const a = side === 1 ? 0.035 : 0;
  return limitHand({f1: p.f1 + a, f2: p.f2 + a * 0.8, th: p.th + a * 0.5, wrist: p.wrist});
};
