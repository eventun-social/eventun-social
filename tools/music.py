#!/usr/bin/env python3
"""EVENTUN music engine: a new, original, royalty-free track for every reel.

make_track(path, seconds, style, seed, cuts)
  style: one of STYLES (23 very different moods) or auto. festive=True adds soft sleigh bells to any style (December).
  seed:  any string (use the date) -> different key, chords, melody, drum groove every day
  cuts:  scene change times in seconds -> riser before and impact on every cut, synced to the video
Stereo 44.1 kHz WAV with reverb, sidechain ducking and soft mastering.
"""
import hashlib, math, wave
import numpy as np
from scipy.signal import lfilter, fftconvolve, butter

SR = 44100
STYLES = {
    #            bpm   mode     swing  drums      bass    harmony   lead     extras
    "house":    (124, "minor", 0.00, "four",     "pluckbass", "stab", "arp",   ["sidechain"]),
    "edm":      (128, "minor", 0.00, "four",     "saw",   "supersaw", "lead",  ["sidechain", "drop"]),
    "trap":     (140, "minor", 0.00, "trap",     "808",   "pad",    "bell",   []),
    "funk":     (112, "minor", 0.12, "funk",     "slap",  "stab",   "pluck",  []),
    "synthwave":(100, "minor", 0.00, "backbeat", "octave","supersaw","arp",   []),
    "lofi":     (84,  "major", 0.18, "lofi",     "sine",  "keys",   "keys",   ["crackle"]),
    "dreampop": (96,  "major", 0.00, "backbeat", "sine",  "pad",    "bell",   []),
    "afro":     (108, "minor", 0.08, "afro",     "pluckbass","keys", "pluck", []),
    "jingle":   (122, "major", 0.10, "backbeat", "walk",  "keys",   "bell",   ["sleigh"]),
    "sleigh":   (132, "major", 0.00, "four",     "octave","stab",   "bell",   ["sleigh", "sidechain"]),
    "disco":    (118, "minor", 0.00, "disco",    "octave", "strings", "brass", []),
    "dnb":      (172, "minor", 0.00, "dnb",      "808",   "pad",     "pluck",  []),
    "reggaeton":(94,  "minor", 0.00, "reggaeton","808",   "stab",    "marimba",[]),
    "latin":    (104, "minor", 0.05, "afro",     "walk",  "piano",   "brass",  []),
    "chiptune": (138, "major", 0.00, "four",     "chip",  "chiparp", "chip",   []),
    "swing":    (150, "major", 0.30, "brush",    "walk",  "piano",   "brass",  []),
    "heist":    (100, "minor", 0.20, "brush",    "walk",  "pizz",    "whistle",[]),
    "epic":     (90,  "minor", 0.00, "toms",     "saw",   "strings", "brass",  []),
    "musicbox": (92,  "major", 0.00, "none",     "sine",  "strings", "musicbox",[]),
    "gospel":   (106, "major", 0.15, "backbeat", "walk",  "organ",   "piano",  []),
    "tropical": (106, "major", 0.00, "four",     "sine",  "piano",   "marimba",["sidechain"]),
    "phonk":    (130, "minor", 0.00, "trap",     "slap",  "pad",     "cowbell",[]),
    "nye":      (126, "major", 0.00, "four",     "saw",   "supersaw","lead",  ["sidechain", "drop"]),
}
PROG = {"major": [[0, 4, 5, 3], [5, 3, 0, 4], [0, 5, 3, 4], [3, 4, 0, 5], [0, 3, 4, 3]],
        "minor": [[0, 5, 2, 6], [0, 3, 5, 4], [0, 6, 5, 6], [5, 6, 0, 0], [0, 4, 5, 3]]}
