// E2A close-up realism fixes (2026-12-02, Defensive Masterclass Part 1 V2). OPT-IN per episode:
//   episode.athleteFix = {hands?, garment?, feet?, floor?}
// Nothing changes for any episode that does not set it (all flags default false). Tactical3D sets the flags once per
// rendered frame from the episode (pure data, so every frame of one render sees the same values).
//   hands    hand-pose library (handPoses.ts): only the ball HOLDER's hands wrap the ball; every other hand takes an
//            anatomical pose chosen from the arm (neutral / open defensive / lane / contest / reach), with joint limits
//   garment  jersey layered OVER the shorts at the waist (the hem wins the depth test against the shorts' bias), shorts
//            waistband pulled under the jersey, no swing of the shorts with the jersey spring
//   feet     planted soles snapped to the floor plane (ankle height from the mesh), swing feet clear the floor
//   floor    cinema floor: softer specular on the wood (no glare on wing / corner camera angles)
//   overlay  defence overlays follow the BODY: the dmHip arc sits outside the mesh hips and is depth-tested (the body
//            hides its far side instead of the arc slicing through the torso)
//   matte    COVER STILLS ONLY (tools/cover): no court/arena/fog, pure green background -> player alpha mask
export type AthleteFix = {hands?: boolean; garment?: boolean; feet?: boolean; floor?: boolean; overlay?: boolean; matte?: boolean};
export const AFIX: Required<AthleteFix> = {hands: false, garment: false, feet: false, floor: false, overlay: false, matte: false};
export const setAthleteFix = (f?: AthleteFix) => {
  AFIX.hands = !!f?.hands;
  AFIX.garment = !!f?.garment;
  AFIX.feet = !!f?.feet;
  AFIX.floor = !!f?.floor;
  AFIX.overlay = !!f?.overlay;
  AFIX.matte = !!f?.matte;
};
export const afixKey = () => `${AFIX.hands ? 'h' : ''}${AFIX.garment ? 'g' : ''}${AFIX.feet ? 'f' : ''}${AFIX.floor ? 'l' : ''}${AFIX.overlay ? 'o' : ''}${AFIX.matte ? 'm' : ''}`;
