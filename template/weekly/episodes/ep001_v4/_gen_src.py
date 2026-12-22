#!/usr/bin/env python3
"""Generate episode.src.<hook>.json for EP001 V004 (hooks A/B/C share the body). Figures live in `data` only."""
import json
DATA = {
  "bucks": {"fine": 15000000, "picks": ["2031", "2032"], "suspension": "GM JON HORST · THROUGH AUG 31, 2027"},
  "curry": {"firstRank": 15, "derPts": "26,952", "olajPts": "26,946", "curryPts": "26,959", "next": "WESTBROOK 27,176"},
  "curryMil": {"pts": 31, "threes": 6, "result": "W 116–101"},
  "boston": {"streak": 9, "tatumPts": 35, "result": "W 118–115 VS DETROIT"},
  "giannis": {"pts": 33, "reb": 10, "blk": 6, "result": "W 119–107 VS SACRAMENTO"},
  "zvezda": {"round": 18, "home": "CRVENA ZVEZDA", "away": "BEŞIKTAŞ", "hs": 113, "as": 73, "ast": 37, "astRecord": 38,
             "jones": "CHRIS JONES: 19 PTS · 12 AST · ROUND 18 MVP"},
  "milano": {"startW": 1, "losses": 10, "wins": ["RED", "ULK", "ASV", "HTA", "MUN", "BES", "IST"]},
  "wnba": {"year": "2027", "months": ["MAY 7", "JUN 3", "JUN 29"], "monthSubs": ["COMETS OPEN VS LIBERTY", "COMMISSIONER'S CUP STARTS", "CUP FINAL"], "teams": 15, "games": 50},
  "ahly": {"years": ["2025", "2026"], "hs": 111, "as": 82, "final": "VS FERROVIÁRIO DE MAPUTO · CAIRO"},
}
HOOK = {
  "A": {"hist": "historic", "steph": "Steph", "and9": "And nine", "nine": "nine straight wins", "here": "Here's your week"},
  "B": {"wild": "wildest", "steph": "Steph Curry just", "mil": "Milwaukee just", "here": "Here's your week"},
  "C": {"follow": "If you follow", "miss": "cannot afford"},
}
BODY = [
  {"id": "bucks", "type": "bucks", "at": "Start with the money", "accent": "#C9A24D", "tin": {"type": "panelUp", "dur": 0.3, "color": "#00471B"},
   "cues": {"m15": "15 million and", "two": "two first-round", "picks": "first-round picks", "cap": "salary cap"}, "quiet": [["m15", "two"]]},
  {"id": "curryRank", "type": "curryRank", "at": "Now Curry", "accent": "#FFC72C", "tin": {"type": "diagonal", "dur": 0.32, "color": "#FFC72C"},
   "cues": {"night": "one night", "toronto": "Toronto", "olaj": "Olajuwon then", "der": "DeRozan 15th"}},
  {"id": "curry15", "type": "curry15", "at": "15th on the all-time", "light": True, "accent": "#1D428A", "tin": {"type": "bloom", "dur": 0.26, "x": 50, "y": 30},
   "cues": {"q0": "15th on the", "q1": "scoring list@end"}, "quiet": [["q0", "q1"]]},
  {"id": "curryMil", "type": "curryMil", "at": "Two days later", "accent": "#FFC72C", "tin": {"type": "slide", "dur": 0.26},
   "cues": {"mil": "in Milwaukee", "p31": "31 points"}},
  {"id": "boston", "type": "boston", "at": "Boston has won", "accent": "#FFFFFF", "tin": {"type": "panel", "dur": 0.3, "color": "#007A33"},
   "cues": {"won": "has won nine", "tatum": "Jayson Tatum", "p35": "35 on Detroit", "det": "Detroit"}},
  {"id": "giannis", "type": "giannis", "at": "Giannis in a Miami", "accent": "#F9A01B", "tin": {"type": "diagonal", "dur": 0.34, "color": "#C8102E"},
   "cues": {"p33": "33 points", "reb": "10 rebounds", "blk": "six blocks", "rim": "the rim"}},
  {"id": "zvezdaScore", "type": "zvezdaScore", "at": "Things got even", "accent": "#FFFFFF", "tin": {"type": "push", "dur": 0.3},
   "cues": {"red": "Red Star beat", "beat": "beat Besiktas", "by40": "by 40", "biggest": "The biggest EuroLeague"}},
  {"id": "zvezdaAssists", "type": "zvezdaAssists", "at": "with 37 assists-0.1", "accent": "#FFFFFF", "tin": {"type": "split", "dur": 0.26},
   "cues": {"short": "one short of"}},
  {"id": "milano", "type": "milano", "at": "And Milan", "accent": "#D7141A", "tin": {"type": "panel", "dur": 0.3, "color": "#D7141A"},
   "cues": {"seven": "seven straight wins", "since": "since"}},
  {"id": "wnba", "type": "wnba", "at": "Over in the WNBA", "accent": "#FA4616", "tin": {"type": "iris", "dur": 0.3, "x": 50, "y": 40},
   "cues": {"year": "the 2027 schedule", "sched": "schedule is out", "out": "is out", "teams": "15 teams"}},
  {"id": "comets", "type": "comets", "at": "Houston Comets-0.12", "accent": "#FA4616", "tin": {"type": "bloom", "dur": 0.26, "x": 50, "y": 40},
   "cues": {"back": "are back and", "games": "50 games"}},
  {"id": "ahly", "type": "ahly", "at": "And finally Al", "accent": "#D9B45A", "tin": {"type": "panelUp", "dur": 0.3, "color": "#7A0E14"},
   "cues": {"champs": "African champions", "b2b": "back-to-back", "score": "111 points"}},
  {"id": "close", "type": "close", "at": "One minute", "accent": "#C9A24D", "tin": {"type": "iris", "dur": 0.3, "x": 50, "y": 45},
   "cues": {"world": "The world of", "every": "Every week", "follow": "Follow E2A"}},
]
HL = ["Curry", "Olajuwon", "Hakeem", "15", "$15", "fifteen-million-dollar", "15th", "two", "31", "nine", "Tatum", "35", "Giannis", "33", "10",
      "six", "40", "37", "record", "seven", "2027", "50", "111", "back-to-back", "Milwaukee", "Boston", "Milan", "DeRozan", "Comets", "Ahly",
      "wildest", "E2A"]