SCALE = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10]}

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def env(n, a=0.005, d=0.2, s=0.0, r=0.05, hold=None):
    t = np.arange(n) / SR; e = np.ones(n)
    e = np.where(t < a, t / max(a, 1e-4), e)
    dd = np.clip((t - a) / max(d, 1e-4), 0, 1)
    e = np.where(t >= a, 1 - (1 - s) * dd, e)
    if hold is not None:
        rel = np.clip((t - hold) / max(r, 1e-4), 0, 1); e = e * (1 - rel)
    return e

def lp(x, cutoff, order=2):
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), "low"); return lfilter(b, a, x)

def hp(x, cutoff, order=2):
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), "high"); return lfilter(b, a, x)

def saw(f, n, phase=0.0):
    t = np.arange(n) / SR; return 2 * ((f * t + phase) % 1.0) - 1

def sq(f, n): return np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR))

# ---------------- instruments ----------------
def kick(n=int(0.35 * SR), punch=1.0):
    t = np.arange(n) / SR; f = 45 + 110 * np.exp(-t * 32)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    x[:200] += np.random.default_rng(1).standard_normal(200) * 0.25 * punch
    return np.tanh(1.6 * x)

def clap(rng, n=int(0.25 * SR)):
    t = np.arange(n) / SR; noise = rng.standard_normal(n)
    e = np.exp(-t * 18) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0) * (t < 0.03))
    return hp(noise, 900) * e * 0.8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.3

def hat(rng, open_=False):
    n = int((0.16 if open_ else 0.04) * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-t * (14 if open_ else 90)) * 0.5

def shaker(rng):
    n = int(0.09 * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 5000) * np.sin(np.pi * np.clip(t / 0.09, 0, 1)) * 0.35

def sleighbell(rng):
    n = int(0.22 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(5):
        o = int(k * 0.012 * SR); f = rng.uniform(5200, 7800)
        x[o:] += np.sin(2 * np.pi * f * t[: n - o]) * np.exp(-t[: n - o] * 35)
    return hp(x + 0.3 * rng.standard_normal(n) * np.exp(-t * 40), 3500) * 0.35

def bell(f, n):
    t = np.arange(n) / SR; mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 3)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.8) * 0.5

def pluck(f, n, bright=3000):
    x = saw(f, n) * env(n, 0.002, 0.25, 0.0)
    return lp(x, bright) * 0.6

def keys(f, n):
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)) * env(n, 0.004, 0.9, 0.25)
    return x * (1 + 0.15 * np.sin(2 * np.pi * 5 * t)) * 0.35

def pad(f, n):
    x = sum(saw(f * d, n, ph) for d, ph in [(1, 0), (1.006, .3), (0.994, .6), (2.002, .1)]) / 4
    return lp(x, 1800) * env(n, 0.35, 0.5, 0.8, 0.4, hold=n / SR - 0.4) * 0.3

def supersaw(f, n):
    x = sum(saw(f * (1 + d), n, ph) for d, ph in [(0, 0), (.008, .2), (-.008, .5), (.015, .7), (-.015, .9)]) / 5
    return lp(x, 4200) * env(n, 0.01, 0.3, 0.7, 0.1, hold=n / SR - 0.1) * 0.32

def stab(f, n):
    x = (saw(f, n) + saw(f * 1.005, n, .5)) / 2
    return lp(x, 2600) * env(n, 0.003, 0.18, 0.0) * 0.5

def lead(f, n):
    t = np.arange(n) / SR; vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    x = 0.6 * saw(f, n) + 0.4 * sq(f, n) * 0.5
    x = np.interp(np.arange(n) * vib, np.arange(n), x)
    return lp(x, 3800) * env(n, 0.01, 0.2, 0.6, 0.08, hold=n / SR - 0.08) * 0.35

def piano(f, n):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.6 + k)) / k ** 1.3 for k in range(1, 7)) * env(n, 0.003, 9, 1, 0.08, hold=n / SR - 0.08) * 0.42

