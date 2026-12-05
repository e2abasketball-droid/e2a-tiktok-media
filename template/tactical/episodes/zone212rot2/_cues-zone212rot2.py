"""adds narration_cue and graphic_event to E2A_212_RotationEvents.json from the hook-A words and the edit props"""
import json
EVF = "tactical/zone212rot2/E2A_212_RotationEvents.json"
d = json.load(open(EVF)); ev = d["events"] if isinstance(d, dict) else d
words = json.load(open("tactical/episodes/zone212rot2/zone212rot2-A.words.json")); words = words["words"] if isinstance(words, dict) else words
scr = json.load(open("tactical/episodes/zone212rot2/build/props-A.json"))["episode"]["shots"][0]["screen"]
for e in ev:
    a, b = e["production_release_s"], e["production_catch_s"] + 0.9
    said = " ".join(w["text"] for w in words if a - 0.3 <= w["start"] <= b)
    e["narration_cue"] = said or None
    g = [f"gold ring under {e['active_defender']} from release"]
    g += [f"text '{x.get('text') or ' / '.join(x.get('lines', []))}' {x['from']:.2f}-{x['to']:.2f} s" for x in scr if a - 0.3 <= x["from"] <= b]
    e["graphic_event"] = g
json.dump(d, open(EVF, "w"), indent=1)
print([(e["event_id"], e["narration_cue"]) for e in ev])
