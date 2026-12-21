#!/usr/bin/env python3
"""V005 wave 2 (lessons2): FINAL scripts for E2AL-N03 / N05 / N06 = the academy specs (docs/e2a-learn/academy/lessons/,
branch v005/academy) with the narration adapted so it never contradicts the picture the engine can show, and the
storyboard re-pointed to plays that pass the generic 5 v 5 validator. Writes docs/e2a-learn/new-lessons/N0x_FINAL.md
and template/learn/episodes/E2AL-N0x/script.json (one continuous take, one tag, lines grouped by section).
  python3 docs/e2a-learn/new-lessons/wave2/make_final_specs.py      (repo root)
"""
import json, os, re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'docs/e2a-learn/academy/lessons')
OUT = os.path.join(ROOT, 'docs/e2a-learn/new-lessons')
EP = os.path.join(ROOT, 'template/learn/episodes')
TAG = 'calm, clear coaching tone'

# ------------------------------------------------------------------------------------------------ per-lesson changes
CH = {}
CH['N03'] = {
    'sections': {
        '3': "Here is a half-court possession. Watch the wing before the pass arrives. Before he catches, he scans. The ball. The help side. His own defender. Three short looks. That is a scan. Now freeze. On the floor we mark three things. The open space, in gold. The defenders' positions. And the teammate nobody is guarding closely.",
        '7': "Mistake one: looking only at the ball and the rim. You drive straight into a defender who was already there. Mistake two: deciding before the catch and never changing it. The closeout was already there, but he still took the planned shot. Mistake three: forcing a play when there is no advantage. Two defenders, one forced shot. Sometimes the smart play is the simple pass.",
        '8': "A full possession. The ball is swung to the wing. He scans before the catch. The corner defender has drifted into the paint. Space is in the corner. There is time, because that defender is far away. So the pass goes to the corner before the defense can recover. Simple. Fast. Correct.",
        '10': "You catch on the wing. Your defender is closing out, and the corner defender has dropped into the paint. Where is the space, and who is free? Pause and decide. The corner is open, and the corner player is free.",
    },
    'storyboard': [
        ('1', '1', 'High broadcast, basket-up, slow push-in', 'e2al17-game (opening, real speed)', 'Title "READING THE GAME"; three-word strip', 'SPACE · TIME · ADVANTAGE'),
        ('2', '2', 'Broadcast', 'e2al20-m-hold (catch, then look: too late)', 'Red ring on the late passer', 'DECIDING TOO LATE'),
        ('3', '3', 'Broadcast, then freeze top-down', 'e2al20-base until the catch', 'Scan rings (ball, help, own defender); gold space zone', 'SCAN BEFORE THE CATCH'),
        ('4', '4', 'Top-down tactical, freeze-frame steps', 'e2al20-base freeze at the catch, then the kick-out', 'Gold space zone; label per question', 'WHERE · HOW LONG · WHO'),
        ('5', '5', 'Mid-height behind the defender, slow motion', 'e2al20-ex2 (aggressive closeout, drive past his shoulder)', 'Ring on the closing defender; HIPS pin', 'READ HIPS AND FEET'),
        ('6', '6', 'High broadcast, one clip per picture', 'e2al38-c4-commit (2-on-1), e2al17-drv-extra (3-on-2 after help), e2al17-al5 (no advantage)', 'Number tag 2v1 / 3v2 / 5v5', 'THREE PICTURES'),
        ('7', '7', 'Broadcast', 'e2al20-m-into, learn-n03-predet-v005, learn-n03-force-v005', 'Red error label; red ring', 'BALL ONLY · PLANNED SHOT · FORCED'),
        ('8', '8', 'High broadcast, game speed then replay', 'learn-n03-game (new)', 'Gold corner space; pass dash', 'SPACE IN THE CORNER'),
        ('9', '9', 'Top-down static', 'learn-n03-game last frame', 'Three-question card', 'ASK THREE QUESTIONS'),
        ('10', '10', 'Freeze learn-n03-game at the catch', 'learn-n03-game', 'Question card; red ring on the corner defender', 'WHERE IS THE SPACE?'),
    ],
    'plays': ("- Reused (generic validator PASS, V005 wave 2): e2al17-game, e2al20-m-hold, e2al20-base, e2al20-ex2, e2al38-c4-commit, "
              "e2al17-drv-extra, e2al17-al5, e2al20-m-into.\n- NEW -v005 copies (originals untouched): learn-n03-predet-v005 (ball speed fix), "
              "learn-n03-force-v005 (forced shot marked contested).\n- New: learn-n03-game (corner defender drifted into the paint; swing, catch and "
              "pass to the corner).\n- Rejected: dm1-t4-angle and onemore-b-commit (drill plays, not 5 v 5), ti-m2m (shows a beaten defender, not "
              "\"no advantage\").\n"),
    'mistakes': ['Looking only at the ball and the rim.', 'Deciding before the catch and not changing the decision.',
                 'Forcing a play when there is no advantage.', 'Long stares that tell the defense where the pass will go.'],
}
CH['N05'] = {
    'sections': {
        '2': "Look at this catch. The player is standing straight up, turned to the passer, not to the basket. He is not ready to shoot. He is not ready to drive. His defender steps up and reaches. Now the only option is a safe pass back. One poor catch, and the offense lost a threat.",
        '3': "Here is a good catch. He is ready before the ball arrives, hands giving a target. He catches and faces the basket. The ball sits near his hip and chest, protected by his body. His eyes are up. From here, every option is open.",
        '4': "Now the decision. Read the distance of your defender. If he is far away, shoot. If he runs at you and is close, drive past him. If he arrives balanced, at an arm's length, keep the ball moving with a pass. The order matters. Look at the rim first, then the defender, then your teammates. Decide fast, because the defender is still moving.",
        '5': "Under FIBA rules, once you hold the ball, one foot must stay on the floor as the pivot foot. You may turn on it, step with the other foot, and turn again. That is a pivot. Use the front pivot to face the basket. Use the reverse pivot to protect the ball and see the other side. If you lift the pivot foot and put it down again before you start a dribble, that is travelling. Protect the ball with your body, away from the defender's hands.",
        '6': "Sometimes the defender sits in the driving lane. He gives you space but takes the drive away. Then the shot is open. Sometimes two defenders crowd you on the catch. Then a strong pivot away from their hands finds the open teammate. And sometimes a second defender comes to help on your drive. That means a teammate is free. Find him with a pass.",
        '7': "Mistake one: catching straight up, turned to the passer. You lose a full second getting ready. Mistake two: holding the ball away from your body, where the defender can reach it. Mistake three: lifting the pivot foot before the dribble. That is a travel.",
        '8': "A full possession. The wing gets ready before the pass. He catches on balance, facing the basket. His defender is late and far away. He rises and shoots in rhythm. On the next play, the same player catches, and this time the defender runs hard at him. One shot fake, one strong first step, and he drives past. Then a pull-up. Same catch, two different answers.",
    },
    'storyboard': [
        ('1', '1', 'Mid-height three-quarter on the ball', 'e2al16-triple (offensive side)', 'Title "TRIPLE THREAT"; three icons', 'THREE THREATS'),
        ('2', '2', 'Same camera', 'learn-n05-poor (new: upright catch, turned to the passer)', 'Red ring on the receiver', 'A POOR CATCH'),
        ('3', '3', 'Close tracking, slow motion through the catch', 'e2al20-ex1 until the catch', 'Gold ring; READY pin', 'READY BEFORE THE BALL'),
        ('4', '4', 'Broadcast, one clip per answer', 'e2al20-ex1 / e2al20-ex2 / e2al16-triple (shoot / drive / pass)', 'Distance ring around the defender', 'FAR · CLOSE · BALANCED'),
        ('5', '5', 'Low close-up on the feet', 'learn-n05-travel (new 5 v 5 picture) + e2al19-c10-pivot', 'Pivot-foot marker', 'PIVOT FOOT STAYS DOWN'),
        ('6', '6', 'Broadcast', 'learn-n05-ex3-v005, e2al19-c10-pivot, e2al20-ex4', 'Help arrow', 'READ THE DEFENDER'),
        ('7', '7', 'Broadcast, each error once', 'learn-n05-poor, learn-n05-travel', 'Red error label', 'STRAIGHT UP · EXPOSED · TRAVEL'),
        ('8', '8', 'High broadcast, real speed', 'e2al20-ex1 then learn-n05-fake-v005', 'Decision tag', 'SAME CATCH, TWO ANSWERS'),
        ('9', '9', 'Top-down static', 'Diagram over e2al20-ex1 last frame', 'Three-row decision table', 'READY · BALANCED · DECIDE'),
        ('10', '10', 'Freeze e2al20-ex2 at the catch', 'e2al20-ex2', 'Question card', 'SHOOT, DRIVE OR PASS?'),
    ],
    'plays': ("- Reused (generic validator PASS): e2al16-triple, e2al20-ex1, e2al20-ex2, e2al20-ex4, e2al19-c10-pivot.\n"
              "- NEW -v005 copies (originals untouched): learn-n05-fake-v005 (ball jump 28.3 m/s + contested pull-up fixed), "
              "learn-n05-ex3-v005 (pull-up 1.74 m -> open).\n- New: learn-n05-poor (poor catch), learn-n05-travel (FIBA Art. 25 footwork "
              "of rules4-travel in a 5 v 5 picture).\n- Rejected: e2al19-m1-pickup (it shows a dribble picked up too early, not a poor catch), "
              "rules4-travel as is (2-player rules demo).\n"),
    'mistakes': ['Catching straight up, turned to the passer.', 'Holding the ball away from the body.',
                 'Lifting the pivot foot before the dribble (travel).'],
}
CH['N06'] = {
    'sections': {
        '2': "Watch this defender. He stands too close and reaches for the ball. The dribbler attacks past his shoulder and goes by him. Now a teammate must leave his own man to help, and that man is open for the pass. One reach created a problem for the whole team.",
        '6': "Use direction. Force the dribbler toward the sideline and the baseline, away from the middle, or follow your team's rule. Show him one side with your body, and he will go there. If he stops his dribble, close the space and stay active. He cannot dribble again, so his options are shoot or pass. If he gets a step past you, do not reach from behind. Turn and run to get back in front, and know that your helper is coming.",
        '7': "Mistake one: reaching for the ball. You lose balance and give up the drive. Mistake two: arriving too fast and too close. One step, and he is past you. Mistake three: standing straight up. A high stance is a slow stance.",
        '8': "A full possession. The ball handler attacks from the top. The defender is at the right cushion, in a low stance. He shows the middle closed, so the dribbler goes toward the sideline. One slide, a drop-step on the crossover, and another slide. The dribbler picks up the ball near the sideline. The defender closes the space, hands up. A difficult pass back out. The defense is intact.",
    },
    'storyboard': [
        ('1', '1', 'Mid-height behind the defender', 'e2al16-stance', 'Title "GUARDING THE BALL"', 'ONE PLAYER STARTS THE DEFENSE'),
        ('2', '2', 'Broadcast', 'learn-n06-reach (new)', 'Red ring on the reaching defender', 'A REACH BREAKS THE DEFENSE'),
        ('3', '3', 'Top-down tactical', 'e2al16-stance freeze', 'Ball-to-basket line; cushion ring', 'PROTECT THE LINE'),
        ('4', '4', 'Low side view, slow motion', 'e2al16-stance + e2al16-footwork', 'Slide route', 'SLIDE, NEVER CROSS'),
        ('5', '5', 'Mid-height', 'e2al16-shooter vs e2al16-driver', 'Cushion ring; HIPS pin', 'WATCH THE HIPS'),
        ('6', '6', 'High broadcast', 'e2al16-influence, e2al16-driver, e2al16-footwork', 'Direction arrow', 'SHOW HIM ONE SIDE'),
        ('7', '7', 'Broadcast, each error once', 'learn-n06-reach, e2al16-m-overrun, e2al16-m-upright', 'Red error label', 'REACH · TOO CLOSE · STRAIGHT UP'),
        ('8', '8', 'High broadcast, real speed then replay', 'learn-n06-game (new)', 'Sideline zone tint', 'KEEP IT IN FRONT'),
        ('9', '9', 'Top-down static', 'learn-n06-game last frame', 'Checklist card', 'LINE · CUSHION · SLIDE'),
        ('10', '10', 'Freeze after the crossover', 'e2al16-footwork', 'Question card', 'REACH OR RUN?'),
    ],
    'plays': ("- Reused (generic validator PASS): e2al16-stance, e2al16-footwork, e2al16-shooter, e2al16-driver, e2al16-influence, "
              "e2al16-m-overrun, e2al16-m-upright.\n- New: learn-n06-reach (too close + reach, beaten, the help leaves a shooter), "
              "learn-n06-game (middle closed, slide, drop-step on the crossover, pick-up near the sideline).\n"
              "- Rejected: every dm1-* clip (1-on-1 drills: 1 O / 1-2 X, three with acceleration jerks > 22 m/s²), e2al54-* (full-court "
              "press, not the half-court basic).\n- Not shown as a clip: crossing the feet (the athlete rig cannot show it reliably): "
              "taught as an instruction in section 4 only.\n"),
    'mistakes': ['Reaching for the ball.', 'Arriving too fast and too close against a quick driver.', 'Standing straight up.',
                 'Reaching from behind after being beaten.'],
}

