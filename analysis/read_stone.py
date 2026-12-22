"""Turns the 37 signs on the Seikilos stone into a note table and a playable melody.
Writes data/notes.csv and media/melody.wav."""
import csv, os, wave
import numpy as np
from notes import NOTES, SIGN, NAME, LINES
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
EIGHTH_S = 0.38                       # tempo used in the film (one eighth = 0.38 s)
TPS = 192 / EIGHTH_S                  # MIDI ticks per second (384 per quarter)

def table():
    rows = []
    for i, (n, s, d, (x, y)) in enumerate(NOTES, 1):
        line = next(k for k, L in enumerate(LINES, 1) if L[0] <= s < L[1])
        rows.append(dict(n=i, line=line, sign=SIGN[n] or '?', pitch=NAME[n], midi=n,
                         start_s=round(s / TPS, 3), dur_s=round(d / TPS, 3), beats=d // 192, stone_x=x, stone_y=y))
    return rows

def lyre(f, dur, sr, rng):
    n = int(sr * (dur + 1.5)); p = int(sr / f); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p]; buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    env = np.ones(n); k = int(sr * (dur + 0.12)); env[k:] = np.exp(-np.arange(n - k) / (sr * 0.3))
    return y * env

def main():
    rows = table()
    with open(os.path.join(ROOT, 'data', 'notes.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    sr = 22050; rng = np.random.default_rng(1); total = rows[-1]['start_s'] + rows[-1]['dur_s'] + 1.6
    out = np.zeros(int(sr * total))
    for r in rows:
        s = lyre(440 * 2 ** ((r['midi'] - 69) / 12), r['dur_s'], sr, rng); i = int(r['start_s'] * sr)
        out[i:i + len(s)] += s[:len(out) - i]
    out = out / np.abs(out).max() * 0.9
    with wave.open(os.path.join(ROOT, 'media', 'melody.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype('<i2').tobytes())
    from collections import Counter
    c = Counter(r['pitch'] for r in rows)
    print(f'{len(rows)} notes, {total - 1.6:.1f} s at one eighth = {EIGHTH_S} s')
    print('most used pitches:', c.most_common(3))
    for k, L in enumerate(LINES, 1):
        print(f'line {k}: ' + ' '.join(r['pitch'] for r in rows if r['line'] == k) + f'   | {L[2]} — {L[3]}')

if __name__ == '__main__':
    main()
