#!/usr/bin/env python3
"""E2A video-kind profiles for the Automated Video Score and qc2 (Innovation Lab S2 wave 4, team H qascore).

Why: a check that cannot apply to a kind of video must not count as an error NOR as a pass. Earlier runs showed
  - silent Lab prototypes: narration_mix came out 100 (nothing to penalise) and qc-render-tech RT_AUDIO fired as ERROR;
  - 2D-board videos: FLOOR_BAD_FRAMES (the 3D wood-floor gate of qc-floor-flicker) fired on the navy board;
  - real footage: there is no engine animation to judge, and no synthetic floor.
A profile says, per kind, which SUB-SCORES and which CHECKS are NOT APPLICABLE (N/A, with the reason). N/A weight is removed
from the applicable weight; it is never counted as covered. The report shows: covered weight / applicable weight.

Kinds (declare with --kind; 'auto' only tells audio vs silent and 2D board vs 3D court by a pixel heuristic, never real footage):
  3d_reel_with_audio   delivered 3D reel with voice + music: every check applies, the V3.3 skeleton is expected
  silent_3d_prototype  silent Lab 3D clip: audio sub-score and audio checks N/A; duration window N/A (demo length)
  silent_2d_prototype  silent 2D board / motion-graphics clip: as above + the 3D floor checks N/A + no skeleton (dots, no bodies)
  narrated_2d_with_audio  (wave 6) 2D / text video with a real voice take: audio applies, floor N/A, no skeleton, own length
  real_footage         real (or stand-in) camera plate: animation realism N/A, floor checks N/A, no skeleton; audio applies
                       only when the file has an audio stream

Per-minute normalisation (normalise()): defect counts are divided by the seconds they were measured on (play seconds for play
checks, video seconds for video / audio checks), floored at MIN_NORM_S so a 4 s demo is not amplified 15x by one finding.
"""
import fnmatch

KINDS = ('3d_reel_with_audio', 'silent_3d_prototype', 'silent_2d_prototype', 'real_footage', 'narrated_2d_with_audio')
MIN_NORM_S = 30.0          # normalisation floor (s): below this the counts are scaled as if the clip lasted 30 s
REF_S = 60.0               # "per minute"
ROOT_SHARE = 0.5           # declared (not measured) share of animation_realism covered by root kinematics alone when the
                           # profile expects a skeleton and the V3.3 solve did not run: the other half (feet, pelvis,
                           # joints) is HUMAN-PENDING and is NOT counted as covered

_AUDIO_CHECKS = {'RT_AUDIO': 'silent Lab prototype by design (no voice generated: Lab rule)',
                 'RT_NO_AUDIO': 'silent Lab prototype by design (no voice generated: Lab rule)',
                 'RT_BOUNCE_SFX': 'no audio stream',
                 'AUDIO_*': 'no audio stream', 'VOICE_*': 'no audio stream', 'LOUDNESS*': 'no audio stream',
                 'TRUE_PEAK*': 'no audio stream', 'AUDIO_END*': 'no audio stream'}
_FLOOR_CHECKS = {'FLOOR_BAD_FRAMES': 'qc-floor-flicker is the 3D wood-floor gate: it reads the navy 2D board / a real floor as dark frames',
                 'FLOOR_BLINK': '3D wood-floor gate (no engine floor here)',
                 'FLOOR_DIP': '3D wood-floor gate (no engine floor here)'}
_DEMO_LENGTH = {'RT_FORMAT': 'qc-render-tech hard-codes a 32-40.5 s reel window: a Lab demo has its own length'}

