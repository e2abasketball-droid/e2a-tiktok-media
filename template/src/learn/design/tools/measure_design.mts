// E2A Learn DESIGN LAB: non-visual evidence for PROPOSALS.md (deterministic, no render).
//   npx tsx src/learn/design/tools/measure_design.mts /tmp/learnreg/props_cur 004,007,020,038 > metrics.json
import fs from 'node:fs';
import path from 'node:path';
import {classifyCuts} from '../CutWipe.tsx';
import {freezeWindows} from '../FreezeTreatment.tsx';
import {layoutShots, clockAt} from '../clock.ts';
import {adaptTo916} from '../transforms.ts';
import type {AdaptReport} from '../transforms.ts';
import {stateOf} from '../PlaybackBug.tsx';
import {spotTarget} from '../FocusSpotlight.tsx';
import {PHONE, phonePx, contrast} from '../tokens.ts';
import {fitCaption} from '../PhoneCaption.tsx';
import {localResolver, makeTacticalResolver} from '../../../tactical/edit.ts';

const dir = process.argv[2];
const ids = (process.argv[3] ?? '004').split(',');
const out: Record<string, unknown> = {};
for (const id of ids) {
  const props = JSON.parse(fs.readFileSync(path.join(dir, `${id}.json`), 'utf8'));
  const ep = props.episode;
  const learn = props.learn;
  const laid = layoutShots(ep);
  const T = makeTacticalResolver(ep.words);
  // freezes
  let nFz = 0, fzSec = 0, shotsFz = 0, manualFz = 0;
  let spotSec = 0;
  for (const l of laid) {
    const play = ep.plays[l.shot.play];
    const toLocal = localResolver(T, l.start, l.end);
    const w = freezeWindows({laid: l, play, toLocal}).filter(([a, b]) => b - a >= 0.8);
    if (w.length) shotsFz++;
    nFz += w.length; fzSec += w.reduce((s, [a, b]) => s + b - a, 0);
    if ((l.shot.screen ?? []).some((s: {type: string}) => s.type === 'freeze')) manualFz++;
    for (let lt = 0; lt < l.end - l.start; lt += 0.5) if (spotTarget(l.shot, lt, toLocal, l.end - l.start, {})) spotSec += 0.5;
  }
  // playback states over the whole episode (2 Hz)
  const states: Record<string, number> = {};
  const total = laid[laid.length - 1].end;
  for (let t = 0; t < total; t += 0.5) { const s = stateOf(clockAt(ep, laid, t).speed); states[s] = (states[s] ?? 0) + 0.5; }
  const cuts = classifyCuts(ep, learn);
  const rep: AdaptReport[] = [];
  adaptTo916(ep, {}, rep);
  const fitted = rep.filter((r) => r.fitted);
  const captions = learn.filter((s: {type: string}) => s.type === 'caption');
  const fits = captions.map((c: {text: string}) => fitCaption(c.text, 68, 54, 1580));
  out[id] = {
    title: ep.title, duration_s: Math.round(total), shots: laid.length,
    freeze: {windows_ge_0_8s: nFz, seconds: Math.round(fzSec), shots_with_freeze: shotsFz, shots_with_manual_freeze_item: manualFz},
    playback_seconds: states,
    spotlight_seconds: spotSec, spotlight_share_pct: Math.round((100 * spotSec) / total),
    cuts: {total: cuts.length, match: cuts.filter((c) => c.kind === 'match').length, jump: cuts.filter((c) => c.kind === 'jump').length, covered: cuts.filter((c) => c.kind === 'covered').length,
      jumps: cuts.filter((c) => c.kind === 'jump').map((c) => ({t: Math.round(c.t * 10) / 10, from: c.from, to: c.to, angle: c.angle, move: c.move}))},
    adapt916: {keys: rep.length, fitted: fitted.length, all_visible_players_in_safe_box: fitted.filter((r) => r.inFrame >= 1).length,
      mean_dist_ratio: +(rep.reduce((s, r) => s + r.dist1 / r.dist0, 0) / Math.max(1, rep.length)).toFixed(2)},
    captions: {n: captions.length, size_px_after_fit: {min: Math.min(...fits.map((f: {size: number}) => f.size)), max: Math.max(...fits.map((f: {size: number}) => f.size))}, two_line: fits.filter((f: {lines: number}) => f.lines === 2).length},
  };
}
const sizes = {caption_before: 46, caption_sub_before: 22, point_before: 34, tag_before: 22, legend_before: 18, caption_after: 68, caption_sub_after: 32, keycard_after: 40, rail_title_after: 30, gap_number_after: 92, ab_label_after: 48};
out.phone_px = Object.fromEntries(Object.entries(sizes).map(([k, v]) => [k, {portrait_inline: +phonePx(v, 1920, PHONE.portraitInline).toFixed(1), landscape_full: +phonePx(v, 1920, PHONE.landscapeFull).toFixed(1)}]));
out.vertical_phone_px = {caption_76: +phonePx(76, 1080, PHONE.vertical).toFixed(1), keycard_44: +phonePx(44, 1080, PHONE.vertical).toFixed(1), rail_34: +phonePx(34, 1080, PHONE.vertical).toFixed(1)};
out.progress_bar_phone_px = {before_6px: +phonePx(6, 1920, 390).toFixed(2), rail_12px: +phonePx(12, 1920, 390).toFixed(2)};
out.contrast = {white_on_navy: +contrast('#FFFFFF', '#0B1C3D').toFixed(2), gold_on_navy: +contrast('#C9A24D', '#0B1C3D').toFixed(2), red_on_navy: +contrast('#E5483A', '#0B1C3D').toFixed(2), redlight_on_navy: +contrast('#FF8F84', '#0B1C3D').toFixed(2),
  navy_on_gold: +contrast('#0B1C3D', '#C9A24D').toFixed(2), kit_X_navy_vs_O_light: +contrast('#0E2147', '#F3F1EC').toFixed(2), kit_X_steel_vs_O_light: +contrast('#3E6FB8', '#F3F1EC').toFixed(2)};
console.log(JSON.stringify(out, null, 1));