def strings(f, n):
    t = np.arange(n) / SR; ph = 2 * np.pi * f * t + 0.12 * np.sin(2 * np.pi * 5.3 * t)
    x = sum(np.sin(k * ph * d) / k for k in range(1, 8) for d in (1, 1.003)) / 2
    return lp(x, 2600) * env(n, 0.12, 0.3, 0.85, 0.2, hold=n / SR - 0.2) * 0.3

def pizz(f, n):
    t = np.arange(n) / SR; return lp(saw(f, n), 1700) * np.exp(-t * 13) * 0.95

def organ(f, n):
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in [(0.5, .5), (1, 1), (2, .6), (3, .35), (4, .25)])
    return x * (1 + 0.12 * np.sin(2 * np.pi * 6.5 * t)) * env(n, 0.01, 0.2, 0.8, 0.06, hold=n / SR - 0.06) * 0.2

def chip(f, n): return np.where((f * np.arange(n) / SR) % 1 < 0.25, 1.0, -1.0) * env(n, 0.002, 0.25, 0.3, 0.02, hold=n / SR - 0.02) * 0.2

def brass(f, n):
    t = np.arange(n) / SR; x = saw(f, n) + saw(f * 1.004, n, .4)
    return (lp(x, 1200) * (1 - np.exp(-t * 25)) + lp(x, 3800) * np.exp(-t * 7)) * env(n, 0.02, 0.2, 0.7, 0.07, hold=n / SR - 0.07) * 0.28

def whistle(f, n):
    t = np.arange(n) / SR; return np.sin(2 * np.pi * 2 * f * t + 0.25 * np.sin(2 * np.pi * 5.5 * t)) * env(n, 0.05, 0.2, 0.8, 0.08, hold=n / SR - 0.08) * 0.32

def marimba(f, n):
    t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.4 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 22)) * 0.75

def musicbox(f, n):
    t = np.arange(n) / SR; return (np.sin(4 * np.pi * f * t) * np.exp(-t * 3.2) + 0.35 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 9)) * 0.5

def cowbell(f, n):
    t = np.arange(n) / SR; return hp(sq(f, n) + sq(f * 1.48, n), 600) * np.exp(-t * 9) * 0.28

def tom(f=85, n=int(0.6 * SR)):
    t = np.arange(n) / SR; return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t * 20))) / SR) * np.exp(-t * 6))

HARMONY = dict(pad=pad, supersaw=supersaw, strings=strings, organ=organ, stab=stab, keys=keys, piano=piano, pizz=pizz, chiparp=chip)
LEADS = dict(bell=bell, lead=lead, pluck=pluck, keys=keys, brass=brass, whistle=whistle, marimba=marimba, musicbox=musicbox, chip=chip, cowbell=cowbell, piano=piano)

def bassnote(kind, f, n, rng):
    t = np.arange(n) / SR
    if kind == "808":
        g = f * (1 + 0.6 * np.exp(-t * 25)); x = np.sin(2 * np.pi * np.cumsum(g) / SR) * env(n, 0.003, 1.2, 0.5, 0.1, hold=n / SR - 0.1)
        return np.tanh(2.2 * x) * 0.55
    if kind in ("saw", "octave"):
        x = lp(saw(f, n), 900) * env(n, 0.004, 0.25, 0.5, 0.05, hold=n / SR - 0.05); return np.tanh(1.5 * x) * 0.5
    if kind == "slap":
        x = lp(saw(f, n) + 0.5 * sq(f, n), 1400) * env(n, 0.002, 0.15, 0.2, 0.04, hold=n / SR - 0.04); return np.tanh(2 * x) * 0.45
    if kind == "chip": return (2 * np.abs(saw(f * 2, n)) - 1) * env(n, 0.002, 0.2, 0.6, 0.02, hold=n / SR - 0.02) * 0.5
    if kind == "pluckbass":
        return np.tanh(2 * lp(saw(f, n), 700) * env(n, 0.003, 0.2, 0.0)) * 0.5
    return np.sin(2 * np.pi * f * t) * env(n, 0.01, 0.3, 0.6, 0.06, hold=n / SR - 0.06) * 0.55  # sine / walk

