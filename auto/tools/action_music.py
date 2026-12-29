"""Original energetic promo music made in code, with IMPACT HITS on given times (app changes in a promo).
User 2026-12-29 on the first spy track: "Background music mai maza nai". This one is punchier: 120 BPM 4/4,
A minor i-VI-III-VII (Am F C G) offbeat supersaw stabs, pulsing sub bass, punchy kick + clap, 16th hats,
an ORIGINAL 4-bar lead hook (pluck with echo), a riser + boom + crash on every hit time, drums drop for half a beat
before each hit. No samples, no copied melody.
Usage: python3 tools/action_music.py <out.wav> <seconds> [hit,hit,...]"""
import sys, subprocess, numpy as np
from scipy.signal import lfilter
SR = 44100; BPM = 120; BEAT = 60 / BPM; S16 = BEAT / 4
N = lambda m: 440 * 2 ** ((m - 69) / 12)
def lp(x, k):  # one-pole low-pass, k in (0,1]
    return lfilter([k], [1, k - 1], x)
def hp(x, k): return x - lp(x, k)
def env(n, a=0.003, d=0.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def saw(f, n, ph=0.0):
    t = np.arange(n) / SR; return 2 * ((t * f + ph) % 1) - 1
def supersaw(m, dur, d=0.18):
    n = int(dur * SR); x = sum(saw(N(m) * (1 + c), n, r) for c, r in ((-0.012, .1), (-0.005, .4), (0, .7), (0.006, .2), (0.013, .9)))
    return lp(x / 5, 0.18) * env(n, 0.004, d)
def kick():
    n = int(0.42 * SR); t = np.arange(n) / SR; f = 45 + 110 * np.exp(-t * 32)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16); x[:int(0.004 * SR)] += np.random.uniform(-.6, .6, int(0.004 * SR))
    return np.tanh(1.8 * x)
def clap():
    n = int(0.35 * SR); t = np.arange(n) / SR; z = hp(np.random.uniform(-1, 1, n), 0.25)
    e = sum(np.exp(-np.maximum(0, t - o) / 0.012) * (t >= o) for o in (0, .011, .022)) / 2 + 0.5 * np.exp(-t / 0.11)
    return lp(z, 0.5) * e + 0.35 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR); z = hp(np.random.uniform(-1, 1, n), 0.7); return z * env(n, 0.0005, 0.09 if open_ else 0.014)
def pluck(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = 0.6 * saw(N(m), n) + 0.4 * np.sign(np.sin(2 * np.pi * N(m) * 2.0 * t)) * 0.5
    k = 0.05 + 0.5 * np.exp(-t / 0.08)  # filter closes over time
    y = np.empty(n); a = 0.0
    step = 64
    for i in range(0, n, step):  # block-wise time-varying filter (fast enough)
        seg = x[i:i + step]; kk = k[i]; zi = [a * (1 - kk)]
        out, zf = lfilter([kk], [1, kk - 1], seg, zi=zi); y[i:i + step] = out; a = out[-1]
    return y * env(n, 0.002, 0.35)
def boom():
    n = int(2.6 * SR); t = np.arange(n) / SR; f = 32 + 70 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9)
    c = lp(hp(np.random.uniform(-1, 1, n), 0.3), 0.6) * np.exp(-t / 0.7) * 0.5
    return np.tanh(1.5 * (s + c))
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; p = t / dur
    z = np.random.uniform(-1, 1, n); x = lp(z, 0.02 + 0.5 * p ** 2) if False else None
    out = np.empty(n); a = 0.0; step = 256
    for i in range(0, n, step):
        kk = 0.02 + 0.55 * (i / n) ** 2; seg = z[i:i + step]
        o, _ = lfilter([kk], [1, kk - 1], seg, zi=[a * (1 - kk)]); out[i:i + step] = o; a = o[-1]
    tone = np.sin(2 * np.pi * np.cumsum(300 + 1500 * p ** 2) / SR) * 0.25
    return (out + tone) * p ** 2.2

