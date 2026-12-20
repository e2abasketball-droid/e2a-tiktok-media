// E2A Learn DESIGN LAB: screen positions of every player's torso + surrounding floor at a master time (for contrast
// measurements on stills: P10 kits / P11 court looks / P02 spotlight).  npx tsx player_points.mts props.json t [W H]
import fs from 'node:fs';
import {clockAt, layoutShots, projector} from '../clock.ts';
import {posAt} from '../../../tactical/play.ts';
import {adaptTo916} from '../transforms.ts';

const [file, ts, Ws, Hs] = process.argv.slice(2);
const props = JSON.parse(fs.readFileSync(file, 'utf8'));
const ep = process.env.VERTICAL ? adaptTo916(props.episode) : props.episode;
const t = parseFloat(ts);
const W = parseInt(Ws ?? '1920'), H = parseInt(Hs ?? '1080');
const laid = layoutShots(ep);
const ck = clockAt(ep, laid, t);
const pr = projector(ck.cam, W, H);
const tracks = (ck.play as unknown as {tracks: Record<string, [number, number, number][]>}).tracks;
const all = Object.keys(tracks).map((id) => ({id, p: posAt(tracks[id], ck.pt)}));
const out = all.map(({id, p}) => {
  const torso = pr([p[0], p[1], 1.25]);
  const head = pr([p[0], p[1], 1.95]), foot = pr([p[0], p[1], 0]);
  // floor probes 1.1 m away in 8 directions, kept only if no other player is within 0.8 m
  const floor = [];
  for (let k = 0; k < 8; k++) {
    const a = (k * Math.PI) / 4, q = [p[0] + 1.1 * Math.cos(a), p[1] + 1.1 * Math.sin(a)];
    if (all.some((o) => o.id !== id && Math.hypot(o.p[0] - q[0], o.p[1] - q[1]) < 0.8)) continue;
    const s = pr([q[0], q[1], 0]);
    if (s.visible && s.x > 0 && s.x < W && s.y > 0 && s.y < H) floor.push([Math.round(s.x), Math.round(s.y)]);
  }
  return {id, team: id[0], torso: [Math.round(torso.x), Math.round(torso.y)], bodyPx: Math.round(Math.abs(foot.y - head.y)), visible: torso.visible && torso.x > 0 && torso.x < W && torso.y > 0 && torso.y < H, floor};
});
console.log(JSON.stringify({t, shot: ck.laid.shot.id, pt: +ck.pt.toFixed(3), players: out}));
