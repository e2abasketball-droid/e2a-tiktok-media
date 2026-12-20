/* E2A Interactive Court MVP (V004 WS08) — offline, no dependencies.
 * Half court in engine metres (rim (0, 1.575), baseline y = 0, sidelines x = ±7.5), basket at the TOP of the board.
 * Model: a play has branches; a branch is a list of STEPS (keyframes). Step k holds every player's spot and the
 * actions of the transition k -> k+1 (moves with via points, one pass, or a shot at the last step).
 * Export = e2a.playbook/v1 (tools/playbook/schema.py) -> tools/playbook/compiler.py -> engine validator.
 */
(() => {
  'use strict';
  // Lab (E2A Innovation Lab, Project 09): the export id prefix is set by the build (lab-board-); the Learn original used 'court-'.
  const ID_PREFIX = window.E2A_ID_PREFIX || 'court-';
  const RIM = [0, 1.575], CORNER_X = 6.6, THREE_R = 6.75, JOIN_Y = 1.575 + Math.sqrt(THREE_R ** 2 - CORNER_X ** 2);
  const IDS_O = ['O1', 'O2', 'O3', 'O4', 'O5'], IDS_X = ['X1', 'X2', 'X3', 'X4', 'X5'], IDS = [...IDS_O, ...IDS_X];
  const MAX_AVG = 4.6, MAX_ACC = 14, SCREEN_HOLD = 0.6, GATHER = 0.35, SHOT_FLIGHT = 1.1, LAYUP_FLIGHT = 0.45;
  const STORE = window.E2A_STORE_KEY || 'e2a-court-v1';
  const $ = (s) => document.querySelector(s);
  const NS = 'http://www.w3.org/2000/svg';
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const d2 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const isThree = (p) => (p[1] <= JOIN_Y ? Math.abs(p[0]) >= CORNER_X : d2(p, RIM) >= THREE_R);
  const team = (id) => id[0];

  // ------------------------------------------------------------------ model
  const towardRim = (p, m) => { const L = d2(p, RIM) || 1; return [r3(p[0] + (RIM[0] - p[0]) / L * m), r3(p[1] + (RIM[1] - p[1]) / L * m)]; };
  function defaultSpots() {
    const O = {O1: [0, 8.6], O2: [5.2, 6.0], O3: [-5.2, 6.0], O4: [6.8, 1.0], O5: [-6.8, 1.0]};
    const pos = {...O};
    IDS_O.forEach((o, i) => { pos[IDS_X[i]] = towardRim(O[o], 1.2); });
    return pos;
  }
  const newStep = (pos, dur = 1.5) => ({dur, pos: clone(pos), moves: {}, pass: null, shot: false});
  function newDoc() {
    const s0 = newStep(defaultSpots());
    s0.holder = 'O1';
    return {name: 'My play', cur: 'A', cmp: null, branches: [{id: 'A', cue: '', answer: '', fork: null, steps: [s0]}]};
  }
  let doc = newDoc();
  let stepIdx = 0, t = 0, playing = false, speed = 1, tool = 'move', compare = false;
  const undo = [], redo = [];

  const B = () => doc.branches.find((b) => b.id === doc.cur);
  const holders = (br) => { const h = []; let cur = br.steps[0].holder || 'O1'; br.steps.forEach((s, k) => { h[k] = cur; if (s.pass) cur = s.pass.to; }); return h; };
  const times = (br) => { const ts = [0]; for (let k = 1; k < br.steps.length; k++) ts.push(ts[k - 1] + br.steps[k - 1].dur); return ts; };
  const lastStep = (br) => { const i = br.steps.findIndex((s) => s.shot); return i >= 0 ? i : br.steps.length - 1; };
  const total = (br) => { const ts = times(br), n = lastStep(br); return ts[n] + (br.steps[n].shot ? GATHER + SHOT_FLIGHT + 0.6 : 0.8); };
  const moveOf = (br, k, id) => {
    const s = br.steps[k], nx = br.steps[k + 1];
    if (!nx) return null;
    const m = s.moves[id];
    if (!m && d2(s.pos[id], nx.pos[id]) < 1e-6) return null;
    return {type: m ? m.type : (team(id) === 'X' ? 'defend' : 'cut'), via: m ? m.via || [] : [], from: s.pos[id], to: nx.pos[id]};
  };
  const pathLen = (pts) => pts.slice(1).reduce((a, p, i) => a + d2(pts[i], p), 0);
  const passFlight = (dist) => {
    if (dist <= 1.0) return {f: 0.25, style: 'handoff'};
    let f = Math.min(1.2, Math.max(0.2, dist / 9));
    if (dist / f < 6) f = dist / 6;
    return {f, style: 'chest'};
  };

  function commit() { undo.push(JSON.stringify(doc)); if (undo.length > 200) undo.shift(); redo.length = 0; }
  function save() { try { localStorage.setItem(STORE, JSON.stringify(doc)); } catch (e) { /* private mode */ } }

  // ------------------------------------------------------------------ geometry at time t
  const ease = (u) => u * u * (3 - 2 * u);
  function along(pts, s) {
    const L = pathLen(pts);
    if (L < 1e-9) return pts[pts.length - 1];
    let want = s * L;
    for (let i = 1; i < pts.length; i++) {
      const seg = d2(pts[i - 1], pts[i]);
      if (want <= seg || i === pts.length - 1) { const u = seg ? Math.min(1, want / seg) : 1; return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u]; }
      want -= seg;
    }
    return pts[pts.length - 1];
  }
  function frameAt(br, tt) {
    const ts = times(br), n = lastStep(br), H = holders(br);
    let k = 0;
    while (k < n && tt >= ts[k + 1] - 1e-9) k++;
    const pos = {};
    for (const id of IDS) {
      if (k >= n) { pos[id] = br.steps[n].pos[id]; continue; }
      const m = moveOf(br, k, id);
      if (!m) { pos[id] = br.steps[k].pos[id]; continue; }
      let u = (tt - ts[k]) / br.steps[k].dur;
      const prevScreen = k > 0 && br.steps[k - 1].moves[id] && br.steps[k - 1].moves[id].type === 'screen';
      if (prevScreen) u = (tt - ts[k] - SCREEN_HOLD) / (br.steps[k].dur - SCREEN_HOLD);
      pos[id] = along([m.from, ...m.via, m.to], ease(Math.max(0, Math.min(1, u))));
    }
    let ball = {holder: H[Math.min(k, n)], at: null};
    if (k < n && br.steps[k].pass) {
      const p = br.steps[k].pass, {f} = passFlight(d2(br.steps[k].pos[p.from], br.steps[k + 1].pos[p.to]));
      const t0 = ts[k + 1] - f;
      if (tt >= t0) { const a = pathPos(br, k, p.from, t0), b = br.steps[k + 1].pos[p.to], u = Math.min(1, (tt - t0) / f); ball = {holder: null, at: [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], h: Math.sin(Math.PI * u)}; }
    }
    if (k >= n && br.steps[n].shot) {
      const t0 = ts[n] + GATHER, a = br.steps[n].pos[H[n]], L = d2(a, RIM), fl = L <= 1.5 ? LAYUP_FLIGHT : SHOT_FLIGHT;
      if (tt >= t0) { const u = Math.min(1, (tt - t0) / fl); ball = {holder: null, at: [a[0] + (RIM[0] - a[0]) * u, a[1] + (RIM[1] - a[1]) * u], h: Math.sin(Math.PI * u) * 1.6}; }
    }
    return {k, pos, ball};
  }
  const pathPos = (br, k, id, tt) => frameAtNoBall(br, tt, k)[id];
  function frameAtNoBall(br, tt, k) {
    const ts = times(br), out = {};
    for (const id of IDS) {
      const m = moveOf(br, k, id);
      if (!m) { out[id] = br.steps[k].pos[id]; continue; }
      out[id] = along([m.from, ...m.via, m.to], ease(Math.max(0, Math.min(1, (tt - ts[k]) / br.steps[k].dur))));
    }
    return out;
  }

  // ------------------------------------------------------------------ spacing analysis
  function spacing(pos, holder) {
    const rows = IDS_O.map((o) => {
      let best = 99, who = '';
      for (const x of IDS_X) { const d = d2(pos[o], pos[x]); if (d < best) [best, who] = [d, x]; }
      return {o, x: who, d: best};
    });
    const warn = [];
    const nn = IDS_O.map((o) => Math.min(...IDS_O.filter((q) => q !== o).map((q) => d2(pos[o], pos[q]))));
    for (let i = 0; i < IDS_O.length; i++) for (let j = i + 1; j < IDS_O.length; j++) {
      const d = d2(pos[IDS_O[i]], pos[IDS_O[j]]);
      if (d < 2.0) warn.push(`Too close: ${IDS_O[i]}–${IDS_O[j]} ${d.toFixed(1)} m (keep ≥ 2 m unless screening)`);
    }
    for (let i = 0; i < IDS.length; i++) for (let j = i + 1; j < IDS.length; j++) {
      const d = d2(pos[IDS[i]], pos[IDS[j]]);
      if (d < 0.6) warn.push(`Bodies overlap: ${IDS[i]}–${IDS[j]} ${d.toFixed(2)} m (engine needs ≥ 0.5 m)`);
    }
    const paint = IDS_O.filter((o) => Math.abs(pos[o][0]) <= 2.45 && pos[o][1] <= 5.8).length;
    if (paint >= 3) warn.push(`${paint} attackers in the paint: crowded`);
    let score = 100 * nn.reduce((a, d) => a + Math.min(d, 4.6) / 4.6, 0) / nn.length;
    score -= 10 * warn.filter((w) => w.startsWith('Too close')).length + (paint >= 3 ? 8 : 0);
    const out = IDS_O.filter((o) => Math.abs(pos[o][0]) > 7.5 || pos[o][1] < 0 || pos[o][1] > 14);
    out.forEach((o) => warn.push(`${o} is out of bounds`));
    return {rows, warn, score: Math.max(0, Math.min(100, Math.round(score))), holder};
  }

  // ------------------------------------------------------------------ export e2a.playbook/v1
  function exportBranch(br) {
    const n = lastStep(br), H = holders(br), steps = br.steps.slice(0, n + 1);
    const notes = [];
    // effective durations: stretch a step so every move stays believable (peak ≈ 1.5 × average speed, accel cap)
    const dur = steps.map((s, k) => {
      if (k === n) return s.dur;
      let need = 0.5;
      for (const id of IDS) {
        const m = moveOf(br, k, id);
        if (!m) continue;
        const L = pathLen([m.from, ...m.via, m.to]);
        const extra = k > 0 && br.steps[k - 1].moves[id] && br.steps[k - 1].moves[id].type === 'screen' ? SCREEN_HOLD : 0;
        need = Math.max(need, L / MAX_AVG + extra, Math.sqrt(6 * L / MAX_ACC) + extra);
      }
      if (need > s.dur + 1e-9) notes.push(`step ${k + 1}: ${s.dur.toFixed(2)} s → ${need.toFixed(2)} s (speed limit)`);
      return Math.max(s.dur, need);
    });
    const ts = [0];
    for (let k = 1; k <= n; k++) ts.push(r3(ts[k - 1] + dur[k - 1]));
    const shot = steps[n].shot;
    const shooter = H[n];
    const layup = shot && d2(steps[n].pos[shooter], RIM) <= 1.5;
    const t0Shot = r3(ts[n] + GATHER), t1Shot = r3(t0Shot + (layup ? LAYUP_FLIGHT : SHOT_FLIGHT));
    const T = r3(shot ? t1Shot + 0.8 : ts[n] + 1.0);
    const start = {}, movements = {}, screens = [];
    for (const id of IDS) start[id] = [r3(steps[0].pos[id][0]), r3(steps[0].pos[id][1])];
    for (let k = 0; k < n; k++) {
      for (const id of IDS) {
        const m = moveOf(br, k, id);
        if (!m) continue;
        const delay = k > 0 && steps[k - 1].moves[id] && steps[k - 1].moves[id].type === 'screen' ? SCREEN_HOLD : 0;
        const kind = {cut: 'cut', dribble: 'dribble', screen: 'screen_set', defend: 'defend'}[m.type] || 'move';
        (movements[id] = movements[id] || []).push({kind, t0: r3(ts[k] + delay), via: m.via.map((p) => [r3(p[0]), r3(p[1])]),
          to: [r3(m.to[0]), r3(m.to[1])], dur: r3(dur[k] - delay)});
        if (m.type === 'screen') {
          const spot = m.to, own = 'X' + id[1];
          const tgt = IDS_X.filter((x) => x !== own).sort((a, b) => d2(steps[k + 1].pos[a], spot) - d2(steps[k + 1].pos[b], spot))[0];
          const user = IDS_O.filter((o) => o !== id).sort((a, b) => d2(steps[k + 1].pos[a], spot) - d2(steps[k + 1].pos[b], spot))[0];
          const from = ts[k + 1], to = Math.min(T, from + SCREEN_HOLD);
          const tp = steps[k + 1].pos[tgt];
          screens.push({screener: id, target: tgt, user, from: r3(from), to: r3(to), angle_deg: r3(Math.atan2(tp[1] - spot[1], tp[0] - spot[0]) * 180 / Math.PI), kind: 'other'});
        }
      }
    }
    // ball
    const ball = [];
    const push = (e) => {
      const last = ball[ball.length - 1];
      if (e.type === 'hold' || e.type === 'dribble') {
        if (e.to - e.from < 1e-6) return;
        if (last && last.type === e.type && last.player === e.player && Math.abs(last.to - e.from) < 1e-6) { last.to = e.to; return; }
      }
      ball.push(e);
    };
    for (let k = 0; k < n; k++) {
      const h = H[k], mv = !!moveOf(br, k, h), p = steps[k].pass;
      const ty = mv ? 'dribble' : 'hold';
      if (p) {
        const {f, style} = passFlight(d2(steps[k].pos[p.from], steps[k + 1].pos[p.to]));
        const tp0 = r3(ts[k + 1] - f);
        push({type: ty, player: h, from: ts[k], to: tp0});
        push(style === 'handoff' ? {type: 'handoff', from: p.from, to: p.to, t0: tp0, t1: ts[k + 1]} : {type: 'pass', from: p.from, to: p.to, t0: tp0, t1: ts[k + 1], style});
      } else push({type: ty, player: h, from: ts[k], to: ts[k + 1]});
    }
    if (shot) {
      push({type: 'hold', player: shooter, from: ts[n], to: t0Shot});
      ball.push(layup ? {type: 'layup', player: shooter, t0: t0Shot, t1: t1Shot, make: true}
        : {type: 'shot', player: shooter, t0: t0Shot, t1: t1Shot, make: true, ...(isThree(steps[n].pos[shooter]) ? {} : {three: false})});
    } else push({type: 'hold', player: H[n], from: ts[n], to: T});
    const marks = {start: 0};
    ts.forEach((v, k) => { if (k) marks[`step${k + 1}`] = v; });
    if (shot) { marks.release = t0Shot; marks.finish = t1Shot; }
    marks.end = T;
    const phases = ts.map((v, k) => ({id: `s${k + 1}`, name: `Step ${k + 1}`, from: v, to: k < n ? ts[k + 1] : T})).filter((p) => p.to - p.from > 1e-6);
    const guards = {}, roles = {}, cues = {};
    IDS_X.forEach((x, i) => { guards[x] = IDS_O[i]; roles[x] = `On ${IDS_O[i]}`; cues[x] = [{type: 'stance', from: 0, to: T, face: IDS_O[i]}]; });
    IDS_O.forEach((o) => { roles[o] = o === H[0] ? 'Ball handler' : 'Attacker'; });
    const annotations = [];
    screens.forEach((s) => annotations.push({type: 'screen', player: s.screener, n: 1, flat: true, from: r3(Math.max(0, s.from - 0.3)), to: r3(Math.min(T, s.to + 0.3))}));
    ball.filter((e) => e.type === 'pass').forEach((e) => annotations.push({type: 'passDash', src: e.from, dst: e.to, t0: e.t0, t1: e.t1, hold: 0.5, color: '#FFFFFF', from: r3(Math.max(0, e.t0 - 0.5)), to: r3(Math.min(T, e.t1 + 0.6))}));
    const out = {id: br.id, label: br.cue ? `${br.cue} → ${br.answer || '?'}` : `Branch ${br.id}`, duration: T, roles, guards, start,
      movements, ball, screens, cues, phases, marks, claims: [], camera: [{t: 0, preset: 'overview'}], annotations,
      notes: ['Drawn in the E2A Interactive Court (interactive/court). No narration claims: REVIEW_REQUIRED (coach).'],
      engine: {source: 'E2A Interactive Court export', squareUp: true}};
    if (br.cue || br.answer) out.read = {by: 'defense', cue: br.cue || '', answer: br.answer || ''};
    if (br.fork) out.diverges_at_measured = r3(times(doc.branches.find((b) => b.id === br.fork.from) || br)[br.fork.step] || 0);
    return {branch: out, notes};
  }
  function slug(s) { return (s || 'play').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'play'; }
  function exportDoc() {
    const id = ID_PREFIX + slug(doc.name);
    const branches = [], notes = [];
    for (const br of doc.branches) {
      const e = exportBranch(br);
      e.branch.play_id = `${id}-${br.id.toLowerCase()}`.replace(/[^a-z0-9-]/g, '-');
      branches.push(e.branch);
      e.notes.forEach((x) => notes.push(`${br.id} ${x}`));
    }
    const pb = {schema: 'e2a.playbook/v1', id, name: doc.name || 'My play', status: 'REVIEW_REQUIRED (coach)',
      review_notes: ['Drawn in the E2A Interactive Court; validate with tools/playbook/validate.py before any use.'],
      source: {kind: 'interactive-court', version: 1},
      court: {type: 'half', units: 'm', frame: 'engine', coach_x_sign: 1}, format: '5v5', defense: 'man',
      players: IDS.map((p) => ({id: p, team: team(p)})), default_branch: doc.branches[0].id, branches,
      meta: {court: {version: 1, doc: clone(doc)}}};
    return {pb, notes};
  }

  // ------------------------------------------------------------------ import e2a.playbook/v1
  const invSmooth = (y) => 0.5 - Math.sin(Math.asin(1 - 2 * Math.min(1, Math.max(0, y))) / 3);
  function buildTrack(start, legs, duration) {   // tools/playbook/compiler.py build_track (explicit points / holds / legs)
    const wp = [[0, start[0], start[1]]];
    let tt = 0, pos = [...start];
    for (const m of legs || []) {
      if (m.kind === 'hold') { tt = m.t1; wp.push([tt, pos[0], pos[1]]); continue; }
      if (m.points) { const t0 = m.t0 ?? tt; if (t0 > tt + 1e-9) wp.push([t0, pos[0], pos[1]]); m.points.forEach((p) => wp.push([...p])); tt = m.points[m.points.length - 1][0]; pos = [m.points[m.points.length - 1][1], m.points[m.points.length - 1][2]]; continue; }
      const st = typeof m.t0 === 'string' ? tt + Number(m.t0) : (m.t0 ?? tt);
      if (st > tt) wp.push([st, pos[0], pos[1]]);
      const pts = [...(m.via || []), ...(m.to ? [m.to] : [])];
      const seg = [pos, ...pts], lens = seg.slice(1).map((q, i) => d2(q, seg[i])), L = lens.reduce((a, b) => a + b, 0);
      const du = m.dur ?? Math.max(L * 1.5 / (m.speed ?? 4), Math.sqrt(6 * L / 14));
      let acc = 0;
      pts.forEach((q, i) => { acc += lens[i]; wp.push([st + du * (m.linear ? acc / L : invSmooth(acc / L)), q[0], q[1]]); });
      tt = st + du; pos = pts[pts.length - 1];
    }
    if (tt < duration) wp.push([duration, pos[0], pos[1]]);
    return wp;
  }
  const lin = (wp, tt) => {
    if (tt <= wp[0][0]) return [wp[0][1], wp[0][2]];
    for (let i = 1; i < wp.length; i++) if (wp[i][0] >= tt) { const a = wp[i - 1], b = wp[i], u = (tt - a[0]) / Math.max(1e-9, b[0] - a[0]); return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]; }
    const l = wp[wp.length - 1]; return [l[1], l[2]];
  };
  function importPlaybook(pb) {
    if (!pb || pb.schema !== 'e2a.playbook/v1') throw new Error('not an e2a.playbook/v1 file');
    if (pb.meta && pb.meta.court && pb.meta.court.doc) return clone(pb.meta.court.doc);   // court export: exact
    const ids = pb.players.map((p) => p.id);
    if (IDS.some((i) => !ids.includes(i))) throw new Error('the court edits 5 v 5 plays (O1-O5, X1-X5)');
    const branches = [];
    for (const b of pb.branches) {
      if (b.inherits) throw new Error(`branch ${b.id} inherits ${b.inherits}: flatten it first (tools/playbook)`);
      const D = b.duration, tr = {};
      for (const id of IDS) tr[id] = buildTrack(b.start[id], (b.movements || {})[id], D);
      const ev = (b.ball || []).map((e) => ({...e, a: e.from !== undefined && typeof e.from === 'number' ? e.from : e.t0, z: typeof e.to === 'number' ? e.to : e.t1}));
      let cand = [0];
      for (const id of IDS) for (let i = 1; i < tr[id].length; i++) { const a = tr[id][i - 1], c = tr[id][i]; const nx = tr[id][i + 1]; if (d2([a[1], a[2]], [c[1], c[2]]) > 1e-6 && (!nx || d2([c[1], c[2]], [nx[1], nx[2]]) < 1e-6)) cand.push(c[0]); }
      ev.filter((e) => e.type === 'pass' || e.type === 'handoff').forEach((e) => cand.push(e.t1));
      const sh = ev.find((e) => e.type === 'shot' || e.type === 'layup');
      if (sh) cand = cand.filter((x) => x <= sh.t0 + 1e-6).concat([Math.max(0, sh.t0 - GATHER)]);
      cand.sort((x, y) => x - y);
      const st = [];
      for (const c of cand) if (!st.length || c - st[st.length - 1] >= 0.6) st.push(c);
      while (st.length > 12) st.splice(1 + Math.floor((st.length - 2) / 2), 1);
      const holderAt = (tt) => { const e = ev.find((x) => (x.type === 'hold' || x.type === 'dribble') && x.a - 1e-6 <= tt && tt <= x.z + 1e-6); return e ? e.player : null; };
      const steps = st.map((tt, k) => ({dur: k + 1 < st.length ? Math.max(0.5, Math.round((st[k + 1] - tt) * 100) / 100) : 1.5,
        pos: Object.fromEntries(IDS.map((id) => [id, lin(tr[id], tt).map(r3)])), moves: {}, pass: null, shot: false}));
      steps[0].holder = holderAt(0.01) || 'O1';
      for (let k = 0; k + 1 < st.length; k++) {
        const a = st[k], z = st[k + 1];
        const p = ev.find((e) => (e.type === 'pass' || e.type === 'handoff') && e.t1 > a + 1e-6 && e.t1 <= z + 1e-6);
        if (p) steps[k].pass = {from: p.from, to: p.to};
        for (const id of IDS) {
          if (d2(steps[k].pos[id], steps[k + 1].pos[id]) < 0.05) { steps[k + 1].pos[id] = steps[k].pos[id]; continue; }
          const via = tr[id].filter((w) => w[0] > a + 1e-6 && w[0] < z - 1e-6).map((w) => [r3(w[1]), r3(w[2])]);
          const thin = via.length > 3 ? [via[Math.floor(via.length / 4)], via[Math.floor(via.length / 2)], via[Math.floor(3 * via.length / 4)]] : via;
          const scr = (b.screens || []).some((s) => s.screener === id && Math.abs(s.from - z) < 0.7);
          const drib = ev.some((e) => e.type === 'dribble' && e.player === id && e.a < z && e.z > a);
          steps[k].moves[id] = {type: team(id) === 'X' ? 'defend' : scr ? 'screen' : drib ? 'dribble' : 'cut', via: thin};
        }
      }
      if (sh) steps[steps.length - 1].shot = true;
      branches.push({id: b.id, cue: (b.read || {}).cue || '', answer: (b.read || {}).answer || '', fork: null, steps});
    }
    return {name: pb.name, cur: branches[0].id, cmp: null, branches};
  }

  // ------------------------------------------------------------------ rendering
  const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
  function drawCourt(svg) {
    svg.innerHTML = '';
    const g = el('g', {class: 'base'}, svg);
    el('rect', {class: 'floor', x: -7.5, y: 0, width: 15, height: 14}, g);
    el('rect', {class: 'paint', x: -2.45, y: 0, width: 4.9, height: 5.8}, g);
    el('circle', {class: 'ln', cx: 0, cy: 5.8, r: 1.8}, g);
    el('path', {class: 'ln', d: `M -6.6 0 L -6.6 ${JOIN_Y} A 6.75 6.75 0 0 0 6.6 ${JOIN_Y} L 6.6 0`}, g);
    el('path', {class: 'ln', d: 'M -1.25 1.2 L -1.25 1.575 A 1.25 1.25 0 0 0 1.25 1.575 L 1.25 1.2'}, g);
    el('path', {class: 'ln', d: 'M -1.8 14 A 1.8 1.8 0 0 1 1.8 14'}, g);
    el('rect', {class: 'ln', x: -7.5, y: 0, width: 15, height: 14}, g);
    el('line', {class: 'board', x1: -0.9, y1: 1.2, x2: 0.9, y2: 1.2}, g);
    el('circle', {class: 'rim', cx: 0, cy: 1.575, r: 0.23}, g);
    el('g', {class: 'dyn'}, svg);
  }
  const pathD = (pts) => 'M ' + pts.map((p) => `${p[0].toFixed(3)} ${p[1].toFixed(3)}`).join(' L ');
  function zigzag(pts) {
    const out = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], L = d2(a, b); if (L < 1e-6) continue;
      const nseg = Math.max(2, Math.floor(L / 0.35)), nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L;
      for (let j = 1; j < nseg; j++) { const u = j / nseg, s = j % 2 ? 0.13 : -0.13; out.push([a[0] + (b[0] - a[0]) * u + nx * s, a[1] + (b[1] - a[1]) * u + ny * s]); }
      out.push(b);
    }
    return out;
  }
  function arrowHead(g, a, b, cls) {
    const L = d2(a, b) || 1, ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, s = 0.32;
    el('path', {class: 'arr ' + cls, d: `M ${b[0] - ux * s - uy * s * 0.6} ${b[1] - uy * s + ux * s * 0.6} L ${b[0]} ${b[1]} L ${b[0] - ux * s + uy * s * 0.6} ${b[1] - uy * s - ux * s * 0.6}`, style: 'stroke-dasharray:none'}, g);
  }
  function drawArrows(g, br, k) {
    if (k >= br.steps.length - 1 && !br.steps[k].shot) return;
    const s = br.steps[k], H = holders(br);
    for (const id of IDS) {
      const m = moveOf(br, k, id);
      if (!m) continue;
      const pts = [m.from, ...m.via, m.to];
      el('path', {class: `arr a-${m.type}`, d: pathD(m.type === 'dribble' ? zigzag(pts) : pts)}, g);
      const a = pts[pts.length - 2], b = pts[pts.length - 1];
      if (m.type === 'screen') { const L = d2(a, b) || 1, nx = -(b[1] - a[1]) / L * 0.35, ny = (b[0] - a[0]) / L * 0.35; el('line', {class: 'arr a-screen', x1: b[0] - nx, y1: b[1] - ny, x2: b[0] + nx, y2: b[1] + ny, 'stroke-width': 0.14}, g); }
      else arrowHead(g, a, b, `a-${m.type}`);
    }
    if (s.pass && br.steps[k + 1]) { const a = s.pos[s.pass.from], b = br.steps[k + 1].pos[s.pass.to]; el('path', {class: 'arr a-pass', d: pathD([a, b])}, g); arrowHead(g, a, b, 'a-pass'); }
    if (s.shot) { const a = s.pos[H[k]]; el('path', {class: 'arr a-shot', d: pathD([a, RIM])}, g); }
  }
  function render(svg, br, tt, interactive) {
    const dyn = svg.querySelector('.dyn');
    dyn.innerHTML = '';
    const fr = frameAt(br, tt);
    const ts = times(br);
    const atStep = interactive && Math.abs(tt - ts[stepIdx]) < 1e-6;
    if (atStep) drawArrows(dyn, br, stepIdx);
    const sp = spacing(fr.pos, fr.ball.holder);
    for (const r of sp.rows) {
      const a = fr.pos[r.o], b = fr.pos[r.x];
      el('line', {class: 'near' + (r.d >= 1.8 ? ' open' : ''), x1: a[0], y1: a[1], x2: b[0], y2: b[1]}, dyn);
      const tx = el('text', {class: 'nearTxt', x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 - 0.12}, dyn); tx.textContent = r.d.toFixed(1);
    }
    for (let i = 0; i < IDS.length; i++) for (let j = i + 1; j < IDS.length; j++) if (d2(fr.pos[IDS[i]], fr.pos[IDS[j]]) < 0.6) el('circle', {class: 'warnRing', cx: fr.pos[IDS[i]][0], cy: fr.pos[IDS[i]][1], r: 0.62}, dyn);
    for (const id of IDS) {
      const p = fr.pos[id], g = el('g', {class: `pl p${team(id)}`, 'data-id': id, transform: `translate(${p[0].toFixed(3)} ${p[1].toFixed(3)})`}, dyn);
      el('circle', {r: 0.36}, g);
      el('text', {y: 0.01}, g).textContent = team(id) === 'O' ? id[1] : id;
    }
    if (fr.ball.holder) { const p = fr.pos[fr.ball.holder]; el('circle', {class: 'ball', cx: p[0] + 0.3, cy: p[1] - 0.3, r: 0.15}, dyn); }
    else if (fr.ball.at) el('circle', {class: 'ball', cx: fr.ball.at[0], cy: fr.ball.at[1] - (fr.ball.h || 0) * 0.5, r: 0.15 + (fr.ball.h || 0) * 0.05}, dyn);
    if (draft) el('path', {class: 'draft', d: pathD(draft)}, dyn);
    return sp;
  }

  // ------------------------------------------------------------------ UI
  const svg = $('#court'), svgC = $('#courtCmp');
  drawCourt(svg); drawCourt(svgC);
  let draft = null;
  function status(msg) { $('#status').textContent = msg || ''; }
  function refresh() {
    const br = B();
    if (stepIdx >= br.steps.length) stepIdx = br.steps.length - 1;
    const T = total(br);
    t = Math.min(t, T);
    const sp = render(svg, br, t, true);
    $('#labelMain').textContent = br.id;
    if (compare) {
      const other = doc.branches.find((b) => b.id === doc.cmp) || doc.branches.find((b) => b.id !== br.id);
      if (other) { render(svgC, other, Math.min(t, total(other)), false); $('#labelCmp').textContent = other.id; }
    }
    $('#wrapCmp').classList.toggle('hidden', !compare);
    $('#btnCompare').classList.toggle('on', compare);
    $('#btnCompare').disabled = doc.branches.length < 2;
    $('#score').textContent = sp.score;
    $('#spacing').innerHTML = sp.rows.map((r) => `<span>${r.o}</span><span class="bar"><i style="width:${Math.min(100, r.d / 5 * 100).toFixed(0)}%"></i></span><span>${r.x} ${r.d.toFixed(1)} m</span>`).join('');
    $('#warnings').innerHTML = sp.warn.length ? sp.warn.map((w) => `<div>⚠ ${w}</div>`).join('') : '<div class="ok">No spacing warnings.</div>';
    $('#steps').innerHTML = '';
    const ts = times(br);
    br.steps.forEach((s, k) => {
      const b = document.createElement('button');
      b.textContent = `${k + 1}${s.shot ? '●' : ''}`;
      b.title = `Step ${k + 1} at ${ts[k].toFixed(1)} s`;
      b.className = k === stepIdx && Math.abs(t - ts[k]) < 1e-6 ? 'on' : '';
      b.dataset.step = k;
      b.onclick = () => { stepIdx = k; t = ts[k]; playing = false; refresh(); };
      $('#steps').appendChild(b);
    });
    $('#stepDur').value = br.steps[stepIdx].dur;
    $('#scrub').value = Math.round(t / T * 1000);
    $('#clock').textContent = `${t.toFixed(1)} s`;
    $('#btnPlay').textContent = playing ? '❚❚' : '▶';
    $('#btnUndo').disabled = !undo.length; $('#btnRedo').disabled = !redo.length;
    $('#branches').innerHTML = '';
    doc.branches.forEach((b) => {
      const x = document.createElement('button');
      x.textContent = b.id; x.className = b.id === doc.cur ? 'on' : ''; x.dataset.branch = b.id;
      x.onclick = () => { doc.cur = b.id; stepIdx = 0; t = 0; refresh(); };
      $('#branches').appendChild(x);
    });
    $('#readCue').value = br.cue || ''; $('#readAnswer').value = br.answer || '';
    $('#playName').value = doc.name;
    document.querySelectorAll('.tools button').forEach((b) => b.classList.toggle('on', b.dataset.tool === tool));
    save();
  }

  // pointer → court metres
  function toCourt(ev, s = svg) { const pt = s.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY; const q = pt.matrixTransform(s.getScreenCTM().inverse()); return [q.x, q.y]; }
  function toScreen(x, y, s = svg) { const pt = s.createSVGPoint(); pt.x = x; pt.y = y; const q = pt.matrixTransform(s.getScreenCTM()); return [q.x, q.y]; }
  const clampCourt = (p) => [r3(Math.max(-7.3, Math.min(7.3, p[0]))), r3(Math.max(0.2, Math.min(13.8, p[1])))];
  function pick(p, filter = () => true) {
    const pos = B().steps[stepIdx].pos;
    let best = null, bd = 0.6;
    for (const id of IDS) if (filter(id)) { const d = d2(p, pos[id]); if (d < bd) [best, bd] = [id, d]; }
    return best;
  }
  function ensureStepTime() { const ts = times(B()); if (Math.abs(t - ts[stepIdx]) > 1e-6) { t = ts[stepIdx]; playing = false; } }
  function ensureNext() {
    const br = B();
    if (!br.steps[stepIdx + 1]) { const s = br.steps[stepIdx]; br.steps.push(newStep(s.pos, s.dur)); }
    return br.steps[stepIdx + 1];
  }
  const simplify = (pts) => {
    const out = [pts[0]];
    for (const p of pts) if (d2(p, out[out.length - 1]) >= 1.0) out.push(p);
    const via = out.slice(1);
    if (via.length <= 3) return via;
    return [via[Math.floor(via.length / 4)], via[Math.floor(via.length / 2)], via[Math.floor(3 * via.length / 4)]];
  };
  let drag = null;
  svg.addEventListener('pointerdown', (ev) => {
    ev.preventDefault();
    ensureStepTime();
    const br = B(), s = br.steps[stepIdx], H = holders(br)[stepIdx], p = toCourt(ev);
    if (br.steps.findIndex((x) => x.shot) >= 0 && stepIdx > lastStep(br)) { status('This step is after the shot.'); return; }
    if (tool === 'move') { const id = pick(p); if (id) { commit(); drag = {kind: 'move', id}; svg.setPointerCapture(ev.pointerId); } return; }
    if (tool === 'ball') { const id = pick(p, (i) => team(i) === 'O'); if (!id) return; if (stepIdx !== 0) { status('Give the ball at step 1; later steps change it with a pass.'); return; } commit(); s.holder = id; refresh(); return; }
    if (tool === 'shoot') { const id = pick(p); if (id !== H) { status('Tap the ball handler to shoot.'); return; } commit(); s.shot = !s.shot; if (s.shot) { br.steps.splice(stepIdx + 1); s.pass = null; } refresh(); status(s.shot ? `${id} shoots at step ${stepIdx + 1} (${isThree(s.pos[id]) ? 'three' : d2(s.pos[id], RIM) <= 1.5 ? 'layup' : 'two'}).` : 'Shot removed.'); return; }
    if (tool === 'erase') { const id = pick(p); if (!id) return; commit(); delete s.moves[id]; if (s.pass && (s.pass.from === id || s.pass.to === id)) s.pass = null; if (br.steps[stepIdx + 1]) br.steps[stepIdx + 1].pos[id] = clone(s.pos[id]); refresh(); return; }
    const filt = {cut: () => true, dribble: (i) => i === H, pass: (i) => i === H, screen: (i) => team(i) === 'O'}[tool];
    const id = pick(p, filt);
    if (!id) { status({dribble: 'Dribble starts from the ball handler.', pass: 'Pass starts from the ball handler.', screen: 'Screens are set by attackers.', cut: 'Start the arrow on a player.'}[tool]); return; }
    if (s.shot) { status('The ball handler shoots at this step: remove the shot first.'); return; }
    drag = {kind: tool, id, pts: [s.pos[id]]};
    draft = [s.pos[id], s.pos[id]];
    svg.setPointerCapture(ev.pointerId);
  });
  svg.addEventListener('pointermove', (ev) => {
    if (!drag) return;
    const p = clampCourt(toCourt(ev)), br = B();
    if (drag.kind === 'move') {
      // the spot holds in the following steps until the player has his own action there
      br.steps[stepIdx].pos[drag.id] = p;
      for (let j = stepIdx + 1; j < br.steps.length && !br.steps[j - 1].moves[drag.id]; j++) br.steps[j].pos[drag.id] = p;
      refresh(); return;
    }
    drag.pts.push(p); draft = [...drag.pts]; refresh();
  });
  const endDrag = (ev) => {
    if (!drag) return;
    const br = B(), s = br.steps[stepIdx];
    const p = ev ? clampCourt(toCourt(ev)) : drag.pts[drag.pts.length - 1];
    const d = drag; drag = null; draft = null;
    if (d.kind === 'move') { refresh(); return; }
    if (d.kind === 'pass') {
      const to = pick(p, (i) => team(i) === 'O' && i !== d.id);
      if (!to) { status('Release the pass on a teammate.'); refresh(); return; }
      commit(); ensureNext(); s.pass = {from: d.id, to};
      status(`Pass ${d.id} → ${to} at the end of step ${stepIdx + 1}.`); refresh(); return;
    }
    if (d2(p, s.pos[d.id]) < 0.3) { refresh(); return; }
    commit();
    const nx = ensureNext();
    const type = d.kind === 'cut' && team(d.id) === 'X' ? 'defend' : d.kind;
    s.moves[d.id] = {type, via: simplify(d.pts.slice(0, -1)).filter((q) => d2(q, p) > 0.6)};
    nx.pos[d.id] = p;
    status(`${d.id}: ${type} in step ${stepIdx + 1} → ${stepIdx + 2}.`);
    refresh();
  };
  svg.addEventListener('pointerup', endDrag);
  svg.addEventListener('pointercancel', () => { drag = null; draft = null; refresh(); });

  // pointerdown (not only click): a tap right after a touch drag on the court must still switch the tool
  document.querySelectorAll('.tools button').forEach((b) => { const on = () => { if (tool !== b.dataset.tool) { tool = b.dataset.tool; refresh(); } }; b.addEventListener('pointerdown', on); b.addEventListener('click', on); });
  $('#btnAddStep').onclick = () => { commit(); const br = B(); if (br.steps[stepIdx].shot) { status('No steps after the shot.'); return; } const s = br.steps[stepIdx]; br.steps.splice(stepIdx + 1, 0, newStep(br.steps[stepIdx + 1] ? br.steps[stepIdx + 1].pos : s.pos, s.dur)); stepIdx++; t = times(br)[stepIdx]; refresh(); };
  $('#btnDelStep').onclick = () => { const br = B(); if (br.steps.length < 2) return; commit(); br.steps.splice(stepIdx, 1); if (stepIdx > 0) { br.steps[stepIdx - 1].moves = {}; br.steps[stepIdx - 1].pass = null; } stepIdx = Math.max(0, stepIdx - 1); t = times(br)[stepIdx]; refresh(); };
  $('#stepDur').onchange = (e) => { commit(); B().steps[stepIdx].dur = Math.max(0.5, Math.min(6, parseFloat(e.target.value) || 1.5)); refresh(); };
  $('#btnPlay').onclick = () => { const T = total(B()); if (!playing && t >= T - 1e-6) t = 0; playing = !playing; last = performance.now(); refresh(); };
  $('#speed').onchange = (e) => { speed = parseFloat(e.target.value); };
  $('#scrub').oninput = (e) => { playing = false; t = parseInt(e.target.value, 10) / 1000 * total(B()); const ts = times(B()); stepIdx = Math.max(0, ts.filter((x) => x <= t + 1e-6).length - 1); refresh(); };
  $('#btnUndo').onclick = () => { if (!undo.length) return; redo.push(JSON.stringify(doc)); doc = JSON.parse(undo.pop()); refresh(); };
  $('#btnRedo').onclick = () => { if (!redo.length) return; undo.push(JSON.stringify(doc)); doc = JSON.parse(redo.pop()); refresh(); };
  $('#btnNew').onclick = () => { commit(); doc = newDoc(); stepIdx = 0; t = 0; compare = false; refresh(); status('New play.'); };
  $('#btnBranch').onclick = () => {
    commit();
    const br = B(), used = doc.branches.map((b) => b.id);
    const id = 'ABCDEFGH'.split('').find((c) => !used.includes(c));
    if (!id) return;
    const steps = clone(br.steps.slice(0, stepIdx + 1));
    const last = steps[steps.length - 1]; last.moves = {}; last.pass = null; last.shot = false;
    doc.branches.push({id, cue: '', answer: '', fork: {from: br.id, step: stepIdx}, steps});
    doc.cmp = br.id; doc.cur = id; compare = true; refresh();
    status(`Branch ${id} = ${br.id} up to step ${stepIdx + 1}. Draw the other read.`);
  };
  $('#btnCompare').onclick = () => { compare = !compare; if (compare && !doc.cmp) doc.cmp = doc.branches.find((b) => b.id !== doc.cur).id; refresh(); };
  $('#readCue').onchange = (e) => { commit(); B().cue = e.target.value; refresh(); };
  $('#readAnswer').onchange = (e) => { commit(); B().answer = e.target.value; refresh(); };
  $('#playName').onchange = (e) => { commit(); doc.name = e.target.value; refresh(); };
  $('#btnExport').onclick = () => {
    const {pb, notes} = exportDoc();
    const blob = new Blob([JSON.stringify(pb, null, 1)], {type: 'application/json'});
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${pb.id}.playbook.json`; document.body.appendChild(a); a.click(); a.remove();
    status(`Exported ${pb.id}.playbook.json (${pb.branches.length} branch${pb.branches.length > 1 ? 'es' : ''}).` + (notes.length ? '\nTiming adjusted: ' + notes.join('; ') : ''));
  };
  $('#fileImport').onchange = async (e) => {
    const f = e.target.files[0]; if (!f) return;
    try { const d = importPlaybook(JSON.parse(await f.text())); commit(); doc = d; stepIdx = 0; t = 0; compare = false; refresh(); status(`Imported ${f.name}.`); }
    catch (err) { status('Import failed: ' + err.message); }
    e.target.value = '';
  };
  const exSel = $('#example');
  (window.E2A_EXAMPLES || []).forEach((x, i) => { const o = document.createElement('option'); o.value = i; o.textContent = x.name; exSel.appendChild(o); });
  exSel.onchange = () => { const x = window.E2A_EXAMPLES[exSel.value]; if (!x) return; try { commit(); doc = importPlaybook(x); stepIdx = 0; t = 0; compare = doc.branches.length > 1; doc.cmp = doc.branches[1] ? doc.branches[1].id : null; refresh(); status(`Loaded library play "${x.name}" (REVIEW_REQUIRED (coach)). Steps are a simplified view of the engine play.`); } catch (err) { status('Load failed: ' + err.message); } exSel.value = ''; };
  document.addEventListener('keydown', (e) => {
    if (e.target.tagName === 'INPUT') return;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); $(e.shiftKey ? '#btnRedo' : '#btnUndo').click(); }
    else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'y') { e.preventDefault(); $('#btnRedo').click(); }
    else if (e.key === ' ') { e.preventDefault(); $('#btnPlay').click(); }
  });
  let last = performance.now();
  function tick(now) {
    const dt = (now - last) / 1000; last = now;
    if (playing) {
      const br = B(), T = total(br);
      t += dt * speed;
      if (t >= T) { t = T; playing = false; }
      const ts = times(br); stepIdx = Math.max(0, ts.filter((x) => x <= t + 1e-6).length - 1);
      refresh();
    }
    requestAnimationFrame(tick);
  }
  try { const s = localStorage.getItem(STORE); if (s) { const d = JSON.parse(s); if (d && d.branches && d.branches.length) doc = d; } } catch (e) { /* ignore */ }
  window.addEventListener('resize', () => refresh());
  refresh();
  requestAnimationFrame(tick);
  // test / automation hooks (read-only helpers + the same export the button downloads)
  window.court = {toScreen: (x, y, which) => toScreen(x, y, which === 'cmp' ? svgC : svg), exportDoc: () => exportDoc().pb, importPlaybook: (pb) => { doc = importPlaybook(pb); stepIdx = 0; t = 0; refresh(); },
    state: () => ({doc: clone(doc), stepIdx, t, playing, tool, compare, total: total(B())}), frameAt: (tt) => frameAt(B(), tt)};
})();
