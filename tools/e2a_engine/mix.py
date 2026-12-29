"""E2A Sports Engine: sound of a film. The mixer of the padel studio (tools/padel/mix.py) with one change: its smoothing filter runs over the Fourier transform, which gives the same
numbers in a fraction of the time. A film without a voice is allowed.

    python3 tools/e2a_engine/mix.py film.audio.json <audio dir> out.wav [--stems dir]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'padel'))
import mix  # noqa: E402


def smooth(x, ms):
    n = max(1, int(mix.SR * ms / 1000))
    k = np.hanning(n + 2)[1:-1]
    y = np.pad(x, n, mode='edge')
    L = 1 << int(np.ceil(np.log2(len(y) + n)))
    a = (n - 1) // 2
    return np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(k / k.sum(), L), L)[a:a + len(y)][n:-n]


if __name__ == '__main__':
    if len(sys.argv) == 2 and sys.argv[1] == '--check':
        x = np.random.default_rng(1).random(20000)
        print('largest difference to the original filter', max(np.abs(smooth(x, m) - mix.smooth(x, m)).max() for m in (3, 8, 20)))
    else:
        mix.smooth = smooth
        mix.main()