def reverb(x, secs=1.6, mix=0.22, seed=5):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = np.random.default_rng(seed).standard_normal(n) * np.exp(-t * 4.2); ir = lp(ir, 6000); ir /= np.sqrt(np.sum(ir ** 2))
    return x + mix * fftconvolve(x, ir)[: len(x)]

# ---------------- arrangement ----------------
CHRISTMAS = ("jingle", "sleigh", "musicbox", "swing", "gospel")  # festive on their own

def make_track(path, seconds, style="auto", seed="eventun", cuts=(), festive=False):
    h = int(hashlib.sha256(f"{seed}|{style}".encode()).hexdigest(), 16)
    rng = np.random.default_rng(h % (2 ** 32))
    if style not in STYLES:
        style = list(STYLES)[h % len(STYLES)]
    bpm, mode, swing, drums, bass_k, harm_k, lead_k, extras = STYLES[style]
    bpm += int(rng.integers(-4, 5)); beat = 60 / bpm; step = beat / 4
    root = 45 + int(rng.integers(0, 12))           # key
    prog = PROG[mode][int(rng.integers(0, len(PROG[mode])))]
    scale = SCALE[mode]
    N = int(seconds * SR) + SR
    ML = np.zeros(N); MR = np.zeros(N); BASS = np.zeros(N); DR = np.zeros(N); duck = np.ones(N)

    def put(buf, x, t0, pan=0.0):
        s = int(t0 * SR)
        if s >= N or s < 0: return
        e = min(N, s + len(x)); seg = x[: e - s]
        if buf == "music":
            ML[s:e] += seg * (1 - pan); MR[s:e] += seg * (1 + pan)
        elif buf == "bass": BASS[s:e] += seg
        else: DR[s:e] += seg

    def tstep(i):  # time of 16th step i with swing
        return i * step + (swing * step if i % 2 == 1 else 0)

    steps = int(seconds / step) + 1
    if festive and "sleigh" not in extras: extras = extras + ["softsleigh"]
    # story arc: sparse start, full groove from cut 1, breakdown before the payoff (second to last cut), full finale
    cc = sorted(c for c in cuts if 0.5 < c < seconds - 0.3)
    arc = len(cc) >= 4
    lift = cc[0] if arc else 0.0
    brk = (cc[-3], cc[-2]) if arc else (-1.0, -1.0)
    sparse = lambda t: t < lift - 0.02 or brk[0] - 0.02 <= t < brk[1] - 0.02
    bar_steps = 16
    chord_of = lambda i: prog[(i // bar_steps) % 4]
    deg = lambda d, octv=0: root + scale[d % 7] + 12 * (d // 7) + 12 * octv
    # drum grooves (16 steps): k=kick s=snare/clap h=hat o=open hat
    G = {"four": dict(k=[0, 4, 8, 12], s=[4, 12], h=[2, 6, 10, 14], o=[]),
         "trap": dict(k=[0, 7, 10], s=[8], h=list(range(0, 16, 2)), o=[]),
         "funk": dict(k=[0, 3, 10], s=[4, 12], h=list(range(16)), o=[14]),
         "backbeat": dict(k=[0, 8, 10], s=[4, 12], h=list(range(0, 16, 2)), o=[]),
         "lofi": dict(k=[0, 7, 10], s=[4, 12], h=[0, 2, 4, 6, 8, 10, 12, 14], o=[]),
         "disco": dict(k=[0, 4, 8, 12], s=[4, 12], h=[0, 3, 4, 7, 8, 11, 12, 15], o=[2, 6, 10, 14]),
         "dnb": dict(k=[0, 10], s=[4, 12], h=list(range(0, 16, 2)), o=[7]),
         "reggaeton": dict(k=[0, 4, 8, 12], s=[3, 6, 11, 14], h=list(range(0, 16, 2)), o=[]),
         "brush": dict(k=[0, 8], s=[4, 12], h=[0, 4, 7, 8, 12, 15], o=[]),
         "toms": dict(k=[0], s=[], h=[], o=[]), "none": dict(k=[], s=[], h=[], o=[]),
         "afro": dict(k=[0, 6, 10], s=[3, 11], h=[0, 3, 4, 7, 8, 11, 12, 15], o=[])}[drums]
    kk = kick(); intro = 0.6  # drums enter after a tiny intro
    for i in range(steps):
        t0 = tstep(i); p = i % 16
        if t0 < intro and p not in (0,): continue
        if "softsleigh" in extras and p % 4 == 0: put("drums", sleighbell(rng) * 0.45, t0)
        if sparse(t0):  # only a light pulse, so the drop hits harder
            if p % 4 == 2 and drums != "none": put("drums", hat(rng) * 0.5, t0)
            continue
        if drums == "toms" and p in (0, 3, 6, 8, 11, 12, 14): put("drums", tom(70 if p % 8 == 0 else 105) * 0.7, t0)
        if p in G["k"]:
            put("drums", kk, t0)
            d0 = int(t0 * SR); dl = int(0.18 * SR)
            if d0 < N: duck[d0:d0 + dl] = np.minimum(duck[d0:d0 + dl], np.linspace(0.35, 1, len(duck[d0:d0 + dl])))
        if p in G["s"]: put("drums", clap(rng) * (0.45 if drums == "brush" else 1), t0)
        if p in G["h"]: put("drums", hat(rng) * (0.6 + 0.4 * rng.random()), t0)
        if p in G["o"]: put("drums", hat(rng, True), t0)
        if drums == "trap" and p in (13, 14, 15) and rng.random() < 0.5: put("drums", hat(rng) * 0.6, t0 + step / 2)
        if "sleigh" in extras and p % 2 == 0: put("drums", sleighbell(rng) * (0.9 if p % 4 == 0 else 0.6), t0)
        if drums in ("lofi", "afro", "funk") and p % 2 == 1: put("drums", shaker(rng), t0)
    # bass
    for i in range(0, steps, 2 if bass_k in ("walk", "slap", "pluckbass", "octave", "chip") else 4):
        p = i % 16; t0 = tstep(i); c = chord_of(i)
        if sparse(t0) or (drums == "none" and p % 8): continue
        if bass_k == "808" and p not in (0, 7, 10): continue
        note = deg(c, -1)
        if bass_k == "octave" and (i // 2) % 2: note += 12
        if bass_k == "walk": note = deg(c + [0, 2, 4, 2][(p // 4) % 4], -1)
        dur = (2 if bass_k in ("walk", "slap", "pluckbass", "octave") else 4) * step * (3 if bass_k == "808" else 0.95)
        put("bass", bassnote(bass_k, hz(note), int(dur * SR), rng), t0)
    # harmony
    for bar in range(int(steps / 16) + 1):
        t0 = tstep(bar * 16); c = prog[bar % 4]; chord = [deg(c), deg(c + 2), deg(c + 4)]
        if harm_k in ("pad", "supersaw", "strings", "organ"):
            for m in chord: put("music", HARMONY[harm_k](hz(m), int(16 * step * SR)), t0, pan=rng.uniform(-.3, .3))
        else:
            if harm_k == "chiparp":
                for q in range(0, 16): put("music", chip(hz(chord[q % 3] + 12), int(step * SR)) * 0.6, t0 + q * step, pan=0.3 * (-1) ** q)
                continue
            hits = {"stab": [0, 6, 10], "piano": [0, 3, 6, 10, 12], "pizz": [0, 4, 6, 10, 14]}.get(harm_k, [0, 8])
            for hpos in hits:
                for m in chord: put("music", HARMONY[harm_k](hz(m + 12), int(4 * step * SR)), t0 + hpos * step, pan=rng.uniform(-.25, .25))
    # lead / melody (motif repeats every 2 bars, varies on the 3rd)
    motif = [(int(rng.integers(0, 16)), int(rng.choice([0, 2, 4, 7, 9, 4, 2]))) for _ in range(int(rng.integers(4, 8)))]
    motif = sorted(set(motif))
    for i in range(intro and 16 or 0, steps):
        p = i % 32; t0 = tstep(i); c = chord_of(i)
        if lead_k == "arp":
            if i % 2 == 0:
                m = deg(c + [0, 2, 4, 7][(i // 2) % 4], 1); put("music", pluck(hz(m), int(1.8 * step * SR), 4200) * 0.8, t0, pan=0.35 * math.sin(i))
            continue
        for (ps, d) in motif:
            if p == ps or p == ps + 16:
                m = deg(c + d, 1 if lead_k != "keys" else 0)
                if (i // 32) % 2 == 1 and p == ps + 16: m += 2 if mode == "major" else 3
                f = hz(m); n = int((3 if lead_k in ("bell", "musicbox", "whistle", "piano") else 2) * step * SR)
                x = LEADS[lead_k](f, n)
                put("music", x * 0.9, t0, pan=rng.uniform(-.2, .2))
    if "sidechain" in extras: ML *= duck; MR *= duck
    # risers & impacts on scene cuts
    fx = np.zeros(N)
    for c in cuts:
        if c <= 0.5 or c >= seconds - 0.3: continue
        if arc and c not in (cc[0], cc[-2]):  # ordinary cut: one small accent that differs per track, so tracks do not all sound alike
            n = int(0.5 * SR); t = np.arange(n) / SR
            hit = [tom(95, n) * 0.35, hp(rng.standard_normal(n), 5000) * np.exp(-t * 9) * 0.12, bell(hz(root + 24), n) * 0.4, pizz(hz(root + 12), n) * 0.5][h % 4]
            s = int(c * SR); e = min(N, s + n); fx[s:e] += hit[: e - s]; continue
        rl = min(1.4, c - 0.2); rn = int(rl * SR); t = np.arange(rn) / SR
        riser = hp(rng.standard_normal(rn), 1500) * (t / rl) ** 2 * 0.2
        s = int((c - rl) * SR); fx[s:s + rn] += riser[: max(0, min(rn, N - s))]
        boom = kick(int(0.9 * SR), 1.4) * 0.8 + hp(rng.standard_normal(int(0.9 * SR)), 3000) * np.exp(-np.arange(int(0.9 * SR)) / SR * 6) * 0.25
        s = int(c * SR); e = min(N, s + len(boom)); fx[s:e] += boom[: e - s]
    if "crackle" in extras:
        cr = np.zeros(N); idx = rng.integers(0, N, int(seconds * 25)); cr[idx] = rng.uniform(-.3, .3, len(idx)); fx += lp(cr, 5000)
    wl = reverb(ML, mix=0.28, seed=5); wr = reverb(MR, mix=0.28, seed=9)
    BASS = hp(BASS, 38); DR = hp(DR, 30)
    pres = lambda x: x + 0.35 * hp(lp(x, 5000), 1500)  # phone-speaker presence lift
    left = pres(1.35 * wl) + 0.62 * BASS + 0.9 * DR + fx
    right = pres(1.35 * wr) + 0.62 * BASS + 0.9 * DR + fx
    st = np.stack([left, right], 1)[: int(seconds * SR)]
    st = st - np.mean(st, 0)
    st = np.tanh(1.1 * st / (np.percentile(np.abs(st), 99.2) + 1e-9)) * 0.92
    fi = int(0.05 * SR); fo = int(1.0 * SR)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]; st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    return style, bpm, root

if __name__ == "__main__":
    import sys
    st = sys.argv[1] if len(sys.argv) > 1 else "auto"
    print(make_track(sys.argv[2] if len(sys.argv) > 2 else "/tmp/t.wav", 14, st, "test", [3.0, 7.0, 11.0]))
