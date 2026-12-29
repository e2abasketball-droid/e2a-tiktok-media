// E2A Sports Engine · branding: a client is a folder with brand.json and a logo, read at run time from public/e2a-engine/branding/<id>/. Changing the client is
// changing one word in the engine config; nothing in the engine is rebuilt. BRANDING_GUIDE.md explains every field.
import {staticFile} from 'remotion';
export type Kit = {shirt: string; shirt2: string; tone: string; collar: string; shorts: string; shorts2: string; stripe: string; accent: string; racket: {face: string; accent: string; edge: string; grip: string}};
export type Brand = {
  id: string; name: string; /** file beside brand.json */ logo: string; /** the logo needs a white plate on dark ground */ plate: boolean; /** ground of the logo, white when missing */ plateColor?: string;
  colors: {primary: string; secondary: string; deep: string; ink: string; white: string; /** secondary, bright enough for a line of light on a dark court */ signal: string};
  court: {turf: string; turfDry: string; surround: string; frame: string};
  kits: {A: Kit; B: Kit}; /** words on LED and boards */ claims: string[]; signature: string; note?: string; fonts: {display: string; text: string};
};
export const brandPath = (id: string, f = 'brand.json') => `e2a-engine/branding/${id}/${f}`;
const HEX = /^#[0-9a-f]{6}$/i;
/** a wrong file stops the render with a sentence, not with a black frame */
export const checkBrand = (b: Brand): string[] => {
  const e: string[] = [], hex = (o: object, p: string) => Object.entries(o).forEach(([k, v]) => { if (typeof v === 'object') hex(v as object, `${p}.${k}`); else if (typeof v !== 'string' || !HEX.test(v)) e.push(`${p}.${k} is not a #rrggbb colour`); });
  for (const k of ['id', 'name', 'logo', 'signature'] as const) if (!b[k]) e.push(`${k} is missing`);
  if (!b.colors || !b.court || !b.kits?.A || !b.kits?.B) return [...e, 'colors, court and kits.A / kits.B are needed'];
  hex(b.colors, 'colors'); hex(b.court, 'court'); hex(b.kits, 'kits'); if (!b.claims?.length) e.push('claims needs one line at least'); return e;
};
export const loadBrand = async (id: string): Promise<Brand> => { const r = await fetch(staticFile(brandPath(id))); if (!r.ok) throw new Error(`brand "${id}" not found: public/${brandPath(id)}`); const b = (await r.json()) as Brand, e = checkBrand(b); if (e.length) throw new Error(`brand "${id}": ${e.join('; ')}`); return b; };
