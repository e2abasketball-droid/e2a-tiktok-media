#!/usr/bin/env python3
"""E2A SPORTS - THE HIDDEN LAYUP V4 (owner brief 2026-11-29 11:37Z): TWO READS from the same action.

The common action is the V3 possession (tactical/specs/_gen-hidden-layup-v3.py, validated): box BLOB, O4 screens for
O1, O1 exits to the right corner, O5 screens for O4. After the second screen the defence decides:

  READ 1 (branch A, "X5 stays")  = the V3 play, unchanged: X5 stays with O5, X4 is delayed, O3 hits O4 at the rim.
  READ 2 (branch B, "X5 helps")  = this file: identical to branch A until the DECISION (owner 3.05 s, O4's burst is
                                   visible); then X5 leaves O5 and steps across O4's path to the rim (between O4 and the
                                   basket); O5 reads it, releases the screen at 3.50 (X4 has already run into him) and
                                   rolls to the rim, opening to the thrower; O3 hits O5; O5 finishes right of the rim.
                                   O4 is covered (X5 in front, X4 trailing) and bends to the left block.

Both branches share every track before the decision, so the edit can reset to the same frame and play either outcome.
Writes tactical/plays/hidden-layup-v4-b.json and tactical/hidden-layup/e2a_hidden_layup_v4_b.json.
  python3 tactical/specs/_gen-hidden-layup-v4.py
"""
import copy, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
spec = importlib.util.spec_from_file_location("hl3", os.path.join(D, "_gen-hidden-layup-v3.py"))
V3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V3)

PRE, END = V3.PRE, V3.END
DECISION = 3.05                     # owner s: X5 reads O4's burst (O4 planted at 2.85) -> the branches split here
r3 = V3.r3


def cut(track, t):
    """keep the waypoints strictly before t (the branch adds its own from t on)"""
    return [w for w in track if w[0] < t - 1e-9]


S2 = V3.S2
M = dict(V3.M)
M.update({"decision": DECISION, "x5_help": 3.30, "screen2_release": 3.50, "roll": 3.50, "rel": 4.00, "k5": 4.00,
          "catch": 4.45, "k6": 4.45, "lay": 4.85, "k7": 4.85, "make": 5.30})
C5 = (0.90, 2.70)     # O5 catches right of the rim, still rolling
R5 = (0.62, 2.10)     # layup release (right hand, right side of the rim)

TR = copy.deepcopy(V3.TR)
# O5: same walk to the screen, holds it through X4's contact (3.40) and O4's brush (3.50), then rolls immediately:
# opens to the thrower, decelerates into the catch, two steps, right-hand layup
TR["O5"] = cut(V3.TR["O5"], 3.50) + [(3.50, S2), (3.80, (1.29, 4.08)), (4.05, (1.23, 3.47)), (4.27, (1.06, 3.02)), (4.45, C5),
                                     (4.85, R5), (5.10, (0.48, 1.84)), (5.55, (0.40, 1.52)), (END, (0.40, 1.52))]
# X5: under O5 (same as A) until the decision; steps across O4's path to the rim (between O4 and the basket), takes O4
# away at the release, then turns to the roll too late
TR["X5"] = cut(V3.TR["X5"], DECISION) + [(DECISION, (1.00, 3.82)), (3.30, (0.70, 3.98)), (3.55, (0.20, 4.02)), (3.80, (-0.40, 3.80)),
                                          (4.00, (-0.80, 3.68)), (4.22, (-0.75, 3.49)), (4.45, (-0.50, 3.28)), (4.85, (-0.28, 2.95)),
                                          (5.10, (0.02, 2.62)), (END, (0.05, 2.58))]
# O4: same cut over the top of O5; X5 shows in front of him, so he bends wide to the left block (no pass to him)
TR["O4"] = cut(V3.TR["O4"], 3.94) + [(3.94, (-0.40, 4.30)), (4.17, (-0.98, 4.13)), (4.45, (-1.45, 3.86)), (4.80, (-1.70, 3.68)),
                                      (END, (-1.70, 3.68))]
