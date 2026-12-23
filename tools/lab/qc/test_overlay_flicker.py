"""Pytest for tools/lab/qc/overlay_flicker.py with synthetic frames (no video, no render).
  python3 -m pytest -q tools/lab/qc/test_overlay_flicker.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overlay_flicker as OF  # noqa: E402

H, W = 240, 320
FLOOR = np.array([196, 140, 90], np.uint8)       # warm wood
CX, CY, RX, RY = 160.0, 130.0, 40.0, 28.0


def frame(ring=True, alpha=0.95, dx=0.0, color=(255, 255, 255)):
    img = np.empty((H, W, 3), np.uint8)
    img[:] = FLOOR
    if ring and alpha > 0:
        yy, xx = np.mgrid[0:H, 0:W]
        q = ((xx - CX - dx) / RX) ** 2 + ((yy - CY) / RY) ** 2
        m = (q >= 0.82 ** 2) & (q <= 1.0)
        c = np.array(color, np.float32)
        img[m] = (alpha * c + (1 - alpha) * FLOOR).astype(np.uint8)
    # a white "player" standing in the middle (must not count as ring: outside the annulus)
    img[int(CY) - 40:int(CY) - 5, int(CX) - 6:int(CX) + 6] = 250
    return img


def track(n, alpha=None, shots=None, dx=None):
    fr = []
    for k in range(n):
        a = 0.95 if alpha is None else alpha[k]
        x = CX + (0 if dx is None else dx[k])
        fr.append({'f': k, 'shot': (shots[k] if shots else 's1'),
                   'rings': [{'player': 'O3', 'color': '#FFFFFF', 'alpha': a, 'cx': x, 'cy': CY, 'rx': RX, 'ry': RY}]})
    return {'frames': fr}


def test_steady_ring_has_no_blinks():
    n = 60
    rep = OF.run_track('synthetic', track(n), frames_iter=(frame() for _ in range(n)))
    m = rep['markers']['O3#FFFFFF']
    assert m['blinks'] == [] and m['dropouts'] == []
    assert m['steady_frames'] == n


def test_one_in_four_flicker_is_detected():
    """the THE LAST MAN pattern: the ring is drawn in 1 frame out of 4 (4 render tabs, 3 broken)"""
    n = 80
    frames = [frame(ring=(k < 20 or k % 4 == 3)) for k in range(n)]
    rep = OF.run_track('synthetic', track(n), frames_iter=iter(frames))
    m = rep['markers']['O3#FFFFFF']
    assert len(m['blinks']) >= 10
    assert all(b['len'] == 3 for b in m['blinks'])
    assert m['missing_pct'] > 40


def test_single_frame_blink_and_long_dropout():
    n = 90
    frames = [frame(ring=not (k == 30 or 60 <= k < 75)) for k in range(n)]
    rep = OF.run_track('synthetic', track(n), frames_iter=iter(frames))
    m = rep['markers']['O3#FFFFFF']
    assert [(b['start'], b['len']) for b in m['blinks']] == [(30, 1)]
    assert [(d['start'], d['len']) for d in m['dropouts']] == [(60, 15)]


def test_scripted_fade_is_not_a_blink():
    """fade-in/out where the scripted alpha is < 1 must not be flagged (only steady spans are judged)"""
    n = 60
    al = [min(1.0, k / 10) * 0.95 if k < 50 else 0.95 * (59 - k) / 10 for k in range(n)]
    frames = [frame(alpha=a) for a in al]
    rep = OF.run_track('synthetic', track(n, alpha=al), frames_iter=iter(frames))
    assert rep['blinks'] == [] and rep['dropouts'] == []


def test_cut_redraw_reported_and_jump_detected_inside_shot():
    n = 40
    shots = ['a'] * 20 + ['b'] * 20
    dx = [0.0] * 10 + [60.0] * 30          # sudden 60 px move at frame 10 inside shot 'a'
    frames = [frame(dx=d) for d in dx]
    rep = OF.run_track('synthetic', track(n, shots=shots, dx=dx), frames_iter=iter(frames))
    m = rep['markers']['O3#FFFFFF']
    assert [c['cut'] for c in m['cut_redraws']] == ['a->b']
    assert any(j['frame'] == 10 for j in m['jumps'])


def test_roi_mode_on_still_sequence():
    n = 48
    frames = [frame(ring=(k % 4 == 0)) for k in range(n)]
    rep = OF.run_roi(iter(frames), '#FFFFFF', (100, 90, 220, 170))
    assert len(rep['blinks']) >= 8
    rep2 = OF.run_roi((frame() for _ in range(n)), '#FFFFFF', (100, 90, 220, 170))
    assert rep2['blinks'] == []


def test_colour_mask_cyan_and_gold_vs_wood():
    img = np.zeros((1, 3, 3), np.uint8)
    img[0, 0] = (95, 211, 230)     # cyan ring
    img[0, 1] = (201, 162, 77)     # gold ring
    img[0, 2] = FLOOR
    c = OF.colour_mask(img, OF.hex2rgb('#5FD3E6'), tol=60)
    assert c[0, 0] and not c[0, 1] and not c[0, 2]
    # gold is close to light wood (RGB distance ~26): it needs a tight tolerance (known limitation, see README)
    g = OF.colour_mask(img, OF.hex2rgb('#C9A24D'), tol=20)
    assert g[0, 1] and not g[0, 2]


# ---------------------------------------------------------------- static audit (overlay_key_audit.py)
import overlay_key_audit as KA  # noqa: E402


def _ep(ov, stable=False):
    return {'stableOverlays': stable, 'shots': [{'id': 's1', 'at': 0.0, 'remap': [[0, 0], [3.0, 3.0]], 'ov3': ov}]}


def test_audit_flags_ring_inserted_in_front_of_plain_route():
    ov = [{'type': 'ring', 'player': 'O3', 'from': 1.0, 'to': 3.0},
          {'type': 'route', 'player': 'O2', 't0': 0, 't1': 0, 'from': 0.5, 'to': 3.0}]
    hz, _ = KA.audit(_ep(ov))
    high = [h for h in hz if h['watched'] and h['severity'] == 'high']
    assert len(high) == 1 and high[0]['new'] == 'ring O3' and high[0]['reuses'] == 'route O2'
    assert abs(high[0]['t'] - 1.033) < 0.05      # ring alpha is 0 on its first frame (null), drawn from the next one


def test_audit_clean_when_ring_is_authored_first_or_route_is_keyed():
    ov = [{'type': 'route', 'player': 'O2', 't0': 0, 't1': 0, 'from': 0.5, 'to': 3.0},
          {'type': 'ring', 'player': 'O3', 'from': 1.0, 'to': 3.0}]
    assert [h for h in KA.audit(_ep(ov))[0] if h['watched']] == []
    ov2 = [{'type': 'ring', 'player': 'O3', 'from': 1.0, 'to': 3.0},
           {'type': 'route', 'player': 'X3', 't0': 0, 't1': 1, 'decay': 30, 'from': 0.0, 'to': 3.0}]
    assert all(h['severity'] != 'high' for h in KA.audit(_ep(ov2))[0])


def test_never_drawn_span_is_weak():
    n = 30
    rep = OF.run_track('synthetic', track(n), frames_iter=(frame(ring=False) for _ in range(n)))
    m = rep['markers']['O3#FFFFFF']
    assert len(m['weak_spans']) == 1 and m['weak_spans'][0]['len'] == n


# ---------------------------------------------------------------- jump coverage gate (Wave F)
def _gold_frame(alpha=1.0, dx=0.0, ring=True):
    return frame(ring=ring, alpha=alpha, dx=dx, color=(232, 194, 90))


def test_roi_real_jump_still_flagged_with_gate():
    """a fully drawn ring that moves 60 px in one frame is still a JUMP (both frames pass the coverage gate)"""
    frames = [_gold_frame(dx=(0.0 if k < 10 else 60.0)) for k in range(20)]
    rep = OF.run_roi(iter(frames), '#E8C25A', (60, 60, 300, 200), tol=40)
    assert [j['frame'] for j in rep['jumps']] == [10]
    assert rep['jumps_gated'] == []


def test_roi_fade_with_faint_moving_pixels_not_flagged():
    """the integ3 pattern: the ring fades out (alpha 1 -> 0) and in the last faint frames only a few stray pixels (a
    different overlay entering the ROI) are left: their centroid moves > 25 px, but coverage < 25 % of the drawn ring"""
    frames = []
    for k in range(24):
        if k < 10:
            img = _gold_frame()
        elif k < 14:
            img = _gold_frame(alpha=1.0 - (k - 9) * 0.2)
        else:
            img = _gold_frame(ring=False)
            x = 70 + (k % 3) * 80          # a small 6x6 gold blob hopping around the ROI
            img[70:76, x:x + 6] = (232, 194, 90)
        frames.append(img)
    rep = OF.run_roi(iter(frames), '#E8C25A', (60, 60, 300, 200), tol=40)
    assert rep['jumps'] == []
    assert len(rep['jumps_gated']) >= 3
    # blink / dropout detection is unchanged by the gate (same detect() on the same coverage) and a fade is no blink
    bl, dr = OF.detect(rep['cov'])
    assert rep['blinks'] == bl == [] and len(rep['dropouts']) == len(dr)
    # without the gate (min_rel=0, min_cov=0) the same centroids would be reported as jumps
    assert len(OF.jumps([75.0, 155.0, 235.0, 75.0], [72.0] * 4)) == 3


def test_track_jump_gate_keeps_steady_jump():
    n = 30
    dx = [0.0] * 15 + [50.0] * 15
    rep = OF.run_track('synthetic', track(n, dx=dx), frames_iter=iter([frame(dx=d) for d in dx]))
    m = rep['markers']['O3#FFFFFF']
    assert [j['frame'] for j in m['jumps']] == [15] and m['jumps_gated'] == []
