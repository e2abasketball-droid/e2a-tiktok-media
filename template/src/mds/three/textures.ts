// MDS three — procedural canvas textures (owned, no downloaded images) + deterministic async loaders.
// Every texture is generated from code and a seed: same input -> same pixels in every render tab.
import {useEffect, useMemo, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import * as THREE from 'three';
import {Font} from 'three/examples/jsm/loaders/FontLoader.js';
import {TTFLoader} from 'three/examples/jsm/loaders/TTFLoader.js';
import {rng} from '../core/motion';
import {C} from '../core/tokens';

const canvas = (w: number, h: number) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return {c, g: c.getContext('2d')!};
};
const tex = (c: HTMLCanvasElement, srgb = true) => {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
};

// ------------------------------------------------------------------ basketball
/**
 * Equirectangular basketball maps for a THREE.SphereGeometry (u = phi, v = theta).
 * Seams: equator, one meridian, two curved loops around the +-X axis (classic 8-panel look).
 * Returns colour map, bump map (pebbles + grooves) and roughness map.
 */
export const basketballMaps = (W = 2048, seed = 11, orange = '#C2561D') => {
  const H = W / 2;
  const seam = new Float32Array(W * H);
  const sw = 0.016; // seam half-width (unit sphere)
  for (let y = 0; y < H; y++) {
    const th = ((y + 0.5) / H) * Math.PI;
    const st = Math.sin(th), ct = Math.cos(th);
    for (let x = 0; x < W; x++) {
      const ph = ((x + 0.5) / W) * Math.PI * 2;
      const dx = -Math.cos(ph) * st, dy = ct, dz = Math.sin(ph) * st;
      const d1 = Math.abs(dy); // equator
      const d2 = Math.abs(dz); // meridian through the poles
      const d3 = Math.abs(Math.abs(dx) - (0.66 + 0.3 * (dy * dy - dz * dz))); // curved loops
      const d = Math.min(d1, d2, d3 * 0.9);
      seam[y * W + x] = Math.max(0, Math.min(1, 1 - (d - sw) / 0.006));
    }
  }
  // colour
  const col = canvas(W, H);
  col.g.fillStyle = orange;
  col.g.fillRect(0, 0, W, H);
  const r = rng(seed);
  // soft leather mottling
  for (let i = 0; i < 900; i++) {
    const x = r() * W, y = r() * H, rad = 20 + r() * 90;
    const grd = col.g.createRadialGradient(x, y, 0, x, y, rad);
    const a = 0.05 + r() * 0.06;
    grd.addColorStop(0, r() > 0.5 ? `rgba(255,170,110,${a})` : `rgba(90,25,5,${a})`);
    grd.addColorStop(1, 'rgba(0,0,0,0)');
    col.g.fillStyle = grd;
    col.g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
  }
  // bump: pebbles
  const bmp = canvas(W, H);
  bmp.g.fillStyle = 'rgb(120,120,120)';
  bmp.g.fillRect(0, 0, W, H);
  const r2 = rng(seed + 1);
  const n = Math.round((W * H) / 26);
  for (let i = 0; i < n; i++) {
    const x = r2() * W, y = r2() * H, rad = 1.1 + r2() * 1.5;
    const v = 150 + Math.floor(r2() * 70);
    bmp.g.fillStyle = `rgb(${v},${v},${v})`;
    bmp.g.beginPath();
    bmp.g.arc(x, y, rad * (1 + 1.6 * Math.abs(y / H - 0.5) ** 3), 0, Math.PI * 2); // compensate polar stretch a bit
    bmp.g.fill();
  }
  // seams into colour (near-black rubber) and bump (grooves) and roughness
  const ci = col.g.getImageData(0, 0, W, H);
  const bi = bmp.g.getImageData(0, 0, W, H);
  const rough = canvas(W, H);
  const ri = rough.g.createImageData(W, H);
  for (let i = 0; i < W * H; i++) {
    const s = seam[i];
    const p = i * 4;
    ci.data[p] = ci.data[p] * (1 - s) + 26 * s;
    ci.data[p + 1] = ci.data[p + 1] * (1 - s) + 18 * s;
    ci.data[p + 2] = ci.data[p + 2] * (1 - s) + 16 * s;
    const b = bi.data[p] * (1 - s) + 20 * s;
    bi.data[p] = bi.data[p + 1] = bi.data[p + 2] = b;
    const rv = 200 - (bi.data[p] - 120) * 0.4 - s * 60; // pebble tops a bit shinier, seams smoother
    ri.data[p] = ri.data[p + 1] = ri.data[p + 2] = Math.max(0, Math.min(255, rv));
    ri.data[p + 3] = 255;
  }
  col.g.putImageData(ci, 0, 0);
  bmp.g.putImageData(bi, 0, 0);
  rough.g.putImageData(ri, 0, 0);
  return {map: tex(col.c), bump: tex(bmp.c, false), rough: tex(rough.c, false)};
};

