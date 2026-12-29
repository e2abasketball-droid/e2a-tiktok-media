// E2A Sports Engine · pictures for LED walls and boards, drawn from the brand file. The logo is always the original file, in its own proportions.
import * as THREE from 'three';
import type {Brand} from '../../branding';
const tex = (c: HTMLCanvasElement) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t; };
/** `logo` sits on a white field between the claims */
export const boardTexture = (b: Brand, logo: THREE.Texture, w: number, h: number, words: string[], o: {logo?: boolean; bg?: string; fg?: string} = {}) => {
  const c = document.createElement('canvas'); c.width = Math.min(4096, Math.round((w / h) * 256)); c.height = Math.round((c.width * h) / w);
  const g = c.getContext('2d')!, W = c.width, H = c.height, img = logo.image as HTMLImageElement, n = words.length, cell = W / n;
  g.fillStyle = o.bg ?? b.colors.deep; g.fillRect(0, 0, W, H); g.textAlign = 'center'; g.textBaseline = 'middle';
  words.forEach((q, i) => {
    const x = cell * i;
    if (q === '@logo') { const lh = Math.min(H * 0.62, (cell * 0.8 * img.height) / img.width), lw = (lh * img.width) / img.height; g.fillStyle = b.plateColor ?? '#FFFFFF'; g.fillRect(x, 0, cell, H); g.drawImage(img, x + (cell - lw) / 2, (H - lh) / 2, lw, lh); return; }
    g.fillStyle = b.colors.primary; for (const s of [-1, 1]) { const cx = x + cell / 2 + s * cell * 0.46, t = H * 0.13; g.beginPath(); g.moveTo(cx - t * 0.5, H * 0.28); g.lineTo(cx + t * 0.5, H * 0.28); g.lineTo(cx + t * 0.5 + s * 0, H * 0.72); g.lineTo(cx - t * 0.5, H * 0.72); g.closePath(); g.fill(); }
    let px = H * 0.52; g.fillStyle = o.fg ?? '#FFFFFF'; for (;;) { g.font = `800 ${px}px "Barlow Condensed", Inter, sans-serif`; if (g.measureText(q).width < cell * 0.82 || px < 8) break; px *= 0.94; } g.fillText(q, x + cell / 2, H * 0.53);
  });
  return tex(c);
};
/** logo on a rounded white plate, size in metres of the logo's height */
export const plate = (b: Brand, logo: THREE.Texture, h: number, k = 0.80) => {
  const img = logo.image as {width: number; height: number}, ar = img.width / img.height, pw = h * ar + h * 0.55, ph = h * 1.55, r = h * 0.14, s = new THREE.Shape(), g = new THREE.Group();
  s.moveTo(-pw / 2 + r, -ph / 2); s.lineTo(pw / 2 - r, -ph / 2); s.quadraticCurveTo(pw / 2, -ph / 2, pw / 2, -ph / 2 + r); s.lineTo(pw / 2, ph / 2 - r); s.quadraticCurveTo(pw / 2, ph / 2, pw / 2 - r, ph / 2); s.lineTo(-pw / 2 + r, ph / 2); s.quadraticCurveTo(-pw / 2, ph / 2, -pw / 2, ph / 2 - r); s.lineTo(-pw / 2, -ph / 2 + r); s.quadraticCurveTo(-pw / 2, -ph / 2, -pw / 2 + r, -ph / 2);
  if (b.plate) g.add(new THREE.Mesh(new THREE.ShapeGeometry(s, 10), new THREE.MeshBasicMaterial({color: b.plateColor ? new THREE.Color(b.plateColor) : new THREE.Color(k, k * 1.01, k * 1.02)})));
  const m = new THREE.MeshBasicMaterial({map: logo, transparent: true, depthWrite: false}); m.color.setScalar(b.plate ? 0.9 : 1); const l = new THREE.Mesh(new THREE.PlaneGeometry(h * ar, h), m); l.position.z = 0.03; l.renderOrder = 1; g.add(l);
  g.traverse((o) => o.layers.enable(1)); return g;
};
export const glow = (c: string, k: number) => { const m = new THREE.MeshBasicMaterial(); m.color.set(c).multiplyScalar(k); return m; };
