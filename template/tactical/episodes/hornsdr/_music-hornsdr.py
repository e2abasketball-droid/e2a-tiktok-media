#!/usr/bin/env python3
"""HORNS defensive reads: music plan from the EDIT (shot starts + voice words), then the owned dark UK-garage shuffle
(tools/audio/darkshuffle_states.py, synthesised with numpy: no samples, no AI music service, no credits).
  A  0 -> hook slow-mo         | B  hook slow motion (the low man decides)   | BREAK rewind
  L  setup + low man (light groove under explanation)                         | A  ACTION (release = the beat returns)
  B  DECISION + READ 01 replay (psychedelic half-time)                        | A  pocket pass release
  BREAK rewind | B  READ 02 slow reveal | A2 skip release: SECOND READ = new harmony | L  snapshot + eyes
  A  "Now you know how to attack it" | BREAK rewind + tense stripped loop to the end (freeze, CAN YOU STOP HORNS?)
Hits: COOKED, HORNS, STOP.  python3 _music-hornsdr.py props.json plan.json"""
import json, sys

P = json.load(open(sys.argv[1]))["episode"]
at = {s["id"]: s["at"] for s in P["shots"]}
rm = {s["id"]: s["remap"] for s in P["shots"]}
W = P["words"]
wt = lambda txt, after=0.0: next(w["start"] for w in W if w["text"].strip(".,?!").lower() == txt.lower() and w["start"] >= after)
dur = round(W[-1]["end"] + P["tail"], 3)


def when(sid, et):
    """first shot second where the remap reaches engine time et (forward segment)"""
    for (a, pa), (b, pb) in zip(rm[sid], rm[sid][1:]):
        if pb > pa and pa <= et <= pb:
            return at[sid] + a + (b - a) * (et - pa) / (pb - pa)
    raise ValueError((sid, et))


hook_slow = at["hook"] + 1.4
hook_rw = at["intro1"] - 0.5
pocket = when("readA2", P["plays"]["R"]["marks"]["rel"])
skip = when("readB2", P["plays"]["C"]["marks"]["rel"])
st = [[0.0, hook_slow, "A"], [hook_slow, hook_rw, "B"], [hook_rw, at["intro1"], "BREAK"],
      [at["intro1"], at["action"], "L"], [at["action"], at["decision"], "A"],
      [at["decision"], pocket, "B"], [pocket, at["readB1"], "A"],
      [at["readB1"], at["readB1"] + 0.3, "BREAK"], [at["readB1"] + 0.3, skip, "B"], [skip, at["lesson1"], "A2"],
      [at["lesson1"], at["close1"], "L"], [at["close1"], at["close2"], "A"], [at["close2"], dur + 1, "BREAK"]]
plan = {"duration": dur, "states": [[round(a, 3), round(b, 3), k] for a, b, k in st],
        "releases": [round(x, 3) for x in (at["action"], pocket, skip, at["close1"])],
        "hits": [round(wt("COOKED") - 0.02, 3), round(wt("HORNS") - 0.02, 3), round(wt("STOP") - 0.02, 3)]}
json.dump(plan, open(sys.argv[2], "w"), indent=1)
print(json.dumps(plan))