// ------------------------------------------------------------------ hardwood + court lines (top view of a half court)
/** Half court top view (FIBA metres scaled into the canvas). Canvas x = court width (15 m), y = 0 baseline .. 14 m. */
export const courtTopTexture = (W = 1024, seed = 5, lines = '#FFFFFF', paint: string = C.navy) => {
  const H = Math.round((W * 14) / 15);
  const {c, g} = canvas(W, H);
  const r = rng(seed);
  // planks along the court length
  const plank = W / 22;
  for (let i = 0; i * plank < W; i++) {
    const t = 0.88 + r() * 0.2;
    g.fillStyle = `rgb(${Math.round(196 * t)},${Math.round(146 * t)},${Math.round(92 * t)})`;
    g.fillRect(i * plank, 0, plank + 1, H);
    for (let k = 0; k < 14; k++) {
      g.strokeStyle = `rgba(110,64,30,${0.08 + r() * 0.1})`;
      g.lineWidth = 1 + r() * 1.5;
      g.beginPath();
      const x0 = i * plank + r() * plank;
      g.moveTo(x0, 0);
      g.bezierCurveTo(x0 + (r() - 0.5) * 8, H * 0.3, x0 + (r() - 0.5) * 8, H * 0.7, x0 + (r() - 0.5) * 6, H);
      g.stroke();
    }
    // plank butt joints
    let y = r() * H * 0.5;
    while (y < H) {
      g.fillStyle = 'rgba(80,45,20,0.35)';
      g.fillRect(i * plank, y, plank, 2);
      y += H * (0.3 + r() * 0.5);
    }
    g.fillStyle = 'rgba(70,40,18,0.4)';
    g.fillRect(i * plank, 0, 1.5, H);
  }
  const m = W / 15; // px per metre
  const X = (xm: number) => (xm + 7.5) * m;
  const Y = (ym: number) => ym * m; // baseline at the TOP of the canvas = far side of a BoxGeometry top face (hoop side)
  // painted key
  g.fillStyle = paint;
  g.globalAlpha = 0.92;
  g.fillRect(X(-2.45), Y(0), 4.9 * m, 5.8 * m);
  g.globalAlpha = 1;
  g.strokeStyle = lines;
  g.lineWidth = Math.max(2, 0.05 * m);
  g.strokeRect(X(-7.5) + 2, 2, 15 * m - 4, 14 * m - 4);
  g.strokeRect(X(-2.45), Y(0), 4.9 * m, 5.8 * m);
  g.beginPath();
  g.arc(X(0), Y(5.8), 1.8 * m, 0, Math.PI * 2);
  g.stroke();
  // 3pt line
  const by = 1.575, rr = 6.75, cx = 6.6;
  const yC = by + Math.sqrt(rr * rr - cx * cx);
  g.beginPath();
  g.moveTo(X(-cx), Y(0));
  g.lineTo(X(-cx), Y(yC));
  const a0 = Math.atan2(yC - by, -cx);
  const a1 = Math.atan2(yC - by, cx);
  g.arc(X(0), Y(by), rr * m, a0, a1, true);
  g.lineTo(X(cx), Y(0));
  g.stroke();
  // centre circle at half line
  g.beginPath();
  g.arc(X(0), Y(14), 1.8 * m, Math.PI, 0, false); // half circle into the court
  g.stroke();
  return tex(c);
};

