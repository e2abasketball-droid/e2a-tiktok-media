// V3 gaze chorus judge. Run: cd template && node_modules/.bin/esbuild ../tools/gev2/athletes/gaze_judge.ts --bundle --platform=node --format=cjs --outfile=/tmp/gaze.cjs && node /tmp/gaze.cjs <anim.json>...
import fs from 'node:fs';
import {parseAnim, ballAt} from '../../../template/src/gev2/anim';
import {faceAt} from '../../../template/src/gev2/face';
for (const f of process.argv.slice(2)) {
  const a = parseAnim(JSON.parse(fs.readFileSync(f, 'utf8'))), ids = Object.keys(a.players);
  let big = 0, mean = 0, ball = 0, sw = 0, n = 0, blinkSum = 0, both = 0; let prev: (number[] | null)[] = [];
  for (let fr = 0; fr < a.n; fr += 3) {
    const t = fr / a.fps, b = ballAt(a, t), T = ids.map((id) => faceAt(a, id, t));
    const P = T.map((x) => x.to);
    let g = 0; for (const p of P) { if (!p) continue; let c = 0; for (const q of P) if (q && Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) < 0.6) c++; g = Math.max(g, c); }
    const onBall = P.filter((p) => p && Math.hypot(p[0] - b[0], p[1] - b[1], p[2] - b[2]) < 0.6).length;
    big += g >= 8 ? 1 : 0; mean += g / ids.length; ball += onBall >= 8 ? 1 : 0;
    const moved = P.filter((p, i) => p && prev[i] && Math.hypot(p[0] - prev[i]![0], p[1] - prev[i]![1], p[2] - prev[i]![2]) > 1.0).length; sw += moved >= 5 ? 1 : 0;
    blinkSum += T.filter((x) => x.blink > 0.5).length; both += T.filter((x) => x.blink > 0.5).length >= 3 ? 1 : 0;
    prev = P.map((p) => (p ? [...p] : null)); n++;
  }
  console.log(`${a.play}: >=8 on one point ${(100 * big / n).toFixed(1)}%  >=8 on the ball ${(100 * ball / n).toFixed(1)}%  mean largest group ${(100 * mean / n).toFixed(0)}%  frames where >=5 switch at once ${(100 * sw / n).toFixed(1)}%  blinks/player/min ${(blinkSum / ids.length / (n * 3 / a.fps) * 60 * 3 / (0.11 * a.fps)).toFixed(1)}  frames with >=3 shut ${(100 * both / n).toFixed(1)}%`);
}
