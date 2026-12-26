export type Word = {text: string; t: number; end?: number; color?: string};
export type Line = {size: number; weight: number; upper: boolean; color: string; track: number; lh: number; words: Word[]; tail?: Line};
export type CaptionCue = {id: string; kind: 'caption'; start: number; end: number; x: number; y: number; anchor: 'top' | 'bottom';
  align: 'left' | 'center'; exit: 'cut' | 'fade' | 'hold'; lines: Line[]; sheen_t?: number; scrim?: number; move?: {t: number; dur: number; y: number}};
export type TitleCue = {id: string; kind: 'title'; start: number; end: number; kicker: Word; words: Word[]; lockup_t: number; exit_t: number};
export type EndCue = {id: string; kind: 'end'; start: number; end: number; cta_t: number; word_t: number; lockup_t: number};
export type Cue = CaptionCue | TitleCue | EndCue;
export type CueFile = {hook: string; fps: number; duration: number; cues: Cue[]};
