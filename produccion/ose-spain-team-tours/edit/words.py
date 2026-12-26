"""Word timings (local to each take, from pocketsphinx forced alignment, verified by Whisper base/small) -> global words.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
fr = lambda t: int(t * T.FPS + 0.5)
LOCAL = {
 'A01': [("What",0.00,0.27),("if",0.27,0.37),("your",0.37,0.55),("team's",0.55,1.08),("next",1.08,1.38),("basketball",1.38,1.79),("experience",1.79,2.48),("was",2.48,2.78),("thousands",2.78,3.38),("of",3.38,3.50),("kilometers",3.50,4.07),("away",4.07,4.30),("from",4.30,4.54),("home?",4.54,4.78)],
 'A02': [("The",0.00,0.21),("best",0.21,0.45),("way",0.45,0.63),("for",0.63,0.84),("a",0.84,0.87),("team",0.87,1.05),("to",1.05,1.16),("grow",1.16,1.49),("is",1.49,1.62),("to",1.62,1.70),("leave",1.70,1.95),("home,",1.95,2.26),("face",2.26,2.58),("new",2.58,2.72),("opponents,",2.72,3.30),("and",3.62,3.78),("experience",3.78,4.30),("a",4.30,4.35),("new",4.35,4.72),("basketball",4.72,5.15),("culture.",5.15,5.79)],
 'A03': [("That's",0.00,0.32),("the",0.32,0.41),("reason",0.41,0.77),("why",0.77,1.08),("we",1.36,1.50),("created",1.50,1.97),("the",1.97,2.27),("E2A",2.27,2.82),("Spain",3.22,3.63),("Team",3.63,3.84),("Tours.",3.84,4.27)],
 'A04': [("Training",0.00,0.45),("camps,",0.45,0.98),("games",1.31,1.56),("against",1.56,1.77),("the",1.77,1.83),("Spanish",1.83,2.15),("teams,",2.15,2.60),("and",2.60,2.73),("an",2.73,2.81),("international",2.81,3.33),("competition.",3.33,3.91)],
 'A05': [("Every",0.12,0.33),("team",0.33,0.46),("is",0.46,0.56),("different,",0.56,1.02),("so",1.02,1.23),("we",1.23,1.35),("design",1.35,1.62),("each",1.62,1.78),("program",1.78,2.19),("around",2.27,2.67),("your",2.67,2.79),("players.",2.79,3.35)],
 'A06': [("Because",0.11,0.39),("the",0.39,0.48),("best",0.48,0.83),("basketball",0.83,1.26),("experiences",1.26,1.81),("aren't",1.81,2.08),("just",2.08,2.38),("about",2.38,2.58),("becoming",2.58,2.90),("better",2.90,3.14),("players.",3.14,3.75)],
 'A07': [("They're",0.00,0.30),("about",0.30,0.67),("becoming",0.67,1.20),("a",1.20,1.30),("better",1.30,1.59),("team.",1.59,1.88)],
 'A08': [("Bring",0.06,0.35),("your",0.35,0.47),("team",0.47,0.65),("to",0.65,0.75),("Spain.",0.75,1.11)],
}
def build():
    words = []
    for take, t in T.VOICE:
        st = fr(t) / T.FPS
        for w, a, b in LOCAL[take]:
            words.append(dict(text=w, start=round(st + a, 3), end=round(st + b, 3), take=take))
    return words
if __name__ == '__main__':
    W = build()
    json.dump(W, open('/tmp/ose/edit/words.json', 'w'), indent=0)
    for take, t in T.VOICE: print(take, fr(t)/T.FPS)
    print(len(W), 'words; last ends', W[-1]['end'])
