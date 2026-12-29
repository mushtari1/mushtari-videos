"""Original spy-thriller background music, made in code (user 2026-12-29 wanted a 'Mission Impossible' feel; that theme is
copyrighted, so this is an ORIGINAL piece in the same genre: 5/4 bar (3+2), bongo-style percussion, staccato bass ostinato in
D minor with its own notes, string tremolo, diminished brass stabs, rising tension every 8 bars). No samples, no copied melody.
Usage: python3 tools/spy_music.py <out.mp3> [seconds]"""
import sys, subprocess, numpy as np
SR = 44100; BPM = 150; E = 60 / BPM / 2  # one eighth note
def env(n, a=0.004, d=0.12):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def tone(f, dur, kind="saw", d=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "saw": w = 2 * ((t * f) % 1) - 1
    elif kind == "sq": w = np.sign(np.sin(2 * np.pi * f * t))
    else: w = np.sin(2 * np.pi * f * t)
    return w * env(n, d=d)
def lp(x, k=0.15):  # one-pole low-pass
    y = np.empty_like(x); a = 0.0
    for i in range(len(x)): a += k * (x[i] - a); y[i] = a
    return y
def drum(f0, f1, dur, noise=0.2, d=0.09):
    n = int(dur * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t * 40)
    ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + noise * np.random.uniform(-1, 1, n)) * env(n, 0.001, d)
def hat(dur=0.05):
    n = int(dur * SR); x = np.random.uniform(-1, 1, n); x = x - lp(x, 0.6); return x * env(n, 0.0005, 0.015)
N = lambda m: 440 * 2 ** ((m - 69) / 12)
def main(out, secs=80):
    np.random.seed(7); L = int(secs * SR) + SR; mix = np.zeros((L, 2))
    def put(x, t, pan=0.0, g=1.0):
        i = int(t * SR); j = min(L, i + len(x)); x = x[: j - i] * g
        mix[i:j, 0] += x * (1 - max(0, pan)); mix[i:j, 1] += x * (1 + min(0, pan))
    bar = 10 * E
    # original bass ostinato (eighth index, midi note): 3+2 grouping, D minor with a chromatic lift every 2nd bar
    bassA = [(0, 38), (1, 38), (3, 41), (4, 38), (6, 36), (8, 38), (9, 40)]
    bassB = [(0, 38), (1, 38), (3, 41), (4, 43), (6, 44), (7, 43), (9, 41)]
    perc = [(0, "lo"), (2, "hi"), (3, "hi"), (5, "lo"), (6, "hi"), (8, "lo"), (9, "hi")]
    nbars = int(secs / bar) + 1
    for b in range(nbars):
        t0 = b * bar; sec = b // 8; inten = min(1.0, 0.55 + 0.12 * sec)
        for k in range(10): put(hat(), t0 + k * E, 0.35, 0.10 * inten * (1.3 if k in (0, 6) else 1))
        for k, w in perc:
            put(drum(420, 260, 0.18, 0.25) if w == "hi" else drum(230, 140, 0.22, 0.2), t0 + k * E, -0.3 if w == "hi" else 0.25, 0.32 * inten)
        if b % 2 == 0: put(drum(120, 48, 0.45, 0.05, 0.2), t0, 0, 0.6 * inten)
        for k, m in (bassA if b % 2 == 0 else bassB):
            x = lp(tone(N(m), E * 0.9, "saw", 0.09), 0.08) + 0.5 * tone(N(m - 12), E * 0.9, "sin", 0.12)
            put(x, t0 + k * E, 0, 0.55 * inten)
        # string tremolo pad (D + A, adds F every 4 bars)
        n = int(bar * SR); t = np.arange(n) / SR; trem = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 7.5 * t))
        pad = sum(np.sin(2 * np.pi * N(m) * t + 0.3 * np.sin(2 * np.pi * 5 * t)) for m in ([62, 69] + ([65] if b % 4 >= 2 else [])))
        put(lp(pad * trem, 0.2) * np.minimum(1, t / 0.3), t0, 0.15, 0.05 * inten)
        # diminished brass stab on the last group of every 2nd bar
        if b % 2 == 1:
            st = sum(lp(tone(N(m), E * 1.6, "saw", 0.25), 0.25) for m in (62, 65, 68, 74))
            put(st, t0 + 8 * E, -0.1, 0.16 * inten)
        # riser into each 8-bar section
        if b % 8 == 7:
            n = int(bar * SR); t = np.arange(n) / SR; f = 200 + 1800 * (t / bar) ** 2
            r = np.random.uniform(-1, 1, n) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR)
            put(lp(r, 0.25) * (t / bar) ** 2, t0, 0, 0.12)
    mix = mix[: int(secs * SR)]
    fade = np.minimum(1, np.arange(len(mix)) / (SR * 0.8))[:, None] * np.minimum(1, (len(mix) - np.arange(len(mix))) / (SR * 2))[:, None]
    mix *= fade; mix /= np.max(np.abs(mix)) * 1.12
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-af", "acompressor=threshold=-14dB:ratio=3,aecho=0.6:0.4:40:0.12", "-b:a", "192k", out], stdin=subprocess.PIPE)
    p.stdin.write(mix.astype(np.float32).tobytes()); p.stdin.close(); p.wait(); print("OK", out)
if __name__ == "__main__": main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 80)
