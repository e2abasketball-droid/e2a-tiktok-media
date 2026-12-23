// E2A Graphics Engine V2: kits as data + kit painter. Digits are big, high-contrast and painted once per player (no per-frame
// change = no flicker). Generic E2A concept kits: no club, no real player.
import * as THREE from 'three';

export type Kit = {jersey: string; side: string; trim: string; number: string; outline: string; shorts: string; stripe: string; sock: string; shoe: string; shoeAccent: string; sole: string; word?: string};
export const KITS = {
  navy: {jersey: '#12264F', side: '#C9A24D', trim: '#C9A24D', number: '#FFFFFF', outline: '#0A1733', shorts: '#12264F', stripe: '#C9A24D', sock: '#F3F1EC', shoe: '#F5F4F0', shoeAccent: '#C9A24D', sole: '#E9E4D8', word: 'E2A'},
  white: {jersey: '#F1EFE9', side: '#12264F', trim: '#12264F', number: '#12264F', outline: '#F1EFE9', shorts: '#F1EFE9', stripe: '#12264F', sock: '#F3F1EC', shoe: '#1A2036', shoeAccent: '#C9A24D', sole: '#F0EEE8', word: 'E2A'},
  whiteGold: {jersey: '#F4F2EC', side: '#C9A24D', trim: '#C9A24D', number: '#0B1C3D', outline: '#C9A24D', shorts: '#F4F2EC', stripe: '#C9A24D', sock: '#F6F4EF', shoe: '#F7F6F2', shoeAccent: '#C9A24D', sole: '#D8C08A', word: 'E2A'},
  gold: {jersey: '#C99B3B', side: '#0B1C3D', trim: '#0B1C3D', number: '#0B1C3D', outline: '#F4E3B4', shorts: '#C99B3B', stripe: '#0B1C3D', sock: '#0B1C3D', shoe: '#F4F2EC', shoeAccent: '#C9A24D', sole: '#0B1C3D', word: 'E2A'},
  ice: {jersey: '#C6D2E4', side: '#0B1C3D', trim: '#0B1C3D', number: '#0B1C3D', outline: '#EEF3FA', shorts: '#C6D2E4', stripe: '#0B1C3D', sock: '#0B1C3D', shoe: '#0F1D3C', shoeAccent: '#DCE6F5', sole: '#E6ECF5', word: 'E2A'},
  charcoal: {jersey: '#2B3140', side: '#8E99AE', trim: '#8E99AE', number: '#F2F4F8', outline: '#161A24', shorts: '#2B3140', stripe: '#8E99AE', sock: '#20242F', shoe: '#ECEEF2', shoeAccent: '#8E99AE', sole: '#C9CED8', word: 'E2A'},
  midnight: {jersey: '#0C1530', side: '#1B2C57', trim: '#DDE6F5', number: '#DDE6F5', outline: '#050A18', shorts: '#0C1530', stripe: '#DDE6F5', sock: '#0C1530', shoe: '#E9EDF4', shoeAccent: '#1B2C57', sole: '#AFBBD0', word: 'E2A'},
} satisfies Record<string, Kit>;
export type KitName = keyof typeof KITS;
export const kitOf = (k: KitName | Kit): Kit => (typeof k === 'string' ? KITS[k] : k);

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
/** jersey: UV cylinder, u around (frontU = centre of the chest), v down (1 v = 0.734 m, 1 u = ~1.25 m) */
export const jerseyTexture = (kit: Kit, num: string, frontU: number) => {
  const key = `J|${JSON.stringify(kit)}|${num}|${frontU}`;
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
  const sy = 0.86; // px per metre along v / along u: keeps the shape of the digits
  const digits = (u: number, hM: number, cy: number) => {
    g.save();
    g.translate(u * W, cy * H);
    g.scale(1.04, sy);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.lineJoin = 'round';
    const px = (hM / 0.734) * H / sy / 0.86; // Anton cap height = 0.86 em
    g.font = `400 ${px}px Anton, Impact, sans-serif`;
    g.lineWidth = px * 0.15;
    g.strokeStyle = kit.trim;
    g.strokeText(num, 0, px * 0.04);
    g.lineWidth = px * 0.075;
    g.strokeStyle = kit.outline;
    g.strokeText(num, 0, px * 0.04);
    g.fillStyle = kit.number;
    g.fillText(num, 0, px * 0.04);
    g.restore();
  };
  const back = (frontU + 0.5) % 1;
  digits(frontU, 0.215, 0.555);
  digits(back, 0.29, 0.5);
  if (kit.word) {
    g.save();
    g.translate(frontU * W, 0.325 * H);
    g.scale(1.04, sy);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.font = '400 88px Anton, Impact, sans-serif';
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
