import numpy as np, wave
from notes import NOTES
SR = 48000; T = 32.0; N = int(SR * T); t = np.arange(N) / SR; rng = np.random.default_rng(5)
EIGHTH = 0.38; S0 = 8.2; TPS = 192 / EIGHTH; SEND = S0 + 9216 / TPS
out = np.zeros(N)
def lp(x, k): ker = np.ones(k) / k; return np.convolve(x, ker, 'same')
def add(sig, st, g=1.0):
    i = int(st * SR); j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * g
def lyre(f, dur):
    n = int(SR * (dur + 2.2)); p = int(SR / f); buf = rng.uniform(-1, 1, p); buf = lp(buf, 3)
    y = np.zeros(n); dec = 0.996
    for i in range(n):
        y[i] = buf[i % p]; buf[i % p] = dec * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    env = np.ones(n); k = int(SR * (dur + 0.15)); env[k:] = np.exp(-np.arange(n - k) / (SR * 0.35))
    return y * env
cache = {}
for n, s, d, p in NOTES:
    f = 440 * 2 ** ((n - 69) / 12); dur = d / TPS
    key = (n, round(dur, 3))
    if key not in cache: cache[key] = lyre(f, dur)
    add(cache[key], S0 + s / TPS, 0.5)
# soft drone on A and E under the song
dr = (np.sin(2 * np.pi * 110 * t) + 0.6 * np.sin(2 * np.pi * 164.8 * t) + 0.3 * np.sin(2 * np.pi * 220 * t))
out += dr * 0.035 * np.clip((t - S0 + 0.8) / 1.5, 0, 1) * np.clip((SEND + 1.5 - t) / 1.5, 0, 1)
# stone grinding while it turns (0-4.6 s)
x = np.arange(int(SR * 4.6)) / SR; n = lp(rng.standard_normal(len(x)), 30) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * x))
add(n * np.sin(np.pi * x / 4.6) ** 0.6, 0.6, 0.9)
# room tone
out += lp(rng.standard_normal(N), 120) * 0.03
# scan ticks 4.7-6.1
x = np.arange(int(SR * 0.04)) / SR; tick = np.sin(2 * np.pi * 2400 * x) * np.exp(-x / 0.006)
for k in range(37): add(tick, 6.5 + 1.2 * k / 36, 0.12)
# hit on "They're notes."
x = np.arange(int(SR * 1.5)) / SR
add(np.sin(2 * np.pi * (60 * np.exp(-x * 3) + 40) * x) * np.exp(-x / 0.4), 7.5, 0.6)
# verdict: low boom + last chord
x = np.arange(int(SR * 4.5)) / SR
add(np.sin(2 * np.pi * (50 * np.exp(-x * 1.2) + 30) * x) * np.exp(-x / 1.2), 27.2, 0.6)
for f in (110, 164.8, 220, 277.2, 329.6): add(lyre(f, 2.5) * 0.9, 27.25 + 0.05 * (f > 200), 0.35)
# simple reverb
ir_n = int(SR * 2.2); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / (SR * 0.45)); ir[0] = 0
wet = np.fft.irfft(np.fft.rfft(out, 2 * N) * np.fft.rfft(ir, 2 * N))[:N]
out = out + wet / np.abs(wet).max() * np.abs(out).max() * 0.35
out = np.tanh(out * 1.4); out = out / np.abs(out).max() * 0.89
with wave.open('sound.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype('<i2').tobytes())
print('ok')
