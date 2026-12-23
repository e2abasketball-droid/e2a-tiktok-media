// E2A Lab P10 Brand Engine v2: the ONLY fonts a brand may pick = the OFL/bundled files already in template/public.
// No network fonts (the headless renderer has no internet). Each family maps to a CSS stack + the weight we use.
import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';
import type {BrandConfig, BrandFont} from '../brandkit';

export const FONT_FILES: Record<BrandFont, {file: string; weight: string}[]> = {
  Anton: [{file: 'anton.woff2', weight: '400'}],
  Inter: [{file: 'inter.woff2', weight: '100 900'}],
  'Barlow Condensed': [600, 700, 800].map((w) => ({file: `fonts/e2a/BarlowCondensed-${w}.woff2`, weight: String(w)})),
  'Barlow Semi Condensed': [500, 600, 700].map((w) => ({file: `fonts/e2a/BarlowSemiCondensed-${w}.woff2`, weight: String(w)})),
  Archivo: [{file: 'fonts/e2a/Archivo-var.woff2', weight: '100 900'}],
  'Archivo Black': [{file: 'fonts/e2a/ArchivoBlack-400.woff2', weight: '400'}],
  'Inter Tight': [{file: 'fonts/e2a/InterTight-var.woff2', weight: '100 900'}],
};

let loaded = false;
export const loadBrandFonts = () => {
  if (loaded) return;
  loaded = true;
  for (const [family, files] of Object.entries(FONT_FILES)) for (const f of files) loadFont({family, url: staticFile(f.file), weight: f.weight});
};

/** display weight that looks right for each family (single-weight families use 400) */
const DISPLAY_W: Record<BrandFont, number> = {Anton: 400, Inter: 800, 'Barlow Condensed': 800, 'Barlow Semi Condensed': 700, Archivo: 800, 'Archivo Black': 400, 'Inter Tight': 800};
const BODY_W: Record<BrandFont, number> = {Anton: 400, Inter: 600, 'Barlow Condensed': 700, 'Barlow Semi Condensed': 600, Archivo: 600, 'Archivo Black': 400, 'Inter Tight': 600};

export type BrandType = {display: string; displayW: number; body: string; bodyW: number; upper: boolean};
export const brandType = (b: BrandConfig): BrandType => {
  const d = b.v2?.display_font ?? 'Anton';
  const bo = b.v2?.body_font ?? 'Inter';
  return {display: `"${d}", Impact, sans-serif`, displayW: DISPLAY_W[d], body: `"${bo}", Arial, sans-serif`, bodyW: BODY_W[bo], upper: true};
};
