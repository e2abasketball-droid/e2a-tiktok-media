// MDS lab — shared constants for the technology comparison (see motion-system/benchmarks/SCENES_SPEC.md).
// Data here is SAMPLE DATA (placeholders), shown with a visible tag in every scene.
import {staticFile} from 'remotion';

export const LAB = {w: 1080, h: 1920, fps: 30, frames: 180} as const;
/** Not committed (public repo): created by `python3 tools/mds/mds_bench.py setup` from the owner's Video2_Alfred.MP4. */
export const PORTRAIT = () => staticFile('mds-lab/portrait.jpg');
export const S1_STATS = [
  {v: '12', l: 'YEARS COACHING'},
  {v: '2', l: 'COUNTRIES'},
  {v: '300+', l: 'PLAYERS'},
];
export const S2_BARS = [
  {l: 'AT THE RIM', v: 62},
  {l: 'MID-RANGE', v: 48},
  {l: 'CORNER 3', v: 71},
  {l: 'ABOVE THE BREAK 3', v: 39},
];
export const S2_HILITE = 2;
export const S2_LINE = [12, 15, 11, 18, 21, 19, 24, 27];
export const S2_PTS = S2_LINE.map((p, j) => [64 + (866 * j) / 7, 1400 - (260 * p) / 30] as const);
export const S2_PATH = S2_PTS.map(([x, y], j) => `${j ? 'L' : 'M'} ${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
export const S2_LEN = S2_PTS.reduce((s, [x, y], j) => (j ? s + Math.hypot(x - S2_PTS[j - 1][0], y - S2_PTS[j - 1][1]) : 0), 0);