# X4: same over-the-top chase; follows O4 to the left block
TR["X4"] = cut(V3.TR["X4"], 4.17) + [(4.17, (0.40, 5.08)), (4.42, (-0.20, 4.80)), (4.70, (-0.80, 4.48)), (5.00, (-1.05, 4.32)),
                                      (END, (-1.08, 4.30))]
# X3: O3 looks at O1 in the corner: X3 shades the corner outlet, then reacts to the pass toward O5
TR["X3"] = cut(V3.TR["X3"], DECISION) + [(DECISION, (3.60, 0.55)), (3.65, (3.95, 0.78)), (4.18, (3.95, 0.78)), (4.83, (2.60, 1.30)),
                                          (END, (2.55, 1.35))]

CAUSES = copy.deepcopy(V3.CAUSES)
CAUSES["X5"] = [c for c in CAUSES["X5"] if c["t"] < DECISION] + [
    {"t": 2.85, "cause": "O4 bursts toward the rim over the top of O5: X5 jumps to help on the cut (leaves O5)"},
    {"t": 4.00, "cause": "the pass goes to the rolling O5: X5 turns and recovers, too late"}]
CAUSES["X4"] = CAUSES["X4"] + [{"t": 3.94, "cause": "O4 bends to the left block: follows him"}]
CAUSES["X3"] = [c for c in CAUSES["X3"] if c["t"] < 2.8] + [{"t": 2.85, "cause": "O3 looks at O1 in the corner: shades the corner outlet"},
                                                             {"t": 4.00, "cause": "O3 passes: turns and sinks"}]


def play():
    V3.TR, V3.M = TR, M
    try:
        p = V3.play()
    finally:
        V3.TR, V3.M = TRB_BACKUP, MB_BACKUP
    et = V3.et
    ST, FACE = V3.ST, V3.FACE
    p["id"] = "hidden-layup-v4-b"
    p["title"] = "E2A The Hidden Layup V4, read 2 (X5 helps on O4, O5 rolls)"
    p["canonical"] = "tactical/hidden-layup/e2a_hidden_layup_v4_b.json"
    p["source"] = "Original E2A 5v5 possession (owner brief 2026-11-29 11:37Z): branch B of the V3 action."
    p["notes"] = ["Generated by tactical/specs/_gen-hidden-layup-v4.py; identical to hidden-layup-v3 before the decision (owner 3.05 s)."]
    p["actions"]["O3"] = [FACE("O4", -PRE, 0.6), FACE("O1", 0.65, 2.30), FACE("O4", 2.35, 3.45), FACE("O5", 3.50, M["rel"] + 0.3),
                          FACE("ball", M["rel"] + 0.35, M["end"])]
    p["actions"]["O4"] = [FACE("ball", -PRE, 0.15), {"type": "screen", "from": et(M["screen1_set"] + 0.02), "to": et(M["screen1_release"]), "face": "X1"},
                          FACE("O5", M["screen1_release"] + 0.05, M["o4_sell"] - 0.05), FACE("O3", M["o4_sell"], M["o4_plant"]),
                          FACE("ball", M["o4_plant"] + 0.05, M["end"])]
    p["actions"]["O5"] = [FACE("ball", -PRE, 1.25), {"type": "screen", "from": et(M["screen2_set"] + 0.02), "to": et(M["screen2_release"]), "face": "X4"},
                          FACE("O3", M["roll"] + 0.05, M["rel"] - 0.12),
                          {"type": "catchReady", "from": et(M["rel"] - 0.1), "to": et(M["catch"] + 0.05), "face": "O3"}]
    p["actions"]["X4"] = [ST("O4", -PRE, M["end"])]
    p["actions"]["X5"] = [ST("O5", -PRE, 3.08), ST("O4", 3.12, 4.15), ST("O5", 4.20, M["lay"] - 0.2),
                          {"type": "contest", "from": et(M["lay"] - 0.15), "to": et(M["make"]), "face": "O5"}]
    p["ball"] = [{"type": "hold", "player": "O3", "from": 0, "to": et(M["rel"]), "pocket": True},
                 {"type": "pass", "from": "O3", "to": "O5", "t0": et(M["rel"]), "t1": et(M["catch"]), "style": "chest", "lead": True, "eyes": 0.25},
                 {"type": "hold", "player": "O5", "from": et(M["catch"]), "to": et(M["lay"]), "pocket": True},
                 {"type": "layup", "player": "O5", "t0": et(M["lay"]), "t1": et(M["make"]), "make": True, "hand": 1}]
    ex = p["v33extra"]
    ex["O5"] = [{"k": "look", "t": et(1.4), "at": "X4", "b": 0.2}, {"k": "look", "t": et(3.30), "at": "X5", "b": 0.2},
                {"k": "burst", "t": et(M["roll"] + 0.02), "side": 1, "wide": 0.25}, {"k": "look", "t": et(3.70), "at": "O3", "b": 0.2},
                {"k": "look", "t": et(M["catch"] + 0.12), "at": "rim", "b": 0.15}]
    ex["O4"] = [s for s in ex["O4"] if s["t"] < et(M["catch"])]
    ex["X5"] = [{"k": "look", "t": et(2.2), "at": "ball", "b": 0.2}, {"k": "burst", "t": et(DECISION + 0.02), "side": 0, "wide": 0.25},
                {"k": "look", "t": et(4.05), "at": "O5", "b": 0.2}]
    ex["O3"] = [{"k": "look", "t": et(0.7), "at": "O1", "b": 0.2}, {"k": "look", "t": et(2.4), "at": "O4", "b": 0.18},
                {"k": "look", "t": et(2.85), "at": "O1", "b": 0.2}, {"k": "look", "t": et(3.45), "at": "O5", "b": 0.2}]
    for pl in p["players"]:
        if pl["id"] == "O5":
            pl["role"] = "Left block: SECOND screener (screens X4), then ROLLS to the rim when X5 helps on O4, and scores"
        if pl["id"] == "X5":
            pl["role"] = "Guards O5; jumps to help on O4's cut (between O4 and the rim), leaves O5, recovers too late"
        if pl["id"] == "O4":
            pl["role"] = "Right block: FIRST screener, uses O5's screen; covered by X5's help, bends to the left block"
        if pl["id"] == "O3":
            pl["role"] = "Inbounder: reads X5's help and hits the rolling O5"
    return p


