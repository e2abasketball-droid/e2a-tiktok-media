// MDS v1 · sports — pure number formatting (no React, no Remotion, no imports).
// Tested with: node --experimental-strip-types tools/mds/tests/sports_format.test.mjs
// Keep this file free of TS-only runtime syntax (enums, namespaces, parameter properties) so Node can strip types.

export type Currency = 'EUR' | 'AUD' | 'USD' | 'GBP';
const SYMBOL: Record<Currency, string> = {EUR: '€', AUD: 'A$', USD: '$', GBP: '£'};

/** round half away from zero to `d` decimals without float garbage (1.005 -> 1.01) */
export const roundTo = (n: number, d = 0): number => {
  const p = Math.pow(10, d);
  const s = n < 0 ? -1 : 1;
  return (s * Math.round(Math.abs(n) * p + 1e-9)) / p;
};

/** 1250000 -> "1,250,000"; decimals are fixed (12.5, 1 -> "12.5") */
export const groupThousands = (n: number, decimals = 0, sep = ','): string => {
  const r = roundTo(n, decimals);
  const neg = r < 0;
  const [int, frac] = Math.abs(r).toFixed(decimals).split('.');
  const g = int.replace(/\B(?=(\d{3})+(?!\d))/g, sep);
  return (neg ? '-' : '') + g + (frac ? '.' + frac : '');
};

/** drop trailing zeros of a fixed string: "1.20" -> "1.2", "12.00" -> "12" */
const trimZeros = (s: string) => (s.includes('.') ? s.replace(/0+$/, '').replace(/\.$/, '') : s);

export type MoneyOpts = {currency?: Currency; style?: 'compact' | 'full'; decimals?: number};
/**
 * Money. compact: 1250000 -> "€1.25M", 1200000 -> "€1.2M", 950000 -> "€950K", 1.5e9 -> "€1.5B".
 * full: 1250000 -> "€1,250,000". Compact keeps up to 2 decimals below 10, 1 below 100, none above (trailing zeros trimmed).
 */
export const formatMoney = (amount: number, opts: MoneyOpts = {}): string => {
  const {currency = 'EUR', style = 'compact'} = opts;
  const sym = SYMBOL[currency];
  const neg = amount < 0 ? '-' : '';
  const a = Math.abs(amount);
  if (style === 'full') return neg + sym + groupThousands(a, opts.decimals ?? 0);
  const units: [number, string][] = [[1e9, 'B'], [1e6, 'M'], [1e3, 'K']];
  for (const [v, u] of units) {
    if (a >= v * 0.9995 || (u === 'K' && a >= 1000)) {
      const x = a / v;
      const d = opts.decimals ?? (x < 10 ? 2 : x < 100 ? 1 : 0);
      const s = trimZeros(roundTo(x, d).toFixed(d));
      // 999,999 -> "1000K": promote to the next unit
      if (u !== 'B' && parseFloat(s) >= 1000) continue;
      return neg + sym + s + u;
    }
  }
  return neg + sym + groupThousands(a, opts.decimals ?? 0);
};

/** 47.6 -> "47.6%" (decimals 1); ratio:true reads 0.476 as 47.6 % */
export const formatPercent = (v: number, decimals = 0, opts: {ratio?: boolean} = {}): string =>
  roundTo(opts.ratio ? v * 100 : v, decimals).toFixed(decimals) + '%';

/**
 * Game clock "mm:ss". Countdown clocks show the CEILING of the remaining time (133.4 s -> "02:14"), like broadcast clocks.
 * tenthsUnderMinute: below 60 s show "ss.t" ("45.3") as basketball scoreboards do.
 */
export const formatClock = (seconds: number, opts: {tenthsUnderMinute?: boolean; mode?: 'ceil' | 'floor'} = {}): string => {
  const s = Math.max(0, seconds);
  if (opts.tenthsUnderMinute && s < 60) {
    const t = opts.mode === 'floor' ? Math.floor(s * 10 + 1e-9) / 10 : Math.ceil(s * 10 - 1e-9) / 10;
    return t.toFixed(1);
  }
  const whole = opts.mode === 'floor' ? Math.floor(s + 1e-9) : Math.ceil(s - 1e-9);
  const m = Math.floor(whole / 60);
  const r = whole % 60;
  return String(m).padStart(2, '0') + ':' + String(r).padStart(2, '0');
};

/** shot clock digits: whole seconds (ceil) from 5 s up, tenths below 5 s ("4.3"), "0" at the buzzer */
export const formatShotClock = (seconds: number): string => {
  if (seconds <= 0) return '0';
  if (seconds >= 5) return String(Math.ceil(seconds - 1e-9));
  return (Math.ceil(seconds * 10 - 1e-9) / 10).toFixed(1);
};

const KM_PER_MI = 1.609344;
/** 17183.4 -> "17,183 km"; unit 'mi' converts */
export const formatDistance = (km: number, opts: {unit?: 'km' | 'mi'; decimals?: number} = {}): string => {
  const unit = opts.unit ?? 'km';
  const v = unit === 'mi' ? km / KM_PER_MI : km;
  return groupThousands(v, opts.decimals ?? 0) + ' ' + unit;
};

/** great-circle distance in km between two [lon, lat] points (mean Earth radius 6371 km) */
export const haversineKm = (a: [number, number], b: [number, number]): number => {
  const R = 6371;
  const rad = Math.PI / 180;
  const dLat = (b[1] - a[1]) * rad;
  const dLon = (b[0] - a[0]) * rad;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a[1] * rad) * Math.cos(b[1] * rad) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.min(1, Math.sqrt(h)));
};

/** 41.39, 2.17 -> "41.39° N · 2.17° E" */
export const formatCoord = (lat: number, lon: number, decimals = 2): string =>
  `${Math.abs(lat).toFixed(decimals)}° ${lat >= 0 ? 'N' : 'S'} · ${Math.abs(lon).toFixed(decimals)}° ${lon >= 0 ? 'E' : 'W'}`;

/** +7 / −3 (true minus sign) / 0 */
export const formatSigned = (n: number, decimals = 0): string => {
  const r = roundTo(n, decimals);
  if (r === 0) return (0).toFixed(decimals);
  return (r > 0 ? '+' : '\u2212') + Math.abs(r).toFixed(decimals);
};

/** win-loss record with an en dash: 12, 3 -> "12–3" */
export const formatRecord = (w: number, l: number): string => `${w}\u2013${l}`;

/** a stat value with fixed decimals and thousands grouping: 1234.5, 1 -> "1,234.5" */
export const formatStat = (v: number, decimals = 0): string => groupThousands(v, decimals);

/** metres with 2 decimals and the feet equivalent: 7.24 -> "7.24 m" ; feet(7.24) -> 23.75 */
export const formatMetres = (m: number, decimals = 2): string => roundTo(m, decimals).toFixed(decimals) + ' m';
export const metresToFeet = (m: number): number => m / 0.3048;
/** 7.2390 m -> "23 ft 9 in" (rounded to the nearest inch) */
export const formatFeetInches = (m: number): string => {
  const inches = Math.round(m / 0.0254);
  return `${Math.floor(inches / 12)} ft ${inches % 12} in`;
};
