// E2A Graphics Engine V2: kits as data + kit painter. Digits are big, high-contrast and painted once per player (no per-frame
// change = no flicker). Generic E2A concept kits: no club, no real player.
import * as THREE from 'three';

export type Kit = {jersey: string; side: string; trim: string; number: string; outline: string; shorts: string; stripe: string; sock: string; shoe: string; shoeAccent: string; sole: string; word?: string; /** practice wear: a T-shirt under the shirt (painted on the body and lifted 9 mm: sleeves to `len` of the upper arm) and long training trousers to the sock (Athlete.tsx dressAttr) */ tee?: string; teeLen?: number; trousers?: string; /** V3: pose folds of shorts and jersey this many times as deep, shade in their valleys, the model's fold relief x sqrt (cloth.ts tubeKit; none or 1 = V2.1): shade inside the folds only, the open cloth keeps its colour */ fold?: number; /** V3: folds that the pose pulls into jersey and shorts, drawn in the shader (wrinkles.ts); 1 = as in a photograph from the baseline; none or 0 = V2.1 */ wrinkle?: number; /** V3, 0..1: dry knitted cloth, without the satin light on dark kits (Athlete.tsx fabricMaterial); none or 0 = as before */ matte?: number;
  /** staff wear (Coaching Lab V004): lettering across the shoulders, small lettering on the chest, polo collar with buttons and the cord of a whistle; none of it exists on a player's shirt */
  back?: string; badge?: string; polo?: string; cord?: string};
