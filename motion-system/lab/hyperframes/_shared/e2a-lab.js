// E2A MDS lab — shared helpers for the HyperFrames scenes (copied into each project's assets/ by
// `python3 tools/mds/mds_bench.py setup`). Mirrors template/src/mds/core/tokens.ts by hand: HyperFrames cannot import
// the TypeScript tokens, so a token change must be repeated here (integration cost measured in RESULTS.md).
(function () {
  // cubic-bezier solver (same algorithm family as Remotion's Easing.bezier / bezier-easing: Newton + bisection)
  function bezier(x1, y1, x2, y2) {
    const A = (a, b) => 1 - 3 * b + 3 * a, B = (a, b) => 3 * b - 6 * a, Cc = (a) => 3 * a;
    const calc = (t, a, b) => ((A(a, b) * t + B(a, b)) * t + Cc(a)) * t;
    const slope = (t, a, b) => 3 * A(a, b) * t * t + 2 * B(a, b) * t + Cc(a);
    function tFor(x) {
      let t = x;
      for (let i = 0; i < 8; i++) {
        const s = slope(t, x1, x2);
        if (Math.abs(s) < 1e-7) break;
        const cx = calc(t, x1, x2) - x;
        if (Math.abs(cx) < 1e-7) return t;
        t -= cx / s;
      }
      let lo = 0, hi = 1; t = x;
      for (let i = 0; i < 40; i++) {
        const cx = calc(t, x1, x2);
        if (Math.abs(cx - x) < 1e-7) break;
        if (cx < x) lo = t; else hi = t;
        t = (lo + hi) / 2;
      }
      return t;
    }
    return (x) => (x <= 0 ? 0 : x >= 1 ? 1 : calc(tFor(x), y1, y2));
  }
  window.E2A = {
    C: {navy: '#0B1C3D', gold: '#C9A24D', goldDeep: '#A9842F', white: '#FFFFFF', mist: 'rgba(255,255,255,0.72)',
      haze: 'rgba(255,255,255,0.42)', hairline: 'rgba(255,255,255,0.16)'},
    EASE: {enter: bezier(0.16, 1, 0.3, 1), exit: bezier(0.5, 0, 0.75, 0), move: bezier(0.65, 0, 0.35, 1)},
    T: (fr) => fr / 30,
  };
})();
