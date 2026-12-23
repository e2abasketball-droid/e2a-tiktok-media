// E2A learnlab: shared half-court renderer (canvas 2D). Owner metres: x -7.5..7.5, y 0 at the endline, basket (0, 1.575).
// Basket UP (Visual System V2), mobile first. Used by the Playbook player (7.3) and the certificate quiz (7.2).
(function (root) {
  'use strict';
  const C = {navy: '#0B1C3D', gold: '#C9A24D', deep: '#A9842F', white: '#FFFFFF', red: '#D2463C', floor: '#13284F',
    line: 'rgba(255,255,255,0.75)', ball: '#E8833A'};
  const COURT = {w: 15, h: 14, rimY: 1.575, threeR: 6.75, cornerX: 6.6, cornerY: 2.99, keyHalf: 2.45, ftY: 5.8, ftR: 1.8};

  function view(canvas, pad) {
    pad = pad == null ? 0.5 : pad;
    const W = canvas.width, H = canvas.height;
    const s = Math.min(W / (COURT.w + 2 * pad), H / (COURT.h + 2 * pad));
    const ox = (W - COURT.w * s) / 2, oy = (H - COURT.h * s) / 2;
    // play-author convention: x < 0 is the offence's RIGHT (roles say "Right corner" at x = -6.6); basket up -> mirror x
    return {s, X: (x) => ox + (7.5 - x) * s, Y: (y) => oy + y * s, W, H};
  }

  function drawCourt(ctx, v) {
    ctx.fillStyle = C.navy; ctx.fillRect(0, 0, v.W, v.H);
    ctx.fillStyle = C.floor; ctx.fillRect(v.X(7.5), v.Y(0), 15 * v.s, 14 * v.s);   // court is symmetric: draw from the screen-left edge (x = +7.5 after the mirror)
    ctx.strokeStyle = C.line; ctx.lineWidth = Math.max(1, v.s * 0.05);
    ctx.strokeRect(v.X(7.5), v.Y(0), 15 * v.s, 14 * v.s);
    ctx.strokeRect(v.X(COURT.keyHalf), v.Y(0), 2 * COURT.keyHalf * v.s, COURT.ftY * v.s);
    ctx.beginPath(); ctx.arc(v.X(0), v.Y(COURT.ftY), COURT.ftR * v.s, 0, Math.PI); ctx.stroke();
    // three-point line: corners + arc
    const a = Math.acos(COURT.cornerX / COURT.threeR);
    ctx.beginPath();
    ctx.moveTo(v.X(COURT.cornerX), v.Y(0)); ctx.lineTo(v.X(COURT.cornerX), v.Y(COURT.rimY + Math.sin(a) * COURT.threeR));
    ctx.arc(v.X(0), v.Y(COURT.rimY), COURT.threeR * v.s, Math.PI - a, a, true);
    ctx.lineTo(v.X(-COURT.cornerX), v.Y(0)); ctx.stroke();
    // centre circle (half) at the half-court line
    ctx.beginPath(); ctx.arc(v.X(0), v.Y(14), 1.8 * v.s, Math.PI, 2 * Math.PI); ctx.stroke();
    // backboard + rim
    ctx.strokeStyle = C.white; ctx.lineWidth = Math.max(2, v.s * 0.08);
    ctx.beginPath(); ctx.moveTo(v.X(-0.9), v.Y(1.2)); ctx.lineTo(v.X(0.9), v.Y(1.2)); ctx.stroke();
    ctx.strokeStyle = C.ball; ctx.lineWidth = Math.max(1.5, v.s * 0.05);
    ctx.beginPath(); ctx.arc(v.X(0), v.Y(COURT.rimY), 0.23 * v.s, 0, 2 * Math.PI); ctx.stroke();
  }

  function arrow(ctx, v, a, b, color, dash, width) {
    const x1 = v.X(a[0]), y1 = v.Y(a[1]), x2 = v.X(b[0]), y2 = v.Y(b[1]);
    ctx.save(); ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width || Math.max(2, v.s * 0.08);
    if (dash) ctx.setLineDash(dash);
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); ctx.setLineDash([]);
    const ang = Math.atan2(y2 - y1, x2 - x1), L = v.s * 0.45;
    ctx.beginPath(); ctx.moveTo(x2, y2);
    ctx.lineTo(x2 - L * Math.cos(ang - 0.4), y2 - L * Math.sin(ang - 0.4));
    ctx.lineTo(x2 - L * Math.cos(ang + 0.4), y2 - L * Math.sin(ang + 0.4)); ctx.closePath(); ctx.fill();
    ctx.restore();
  }

  function path(ctx, v, pts, color, dash) {
    if (pts.length < 2) return;
    ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = Math.max(1.5, v.s * 0.06); if (dash) ctx.setLineDash(dash);
    ctx.beginPath(); ctx.moveTo(v.X(pts[0][0]), v.Y(pts[0][1]));
    for (const p of pts.slice(1)) ctx.lineTo(v.X(p[0]), v.Y(p[1]));
    ctx.stroke(); ctx.restore();
  }

  function screenBar(ctx, v, p, heading) {
    // T bar across the screener's body, perpendicular to his heading
    const h = heading == null ? 0 : heading, L = 0.55;
    const dx = -Math.sin(h) * L, dy = Math.cos(h) * L;
    ctx.save(); ctx.strokeStyle = C.gold; ctx.lineWidth = Math.max(3, v.s * 0.12); ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(v.X(p[0] - dx), v.Y(p[1] - dy)); ctx.lineTo(v.X(p[0] + dx), v.Y(p[1] + dy)); ctx.stroke();
    ctx.restore();
  }

  function player(ctx, v, id, p, opts) {
    opts = opts || {};
    const off = id[0] === 'O', r = 0.42 * v.s, x = v.X(p[0]), y = v.Y(p[1]);
    if (opts.halo) {
      ctx.save(); ctx.strokeStyle = opts.haloColor || C.gold; ctx.lineWidth = Math.max(2, v.s * 0.09);
      ctx.beginPath(); ctx.arc(x, y, r * 1.55, 0, 2 * Math.PI); ctx.stroke(); ctx.restore();
    }
    ctx.save(); ctx.globalAlpha = opts.dim ? 0.35 : 1;
    ctx.fillStyle = off ? C.gold : C.white; ctx.strokeStyle = off ? C.navy : C.gold; ctx.lineWidth = Math.max(1.5, v.s * 0.06);
    ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
    ctx.fillStyle = C.navy; ctx.font = `700 ${Math.round(r * 0.95)}px Inter, system-ui, sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(id, x, y + 1);
    ctx.restore();
  }

  function ball(ctx, v, b) {
    const r = Math.max(4, 0.2 * v.s * (1 + Math.min(1, (b[2] || 0) / 6)));
    ctx.save(); ctx.fillStyle = C.ball; ctx.strokeStyle = C.navy; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(v.X(b[0]), v.Y(b[1]) - (b[2] > 1.2 ? (b[2] - 1.2) * v.s * 0.15 : 0), r, 0, 2 * Math.PI);
    ctx.fill(); ctx.stroke(); ctx.restore();
  }

  root.E2ACourt = {C, COURT, view, drawCourt, arrow, path, screenBar, player, ball};
})(typeof window !== 'undefined' ? window : globalThis);