export const KITS = {
  navy: {jersey: '#12264F', side: '#C9A24D', trim: '#C9A24D', number: '#FFFFFF', outline: '#0A1733', shorts: '#12264F', stripe: '#C9A24D', sock: '#F3F1EC', shoe: '#F5F4F0', shoeAccent: '#C9A24D', sole: '#E9E4D8', word: 'E2A'},
  /** V3 (reel, round 2): navy in the brand's own navy #0B1C3D. In the socialV21 reel views it stands further off the blue paint (legibility.py, 3 wide frames:
   *  worst patch dE +1.3 to +4.0, on dark floor +0.5 to +3.3, greyscale on dark +0.9 to +2.6) and nothing is crushed. Not the default: not measured in the other styles */
  navyBrand: {jersey: '#0B1C3D', side: '#C9A24D', trim: '#C9A24D', number: '#FFFFFF', outline: '#0A1733', shorts: '#0B1C3D', stripe: '#C9A24D', sock: '#F3F1EC', shoe: '#F5F4F0', shoeAccent: '#C9A24D', sole: '#E9E4D8', word: 'E2A'},
  white: {jersey: '#F2F3F5', side: '#12264F', trim: '#12264F', number: '#12264F', outline: '#F2F3F5', shorts: '#F2F3F5', stripe: '#12264F', sock: '#F3F1EC', shoe: '#1A2036', shoeAccent: '#C9A24D', sole: '#F0EEE8', word: 'E2A'},
  /** V3 (round 3, option, not the default): the V2.1 white with pose folds 2.5x as deep, their valleys shaded (cloth.ts tubeKit) and the model's own fold relief x1.6.
   *  Shows from close (shorts: hem rings, crotch); at reel size (360 px) no one sees it (EXPERIMENT_LOG_V3_PLAYERS CL3-*). A lower albedo was measured and discarded */
  whiteFolds: {jersey: '#F2F3F5', side: '#12264F', trim: '#12264F', number: '#12264F', outline: '#F2F3F5', shorts: '#F2F3F5', stripe: '#12264F', sock: '#F3F1EC', shoe: '#1A2036', shoeAccent: '#C9A24D', sole: '#F0EEE8', word: 'E2A', fold: 2.5},
  whiteGold: {jersey: '#F4F2EC', side: '#C9A24D', trim: '#C9A24D', number: '#0B1C3D', outline: '#C9A24D', shorts: '#F4F2EC', stripe: '#C9A24D', sock: '#F6F4EF', shoe: '#F7F6F2', shoeAccent: '#C9A24D', sole: '#D8C08A', word: 'E2A'},
  gold: {jersey: '#C99B3B', side: '#0B1C3D', trim: '#0B1C3D', number: '#0B1C3D', outline: '#F4E3B4', shorts: '#C99B3B', stripe: '#0B1C3D', sock: '#0B1C3D', shoe: '#F4F2EC', shoeAccent: '#C9A24D', sole: '#0B1C3D', word: 'E2A'},
  ice: {jersey: '#C6D2E4', side: '#0B1C3D', trim: '#0B1C3D', number: '#0B1C3D', outline: '#EEF3FA', shorts: '#C6D2E4', stripe: '#0B1C3D', sock: '#0B1C3D', shoe: '#0F1D3C', shoeAccent: '#DCE6F5', sole: '#E6ECF5', word: 'E2A'},
  charcoal: {jersey: '#2B3140', side: '#8E99AE', trim: '#8E99AE', number: '#F2F4F8', outline: '#161A24', shorts: '#2B3140', stripe: '#8E99AE', sock: '#20242F', shoe: '#ECEEF2', shoeAccent: '#8E99AE', sole: '#C9CED8', word: 'E2A'},
  midnight: {jersey: '#0C1530', side: '#1B2C57', trim: '#DDE6F5', number: '#DDE6F5', outline: '#050A18', shorts: '#0C1530', stripe: '#DDE6F5', sock: '#0C1530', shoe: '#E9EDF4', shoeAccent: '#1B2C57', sole: '#AFBBD0', word: 'E2A'},
  black: {jersey: '#17181B', side: '#C9A24D', trim: '#C9A24D', number: '#F6F2E6', outline: '#17181B', shorts: '#17181B', stripe: '#C9A24D', sock: '#17181B', shoe: '#1B1C20', shoeAccent: '#C9A24D', sole: '#C9A24D', word: 'E2A'},
  lab: {jersey: '#E9EAEC', side: '#C3C8CF', trim: '#C3C8CF', number: '#4A525E', outline: '#E9EAEC', shorts: '#E9EAEC', stripe: '#C3C8CF', sock: '#EFEFED', shoe: '#EDEDEB', shoeAccent: '#C3C8CF', sole: '#DADCDF', word: 'E2A'},
  /** the blue of the defence in cinematic3d: against smoked oak and dark paint it separates by hue and by lightness (midnight does neither). Not for the
   *  lighter paint of signatureV2, there it is the weakest kit (LOOK.md) */
  cobalt: {jersey: '#2C52A0', side: '#E9EDF4', trim: '#E9EFFA', number: '#FFFFFF', outline: '#0A1330', shorts: '#2C52A0', stripe: '#E9EDF4', sock: '#E9EDF4', shoe: '#E9EDF4', shoeAccent: '#2C52A0', sole: '#C3CDDF', word: 'E2A'},
  /** PRACTICE WEAR of the Coaching Lab (world B): everybody in the same pale grey and graphite, so it reads as one training group. Attack: sleeveless practice shirt; defence: a gold bib over a grey
   *  T-shirt, so sleeves AND colour tell the roles apart from every camera; coach: navy training T-shirt and grey shorts. No big numbers */
  practice: {jersey: '#969CA6', side: '#969CA6', trim: '#1B2740', number: '#1B2740', outline: '#969CA6', shorts: '#1F2023', stripe: '#1F2023', sock: '#F1F1EE', shoe: '#F5F4F0', shoeAccent: '#8E99AE', sole: '#E9E4D8', word: 'E2A'},
  practiceBib: {jersey: '#E5A11B', side: '#E5A11B', trim: '#A9730A', number: '#1A2233', outline: '#D29113', shorts: '#1F2023', stripe: '#1F2023', sock: '#F1F1EE', shoe: '#1A2036', shoeAccent: '#C9A24D', sole: '#F0EEE8', word: 'E2A', tee: '#8C929C', teeLen: 0.62},
  coach: {jersey: '#0B162E', side: '#0B162E', trim: '#0B162E', number: '#E9D9A8', outline: '#0B162E', shorts: '#8B8F96', stripe: '#8B8F96', sock: '#F1F1EE', shoe: '#F5F4F0', shoeAccent: '#C9A24D', sole: '#E9E4D8', word: 'E2A', tee: '#0B162E', teeLen: 0.66},
  /** STAFF WEAR (V004): nobody on the floor is dressed like him. Dark navy polo with a white collar, COACH across the shoulders, long charcoal trousers, dark shoes, the cord of a whistle */
  coachStaff: {jersey: '#0D1B3A', side: '#0D1B3A', trim: '#0D1B3A', number: '#FFFFFF', outline: '#0D1B3A', shorts: '#3B4048', stripe: '#3B4048', sock: '#3B4048', shoe: '#17181B', shoeAccent: '#3B4048', sole: '#D8D8D4', tee: '#0D1B3A', teeLen: 0.72, trousers: '#3B4048', matte: 0.7,
    back: 'COACH', badge: 'E2A COACH', polo: '#F4F5F7', cord: '#C9A24D'},
  /** iSPORTCOACH prototype (private, 28 Dec 2026): attack in the client's orange with white and petrol details, defence in petrol with white. Colours from the logo
   *  (#FE6A00 / #00688F); the jersey orange is one step deeper than the logo so that it keeps its hue under the warm key of the arena and off the maple */
  iscOrange: {jersey: '#F26300', side: '#FFFFFF', trim: '#00688F', number: '#FFFFFF', outline: '#03465F', shorts: '#F26300', stripe: '#FFFFFF', sock: '#F4F4F2', shoe: '#F5F4F0', shoeAccent: '#00688F', sole: '#E9E4D8', word: 'iSPORTCOACH'},
  iscPetrol: {jersey: '#00658C', side: '#FFFFFF', trim: '#FFFFFF', number: '#FFFFFF', outline: '#03465F', shorts: '#00658C', stripe: '#FFFFFF', sock: '#F4F4F2', shoe: '#14232C', shoeAccent: '#FE6A00', sole: '#D8DCDF', word: 'iSPORTCOACH'},
  /** pure colours for the measuring frame (post.ts mask, tools/gev2/legibility.py), never for a picture */
  maskO: {jersey: '#FF0000', side: '#FF0000', trim: '#FF0000', number: '#FF00FF', outline: '#FF0000', shorts: '#FF0000', stripe: '#FF0000', sock: '#FF0000', shoe: '#FF0000', shoeAccent: '#FF0000', sole: '#FF0000'},
  maskX: {jersey: '#00FF00', side: '#00FF00', trim: '#00FF00', number: '#00FFFF', outline: '#00FF00', shorts: '#00FF00', stripe: '#00FF00', sock: '#00FF00', shoe: '#00FF00', shoeAccent: '#00FF00', sole: '#00FF00'},
} satisfies Record<string, Kit>;
export type KitName = keyof typeof KITS;
/** a name, a whole kit, or a kit with some keys changed: {base: 'white', wrinkle: 1} */
export const kitOf = (k: KitName | Kit | (Partial<Kit> & {base: KitName})): Kit => (typeof k === 'string' ? KITS[k] : 'base' in k ? {...KITS[k.base], ...k} : k);

