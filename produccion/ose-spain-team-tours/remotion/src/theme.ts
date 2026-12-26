// E2A x OSE BARCELONA - reusable typography system (V001)
export const FONT = "'MontserratVF', 'Montserrat', sans-serif";
export const ORANGE = '#F3820F';           // measured on the reference (median #F07D09, 90th pct #F3821E)
export const WHITE = '#FFFFFF';
export const SHADOW = '0 0.035em 0.2em rgba(0,0,0,0.46), 0 0.01em 0.035em rgba(0,0,0,0.38)';
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const easeOut = (v: number) => 1 - Math.pow(1 - clamp01(v), 3);
export const easeInOut = (v: number) => {const x = clamp01(v); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;};
