// MDS v1 · type — measure text so it always fits its box (auto shrink, never cut, never overflow).
// Uses @remotion/layout-utils (measureText / fitTextOnNLines). Those functions cache measurements, so we only call
// them once the E2A fonts are really loaded (useFontsReady), otherwise a fallback-font width would be cached forever.
import {useEffect, useState} from 'react';
import {continueRender, delayRender} from 'remotion';
import {fitTextOnNLines, measureText} from '@remotion/layout-utils';

const FACES = [
  '800 100px "Barlow Condensed"', '700 100px "Barlow Condensed"', '600 100px "Barlow Condensed"',
  '500 100px "Barlow Semi Condensed"', '600 100px "Barlow Semi Condensed"', '700 100px "Barlow Semi Condensed"',
  '400 100px "Anton"', '400 100px "Archivo Black"', '500 100px "Inter Tight"',
];
let ready = false;
let pending: Promise<void> | null = null;
const ensureFonts = () => {
  if (!pending) {
    pending = Promise.all(FACES.map((f) => document.fonts.load(f)))
      .then(() => document.fonts.ready)
      .then(() => { ready = true; })
      .catch(() => { ready = true; });
  }
  return pending;
};

/** true once the MDS fonts are loaded; holds the render (delayRender) until then. */
export const useFontsReady = () => {
  const [ok, setOk] = useState(ready);
  const [handle] = useState(() => (ready ? null : delayRender('MDS type: waiting for fonts before measuring')));
  useEffect(() => {
    if (!ok) ensureFonts().then(() => setOk(true));
  }, [ok]);
  useEffect(() => {
    if (ok && handle !== null) continueRender(handle);
  }, [ok, handle]);
  return ok;
};

export type FitSpec = {
  text: string;
  fontFamily: string;
  fontWeight: number | string;
  letterSpacing?: string;
  /** preferred (maximum) size in px */
  maxSize: number;
  /** below this the text is flagged as not fitting (it is still drawn whole, never cut) */
  minSize?: number;
  width: number;
  height?: number;
  maxLines?: number;
  lineHeight?: number;
  fontVariantNumeric?: string;
};
export type FitResult = {fontSize: number; lines: string[]; fits: boolean; width: number};

type Common = {fontFamily: string; fontWeight: number | string; letterSpacing?: string; fontVariantNumeric?: string};
/** Re-break `lines` into the same number of lines with the smallest possible widest line (no dangling last word). */
const balance = (lines: string[], size: number, common: Common): string[] => {
  const n = lines.length;
  if (n < 2) return lines;
  const words = lines.join(' ').split(' ');
  const w = (t: string) => measureText({...common, text: t, fontSize: size}).width;
  const wrap = (maxW: number) => {
    const out: string[] = [];
    let cur = '';
    for (const word of words) {
      const next = cur ? cur + ' ' + word : word;
      if (cur && w(next) > maxW) { out.push(cur); cur = word; } else cur = next;
    }
    if (cur) out.push(cur);
    return out;
  };
  let lo = Math.max(...words.map(w)), hi = Math.max(...lines.map(w));
  let best = lines;
  for (let i = 0; i < 12; i++) {
    const mid = (lo + hi) / 2;
    const r = wrap(mid);
    if (r.length <= n) { best = r; hi = mid; } else lo = mid;
  }
  return best;
};

/** Largest size <= maxSize at which `text` fits `width` (and `height`) in at most `maxLines` lines. */
export const fitBox = (s: FitSpec, fontsReady: boolean): FitResult => {
  const lh = s.lineHeight ?? 1;
  const maxLines = Math.max(1, s.maxLines ?? 1);
  const text = s.text.replace(/\s+/g, ' ').trim();
  if (!fontsReady || !text) return {fontSize: s.maxSize, lines: [text], fits: true, width: s.width};
  const common = {fontFamily: s.fontFamily, fontWeight: s.fontWeight, letterSpacing: s.letterSpacing, fontVariantNumeric: s.fontVariantNumeric};
  let size: number;
  let lines: string[];
  // single line if it fits at max size, even when more lines are allowed (titles read better on one line)
  const one = measureText({...common, text, fontSize: s.maxSize});
  if (one.width <= s.width || maxLines === 1) {
    size = Math.min(s.maxSize, (s.maxSize * s.width) / Math.max(1, one.width));
    lines = [text];
  } else {
    const r = fitTextOnNLines({...common, text, maxLines, maxBoxWidth: s.width, maxFontSize: s.maxSize});
    size = r.fontSize;
    lines = balance(r.lines.filter((l) => l.length > 0), size, common);
  }
  if (s.height && lines.length * size * lh > s.height) size = s.height / (lines.length * lh);
  size = Math.floor(size * 10) / 10;
  const widest = Math.max(...lines.map((l) => measureText({...common, text: l, fontSize: size}).width));
  return {fontSize: size, lines, fits: size >= (s.minSize ?? 0), width: widest};
};

/** Hook form: waits for fonts, then fits. */
export const useFit = (s: FitSpec): FitResult => {
  const ok = useFontsReady();
  return fitBox(s, ok);
};
