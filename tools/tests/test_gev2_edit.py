#!/usr/bin/env python3
"""Tests of the editing layer's Python tools (flash meter, placing of stems). Run: python3 tools/tests/test_gev2_edit.py"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2'))
import flash  # noqa: E402


def clip(fn, n=90):
    return np.array([[fn(f)] * 60 for f in range(n)], np.float32)


class Flash(unittest.TestCase):
    def most(self, y):
        return flash.worst(flash.changes(y), 30)[0]

    def test_still_and_noise(self):
        self.assertEqual(self.most(clip(lambda f: 0.3)), 0)
        self.assertEqual(self.most(clip(lambda f: 0.3 + 0.04 * np.sin(f))), 0)

    def test_one_flash_is_two_changes(self):
        self.assertEqual(self.most(clip(lambda f: 0.2 + (0.6 * np.exp(-(f - 40) / 4) if f >= 40 else 0))), 2)

    def test_strobe_fails(self):
        self.assertGreater(self.most(clip(lambda f: 0.1 if (f // 3) % 2 else 0.6)), 6)

    def test_slow_fade_is_one_change(self):
        self.assertLessEqual(self.most(clip(lambda f: 0.05 + 0.6 * f / 90)), 1)

    def test_cut_is_one_change(self):
        self.assertEqual(self.most(clip(lambda f: 0.1 if f < 45 else 0.5)), 1)

    def test_small_area_does_not_count(self):
        y = clip(lambda f: 0.2)
        y[:, :10] = np.where((np.arange(90) // 3 % 2)[:, None] == 1, 0.8, 0.1)
        self.assertEqual(self.most(y), 0)

    def test_letters_that_travel_are_movement(self):
        y = clip(lambda f: 0.1)
        for f in range(90):
            y[f, (np.arange(20) + 3 * f) % 60] = 0.8       # a third of the screen is white, somewhere else in every frame
        self.assertLessEqual(self.most(y), 1)

    def test_two_bright_pictures_do_not_flash(self):
        self.assertEqual(self.most(clip(lambda f: 0.85 if (f // 3) % 2 else 1.0)), 0)


class Audio(unittest.TestCase):
    def test_level_length_and_place(self):
        with tempfile.TemporaryDirectory() as d:
            src, out, spec = f'{d}/tone.wav', f'{d}/out.wav', f'{d}/a.json'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=d=8:c=pink:a=0.2:r=48000:seed=3', src], check=True)
            Path(spec).write_text(json.dumps({'duration': 6, 'start': 0, 'total': 6, 'lufs': -14, 'tp': -1, 'tracks': [{'src': src, 'from': 1, 'at': 1.0, 'fadeOut': 0.5}]}))
            r = json.loads(subprocess.run([sys.executable, str(R / 'tools/gev2/audio_finish.py'), spec, out], capture_output=True, text=True, check=True, env={**os.environ, 'OMP_NUM_THREADS': '1'}).stdout.strip().splitlines()[-1])
            self.assertAlmostEqual(r['lufs'], -14, delta=1.0)
            self.assertLessEqual(r['true_peak'], -0.9)
            pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
            self.assertEqual(len(pcm), 6 * 48000)
            self.assertLess(np.abs(pcm[:47000]).max(), 1e-4)      # silence before `at`
            self.assertGreater(np.abs(pcm[60000:96000]).max(), 0.05)

    def test_repeated_bars_join_without_overlap(self):
        """two parts of one file (`dur`) one after the other: the first stops where the second begins"""
        sys.path.insert(0, str(R / 'tools/gev2'))
        import audio_finish
        with tempfile.TemporaryDirectory() as d:
            src, out = f'{d}/two.wav', f'{d}/out.wav'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=f=300:d=4:r=48000', '-f', 'lavfi', '-i', 'sine=f=1200:d=4:r=48000', '-filter_complex', '[0][1]concat=n=2:v=0:a=1', src], check=True)
            audio_finish.place({'duration': 4, 'tracks': [{'src': src, 'from': 5, 'at': 0, 'dur': 2, 'fadeIn': 0.006, 'fadeOut': 0.01}, {'src': src, 'from': 1, 'at': 2, 'fadeIn': 0.006, 'fadeOut': 0.1}]}, out)
            pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
            high = lambda a, b: (lambda q, f: q[np.abs(f - 1200) < 30].max() / q[np.abs(f - 300) < 30].max())(np.abs(np.fft.rfft(pcm[int(a * 48000):int(b * 48000)])), np.fft.rfftfreq(int(b * 48000) - int(a * 48000), 1 / 48000))
            self.assertGreater(high(0.5, 1.9), 50)       # only the second half of the file
            self.assertLess(high(2.1, 3.5), 0.02)        # only the first half


@unittest.skipUnless((Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')) / 'gev2-spain.anim.json').exists() and (R / 'template/node_modules').exists(), 'needs the baked plays and node_modules')
class Sheets(unittest.TestCase):
    def test_demo_edit_follows_the_rules(self):
        """the demo is made of real plays and passes the lint of the exporter"""
        with tempfile.TemporaryDirectory() as d:
            spec = subprocess.run([sys.executable, str(R / 'tools/gev2/edit_sheets.py'), 'spec', 'demo'], capture_output=True, text=True, check=True).stdout
            Path(f'{d}/demo.json').write_text(spec)
            r = subprocess.run(['node', 'scripts/gev2-export.mjs', f'{d}/demo.json', f'{d}/x.mp4', '--lint'], cwd=R / 'template', capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr[-800:])
            self.assertIn(' 0 findings', r.stdout)

    def test_blocking_finds_names_that_do_not_exist(self):
        """blocking sheet: the demo has no problem; an unknown event and an unknown layer are reported with their frame"""
        with tempfile.TemporaryDirectory() as d:
            e = json.loads(subprocess.run([sys.executable, str(R / 'tools/gev2/edit_sheets.py'), 'spec', 'demo'], capture_output=True, text=True, check=True).stdout)
            run = lambda x: (Path(f'{d}/e.json').write_text(json.dumps(x)), json.loads(subprocess.run(['node', 'scripts/gev2-block.mjs', f'{d}/e.json', '45'], cwd=R / 'template', capture_output=True, text=True, check=True).stdout))[1]
            good = run(e)
            self.assertEqual(good['problems'], [])
            word = good['frames'][0]['words'][0]['q']                    # World Type solved through the camera: inside the safe area, centred
            left, right = min(p[0] for p in word[:2]), max(p[0] for p in word[:2])
            self.assertGreaterEqual(left, good['safe']['x0'])
            self.assertLessEqual(right, good['safe']['x1'])
            self.assertAlmostEqual((left + right) / 2, 270, delta=4)
            bad = run({**e, 'layers': [{'type': 'options', 't0': 3, 't1': 4, 'args': {'event': 'no-such-event'}}, {'type': 'tittle', 't0': 0, 't1': 1}]})
            self.assertEqual({p['layer'] for p in bad['problems']}, {'options', 'tittle'})
            for k in e['shots'][1]['camera']:                            # the second picture looks away from the ball
                k['rig']['target'][0] += 9
            self.assertIn('cut ballMatch', {p['layer'] for p in run(e)['problems']})

    def test_sheet_pictures_are_frames_of_one_edit(self):
        """every proof of a sheet shows its own element: the picked frame lies in the right shot and carries the right transition or layer"""
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, 'MODE': 'jobs', 'OUT': d, 'SERVE': f'{d}/bundle'}
            os.makedirs(f'{d}/plates')
            for n in ('tac', 'dec', 'zone', 'ham', 'hero'):
                Path(f'{d}/plates/{n}.jpg').write_bytes(b'x')
            for kind, key in (('layers', 'layers'), ('transitions', 'trans')):
                subprocess.run([sys.executable, str(R / 'tools/gev2/edit_sheets.py'), kind], env=env, capture_output=True, text=True, check=True)
                job = json.loads(Path(f'{d}/_{kind}.json').read_text())
                Path(f'{d}/e.json').write_text(json.dumps(job['props']))
                r = json.loads(subprocess.run(['node', 'scripts/gev2-block.mjs', f'{d}/e.json', ','.join(job['pick'])], cwd=R / 'template', capture_output=True, text=True, check=True).stdout)
                self.assertEqual(r['problems'], [])
                self.assertEqual(len(r['frames']), len(job['pick']))
                for f in r['frames']:
                    o = Path(job['pick'][str(f['f'])])
                    if kind == 'layers':
                        self.assertEqual(f[key], [o.stem], f"frame {f['f']}")
                    else:                                           # 00 = picture A, the last file = picture B, between them the transition
                        inside = 0 < int(o.stem) < max(int(Path(q).stem) for q in job['pick'].values() if Path(q).parent == o.parent)
                        self.assertEqual(f.get(key), o.parent.name if inside else None, f"frame {f['f']} {o}")

    def test_segments_cover_the_piece_once(self):
        """the exporter splits a piece without a gap or an overlap and goes on where it stopped"""
        with tempfile.TemporaryDirectory() as d:
            spec = subprocess.run([sys.executable, str(R / 'tools/gev2/edit_sheets.py'), 'spec', 'demo'], capture_output=True, text=True, check=True).stdout
            Path(f'{d}/demo.json').write_text(spec)
            plan = lambda: [json.loads(Path(x).read_text()) for x in subprocess.run(['node', 'scripts/gev2-export.mjs', f'{d}/demo.json', f'{d}/x.mp4', '--plan', '--segment', '50'], cwd=R / 'template', capture_output=True, text=True, check=True).stdout.split() if x.endswith('.json')]
            a = plan()
            self.assertEqual([f for j in a for f in range(j['from'], j['to'] + 1)], list(range(a[-1]['to'] + 1)))
            for f in range(0, 70):
                Path(f'{d}/x.mp4.frames/f{f:05d}.jpg').write_bytes(b'x')
            b = plan()
            self.assertEqual((b[0]['from'], b[-1]['to']), (70, a[-1]['to']))
            # a changed edit: only the pictures the change can touch are gone (here the last shot; the pictures of the first shots stay)
            for f in range(70, a[-1]['to'] + 1):
                Path(f'{d}/x.mp4.frames/f{f:05d}.jpg').write_bytes(b'x')
            e = json.loads(spec)
            e['shots'][-1]['style'] = 'whiteLab' if e['shots'][-1].get('style') != 'whiteLab' else 'signatureV2'
            Path(f'{d}/demo.json').write_text(json.dumps(e))
            c = [json.loads(x.read_text()) for x in (Path(q) for q in self.export(d, '--plan', '--segment', '50').stdout.split('\n') if q.endswith('.json'))]
            n = round(e['shots'][-1].get('duration', 5) * 30)
            self.assertEqual((c[0]['from'], c[-1]['to']), (a[-1]['to'] + 1 - n, a[-1]['to']))
            # every second picture: the rest of the film is there already, so only even frames of the last shot are asked for
            q = [json.loads(Path(x).read_text()) for x in self.export(d, '--plan', '--step', '2').stdout.split('\n') if x.endswith('.json')]
            want = [int(f) for j in q for f in j['pick']]
            self.assertTrue(want and all(f % 2 == 0 and f >= c[0]['from'] for f in want))
            # another engine: the exporter does not mix, unless it is told that the pictures are still right
            os.makedirs(f'{d}/b')
            Path(f'{d}/b/bundle.js').write_text('new')
            self.assertEqual(self.export(d, '--plan', '--serve', f'{d}/b').returncode, 4)
            self.assertEqual(self.export(d, '--plan', '--keep', '--serve', f'{d}/b').returncode, 0)

    @staticmethod
    def export(d, *a):
        return subprocess.run(['node', 'scripts/gev2-export.mjs', f'{d}/demo.json', f'{d}/x.mp4', *a], cwd=R / 'template', capture_output=True, text=True)


class WaitingSlot(unittest.TestCase):
    """a job that waits in the queue for the lock: decides what to do when its turn comes (no browser is started in these cases)"""
    def run_job(self, **job):
        with tempfile.TemporaryDirectory() as d:
            for f in job.pop('there', []):
                Path(d, f'f{f:05d}.jpg').touch()
            Path(d, 'job.json').write_text(json.dumps({'dir': d, 'ext': 'jpg', 'props': {}, 'serveUrl': '-', **job}))
            r = subprocess.run(['node', 'scripts/gev2-export.mjs', '--worker', f'{d}/job.json'], cwd=R / 'template', capture_output=True, text=True)
            return r.returncode, r.stdout

    def test_leaves_at_once_when_it_is_too_late(self):
        self.assertEqual(self.run_job(sets=[[0, 2]], until=1), (0, 'too late: nothing rendered\n'))

    def test_nothing_left_in_any_list(self):
        self.assertEqual(self.run_job(sets=[[0, 2], [4]], there=[0, 2, 4]), (0, 'pictures: there already\n'))


class Motion(unittest.TestCase):
    """the moving sketch (edit_motion.py): which shot a frame of the film shows, and the house lights"""
    def setUp(self):
        import edit_motion
        self.M = edit_motion
        self.TL = {'slots': [{'i': 0, 'from': 0, 'n': 30}, {'i': 1, 'from': 20, 'n': 30}, {'i': 2, 'from': 40, 'n': 30}],
                   'trans': [{'i': 0, 'from': 20, 'n': 10, 'type': 'whip'}, {'i': 1, 'from': 40, 'n': 10, 'type': 'goldSweep'}], 'total': 70}

    def test_whip_shows_one_shot_and_changes_in_the_middle(self):
        p = self.M.picks(self.TL, [19, 20, 24, 25, 29, 30], 30)
        self.assertEqual([[k for k, _ in on] for on, _ in p], [[0], [0], [0], [1], [1], [1]])
        self.assertAlmostEqual(p[3][0][0][1], 5 / 30)         # seconds of the clip, not of the film

    def test_sweep_needs_both_pictures(self):
        p = self.M.picks(self.TL, [39, 40, 49, 50], 30)
        self.assertEqual([[k for k, _ in on] for on, _ in p], [[1], [1, 2], [1, 2], [2]])
        self.assertTrue(0 < p[1][1] < p[2][1] < 1)

    def test_house_lights(self):
        s = {'house': [{'at': 0, 'key': 0.0}, {'at': 1, 'key': 0.0}, {'at': 1.5, 'key': 1.0}]}
        self.assertEqual([round(self.M.key(s, c), 2) for c in (0, 1, 1.25, 1.5, 9)], [0, 0, 0.5, 1, 1])
        self.assertEqual(self.M.key({}, 3), 1)


if __name__ == '__main__':
    unittest.main()
