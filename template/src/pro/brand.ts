import '../theme'; // loads Anton + Inter from public/

// 2026-12-03 (FBCV pilot): live bindings so an episode brand theme (src/t3d/brandTheme.ts) can swap the palette;
// defaults unchanged.
export let NAVY = '#0B1C3D';
export let NAVY_DEEP = '#060F22';
export let GOLD = '#C9A24D';
export let GOLD_LIGHT = '#E6C374';
export let GOLD_DEEP = '#A9842F';
export const setProPalette = (p: {NAVY: string; NAVY_DEEP: string; GOLD: string; GOLD_LIGHT: string; GOLD_DEEP: string}) => {
  NAVY = p.NAVY;
  NAVY_DEEP = p.NAVY_DEEP;
  GOLD = p.GOLD;
  GOLD_LIGHT = p.GOLD_LIGHT;
  GOLD_DEEP = p.GOLD_DEEP;
};
export const WHITE = '#FFFFFF';
export const MUTED = 'rgba(255,255,255,0.66)';
export const RED = '#E4572E';
export const DISPLAY = 'Anton, Impact, sans-serif';
export const BODY = 'Inter, Arial, sans-serif';

// Safe area for Instagram Reels, TikTok and YouTube Shorts (1080x1920):
// keep text out of the top 220 px, the bottom 420 px and the right 150 px (action buttons).
export const SAFE = {top: 220, bottom: 1500, left: 80, right: 930};