// ------------------------------------------------------------------ jersey face
/** Jersey face. `outline` = closed path in jersey units (x -w/2..w/2, y 0..h, y up); outside it is transparent. */
export const jerseyTexture = (o: {w: number; h: number; primary: string; trim: string; number: string; name?: string; numberColor?: string; outline?: THREE.Vector2[]}) => {
  const S = 1024;
  const {c, g} = canvas(S, Math.round((S * o.h) / o.w));
  const H = c.height;
  const path = new Path2D();
  if (o.outline) {
    o.outline.forEach((p, i) => {
      const x = (p.x / o.w + 0.5) * S, y = H - (p.y / o.h) * H;
      if (i === 0) path.moveTo(x, y);
      else path.lineTo(x, y);
    });
    path.closePath();
    g.save();
    g.clip(path);
  }
  g.fillStyle = o.primary;
  g.fillRect(0, 0, S, H);
  // subtle side panels
  g.fillStyle = 'rgba(255,255,255,0.05)';
  g.fillRect(0, 0, S * 0.16, H);
  g.fillRect(S * 0.84, 0, S * 0.16, H);
  // fabric knit
  const r = rng(3);
  for (let i = 0; i < 9000; i++) {
    g.fillStyle = `rgba(${r() > 0.5 ? '255,255,255' : '0,0,0'},0.03)`;
    g.fillRect(r() * S, r() * H, 2, 2);
  }
  // hem trim
  g.fillStyle = o.trim;
  g.fillRect(0, H - 26, S, 10);
  g.font = `800 ${Math.round(H * 0.42)}px "Barlow Condensed", "Anton", sans-serif`;
  g.textAlign = 'center';
  g.textBaseline = 'alphabetic';
  if (o.name) {
    g.font = `700 ${Math.round(H * 0.075)}px "Barlow Condensed", sans-serif`;
    g.fillStyle = o.numberColor ?? o.trim;
    (g as CanvasRenderingContext2D & {letterSpacing?: string}).letterSpacing = '6px';
    g.fillText(o.name.toUpperCase(), S / 2, H * 0.3);
  }
  g.font = `800 ${Math.round(H * 0.42)}px "Barlow Condensed", "Anton", sans-serif`;
  g.lineWidth = 10;
  g.strokeStyle = C.navyDeep;
  g.strokeText(o.number, S / 2, H * 0.74);
  g.fillStyle = o.numberColor ?? o.trim;
  g.fillText(o.number, S / 2, H * 0.74);
  if (o.outline) {
    g.restore();
    g.strokeStyle = o.trim; // collar / armhole / hem trim along the outline
    g.lineWidth = 22;
    g.save();
    g.clip(path);
    g.stroke(path);
    g.restore();
  }
  return tex(c);
};

// ------------------------------------------------------------------ scoreboard face (seven-segment digits, emissive)
const SEG: Record<string, string> = {
  '0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g', ' ': '',
};
const drawDigit = (g: CanvasRenderingContext2D, ch: string, x: number, y: number, w: number, h: number, on: string, off: string) => {
  const t = w * 0.18;
  const segs: Record<string, [number, number, number, number]> = {
    a: [x + t, y, w - 2 * t, t],
    b: [x + w - t, y + t, t, h / 2 - 1.5 * t],
    c: [x + w - t, y + h / 2 + t / 2, t, h / 2 - 1.5 * t],
    d: [x + t, y + h - t, w - 2 * t, t],
    e: [x, y + h / 2 + t / 2, t, h / 2 - 1.5 * t],
    f: [x, y + t, t, h / 2 - 1.5 * t],
    g: [x + t, y + h / 2 - t / 2, w - 2 * t, t],
  };
  const lit = SEG[ch] ?? '';
  for (const k of Object.keys(segs)) {
    g.fillStyle = lit.includes(k) ? on : off;
    const [sx, sy, sw, sh] = segs[k];
    g.beginPath();
    g.roundRect(sx + 2, sy + 2, sw - 4, sh - 4, t * 0.35);
    g.fill();
  }
};

/** returns {map, emissive}: digits lit gold (home/away) and white (clock) */
export const scoreboardTexture = (home: string, away: string, clock: string, labels: [string, string] = ['HOME', 'AWAY']) => {
  const W = 1024, H = 512;
  const base = canvas(W, H);
  const em = canvas(W, H);
  for (const {g, isEm} of [{g: base.g, isEm: false}, {g: em.g, isEm: true}]) {
    g.fillStyle = isEm ? '#000' : '#0A0F1A';
    g.fillRect(0, 0, W, H);
    const off = isEm ? '#000' : 'rgba(255,255,255,0.05)';
    const gold = isEm ? '#E2B865' : '#6B5524';
    const white = isEm ? '#F4F7FF' : '#5A5F6A';
    const dW = 92, dH = 170;
    const drawNum = (s: string, x0: number, y0: number, col: string, w = dW, h = dH) => {
      s.split('').forEach((ch, i) => {
        if (ch === ':') {
          g.fillStyle = col;
          g.fillRect(x0 + i * (w + 18) + w * 0.4, y0 + h * 0.28, w * 0.2, w * 0.2);
          g.fillRect(x0 + i * (w + 18) + w * 0.4, y0 + h * 0.64, w * 0.2, w * 0.2);
        } else drawDigit(g, ch, x0 + i * (w + 18), y0, w, h, col, off);
      });
    };
    drawNum(home.padStart(3, ' '), 40, 210, gold);
    drawNum(away.padStart(3, ' '), W - 40 - 3 * (dW + 18) + 18, 210, gold);
    drawNum(clock, W / 2 - (clock.length * (60 + 12)) / 2, 40, white, 60, 110);
    g.font = '700 40px "Barlow Condensed", sans-serif';
    g.fillStyle = isEm ? 'rgba(255,255,255,0.75)' : '#30343C';
    g.textAlign = 'left';
    g.fillText(labels[0], 46, 440 + 26);
    g.textAlign = 'right';
    g.fillText(labels[1], W - 46, 440 + 26);
  }
  return {map: tex(base.c), emissive: tex(em.c)};
};

