// MDS v1 — premium subtitle styles (module `subs`).
// Eight looks that share ONE quality standard: 56-72 px at 1080 w, soft-shadow contrast, max 2 lines, no box unless the
// style needs a plate, no position jumps between groups, selective emphasis (max 1 word per group, chosen upstream by
// tools/mds/mds_subs.py). Style 1 `sports-minimal` IS the owner default (E2A MINIMAL WHITE SUBTITLES, 11 Dec 2026):
// white only, no plate, no coloured words, 0.1 s fade. The other seven are opt-in looks for other profiles.
import {C, FONT} from '../core/tokens';

export type SubStyleId =
  | 'sports-minimal'
  | 'documentary-cinematic'
  | 'educational'
  | 'weekly-report'
  | 'kinetic-impact'
  | 'interview'
  | 'commercial-premium'
  | 'emotional-storytelling';

export type EmphasisMode = 'none' | 'weight' | 'gold' | 'underline' | 'scale-gold';
export type EnterKind = 'fade' | 'rise' | 'mask' | 'punch' | 'blur' | 'slow-fade';

export type SubStyle = {
  id: SubStyleId;
  name: string;
  note: string;
  font: string;
  weight: number;
  /** emphasised word weight (only when emphasis mode uses weight) */
  emphWeight?: number;
  /** px at 1080 frame width; auto size picks inside [min, max] by line length (quality floor 56) */
  size: {min: number; max: number};
  /** average glyph width in em (for auto size + the conflict tool's box estimate) */
  charW: number;
  upper: boolean;
  tracking: string;
  lineHeight: number;
  color: string;
  shadow: string;
  plate?: {bg: string; padX: number; padY: number; radius: number; rule?: string};
  emphasis: EmphasisMode;
  enter: {kind: EnterKind; frames: number; stagger?: number};
  exitFrames: number;
  align: 'center' | 'left';
  /** speaker tag above the text (interview, real recordings) */
  speakerTag?: boolean;
  /** vertical rule at the left of the block (interview) */
  rule?: boolean;
};

// Soft, wide shadow: legibility on bright footage without an outline or a box.
const SOFT = '0 1px 2px rgba(0,0,0,0.55), 0 2px 10px rgba(0,0,0,0.35)';
const SOFT_DEEP = '0 1px 3px rgba(0,0,0,0.6), 0 4px 18px rgba(0,0,0,0.45)';

export const SUB_STYLES: Record<SubStyleId, SubStyle> = {
  'sports-minimal': {
    id: 'sports-minimal', name: 'Sports minimal', note: 'Owner default: white only, no plate, no colour, 0.1 s fade',
    font: '"Inter", "Inter Tight", sans-serif', weight: 600, size: {min: 56, max: 66}, charW: 0.54, upper: false,
    tracking: '-0.005em', lineHeight: 1.14, color: '#FAFAF7', shadow: SOFT, emphasis: 'none',
    enter: {kind: 'fade', frames: 3}, exitFrames: 3, align: 'center',
  },
  'documentary-cinematic': {
    id: 'documentary-cinematic', name: 'Documentary cinematic', note: 'Stories: semi-condensed, calm rise, no emphasis',
    font: FONT.sub, weight: 500, size: {min: 56, max: 64}, charW: 0.45, upper: false, tracking: '0.01em', lineHeight: 1.16,
    color: '#F6F3EC', shadow: SOFT_DEEP, emphasis: 'none', enter: {kind: 'rise', frames: 8, stagger: 3}, exitFrames: 6, align: 'center',
  },
  educational: {
    id: 'educational', name: 'Educational', note: 'Learn / Coaching Lab: key term underlined in gold, 16:9 aware',
    font: FONT.body, weight: 600, size: {min: 56, max: 64}, charW: 0.52, upper: false, tracking: '-0.005em', lineHeight: 1.16,
    color: C.white, shadow: SOFT, emphasis: 'underline', enter: {kind: 'fade', frames: 4}, exitFrames: 3, align: 'center',
  },
  'weekly-report': {
    id: 'weekly-report', name: 'Weekly report', note: 'News reels: condensed caps, line mask reveal, numbers in gold',
    font: FONT.display, weight: 700, size: {min: 60, max: 70}, charW: 0.43, upper: true, tracking: '0.02em', lineHeight: 1.06,
    color: C.white, shadow: SOFT, emphasis: 'gold', enter: {kind: 'mask', frames: 6, stagger: 2}, exitFrames: 3, align: 'center',
  },
  'kinetic-impact': {
    id: 'kinetic-impact', name: 'Kinetic impact', note: 'Hooks: group punches in, one key word larger in gold, still readable',
    font: FONT.display, weight: 800, size: {min: 64, max: 72}, charW: 0.45, upper: true, tracking: '0.01em', lineHeight: 1.02,
    color: C.white, shadow: SOFT_DEEP, emphasis: 'scale-gold', enter: {kind: 'punch', frames: 6}, exitFrames: 3, align: 'center',
  },
  interview: {
    id: 'interview', name: 'Interview', note: 'Real recordings: speaker tag, left aligned, gold hairline rule',
    font: FONT.body, weight: 500, size: {min: 56, max: 60}, charW: 0.5, upper: false, tracking: '-0.005em', lineHeight: 1.18,
    color: C.white, shadow: SOFT, emphasis: 'none', enter: {kind: 'fade', frames: 5}, exitFrames: 4, align: 'left',
    speakerTag: true, rule: true,
  },
  'commercial-premium': {
    id: 'commercial-premium', name: 'Commercial premium', note: 'Creative Studio: refined navy plate, blur-in, no colour',
    font: FONT.body, weight: 500, size: {min: 56, max: 60}, charW: 0.5, upper: false, tracking: '0em', lineHeight: 1.18,
    color: C.white, shadow: 'none', plate: {bg: 'rgba(6,17,42,0.78)', padX: 30, padY: 16, radius: 4, rule: C.goldDeep},
    emphasis: 'weight', emphWeight: 700, enter: {kind: 'blur', frames: 8}, exitFrames: 5, align: 'center',
  },
  'emotional-storytelling': {
    id: 'emotional-storytelling', name: 'Emotional storytelling', note: 'Slow fade, warm white, line by line, no emphasis',
    font: FONT.sub, weight: 500, size: {min: 56, max: 62}, charW: 0.45, upper: false, tracking: '0.015em', lineHeight: 1.2,
    color: '#F4EFE6', shadow: SOFT_DEEP, emphasis: 'none', enter: {kind: 'slow-fade', frames: 12, stagger: 6}, exitFrames: 9, align: 'center',
  },
};

export const SUB_STYLE_ORDER: SubStyleId[] = [
  'sports-minimal', 'documentary-cinematic', 'educational', 'weekly-report',
  'kinetic-impact', 'interview', 'commercial-premium', 'emotional-storytelling',
];

/** Slot anchors (top of the text block) per frame shape. bottom = owner default band (y 1290 at 1080x1920). */
export const SUB_SLOTS = {
  '9x16': {bottom: 1290, top: 300, mid: 1010},
  '16x9': {bottom: 846, top: 90, mid: 600},
} as const;
export type SubSlot = keyof (typeof SUB_SLOTS)['9x16'];

/** Max text width per frame shape (px at native size): symmetric margins clear of the IG / TikTok right rail. */
export const SUB_MAX_W = {'9x16': 860, '16x9': 1400} as const;