# Trial edits: each hook version gets its own transitions, camera and subtitle look (owner: trials MUCH different).
EDIT = {"A": {}, "B": {"camera": "push", "captions": "plate"}, "C": {"camera": "punch", "captions": "caps"}}
TIN = {"B": ["iris", "slide", "panel", "bloom", "panelUp", "push", "diagonal", "split", "iris", "panel", "slide", "push", "bloom"],
       "C": ["split", "push", "iris", "diagonal", "bloom", "panelUp", "slide", "panel", "diagonal", "iris", "push", "split", "bloom"]}
import copy
for k, cues in HOOK.items():
    src = {"episode": {"series": "E2A WEEKLY", "number": "001", "version": "V004", "hook": k, "period": "DEC 14–20, 2026", "data": DATA},
           "fps": 30, "tail": 1.0, "min_duration": 0,
           "captions": {"max_words": 4, "max_chars": 24, "highlight": HL},
           "scenes": [{"id": "hook", "type": "hook", "variant": k, "at": 0, "accent": "#C9A24D", "cues": cues,
                       "quiet": [["start0", "hist"]] if k == "A" else []}] + BODY}
    src["episode"]["edit"] = EDIT[k]
    if k in TIN:
        src["scenes"] = [src["scenes"][0]] + copy.deepcopy(BODY)
        for sc, ty in zip(src["scenes"][1:], TIN[k]):
            sc["tin"] = {**sc.get("tin", {}), "type": ty}
    if k == "A":
        src["scenes"][0]["cues"]["start0"] = "A fifteen-million-dollar"
    json.dump(src, open(f"episode.src.{k}.json", "w"), indent=1, ensure_ascii=False)
print("ok")