TRB_BACKUP, MB_BACKUP = V3.TR, V3.M

KEYS_B = [("K0", 0.0, "Initial box (same as read 1)"), ("K1", 1.25, "FIRST screen set (same as read 1)"),
          ("K2", 2.25, "First action complete (same as read 1)"), ("K3", 2.62, "SECOND screen set (same as read 1): the decision point"),
          ("K4", 3.50, "X4 has run into O5; X5 has left O5 to help on O4's cut; O5 releases and rolls"),
          ("K5", 4.00, "O5 rolling, open to the thrower; X5 between O4 and the rim; O3 releases the throw-in to O5"),
          ("K6", 4.45, "O5 catches right of the rim; X5 turns back, too late"), ("K7", 4.85, "O5 releases the right-hand layup")]


def canonical(sampled, p):
    V3.TR, V3.M, V3.KEYS, V3.CAUSES = TR, M, KEYS_B, CAUSES
    state_b = copy.deepcopy(V3.STATE)
    for k in ("K4", "K5", "K6", "K7"):
        state_b[k].update({"K4": {"O5": "releases the screen, rolls", "X5": "HELPS on O4 (left O5)", "O4": "cut covered by X5", "X4": "contact with O5, over the top"},
                           "K5": {"O3": "PASS release to O5", "O5": "rolling, open to the ball", "O4": "bends to the left block", "X5": "between O4 and the rim", "X4": "trailing O4"},
                           "K6": {"O5": "CATCH (in motion)", "O4": "left block", "X5": "recovering to O5, late", "X4": "with O4", "O3": "stepping in"},
                           "K7": {"O5": "LAYUP release", "X5": "late contest", "O4": "left block", "X4": "with O4"}}[k])
    old_state, V3.STATE = V3.STATE, state_b
    old_ball, V3.BALL_OWNER = V3.BALL_OWNER, dict(V3.BALL_OWNER, K5="O3 (release to O5)", K6="O5", K7="O5 (release)")
    old_sc, V3.SCREEN_STATE = V3.SCREEN_STATE, dict(V3.SCREEN_STATE, K4="screen 2 set, X4 in contact; released at 3.50 (roll)", K5="none (O5 rolling)")
    old_re, V3.REACTION = V3.REACTION, dict(V3.REACTION, K4="X5 jumps to help on O4's cut, leaving O5", K5="X5 takes O4 away; O5 open on the roll",
                                            K6="X5 turns to O5, too late", K7="late contest by X5")
    try:
        can = V3.canonical(sampled)
    finally:
        V3.TR, V3.M, V3.KEYS, V3.CAUSES = TRB_BACKUP, MB_BACKUP, KEYS_A, CAUSES_A
        V3.STATE, V3.BALL_OWNER, V3.SCREEN_STATE, V3.REACTION = old_state, old_ball, old_sc, old_re
    can["id"] = "e2a_hidden_layup_v4_b"
    can["episode"] = "The Hidden Layup V4, read 2: X5 helps on O4, O5 rolls"
    can["status"] = "CANONICAL V4 read 2 (owner brief 2026-11-29 11:37Z). Identical to e2a_hidden_layup_v3 before the decision."
    can["players"] = p["players"]
    can["designed_spots"].update({"O5_catch": list(C5), "O5_release": list(R5)})
    can["ball_events"] = [{"t": 0.0, "event": "the ball is at O3's disposal out of bounds (5 s count starts)"},
                          {"t": M["rel"], "event": "throw-in release O3 -> O5 (chest pass, lead, to the roll)"}, {"t": M["catch"], "event": "O5 catches (K6)"},
                          {"t": M["lay"], "event": "layup release, right hand (K7)"}, {"t": M["make"], "event": "make"}]
    can["screens"][1]["released_at"] = M["screen2_release"]
    can["coverage"] = {"name": "man-to-man; X4 stays home through the first screen; X5 HELPS on O4's cut after the second screen (leaves O5)",
                       "x4_show": False, "branch": "help", "decision_owner_s": DECISION,
                       "honesty": "Read 2 of the same action (Class C design). Shown in the video as an alternative branch from the same decision frame, never as the same possession."}
    can["branch"] = {"of": "e2a_hidden_layup_v3", "split_owner_s": DECISION, "shared_before_split": True}
    can["lesson"]["video_id"] = "e2a-hidden-layup-blob-v4"
    can["corrections_log"].append({"date": "2026-11-29", "what": "V4 read 2", "change": "branch B: from 3.05 s X5 helps across O4's path, O5 releases at 3.50 and rolls, O3 -> O5, right-hand layup; O4 bends to the left block"})
    return can


KEYS_A, CAUSES_A = V3.KEYS, V3.CAUSES

if __name__ == "__main__":
    p = play()
    out = os.path.join(T, "tactical", "plays", "hidden-layup-v4-b.json")
    json.dump(p, open(out, "w"), indent=1)
    sampled = V3.sample_engine(out, [k[1] for k in KEYS_B])
    can = canonical(sampled, p)
    cout = os.path.join(T, "tactical", "hidden-layup", "e2a_hidden_layup_v4_b.json")
    json.dump(can, open(cout, "w"), indent=1)
    # shared-prefix check: every track identical to read 1 before the decision
    a = json.load(open(os.path.join(T, "tactical", "plays", "hidden-layup-v3.json")))["tracks"]
    for pid, wps in p["tracks"].items():
        pa = [w for w in a[pid] if w[0] < DECISION + PRE - 1e-9]
        pb = [w for w in wps if w[0] < DECISION + PRE - 1e-9]
        assert pa == pb, f"{pid} differs from read 1 before the decision"
    print("wrote", out, "and", cout, "(shared prefix OK)")
