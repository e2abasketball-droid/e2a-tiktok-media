// E2A INNOVATION LAB (2026-12-19) - project D: white-label brand config. One config = one identity; the same
// composition renders any of them. Demo identities are ORIGINAL concepts (invented names, generated monograms), clearly
// marked as concept: they are not clients and imply no real club. E2A appears only as a discreet producer credit.
export type BrandConfig = {
  client_id: string;
  is_demo: boolean;
  name: string;          // shown on screen
  short: string;         // 2-4 letters for the generated monogram (no third-party logo is ever drawn)
  logo?: string;         // staticFile path of an AUTHORISED logo; absent = generated monogram
  primary: string;       // background / dominant
  secondary: string;     // accent (offence, highlights)
  ink: string;           // text on primary
  defence: string;       // defenders' colour
  error: string;         // only for defensive errors
  display: string;       // display font family (must be bundled)
  body: string;
  language: 'en';
  producer_credit: boolean;
};

export const E2A: BrandConfig = {
  client_id: 'E2A', is_demo: false, name: 'E2A Basketball', short: 'E2A', logo: 'brand/e2a-logo-2026.png',
  primary: '#0B1C3D', secondary: '#C9A24D', ink: '#FFFFFF', defence: '#FFFFFF', error: '#D8574B',
  display: 'Anton, Impact, sans-serif', body: 'Inter, Arial, sans-serif', language: 'en', producer_credit: false,
};

export const DEMO_NORTHCOURT: BrandConfig = {
  client_id: 'DEMO_CLUB_01', is_demo: true, name: 'Northcourt Basketball', short: 'NC',
  primary: '#172E4F', secondary: '#E26D37', ink: '#F4F1EA', defence: '#9FB8D6', error: '#E04A3F',
  display: 'Anton, Impact, sans-serif', body: 'Inter, Arial, sans-serif', language: 'en', producer_credit: true,
};

export const DEMO_HARBOUR: BrandConfig = {
  client_id: 'DEMO_ACADEMY_02', is_demo: true, name: 'Harbour City Academy', short: 'HCA',
  primary: '#F3F5F2', secondary: '#0F7B6C', ink: '#14231F', defence: '#4E5B57', error: '#C2412D',
  display: 'Anton, Impact, sans-serif', body: 'Inter, Arial, sans-serif', language: 'en', producer_credit: true,
};

export const BRANDS: Record<string, BrandConfig> = {E2A, DEMO_CLUB_01: DEMO_NORTHCOURT, DEMO_ACADEMY_02: DEMO_HARBOUR};

/** WCAG relative-luminance contrast ratio, used by the brand QC (text on primary must be >= 4.5). */
export const contrast = (a: string, b: string): number => {
  const L = (h: string) => {
    const c = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  };
  const [x, y] = [L(a), L(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
};