// ------------------------------------------------------------------ ribbon + phone screen
export const ribbonTexture = (navy: string = C.navy, gold: string = C.gold) => {
  const {c, g} = canvas(256, 512);
  g.fillStyle = navy;
  g.fillRect(0, 0, 256, 512);
  g.fillStyle = gold;
  g.fillRect(36, 0, 22, 512);
  g.fillRect(198, 0, 22, 512);
  g.fillStyle = 'rgba(255,255,255,0.85)';
  g.fillRect(118, 0, 20, 512);
  return tex(c);
};

/** Default phone screen: a minimal 9:16 E2A card (navy, gold rule, court lines). Pass your own image instead. */
export const phoneScreenTexture = (title = 'MORE THAN A GAME') => {
  const W = 540, H = 1170;
  const {c, g} = canvas(W, H);
  g.fillStyle = C.navy;
  g.fillRect(0, 0, W, H);
  g.strokeStyle = 'rgba(255,255,255,0.22)';
  g.lineWidth = 3;
  g.strokeRect(60, 560, W - 120, 480);
  g.beginPath();
  g.arc(W / 2, 1040, 150, Math.PI, 0);
  g.stroke();
  g.strokeRect(W / 2 - 80, 840, 160, 200);
  g.fillStyle = C.gold;
  g.fillRect(60, 300, 90, 8);
  g.fillStyle = '#FFFFFF';
  g.font = '800 92px "Barlow Condensed", sans-serif';
  title.split(' ').reduce<string[]>((acc, w) => {
    const last = acc[acc.length - 1];
    if (last && (last + ' ' + w).length <= 9) acc[acc.length - 1] = last + ' ' + w;
    else acc.push(w);
    return acc;
  }, []).forEach((line, i) => g.fillText(line, 60, 410 + i * 88));
  return tex(c);
};

// ------------------------------------------------------------------ loading (IMPORTANT)
// @remotion/three only redraws the WebGL canvas when the Remotion frame changes, so anything that arrives later via
// React state inside the canvas is never drawn in that frame. All async assets are therefore PRELOADED OUTSIDE the
// canvas (Stage3D calls useStagePreload and mounts the canvas only when everything is ready); inside the canvas the
// hooks below read synchronous caches.
const texCache = new Map<string, THREE.Texture>();
const ttfCache = new Map<string, Font>();
export const TTF_DEFAULT = 'mds/three/fonts/BarlowCondensed-800.ttf';
export const CANVAS_FONTS = ['800 100px "Barlow Condensed"', '700 40px "Barlow Condensed"'];

const url = (p: string) => (/^(https?:|data:)/.test(p) ? p : staticFile(p));

export const preloadTexture = (path: string, srgb = true) =>
  texCache.has(path)
    ? Promise.resolve(texCache.get(path)!)
    : new THREE.TextureLoader().loadAsync(url(path)).then((x) => {
        if (srgb) x.colorSpace = THREE.SRGBColorSpace;
        x.anisotropy = 8;
        texCache.set(path, x);
        return x;
      });

export const preloadTTF = (path = TTF_DEFAULT) =>
  ttfCache.has(path)
    ? Promise.resolve(ttfCache.get(path)!)
    : new TTFLoader().loadAsync(url(path)).then((json) => {
        const f = new Font(json as never);
        ttfCache.set(path, f);
        return f;
      });

/** Call OUTSIDE ThreeCanvas. Returns true when canvas fonts, the TTF font and the given textures are cached. */
export const useStagePreload = (textures: string[] = [], ttf: string[] = [TTF_DEFAULT]) => {
  const key = [...textures, '|', ...ttf].join(',');
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender(`mds3d preload ${key}`, {timeoutInMilliseconds: 60000}));
  useEffect(() => {
    let alive = true;
    Promise.all([
      ...CANVAS_FONTS.map((f) => document.fonts.load(f).catch(() => null)),
      ...ttf.map((t) => preloadTTF(t).catch((e) => console.warn('[mds3d] ttf failed', t, e))),
      ...textures.map((t) => preloadTexture(t).catch((e) => console.warn('[mds3d] texture failed', t, e))),
    ]).then(() => {
      if (alive) setReady(true);
      continueRender(handle);
    });
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, handle]);
  return ready;
};

/** inside the canvas: canvas fonts were awaited by useStagePreload */
export const useFontReady = (_spec?: string) => true;
/** inside the canvas: a texture preloaded by Stage3D (`preload` prop / defaults); null if it was not preloaded */
export const usePublicTexture = (path: string | null | undefined) => (path ? texCache.get(path) ?? null : null);
/** inside the canvas: TTF font preloaded by Stage3D */
export const useTTF = (path = TTF_DEFAULT) => ttfCache.get(path) ?? null;

export const useMemoTex = <T,>(make: () => T, deps: unknown[]) =>
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useMemo(make, deps);
