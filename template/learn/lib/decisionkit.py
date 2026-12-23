#!/usr/bin/env python3
"""E2A BASKETBALL DECISION ENGINE v1 (reusable, 2026-12-14, pilot E2A Originals EP04 The Triangle Offense).

ONE possession, SEVERAL answers. A `Decision` owns:
  * a STEM: one function that builds the shared part of the possession (alignment, entry, the moment of the choice) on
    any playkit Play subclass. It is called once per branch on a fresh play, so every branch starts from the SAME
    deterministic state (same players, spots, orientation, ball, timing) - not three formations that only look alike;
  * the FORK: the play time of the choice (a mark set by the stem, e.g. the post catch);
  * BRANCHES: one function per defensive reaction -> offensive answer, appended after the fork on its own copy.
Each written play carries `branch: {group, read, result, fork, offenceSharedUntil, defence, answer}` (the same contract
as scripts/test-branches.mts, which compares two plays) and `decision: {...}` with the declared teaching events
(defensive decision -> offensive reaction -> advantage -> opportunity) that the edit and the graphics read.
tools/decision_validate.py checks N branches at once: identical stem up to the fork (<= 3 mm, ball included), the
branches really differ after it, every declared pass lane is clear of defenders at the release, every declared cutter
corridor is clear when the cutter uses it, no defender stands frozen while the ball is live, and the declared result
matches the ball events.

Reuse (E2A Learn / Originals): Pick and Roll coverages, Spain PnR, Hammer, Chicago, zone offense, Post Split, rotations:
    D = Decision('tri', stem=build_stem, fork_mark='post_c', make=lambda pid, title: MyPlay(pid, title))
    D.branch('stay', 'STAY HOME', build_stay, result='jumper', defence='X5 alone on the post', answer='1v1')
    plays = D.build()        # {pid: play dict}; D.write(out_dir)
"""
import copy, json, os

from playkit import ball_rules, r3


class Decision:
    def __init__(self, group, stem, fork_mark, make, title=''):
        self.group, self.stem, self.fork_mark, self.make, self.title = group, stem, fork_mark, make, title
        self.branches = []

    def branch(self, key, label, fn, result, defence, answer, advantage='', opportunity='', offence_shared_until=None):
        """fn(play, fork_time, info) appends this branch's events after the fork and returns a dict of extra marks / teaching
        events (keys: defence_t, reaction_t, advantage_t, opportunity_t, lanes, corridors). offence_shared_until: play time
        until which the OFFENCE is still identical to the other branches (only the defence has read); default = fork."""
        self.branches.append(dict(key=key, label=label, fn=fn, result=result, defence=defence, answer=answer, advantage=advantage,
                                  opportunity=opportunity, osu=offence_shared_until))
        return self

    def build(self, post=None):
        out = {}
        for i, b in enumerate(self.branches):
            pid = f'{self.group}-{b["key"]}'
            p = self.make(pid, f'{self.title} | {b["label"]}')
            info = self.stem(p) or {}
            fork = p.marks[self.fork_mark]
            ev = b['fn'](p, fork, info) or {}
            p.finish(end=ev.get('end'))
            d = p.to_dict()
            if post:
                post(d)
            ball_rules(d)
            d['branch'] = {'group': self.group, 'read': b['key'], 'index': i, 'label': b['label'], 'result': b['result'], 'fork': r3(fork),
                           'offenceSharedUntil': r3(b['osu'] if b['osu'] is not None else ev.get('offence_shared_until', fork)),
                           'defence': b['defence'], 'answer': b['answer']}
            d['decision'] = {'engine': 'E2A Basketball Decision Engine v1 (learn/lib/decisionkit.py)', 'group': self.group, 'fork': r3(fork),
                             'stem': info.get('stem', ''), 'events': {k: v for k, v in ev.items() if k.endswith('_t')},
                             'lanes': ev.get('lanes', []), 'corridors': ev.get('corridors', []), 'frozenOk': ev.get('frozen_ok', []),
                             'advantage': b['advantage'], 'opportunity': b['opportunity'], 'branches': [x['key'] for x in self.branches]}
            out[pid] = d
        return out

    def write(self, out_dir, post=None):
        plays = self.build(post)
        for pid, d in plays.items():
            json.dump(d, open(os.path.join(out_dir, pid + '.json'), 'w'), indent=1)
        return plays