PROG = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]  # Am F C G (root, triad)
# original hook: (16th index in a 4-bar phrase, midi, length in 16ths)
HOOK = [(0, 76, 2), (3, 76, 1), (4, 79, 2), (6, 76, 2), (10, 74, 2), (12, 72, 3),
        (16, 72, 2), (19, 72, 1), (20, 76, 2), (22, 77, 2), (26, 76, 2), (28, 72, 3),
        (32, 72, 2), (35, 72, 1), (36, 76, 2), (38, 79, 2), (42, 81, 2), (44, 79, 3),
        (48, 79, 2), (51, 77, 1), (52, 76, 2), (54, 74, 2), (56, 72, 2), (58, 71, 2), (60, 69, 4)]

def main(out, secs, hits):
    np.random.seed(11); L = int((secs + 3) * SR); mix = np.zeros((L, 2))
    def put(x, t, pan=0.0, g=1.0):
        i = int(t * SR)
        if i >= L or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(L, i + len(x)); x = x[: j - i] * g
        mix[i:j, 0] += x * (1 - max(0, pan)); mix[i:j, 1] += x * (1 + min(0, pan))
    hits = sorted(h for h in hits if 0 < h < secs)
    start_full = hits[0] if hits else 4 * BEAT * 2
    def near_hit(t): return any(h - 0.5 * BEAT <= t < h for h in hits)
    K, C, H, HO = kick(), clap(), hat(), hat(True)
    nb = int(secs / (4 * BEAT)) + 2
    for b in range(nb):
        t0 = b * 4 * BEAT; root, tri = PROG[b % 4]; full = t0 >= start_full - 1e-6
        # pad: soft chord bed always (intro too)
        put(supersaw(tri[0] + 12, 4 * BEAT, 1.6) + supersaw(tri[1] + 12, 4 * BEAT, 1.6) + supersaw(tri[2] + 12, 4 * BEAT, 1.6), t0, 0.1, 0.05 if full else 0.09)
        for s in range(16):
            t = t0 + s * S16
            if near_hit(t) or not full:
                if not full and s % 4 == 0: put(H, t, 0.3, 0.12)
                continue
            if s % 4 == 0: put(K, t, 0, 0.95)
            if s in (4, 12): put(C, t, -0.05, 0.55)
            put(HO if s % 4 == 2 else H, t, 0.35, 0.16 if s % 4 == 2 else (0.10 if s % 2 else 0.07))
            if s % 2 == 0:  # pulsing bass (8ths), octave jump on the 'and'
                m = root - 12 + (12 if s % 4 == 2 else 0); n = int(S16 * 1.8 * SR); tt = np.arange(n) / SR
                x = 0.8 * np.sin(2 * np.pi * N(m - 12 if s % 4 == 0 else m - 12) * tt) + 0.5 * lp(saw(N(m), n), 0.12)
                put(np.tanh(1.4 * x) * env(n, 0.003, 0.12), t, 0, 0.42)
            if s % 4 == 2:  # offbeat supersaw stab
                put(sum(supersaw(m + 12, S16 * 1.6, 0.09) for m in tri), t, -0.15, 0.2)
        if full:  # lead hook, every 4 bars, from the second phrase of full section on
            ph = int((t0 - start_full) / (4 * BEAT) + 1e-6)
            if ph >= 0:
                q = ph % 4
                for s16, m, ln in HOOK:
                    if q * 16 <= s16 < (q + 1) * 16:
                        t = t0 + (s16 - q * 16) * S16
                        if near_hit(t): continue
                        p = pluck(m, ln * S16 + 0.25); put(p, t, -0.2, 0.17); put(p, t + 3 * S16, 0.35, 0.06)  # dotted echo
    for h in hits:
        put(riser(2.0), h - 2.0, 0, 0.22); put(boom(), h, 0, 0.75)
    if hits: put(boom(), secs - 2.4, 0, 0.6)
    mix = mix[: int(secs * SR)]
    n = len(mix); fade = (np.minimum(1, np.arange(n) / (SR * 0.5)) * np.minimum(1, (n - np.arange(n)) / (SR * 1.8)))[:, None]
    mix *= fade; mix /= np.max(np.abs(mix)) * 1.05
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-af", "acompressor=threshold=-12dB:ratio=3:attack=5:release=120,aecho=0.7:0.5:60:0.10,loudnorm=I=-14:TP=-1.2", out], stdin=subprocess.PIPE)
    p.stdin.write(mix.astype(np.float32).tobytes()); p.stdin.close(); p.wait(); print("OK", out)

if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else [])