PROFILES = {
    '3d_reel_with_audio': {
        'desc': 'delivered 3D reel with voice + music', 'audio': True, 'skeleton': True, 'duration_applies': True,
        'na_subscores': {}, 'na_checks': {}},
    'silent_3d_prototype': {
        'desc': 'silent Lab 3D prototype', 'audio': False, 'skeleton': True, 'duration_applies': False,
        'na_subscores': {'narration_mix': 'silent prototype: no voice / music by Lab rule (a 100 here would be meaningless)'},
        'na_checks': dict(_AUDIO_CHECKS, **_DEMO_LENGTH)},
    'silent_2d_prototype': {
        'desc': 'silent 2D board / motion-graphics prototype', 'audio': False, 'skeleton': False, 'duration_applies': False,
        'na_subscores': {'narration_mix': 'silent prototype: no voice / music by Lab rule (a 100 here would be meaningless)'},
        'na_checks': dict(_AUDIO_CHECKS, **_FLOOR_CHECKS, **_DEMO_LENGTH)},
    'real_footage': {
        'desc': 'real (or stand-in) camera footage', 'audio': None, 'skeleton': False, 'duration_applies': False,
        'na_subscores': {'animation_realism': 'real footage: no engine animation to judge (players are filmed, not animated)'},
        'na_checks': dict(_FLOOR_CHECKS, **_DEMO_LENGTH)},
    # wave 6 (qaspan): a 2D / text / board video WITH real narration (e.g. the audio-styles comparison): audio applies in
    # full, there is no engine floor and no bodies, and it has its own length (not a 32-40 s reel)
    'narrated_2d_with_audio': {
        'desc': '2D board / text video with real voice (+ music)', 'audio': True, 'skeleton': False, 'duration_applies': False,
        'na_subscores': {}, 'na_checks': dict(_FLOOR_CHECKS, **_DEMO_LENGTH)},
}


def profile(kind, has_audio=None):
    """Return a copy of the profile; for real_footage without an audio stream the audio part becomes N/A too."""
    if kind not in PROFILES:
        raise ValueError(f'unknown kind {kind!r}: one of {KINDS}')
    p = {k: (dict(v) if isinstance(v, dict) else v) for k, v in PROFILES[kind].items()}
    p['kind'] = kind
    if kind == 'real_footage' and has_audio is False:
        p['na_subscores']['narration_mix'] = 'real footage file without an audio stream'
        p['na_checks'].update(_AUDIO_CHECKS)
    return p


def na_reason(prof, check):
    if not prof:
        return None
    for pat, why in prof['na_checks'].items():
        if fnmatch.fnmatchcase(check, pat):
            return why
    return None


def split_na(findings, prof):
    """(applicable, not_applicable) - N/A findings keep every field and get 'na_reason'."""
    keep, na = [], []
    for f in findings:
        r = na_reason(prof, f['check'])
        if r:
            na.append(dict(f, na_reason=r))
        else:
            keep.append(f)
    return keep, na


def wood_floor_fraction(rgb):
    """rgb: (N, h, w, 3) uint8/int. Median per-frame share of warm wood-floor pixels (the 3D court), vs the navy 2D board."""
    import numpy as np
    x = rgb.astype(np.int16)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    wood = (r > 140) & (r - b > 45) & (g > 90) & (g < r) & (g > b)
    return float(np.median(wood.mean((1, 2))))


def auto_kind(has_audio, rgb):
    """Heuristic only (reported as such): audio stream -> 3d_reel_with_audio; silent -> 3D if wood floor >= 12 % of pixels."""
    if has_audio:
        return '3d_reel_with_audio', 'auto: audio stream present'
    w = wood_floor_fraction(rgb)
    return ('silent_3d_prototype' if w >= 0.12 else 'silent_2d_prototype'), f'auto: silent, wood-floor pixels {w:.0%} (3D if >= 12 %)'


def normalise(n_err, n_heu, seconds):
    """Per-minute defect rates and the penalty formula applied to the per-minute counts (same formula as penalty_score)."""
    s = max(float(seconds or 0), MIN_NORM_S)
    k = REF_S / s
    e, h = n_err * k, n_heu * k
    score = 100 * (1 - min(1, 0.25 * e)) * (1 - min(0.4, 0.04 * h))
    return {'seconds': round(float(seconds or 0), 2), 'norm_seconds': s, 'err_per_min': round(e, 2), 'heu_per_min': round(h, 2),
            'score_per_min': round(score, 1)}