HDR = '| Scene | Section | Camera | Players / play | Overlays (max 2) | Caption |\n|---|---|---|---|---|---|\n'


def sentences(text):
    return [s.strip() for s in re.findall(r'[^.?!]+[.?!]', text)]


def lines_of(text, maxw=24):
    """group sentences into narration lines (each <= maxw words, except a single long sentence)"""
    out, cur = [], []
    for s in sentences(text):
        brk = s.startswith('Mistake ') or s in ('Two.', 'Three.')     # each mistake / picture starts its own line
        if cur and (brk or len(' '.join(cur + [s]).split()) > maxw):
            out.append(' '.join(cur))
            cur = []
        cur.append(s)
    if cur:
        out.append(' '.join(cur))
    return out


def build(n):
    src = open(os.path.join(SRC, f'{n}.md')).read()
    c = CH[n]
    t = src
    for num, body in c['sections'].items():
        t = re.sub(rf'(^### {num}\.[^\n]*\n)(.*?)(?=^### |^## )', lambda m: m.group(1) + body + '\n\n', t, flags=re.M | re.S)
    t = t.replace('- Status: READY_FOR_REVIEW (spec)', '- Status: READY_FOR_REVIEW (final script V005 wave 2; voice BLOCKED: no credits)')
    rows = ''.join(f'| {a} | {b} | {cam} | {pl} | {ov} | {cap} |\n' for a, b, cam, pl, ov, cap in c['storyboard'])
    t = re.sub(r'(^## Storyboard\n)(.*?)(?=^## )', lambda m: m.group(1) + HDR + rows + '\n', t, flags=re.M | re.S)
    t = re.sub(r'(^## Plays needed\n)(.*?)(?=^## )', lambda m: m.group(1) + c['plays'] + '\n', t, flags=re.M | re.S)
    t = re.sub(r'(^## Common mistakes\n)(.*?)(?=^## )', lambda m: m.group(1) + ''.join(f'- {x}\n' for x in c['mistakes']) + '\n', t, flags=re.M | re.S)
    t += ('\n## V005 wave 2 notes\n- Source: academy spec `docs/e2a-learn/academy/lessons/%s.md` (v005/academy). Narration changed only where the '
          'engine picture would contradict it (see `docs/e2a-learn/new-lessons/WAVE2_READY_FOR_VOICE.md`).\n'
          '- Plays: VALIDATED_AUTO + PENDING_HUMAN_REVIEW (coach). Animatic: EXPERIMENT. Lesson: BLOCKED (voice credits).\n' % n)
    open(os.path.join(OUT, f'{n}_FINAL.md'), 'w').write(t)
    # script.json from the final narration
    secs = dict(re.findall(r'^### (\d+)\.[^\n]*\n(.*?)(?=^### |^## )', t, re.M | re.S))
    lines, first = [], []
    for k in range(1, 11):
        first.append(len(lines))
        body = ' '.join(secs[str(k)].split())
        parts = [body]
        if k == 10 and 'Pause and decide.' in body:      # the answer is its own line, after a thinking pause
            q, a = body.split('Pause and decide.', 1)
            parts = [q + 'Pause and decide.', a.strip()]
        for part in parts:
            for ln in lines_of(part):
                lines.append([f'tag:{TAG}', ln])
    title = re.search(r'^# E2AL-\S+\s*[—-]\s*(.+)$', t, re.M).group(1).strip()
    sj = {'id': f'E2AL-{n}', 'title': title,
          'note': (f'E2A Learn {n} (V005 wave 2, lessons2). Final script = {n}_FINAL.md (academy spec adapted to the picture). '
                   'ONE continuous Nathaniel take (eleven_v4, no voice settings, one tag). Outro = standard E2AL-001 outro wav. '
                   'NOT GENERATED: no credits approved for this lesson.'),
          'flow': 'continuous', 'first_lines': first, 'lines': lines}
    d = os.path.join(EP, f'E2AL-{n}')
    os.makedirs(d, exist_ok=True)
    json.dump(sj, open(os.path.join(d, 'script.json'), 'w'), indent=1)
    # draft teaching pauses (seconds after line k), same scale as E2AL-N02 voice-cfg.json: applied only where the real take
    # has a measured silence (learn/tools/nlesson_voice.py); the placeholder timing uses them as they are
    pauses = {}
    for i in range(len(lines) - 1):
        nxt_first = (i + 1) in first
        sec = max(j for j, f0 in enumerate(first) if f0 <= i) + 1
        p = 1.3 if nxt_first else 0.5
        if sec == 7:
            p = 1.6                                   # each mistake clip plays out
        if sec == 8 and i == first[7]:
            p = 3.0                                   # game speed: the possession plays without words
        if sec == 10 and i == first[9]:
            p = 3.0                                   # pause and decide
        pauses[str(i)] = p
    k = n.lower()
    cfg = {'raw': f'v005-lessons2/{k}/take-raw.mp3', 'scribe': f'v005-lessons2/{k}/scribe-words.json', 'out': f'v005-lessons2/{k}/voice.wav',
           'lead': 4.0, 'outro_gap': 1.6, 'tail': 3.2, 'pauses': pauses,
           '_status': 'DRAFT pauses for the placeholder timing; the take does not exist (BLOCKED: voice credits)'}
    json.dump(cfg, open(os.path.join(d, 'voice-cfg.json'), 'w'), indent=1)
    words = sum(len(l[1].split()) for l in lines)
    chars = sum(len(l[1]) for l in lines)
    print(n, len(lines), 'lines', words, 'words', chars, 'chars', 'first', first)


if __name__ == '__main__':
    for n in ('N03', 'N05', 'N06'):
        build(n)
