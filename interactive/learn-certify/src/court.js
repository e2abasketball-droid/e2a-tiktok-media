// Minimal canvas court + clip player for animation / error-spot questions (geometry as tools/learn_assess/lib.frame_svg).
(function (root) {
  'use strict';
  const NAVY = '#0B1C3D', GOLD = '#C9A24D', LINE = '#8FA3C7';
  function draw(cv, f, full) {
    const S = 26, PAD = 10, y1 = full ? 28 : 14, W = 15 * S + 2 * PAD, H = y1 * S + 2 * PAD;
    if (cv.width !== W * 2) { cv.width = W * 2; cv.height = H * 2; }
    const g = cv.getContext('2d'); g.setTransform(2, 0, 0, 2, 0, 0);
    const P = (x, y) => [PAD + (x + 7.5) * S, PAD + (y1 - y) * S];
    g.fillStyle = '#07142d'; g.fillRect(0, 0, W, H);
    g.fillStyle = NAVY; g.strokeStyle = LINE; g.lineWidth = 2;
    let [x0, y0] = P(-7.5, y1); g.fillRect(x0, y0, 15 * S, y1 * S); g.strokeRect(x0, y0, 15 * S, y1 * S);
    const ends = full ? [[0, 1], [28, -1]] : [[0, 1]];
    for (const [b, sg] of ends) {
      const f2 = (d) => b + sg * d;
      const [lx, ly] = P(-2.45, Math.max(f2(0), f2(5.8))); g.fillStyle = '#13284f'; g.fillRect(lx, ly, 4.9 * S, 5.8 * S); g.strokeRect(lx, ly, 4.9 * S, 5.8 * S);
      const [rx, ry] = P(0, f2(1.575));
      g.beginPath(); g.arc(rx, ry, 6.75 * S, sg > 0 ? Math.PI + 0.19 : 0.19, sg > 0 ? -0.19 : Math.PI - 0.19); g.stroke();
      g.strokeStyle = GOLD; g.beginPath(); g.arc(rx, ry, 0.23 * S, 0, 7); g.stroke(); g.strokeStyle = LINE;
    }
    if (full) { const [a, c] = P(-7.5, 14); g.beginPath(); g.moveTo(a, c); g.lineTo(a + 15 * S, c); g.stroke(); }
    for (const [id, xy] of Object.entries(f.P)) {
      const [x, y] = P(xy[0], xy[1]); const off = id[0] === 'O';
      g.beginPath(); g.arc(x, y, 10, 0, 7); g.fillStyle = off ? '#fff' : NAVY; g.fill(); g.lineWidth = 2; g.strokeStyle = off ? GOLD : '#F08080'; g.stroke();
      g.fillStyle = off ? NAVY : '#F7B0B0'; g.font = '700 10px Inter, Arial'; g.textAlign = 'center'; g.fillText(off ? id.slice(1) : id, x, y + 4);
    }
    const [bx, by] = P(f.B[0], f.B[1]); g.beginPath(); g.arc(bx + 11, by - 11, 4.5, 0, 7); g.fillStyle = '#E8842A'; g.fill();
    g.strokeStyle = LINE;
  }
  function play(cv, clip, opts) {
    const full = clip.some((f) => Object.values(f.P).some((p) => p[1] > 14.3));
    if (opts && opts.instant) { draw(cv, clip[clip.length - 1], full); return () => {}; }
    let i = 0, stop = false;
    const step = () => { if (stop) return; draw(cv, clip[i], full); i += 1; if (i < clip.length) setTimeout(step, 100); else if (opts && opts.done) opts.done(); };
    step();
    return () => { stop = true; };
  }
  root.E2ACourt = {draw, play};
})(window);