export const SKINS = ['#6E4630', '#C48C62', '#8A5636', '#DCAA84', '#50311F', '#B3784F', '#9A6544', '#D2996F', '#5E3B27', '#A5704D'];
export const HAIRS = ['#0E0B0A', '#17100C', '#241812', '#0B0909', '#3A2618', '#120D0B', '#1C1410', '#4A3220', '#0D0A09', '#201612'];

const texCache = new Map<string, THREE.CanvasTexture>();
const finish = (key: string, c: HTMLCanvasElement) => {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.flipY = false;
  t.anisotropy = 8;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  texCache.set(key, t);
  return t;
};
const W = 2048, H = 1024;
/** where things go on the UV cylinder of a jersey: m = metres per v, sx / sy keep the shape of the digits, numbers and word: height (m) and centre v */
export type JerseyLayout = {m: number; sx: number; sy: number; front: [number, number]; back: [number, number]; word: [number, number]; /** lines round the digits (trim, outline; part of the em) and extra space between two digits: thick lines close the gaps of an 8 at phone size */ ring?: [number, number]; gap?: number; /** widest number, outline included, as half widths in u (front, back): the back narrows between the arm holes */ fit?: [number, number]};
export const LAYOUTS = {
  v32: {m: 0.734, sx: 1.04, sy: 0.86, front: [0.215, 0.555], back: [0.29, 0.5], word: [0.054, 0.325]},
  a4: {m: 0.7661, sx: 1.16, sy: 0.756, front: [0.186, 0.598], back: [0.29, 0.462], word: [0.034, 0.424], ring: [0.11, 0.085], gap: 0.03, fit: [0.15, 0.158]},
} satisfies Record<string, JerseyLayout>;
/** jersey: UV cylinder, u around (frontU = centre of the chest), v down */
export const jerseyTexture = (kit: Kit, num: string, frontU: number, layout: keyof typeof LAYOUTS = 'v32') => {
  const Y: JerseyLayout = LAYOUTS[layout], [ringT, ringO] = Y.ring ?? [0.15, 0.075];
  const key = `J|${JSON.stringify(kit)}|${num}|${frontU}|${layout}`;
  const hit = texCache.get(key);
  if (hit) return hit;
  const c = document.createElement('canvas');
  c.width = W;
  c.height = H;
  const g = c.getContext('2d')!;
  g.fillStyle = kit.jersey;
  g.fillRect(0, 0, W, H);
  // side panels: tapered, with a thin trim line on each edge
  for (const u of [0, 0.5, 1]) {
    const x = u * W;
    g.fillStyle = kit.side;
    g.beginPath();
    g.moveTo(x - 46, 0); g.lineTo(x + 46, 0); g.lineTo(x + 46, H * 0.3); g.quadraticCurveTo(x + 60, H * 0.7, x + 128, H); g.lineTo(x - 128, H); g.quadraticCurveTo(x - 60, H * 0.7, x - 46, H * 0.3);
    g.closePath();
    g.fill();
    g.strokeStyle = kit.outline;
    g.lineWidth = 8;
    g.stroke();
  }
  const digits = (u: number, hM: number, cy: number, fit?: number) => {
    g.save();
    g.translate(u * W, cy * H);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.lineJoin = 'round';
    const px = (hM / Y.m) * H / Y.sy / 0.86; // Anton cap height = 0.86 em
    g.font = `400 ${px}px Anton, Impact, sans-serif`;
    const x0 = (px * (Y.gap ?? 0)) / 2;
    if (Y.gap) g.letterSpacing = `${(px * Y.gap).toFixed(1)}px`;
    g.scale(fit ? Math.min(Y.sx, (2 * fit * W) / (g.measureText(num).width - 2 * x0 + px * ringT)) : Y.sx, Y.sy);
    g.lineWidth = px * ringT;
    g.strokeStyle = kit.trim;
    g.strokeText(num, x0, px * 0.04);
    g.lineWidth = px * ringO;
    g.strokeStyle = kit.outline;
    g.strokeText(num, x0, px * 0.04);
    g.fillStyle = kit.number;
    g.fillText(num, x0, px * 0.04);
    g.restore();
  };
  const back = (frontU + 0.5) % 1;
  digits(frontU, ...(Y.front as [number, number]), Y.fit?.[0]);
  digits(back, ...(Y.back as [number, number]), Y.fit?.[1]);
  if (kit.back || kit.badge) {
    const put = (s: string, u: number, hM: number, cy: number, dx = 0) => {
      g.save(); g.translate(u * W + dx, cy * H); g.scale(Y.sx, Y.sy); g.textAlign = 'center'; g.textBaseline = 'middle';
      const px = (hM / Y.m) * H / Y.sy / 0.86; g.font = `400 ${px.toFixed(0)}px Anton, Impact, sans-serif`; g.letterSpacing = `${(px * 0.06).toFixed(0)}px`; g.fillStyle = kit.number; g.fillText(s, 0, 0); g.restore();
    };
    if (kit.back) put(kit.back, back, 0.098, 0.36);
    if (kit.badge) put(kit.badge, frontU, 0.030, 0.47, 0.055 * W);
  }
  if (kit.polo) {                                   // collar all round the neck, placket with two buttons, cord of the whistle with the whistle on it
    const x = frontU * W;
    g.fillStyle = kit.jersey; g.fillRect(x - 26, 0, 52, H * 0.46);
    g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 3; g.strokeRect(x - 26, -8, 52, H * 0.46 + 8);
    g.fillStyle = kit.polo; for (const k of [0.33, 0.41]) { g.beginPath(); g.arc(x, H * k, 6, 0, 7); g.fill(); }
    if (kit.cord) { g.strokeStyle = kit.cord; g.lineWidth = 13; g.lineCap = 'round'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x + s * 170, H * 0.10); g.quadraticCurveTo(x + s * 96, H * 0.40, x, H * 0.565); g.stroke(); }
      g.fillStyle = '#E9ECF1'; g.beginPath(); g.ellipse(x, H * 0.60, 30, 26, 0, 0, 7); g.fill(); g.fillRect(x - 4, H * 0.578, 52, 20); g.fillStyle = '#20242C'; g.beginPath(); g.arc(x - 4, H * 0.60, 9, 0, 7); g.fill(); }
  }
  if (kit.word) {
    g.save();
    g.translate(frontU * W, Y.word[1] * H);
    g.scale(Y.sx, Y.sy);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.font = `400 ${((Y.word[0] / Y.m) * H / Y.sy / 0.86).toFixed(0)}px Anton, Impact, sans-serif`;
    g.fillStyle = kit.number;
    g.letterSpacing = '6px';
    g.fillText(kit.word, 0, 0);
    g.restore();
  }
  return finish(key, c);
};
/** shorts: base colour + side stripes (u = 0, .5 are the outside of each leg) */
export const shortsTexture = (kit: Kit) => {
  const key = `S|${JSON.stringify(kit)}`;
  const hit = texCache.get(key);
  if (hit) return hit;
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = kit.shorts;
  g.fillRect(0, 0, 1024, 512);
  for (const u of [0, 0.5, 1]) {
    const x = u * 1024;
    g.fillStyle = kit.stripe;
    g.beginPath();
    g.moveTo(x - 20, 0); g.lineTo(x + 20, 0); g.lineTo(x + 74, 512); g.lineTo(x - 74, 512);
    g.closePath();
    g.fill();
  }
  g.fillStyle = kit.trim;
  g.fillRect(0, 0, 1024, 26);
  return finish(key, c);
};
