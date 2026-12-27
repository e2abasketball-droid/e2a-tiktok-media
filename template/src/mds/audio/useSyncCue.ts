// MDS v1 — read cues from a syncmap.json (tools/mds/mds_audio_sync.py) as FRAMES of the current composition.
// Cue times are stored in seconds, so the same syncmap works at any fps.
import {useVideoConfig} from 'remotion';

export type CueType = 'title_in' | 'stat_reveal' | 'screen' | 'basket' | 'visual_hit' | 'scene_change' | 'photo_reveal' | 'product_in' | 'logo_in' | 'logo_out';
export type SyncCue = {type: CueType; t: number; frame?: number; index?: number; word?: string; snapped_to?: string | null; snap_delta_ms?: number; why?: string | null};
export type SyncMap = {
  meta: {fps: number; duration: number; tempo_bpm?: number; [k: string]: unknown};
  cues: SyncCue[];
  speech?: [number, number][] | number[][];
  pauses?: {start: number; end: number; dur: number; flag: string | null}[];
  stressed?: {word: string; t: number; z: number}[];
  music?: {tempo_bpm?: number; beats?: number[]; downbeats?: number[]; onsets?: {t: number; strength: number}[]};
  words?: {text: string; start: number; end: number}[];
  waveform_voice?: number[];
  waveform_music?: number[];
};

/** Pure helper: frame of the `index`-th cue of `type` (null if absent). */
export const cueFrame = (sm: SyncMap, type: CueType, index = 0, fps = 30, offsetFrames = 0): number | null => {
  const c = sm.cues.filter((x) => x.type === type && typeof x.t === 'number')[index];
  return c ? Math.round(c.t * fps) + offsetFrames : null;
};

/** Hook: frame of the `index`-th cue of `type` at the composition fps. Falls back to `fallback` when absent. */
export const useSyncCue = (sm: SyncMap, type: CueType, index = 0, fallback: number | null = null, offsetFrames = 0): number | null => {
  const {fps} = useVideoConfig();
  return cueFrame(sm, type, index, fps, offsetFrames) ?? fallback;
};

/** All cues of a type as frames. */
export const useSyncCues = (sm: SyncMap, type: CueType): number[] => {
  const {fps} = useVideoConfig();
  return sm.cues.filter((x) => x.type === type && typeof x.t === 'number').map((c) => Math.round(c.t * fps));
};
