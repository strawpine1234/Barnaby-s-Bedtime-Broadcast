"""Synthesize every sound in the game into assets/audio. No samples are used.

Run make_voices.ps1 first, then this with Blender's Python (it has numpy):
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" tools/make_audio.py

Loops are seamless because everything in them wraps around: noise is built from
its spectrum, tones complete whole cycles, and echoes are circular.
"""
import os
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "audio")
rng = np.random.default_rng(1986)


# --- Building blocks --------------------------------------------------------

def secs(s):
    return np.arange(int(s * SR)) / SR


def band(x, lo, hi, soft=0.35):
    """Circular band-pass with soft edges (in octaves)."""
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    g = 1 / (1 + np.exp(np.minimum(-np.log2(f / lo) / soft * 4, 500))) / (1 + np.exp(np.log2(f / hi) / soft * 4))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def noise(s, lo=20, hi=16000, tilt=0.0):
    """Noise that loops; tilt is dB per octave."""
    n = int(s * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 10)
    x = band(np.fft.irfft(spec * (f / 1000) ** (tilt / 6.02), n), lo, hi)
    return x / np.std(x)


def tone(s, freq, amp=1.0, phase=0.0):
    """A sine rounded to whole cycles so it loops."""
    return amp * np.sin(2 * np.pi * round(freq * s) / s * secs(s) + phase)


def wobble(s, lo, hi, rate):
    """Slow looping random movement between lo and hi."""
    x = noise(s, 0.01, rate)
    x = (x - x.min()) / (x.max() - x.min())
    return lo + (hi - lo) * x


def ease(x):
    """Fade the last third, so nothing is cut off while it still rings."""
    n = len(x) // 3
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return x


def modes(s, parts):
    """Struck object: (freq, decay seconds, amp) partials."""
    t = secs(s)
    return ease(sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + rng.uniform(0, 0.4)) for f, d, a in parts))


def env(s, attack, decay):
    t = secs(s)
    return ease(np.minimum(t / attack, 1) * np.exp(-np.maximum(t - attack, 0) / decay))


def glide(freqs, s):
    """Phase of a pitch that moves through evenly spaced points."""
    f = np.interp(np.linspace(0, 1, int(s * SR)), np.linspace(0, 1, len(freqs)), freqs)
    return 2 * np.pi * np.cumsum(f) / SR


def put(buf, x, at, gain=1.0, wrap=False):
    i = int(at * SR)
    if wrap:
        np.add.at(buf, (i + np.arange(len(x))) % len(buf), x * gain)
    else:
        n = min(len(x), len(buf) - i)
        if n > 0:
            buf[i:i + n] += x[:n] * gain
    return buf


def room(x, size=1.2, wet=0.35, lo=120, hi=3500, loop=False):
    """Echo of a big dead building: filtered, decaying noise."""
    ir = band(rng.standard_normal(int(size * SR)), lo, hi) * np.exp(-secs(size) / (size / 5))
    ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    if not loop:
        x = np.concatenate([x, np.zeros(len(ir))])
    n = len(x)
    if len(ir) < n:
        ir = np.concatenate([ir, np.zeros(n - len(ir))])
    return x + wet * np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(ir[:n]), n)


def drive(x, amount):
    return np.tanh(x / np.max(np.abs(x)) * amount)


LOOPS = []


def save(name, x, peak=0.7, loop=False):
    if loop:
        LOOPS.append(name)
    else:
        # Trim the silent tail, then fade both ends so nothing clicks.
        loud = np.nonzero(np.abs(x) > np.max(np.abs(x)) * 0.002)[0]
        x = x[:loud[-1] + 1].copy()
        a, b = int(0.002 * SR), min(int(0.06 * SR), len(x) // 4)
        x[:a] *= np.linspace(0, 1, a)
        x[-b:] *= np.linspace(1, 0, b)
    x = x - np.mean(x)
    x = x / np.max(np.abs(x)) * peak
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def thud(freq=70, s=0.5, hard=0.5):
    return np.sin(glide([freq * 1.8, freq, freq * 0.8], s)) * env(s, 0.003, s / 5) \
        + hard * noise(s, 80, 2500, -4) * 0.3 * env(s, 0.001, 0.03)


def click(freq=2200, s=0.06):
    return noise(s, freq * 0.5, freq * 2.2) * env(s, 0.0005, 0.006) * 0.4 + modes(s, [(freq, 0.008, 1), (freq * 1.7, 0.005, .6)])


def pan_hit():
    f = rng.uniform(380, 900)
    parts = [(f * r, rng.uniform(0.08, 0.35), 1 / (1 + i * 0.5)) for i, r in enumerate((1, 1.51, 2.27, 3.13, 4.4, 5.9))]
    return modes(1.0, parts) + noise(1.0, 2000, 9000) * env(1.0, 0.0005, 0.01) * 0.6


def bell(f=1180, s=3.5):
    """A small brass bedside bell, a little out of true."""
    return modes(s, [(f, 1.0, 1), (f * 1.006, 0.9, .7), (f * 2.02, 0.6, .6), (f * 2.74, 0.45, .5), (f * 4.1, 0.2, .35), (f * 5.6, 0.1, .25)]) \
        * np.minimum(secs(s) / 0.001, 1)


def flap(s=0.16, lo=250, hi=2600):
    return noise(s, lo, hi, -3) * np.sin(np.pi * np.linspace(0, 1, int(s * SR)) ** 0.6) ** 2


def page(s):
    x = noise(s, 1500, 9000)
    crackle = (rng.random(len(x)) > 0.996) * rng.random(len(x)) * 8
    crackle = np.convolve(crackle, np.exp(-np.arange(200) / 40), "same")
    return np.tanh(x * (0.35 + crackle) * 0.8) * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.5


def drip(f):
    s = 0.22
    return np.sin(glide([f, f * 0.8, f * 1.9], s)) * env(s, 0.004, 0.035)


def vowel(f0, s, formants, breath=0.15):
    ph = glide(f0, s)
    src = sum(np.sin(k * ph) / k for k in range(1, 30)) + breath * noise(s, 300, 8000)
    return sum(g * band(src, f * 0.88, f * 1.14) for f, g in formants)


def step(soft):
    x = np.zeros(int(0.4 * SR))
    put(x, thud(rng.uniform(62, 80), 0.25, 0.3 if soft else 0.9), 0, 0.5 if soft else 1)
    put(x, noise(0.09, 500, 5000, -3) * env(0.09, 0.01, 0.025), 0.02, 0.12 if soft else 0.25)
    return x


def voice(name):
    with wave.open(os.path.join(HERE, "voice", name + ".wav"), "rb") as f:
        assert f.getframerate() == SR and f.getnchannels() == 1
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768.0
    loud = np.nonzero(np.abs(x) > 0.01)[0]
    return x[loud[0]:loud[-1]]


def toy(x, pitch, lo=350, hi=3800, warble=0.012):
    """An old speaker in a tin chest: shifted, warbling tape, narrow band."""
    n = int(len(x) / pitch)
    at = np.linspace(0, len(x) - 1, n)
    at = np.clip(at + warble * SR / 12 * np.sin(2 * np.pi * 3.1 * np.arange(n) / SR), 0, len(x) - 1)
    x = np.interp(at, np.arange(len(x)), x)
    pad = int(0.1 * SR)
    x = band(np.concatenate([np.zeros(pad), x, np.zeros(pad)]), lo, hi)[pad:]
    return drive(x, 1.8) + 0.006 * noise(len(x) / SR + 0.001, 500, 6000)[:len(x)]


# --- Loops ------------------------------------------------------------------

def loops():
    S = 12.0
    hum = sum(tone(S, 60 * k, a) for k, a in ((1, 1), (2, .7), (3, .25), (4, .3), (6, .1)))
    save("booth_loop", np.tanh(hum * 1.2) * 0.14 * wobble(S, .8, 1, .4) + noise(S, 60, 900, -4) * 0.1 * wobble(S, .5, 1, .3)
         + tone(S, 43, .12) * wobble(S, 0, 1, .2), 0.5, True)

    buzz = np.sign(tone(4, 120)) + 0.5 * np.sign(tone(4, 120.5))
    save("light_loop", band(buzz, 700, 7000) * wobble(4, .3, 1, 9) + noise(4, 2500, 9000) * 0.05, 0.4, True)

    save("cctv_loop", noise(6, 900, 9000, -2) * 0.2 * wobble(6, .6, 1, 2) + tone(6, 120, .12) + tone(6, 6100, .03), 0.35, True)

    s = noise(4, 200, 14000)
    s = s * wobble(4, .25, 1, 14) + 0.5 * noise(4, 60, 400) * (wobble(4, 0, 1, 10) > 0.55)
    save("static_loop", np.tanh(s * 0.7), 0.6, True)

    save("camcorder_loop", tone(6, 232, .3) * wobble(6, .7, 1, 6) + tone(6, 464, .12) + noise(6, 600, 5000, -2) * 0.15
         + noise(6, 1800, 3200) * 0.1 * (1 + tone(6, 11)), 0.3, True)

    S = 24.0
    x = sum(tone(S, f, a) * wobble(S, 0, 1, .15) for f, a in ((36.7, 1), (55, .6), (58.3, .5), (73.4, .3), (110.6, .15), (116.5, .12)))
    x = x * 0.5 + noise(S, 40, 350, -5) * 0.2 * wobble(S, .2, 1, .25) + noise(S, 500, 900) * 0.035 * wobble(S, 0, 1, .2) ** 2
    # Overtones keep the drone audible on small speakers.
    x = np.tanh(x * 2) * .5 + noise(S, 150, 700, -3) * .08 * wobble(S, .1, 1, .2)         + sum(tone(S, f, .09) * wobble(S, 0, 1, .12) for f in (220, 233.1, 311.1, 329.6))
    for _ in range(7): # The building settling.
        put(x, room(modes(0.6, [(rng.uniform(90, 260), .08, 1), (rng.uniform(300, 700), .04, .5)]), 1.6, 1.2), rng.uniform(0, S), rng.uniform(.1, .3), True)
    save("roam_loop", x, 0.6, True)

    S = 16.0
    x = sum(tone(S, f, a) * wobble(S, .1, 1, .2) for f, a in ((32, 1), (34, .8), (48.5, .5), (51.4, .45)))
    x = np.tanh(x * 2.2) + sum(tone(S, f, .14) * wobble(S, 0, 1, .2) for f in (185, 196, 277.2))
    save("blackout_loop", x * 0.5 + noise(S, 150, 900, -3) * .07 * wobble(S, 0, 1, .4) + noise(S, 30, 180, -4) * 0.25 * wobble(S, .2, 1, .5), 0.6, True)

    x = np.zeros(int(2.0 * SR))
    for at in (0, 0.98):
        put(x, thud(62, 0.4, .25), at, 1, True)
        put(x, thud(54, 0.4, .2), at + 0.24, .7, True)
    save("heart_loop", band(np.tanh(x * 3), 45, 500), 0.7, True)

    S = 6.4
    x = np.zeros(int(S * SR))
    for k in range(4): # One flipper, then the weight behind it.
        pull = 1.1 + rng.uniform(-.1, .1)
        scrape = noise(pull, 70, 1400, -5) * np.sin(np.pi * np.linspace(0, 1, int(pull * SR)) ** 0.7) * wobble(pull, .3, 1, 25)
        put(x, scrape, k * 1.6 + rng.uniform(0, .1), .5, True)
        put(x, thud(52, .5, .4), k * 1.6 + pull * .9, 1.3, True)
    save("drag_loop", room(x, 1.4, .6, 60, 1500, True), 0.7, True)

    S = 7.2
    x = np.zeros(int(S * SR))
    for k in range(2):
        for at, s, lo, hi, g in ((0, 1.3, 250, 1500, .7), (1.6, 1.7, 120, 800, 1)):
            e = np.sin(np.pi * np.linspace(0, 1, int(s * SR)) ** .8) ** 1.5
            put(x, (noise(s, lo, hi, -2) + .8 * noise(s, 60, 160) * wobble(s, 0, 1, 28)) * e, k * 3.6 + at, g, True)
    save("breath_loop", room(x, .7, .4, 80, 1800, True), 0.6, True)

    x = np.zeros(int(8 * SR))
    for at in (.2, .5, .62, 1.9, 2.8, 2.95, 3.05, 4.4, 5.6, 5.75, 6.9, 7.1):
        put(x, pan_hit(), at + rng.uniform(0, .05), rng.uniform(.3, 1), True)
    save("pans_loop", room(x, 1.3, .7, 200, 5000, True), 0.6, True)

    x = np.zeros(int(7 * SR))
    for at, s in ((.3, .5), (1.9, .8), (2.6, .4), (4.8, .9)):
        put(x, page(s), at, rng.uniform(.5, 1), True)
    put(x, modes(.3, [(310, .04, 1), (560, .02, .6)]), 5.9, .8, True) # beak
    put(x, modes(.3, [(330, .04, 1), (590, .02, .6)]), 6.1, .6, True)
    save("pages_loop", room(x, .9, .4, 200, 4000, True), 0.5, True)

    x = np.zeros(int(6 * SR))
    for at in (.1, 1.5, 1.8, 3.4, 4.9):
        put(x, drip(rng.uniform(420, 700)), at, rng.uniform(.5, 1), True)
    x += noise(6, 100, 900, -3) * 0.015 * wobble(6, 0, 1, 1)
    save("drip_loop", room(x, 1.5, .8, 200, 4000, True), 0.6, True)

    x = sum(tone(5, 100 * k, 1 / k) for k in range(1, 9)) * wobble(5, .7, 1, 5) + tone(5, 1570, .12) + noise(5, 200, 4000, -3) * .2
    save("transmitter_loop", np.tanh(x), 0.5, True)

    music()


def music():
    """An original lullaby on a tired music box: 3/4, D minor, spring running down."""
    beat = 0.62
    tune = [ # (beat, length is whatever rings, MIDI note)
        (0, 69), (1, 74), (2, 77), (3, 76), (5, 72), (6, 70), (7, 74), (8, 79), (9, 77), (11, 76),
        (12, 74), (13, 77), (14, 81), (15, 80), (17, 76), (18, 77), (19, 74), (20, 70), (21, 73), (23, 69),
        (24, 69), (25, 74), (26, 77), (27, 79), (29, 81), (30, 82), (31, 79), (32, 75), (33, 74),
        (36, 70), (37, 69), (38, 64), (39, 65), (41, 61), (42, 62)]
    bass = [50, 45, 46, 48, 50, 52, 46, 45, 50, 48, 43, 50, 46, 45, 50, 50]
    S = 48 * beat
    x = np.zeros(int(S * SR))

    def pling(note, g, at):
        f = 440 * 2 ** ((note - 69 + rng.uniform(-.12, .12)) / 12)
        put(x, modes(2.6, [(f, .7, 1), (f * 2.005, .35, .25), (f * 5.2, .07, .3), (f * 8.9, .03, .2)]), at + rng.uniform(0, .025), g, True)
        put(x, click(3000, .03), at, g * .05, True)
    for b, note in tune:
        pling(note, rng.uniform(.7, 1), b * beat)
    for i, note in enumerate(bass):
        pling(note + 12, .4, i * 3 * beat)
        if i % 2:
            pling(note + 19, .22, (i * 3 + 2) * beat)
    x = room(x, 2.4, .8, 150, 3000, True)
    # A dragging tape: the read point sways but returns to where it began.
    n = np.arange(len(x))
    sway = .0035 * np.sin(2 * np.pi * 9 * n / len(x)) + .0007 * np.sin(2 * np.pi * 61 * n / len(x))
    x = np.interp((n + sway * SR) % len(x), np.arange(len(x) + 1), np.append(x, x[0]))
    x = x / np.max(np.abs(x))
    x += tone(S, 36.7, .12) * wobble(S, 0, 1, .15) + noise(S, 500, 6000, -2) * .006
    save("music_loop", x, 0.6, True)


# --- One-shots --------------------------------------------------------------

def shots():
    x = np.zeros(int(1.2 * SR))
    put(x, noise(.22, 200, 3000, -3) * np.linspace(.2, 1, int(.22 * SR)), 0, .2)
    put(x, thud(58, .7, 1.2) + modes(.7, [(141, .12, .6), (233, .1, .4), (397, .06, .3)]), .2, 1.2)
    save("door_shut", room(x, 1.1, .5), .85)
    x = np.zeros(int(.9 * SR))
    put(x, click(900, .1), 0, .8)
    put(x, noise(.4, 200, 2600, -3) * np.linspace(1, .1, int(.4 * SR)), .05, .25)
    put(x, thud(80, .3, .5), .42, .6)
    save("door_open", room(x, 1.0, .4), .65)

    save("click", click(1500), .4)
    save("light_on", put(put(np.zeros(int(.3 * SR)), click(1300), 0), noise(.2, 700, 7000) * env(.2, .01, .05), .03, .3), .5)
    save("cam_switch", put(put(np.zeros(int(.2 * SR)), click(2600), 0), noise(.12, 400, 9000) * env(.12, .002, .03), .015, .5), .5)
    s = .35
    save("monitor_up", np.sin(glide([300, 900, 2400], s)) * .15 * env(s, .05, .1) + noise(s, 300, 8000) * env(s, .01, .08) * .4 + put(np.zeros(int(s * SR)), thud(120, .2), 0), .6)
    save("monitor_down", np.sin(glide([2000, 500, 90], s)) * .2 * env(s, .01, .09) + put(np.zeros(int(s * SR)), thud(100, .3), .04), .6)

    save("bell", room(bell(), 2.5, .9, 200, 5000), .7)
    x = np.zeros(int(6 * SR))
    for k in range(5):
        put(x, bell(1180, 3), k * .62, .6 + .1 * k)
    save("bell_dark", room(x, 3, 1.1, 150, 4000), .8)
    x = np.zeros(int(3.5 * SR))
    put(x, bell(1180, 3), 0)
    put(x, bell(1180, 3), .18, .8)
    save("bell_near", room(x, .6, .2, 300, 7000), .9)
    x = np.zeros(int(.8 * SR))
    for at in (0, .16, .29):
        put(x, modes(.15, [(1180, .012, 1), (410, .02, .9), (2400, .006, .5)]), at)
    save("bell_dead", x, .6)

    x = np.zeros(int(2.4 * SR))
    for at in (0, .07, .22, .31, .6, .95):
        put(x, pan_hit(), at, rng.uniform(.4, 1))
    save("pans", room(x, 1.8, .9, 200, 4500), .7)
    x = np.zeros(int(2.6 * SR))
    for k in range(2):
        e = np.sin(np.pi * np.linspace(0, 1, SR) ** .7) * wobble(1, .3, 1, 25)
        put(x, noise(1, 70, 1400, -5) * e, k * 1.3, .5)
        put(x, thud(52, .5, .4), k * 1.3 + .9, 1.3)
    save("drag", room(x, 1.5, .7, 60, 1500), .75)
    x = np.zeros(int(1.6 * SR))
    put(x, noise(.6, 70, 1400, -5) * np.linspace(1, .3, int(.6 * SR)), 0, .5)
    put(x, thud(44, .9, .6), .6, 2)
    save("drag_stop", room(x, 1.5, .7, 50, 1200), .8)
    x = np.zeros(int(5 * SR))
    for k in range(4):
        e = np.sin(np.pi * np.linspace(0, 1, SR) ** .7) * wobble(1, .3, 1, 25)
        put(x, noise(1, 70, 1400 / (1 + k), -5) * e, k * 1.2, .5 * .55 ** k)
        put(x, thud(52, .5, .2), k * 1.2 + .9, 1.3 * .55 ** k)
    save("drag_away", room(x, 2, 1.1, 50, 900), .65)

    x = np.zeros(int(1.8 * SR))
    put(x, page(.6), 0)
    put(x, page(.8), .7, .8)
    save("pages", room(x, 1.1, .5, 200, 5000), .6)
    x = np.zeros(int(2.2 * SR))
    for k in range(8):
        put(x, flap(.17), k * .19 + .006 * k * k, .8 ** k)
    save("wings", room(x, 1.5, .8, 150, 3000), .75)
    x = np.zeros(int(2.6 * SR))
    for at, f in ((0, 520), (.8, 640), (1.0, 450), (1.9, 560)):
        put(x, drip(f), at)
    save("drip", room(x, 1.6, .9, 200, 4000), .6)

    for name, speed in (("step_quick", .31), ("step_slow", .78)):
        x = np.zeros(int((1.4 if speed < .5 else 2.7) * SR))
        at = .04
        while at < len(x) / SR - .3:
            put(x, step(speed > .5), at, rng.uniform(.8, 1))
            at += speed + rng.uniform(-.015, .015)
        save(name, room(x, 1.3, .5, 100, 2500), .7 if speed < .5 else .3)

    save("flashlight", put(put(np.zeros(int(.15 * SR)), click(1900), 0), click(1200), .035, .6), .5)
    x = np.zeros(int(.6 * SR))
    for at in (0, .05, .17, .22, .38):
        put(x, noise(.04, 900, 8000) * env(.04, .001, .012), at, rng.uniform(.4, 1))
    save("flicker", x + tone(.6, 120, .25) * np.linspace(1, 0, len(x)), .5)
    s = 2.2
    x = np.sin(glide([420, 190, 60, 28], s)) * np.linspace(.5, 0, int(s * SR)) ** 1.2
    x += band(np.sign(np.sin(glide([120, 80, 30, 14], s))), 60, 1800) * np.linspace(.4, 0, int(s * SR))
    put(x, thud(46, .9, 1.4), 0, 1.6)
    save("power_down", room(x, 2.2, .8, 50, 2000), .85)
    s = 1.5
    save("dead_light", np.sin(glide([900, 400, 150], s)) * env(s, .01, .25) * .4 + put(np.zeros(int(s * SR)), click(900), 0), .45)

    x = np.zeros(int(.5 * SR))
    put(x, noise(.15, 400, 5000, -3) * env(.15, .03, .04), 0, .5)
    put(x, thud(150, .2, .6), .1, .6)
    save("pickup", room(x, .5, .25), .5)
    x = np.zeros(int(.8 * SR))
    put(x, thud(75, .5, 1), 0)
    put(x, modes(.3, [(210, .05, .6), (480, .03, .4)]), .09)
    save("place", room(x, 1.2, .5), .7)
    x = np.zeros(int(1.0 * SR))
    put(x, click(1000, .1), 0)
    put(x, tone(.8, 120, .5) * np.linspace(0, 1, int(.8 * SR)) * np.linspace(1, 0, int(.8 * SR)), .05)
    save("fuse", room(x, .8, .4), .6)
    s = 1.0
    x = noise(s, 60, 12000, -2) * env(s, .0005, .09) * 1.2
    put(x, thud(55, .8, 1), 0, 2)
    for _ in range(14):
        put(x, click(rng.uniform(2500, 6000), .03), rng.uniform(.05, .7), rng.uniform(.1, .6))
    save("fuse_bang", room(drive(x, 3), 2, .6), .9)
    save("paper", page(.7), .5)
    s = .7
    x = noise(s, 250, 3500, -3) * np.sin(np.pi * np.linspace(0, 1, int(s * SR))) * wobble(s, .2, 1, 18)
    put(x, thud(110, .25, .5), .5, 1.2)
    save("hide", x, .55)
    s = .9
    save("breath_in", noise(s, 900, 5000, -2) * np.linspace(0, 1, int(s * SR)) ** 1.4, .35)
    save("breath_out", noise(1.3, 400, 2800, -3) * env(1.3, .12, .3), .4)

    x = np.zeros(int(7 * SR))
    for k, note in enumerate((74, 69, 65, 62)): # Six o'clock, from a clock that has had enough.
        f = 440 * 2 ** ((note - 69.2) / 12)
        put(x, modes(4, [(f, 1.3, 1), (f * 2.01, .7, .5), (f * 2.76, .5, .4), (f * 5.4, .15, .2)]), k * .75)
    save("six_am", room(x, 3, .7, 150, 4000), .7)
    x = np.zeros(int(4 * SR))
    for k, note in enumerate((69, 74, 77)):
        f = 440 * 2 ** ((note - 69) / 12)
        put(x, modes(3, [(f, .8, 1), (f * 2.005, .35, .25), (f * 5.2, .07, .3)]), k * .28)
    save("done", room(x, 2.4, .8, 150, 3500), .55)


def numbers():
    """Each number of Pippin's count on its own, so the game can skip some."""
    for k in range(10):
        save("pippin_n%d" % (k + 1), room(toy(voice("count_%d" % (k + 1)), 1.3), 1.2, .5, 300, 3500), .65)


def voices():
    x = np.zeros(int(1.6 * SR))
    for k in range(6):
        f = 560 * .95 ** k * rng.uniform(.97, 1.03)
        s = .13
        ha = vowel([f, f * 1.12, f * .86], s, ((620, 1), (1250, .7), (2900, .35)), .3) * np.sin(np.pi * np.linspace(0, 1, int(s * SR))) ** .8
        put(x, ha, .02 + k * .165 + .008 * k * k, .92 ** k)
    save("giggle", room(drive(x, 1.5), 2, .9, 300, 3500), .6)
    x = np.zeros(int(10.2 * SR))
    for k in range(10): # One a second, in step with the number on screen.
        put(x, toy(voice("count_%d" % (k + 1)), 1.3), k, 1)
    save("pippin_count", room(x, 1.8, .6, 300, 3500), .6)
    for name in ("ready", "found", "win"):
        save("pippin_" + name, room(toy(voice(name), 1.3), 1.5, .45, 300, 3500), .75)
    save("goodnight", room(toy(voice("goodnight"), .82, 110, 2800, .008), 2.2, .6, 100, 2500), .65)


SCARE = 1.55 # The face is gone after 0.92 s; the machine takes longer to die.


def curve(points):
    """A line through (second, value) points, as long as a jumpscare."""
    return np.interp(secs(SCARE), *zip(*points))


def phase(freq):
    return 2 * np.pi * np.cumsum(freq) / SR


def gears(rate, pitch, rough=1.0):
    """Teeth that no longer fit: a ringing knock per tooth, some of them slipping."""
    x = np.zeros(int(SCARE * SR))
    t = 0.0
    while t < SCARE - 0.1:
        r = float(np.interp(t, *zip(*rate)))
        f = pitch * rng.uniform(.85, 1.2)
        k = modes(.07, [(f, .012, 1), (f * 2.63, .008, .8), (f * 4.17, .005, .6)]) + noise(.07, 1500, 9000) * env(.07, .0005, .004) * .5
        put(x, k, t, rng.uniform(.4, 1) * (0 if rng.random() < .12 * rough else 1))
        t += rng.uniform(1 - .25 * rough, 1 + .25 * rough) / max(r, 4)
    return x


def motor(points, poles=7):
    """An electric motor under far too much load."""
    f = curve(points) * (1 + .025 * wobble(SCARE, -1, 1, 30))
    p = phase(f)
    x = sum(np.sin(p * k + 1.5 * np.sin(p / poles)) / k ** .7 for k in (1, 2, 3, 5, 8))
    return x * (.65 + .35 * np.sign(np.sin(p / poles)))


def shriek(points):
    """Dry metal dragged over metal: it sticks, slips and splits into overtones."""
    f = curve(points) * (1 + .05 * wobble(SCARE, -1, 1, 16))
    p = phase(f)
    bite = .9 + 1.6 * wobble(SCARE, 0, 1, 18)
    x = sum(g * np.sin(p * r + bite * np.sin(p * 1.414 * r)) for r, g in ((1, 1), (1.53, .7), (2.71, .45)))
    return x * (.35 + .65 * (wobble(SCARE, 0, 1, 70) > .42))


def cry(points, formants, robot, crush=7000, skip=0.0):
    """A voice box asked for a scream it was never built to make."""
    f = curve(points) * (1 + .06 * np.sin(2 * np.pi * 11 * secs(SCARE)) * curve(((0, .2), (.5, 1), (SCARE, 1.4)))
                         + .025 * wobble(SCARE, -1, 1, 14))
    p = phase(f)
    # The half-speed partials make it hoarse: a throat tearing, or a belt.
    src = sum(np.sin(p * k) / k ** .6 for k in range(1, 26) ) + .7 * sum(np.sin(p * (k + .5)) / k ** .6 for k in range(1, 14))
    src += noise(SCARE, 500, 7000) * .2
    # The jaw opens and closes: each formant slides between two values.
    open_ = wobble(SCARE, 0, 1, 5)
    x = 0
    for lo, hi, g in formants:
        x = x + g * ((1 - open_) * band(src, lo * .86, lo * 1.16, .15) + open_ * band(src, hi * .86, hi * 1.16, .15))
    x = drive(x, 2.5) * (.7 + .3 * np.sin(2 * np.pi * robot * secs(SCARE)))
    hold = max(int(SR / crush), 1)
    x = np.repeat(x[::hold], hold)[:len(x)]
    if skip: # The tape catches and repeats the same instant of pain.
        n = int(.055 * SR)
        at = int(skip * SR)
        for k in range(1, 5):
            x[at + k * n:at + (k + 1) * n] = x[at:at + n] * (1 - .08 * k)
    return np.round(x * 24) / 24


def slam(f):
    s = .8
    return thud(52, s, 1.2) * 1.4 + modes(s, [(f * r, d, a) for r, d, a in ((1, .22, 1), (1.47, .17, .8), (2.09, .14, .7), (2.56, .1, .6), (3.83, .06, .5), (5.2, .04, .4))]) * .8


def scares():
    """Loud for as long as the face is there, then something giving up."""
    n = int(SCARE * SR)
    t = secs(SCARE)
    hit = np.minimum(t / .003, 1)
    live = curve(((0, 1), (.9, 1), (1.02, .3), (SCARE, 0)))
    dying = curve(((0, .75), (.85, .9), (1.0, .55), (SCARE, 0)))
    hiss = noise(SCARE, 2500, 12000) * curve(((0, .9), (.25, .25), (.9, .3), (.95, .8), (1.3, .05), (SCARE, 0)))

    def unit(x):
        return x / np.std(x[:int(.9 * SR)])
    # voice, shriek, motor, gears, slam pitch, and how much of each
    made = {
        # A reading voice stretched into a screech by a neck turned too far.
        "odette": (cry(((0, 500), (.12, 1050), (.5, 900), (.62, 1250), (.9, 820), (SCARE, 190)), ((700, 1100, 1), (1500, 2100, .9), (3100, 3600, .7)), 83, 9000, .34),
                   shriek(((0, 1500), (.3, 2500), (.9, 2000), (SCARE, 500))), motor(((0, 190), (.3, 520), (.9, 430), (SCARE, 40))),
                   gears(((0, 60), (.9, 85), (SCARE, 8)), 1300), 610, (1.0, .6, .4, .5)),
        # A bellow from a chest of seized pistons.
        "wallace": (cry(((0, 90), (.15, 175), (.55, 150), (.7, 205), (.9, 140), (SCARE, 48)), ((320, 620, 1), (850, 1150, .9), (2300, 2600, .5)), 31, 6000),
                    shriek(((0, 620), (.4, 880), (.9, 700), (SCARE, 180))), motor(((0, 60), (.25, 150), (.9, 115), (SCARE, 18))),
                    gears(((0, 24), (.9, 34), (SCARE, 5)), 420), 230, (1.15, .4, .6, .8)),
        # A wind-up toy over-wound, small voice caught and skipping.
        "pippin": (cry(((0, 620), (.15, 980), (.4, 860), (.9, 1150), (SCARE, 150)), ((650, 950, 1), (1300, 1900, 1), (3000, 3400, .6)), 120, 5000, .2),
                   shriek(((0, 2100), (.5, 3100), (.9, 2700), (SCARE, 700))), motor(((0, 300), (.8, 900), (.9, 800), (SCARE, 50)), 5),
                   gears(((0, 50), (.9, 120), (SCARE, 6)), 2100, .6), 880, (1.0, .45, .5, .8)),
        # A host still trying to say goodnight through a crushed speaker.
        "barnaby": (cry(((0, 130), (.1, 330), (.45, 270), (.6, 390), (.9, 250), (SCARE, 62)), ((420, 820, 1), (950, 1400, 1), (2500, 2900, .6)), 47, 6500, .5),
                    shriek(((0, 900), (.35, 1500), (.9, 1150), (SCARE, 260))), motor(((0, 80), (.3, 240), (.9, 190), (SCARE, 22))),
                    gears(((0, 35), (.9, 55), (SCARE, 5)), 760), 340, (1.15, .55, .5, .6)),
        # No mouth and nobody's parts: two voices that do not agree, behind cloth.
        "understudy": (band(cry(((0, 240), (.2, 480), (.9, 560), (SCARE, 70)), ((380, 700, 1), (1000, 1700, .9), (2400, 2800, .6)), 59, 7000)
                            + .8 * cry(((0, 700), (.3, 410), (.9, 365), (SCARE, 90)), ((500, 900, 1), (1200, 1600, .9), (2700, 3100, .5)), 71, 5000, .4), 150, 3800),
                       shriek(((0, 1900), (.5, 1100), (.9, 1700), (SCARE, 300))), motor(((0, 110), (.4, 330), (.9, 270), (SCARE, 25)), 3),
                       gears(((0, 45), (.9, 40), (SCARE, 4)), 1000, 1.6), 450, (1.2, .6, .4, .6)),
    }
    for who, (voice_, metal, engine, teeth, ring, mix) in made.items():
        x = unit(voice_) * mix[0] * 1.6 * dying + unit(metal) * mix[1] * .8 * live + unit(engine) * mix[2] * dying + unit(teeth) * mix[3] * .7 * dying + hiss * .12
        if who == "barnaby": # He is still holding the bell.
            x += bell(1180, SCARE) * 1.6 + put(np.zeros(n), bell(1251, 1.2), .3) * 1.4
        if who == "wallace":
            for at in (.02, .11, .27, .5):
                put(x, pan_hit(), at, .9)
        put(x, slam(ring), 0, 2.2)
        put(x, slam(ring * .8), .9, 1.0) # Something inside lets go.
        x = drive(x * hit, 2.4)
        save("scare_" + who, room(x, .4, .3, 100, 5000), .92)


def extras():
    """Newer sounds. Kept last, so that adding one leaves the others unchanged."""
    s = .67 # As long as the head tilt.
    x = noise(s, 300, 3000, -2) * 0
    for at in np.cumsum(rng.uniform(.018, .05, 18)): # A dry neck joint, tooth by tooth.
        if at < s - .05:
            f = 700 + 500 * at
            put(x, modes(.05, [(f, .008, 1), (f * 2.3, .005, .5)]), at, rng.uniform(.3, 1) * np.sin(np.pi * at / s))
    whine = np.sin(glide([240, 420, 380, 160], s)) * np.sin(np.pi * np.linspace(0, 1, len(x))) * .12
    save("tilt", room(x + whine, 1, .4, 150, 3000), .5)

    S = 18.0 # What the camcorder hears of itself: preamp hiss, tape, a hand on plastic.
    x = noise(S, 700, 9000, -1) * .16 * wobble(S, .85, 1, 1) + noise(S, 220, 600, -3) * .05 * wobble(S, 0, 1, .6)
    x += tone(S, 1180, .012) + tone(S, 2360, .008)
    for at in (2.1, 2.3, 6.8, 9.9, 13.4, 13.5, 16.2):
        rub = noise(.22, 250, 2600, -3) * np.sin(np.pi * np.linspace(0, 1, int(.22 * SR))) ** 2
        put(x, rub, at + rng.uniform(-.2, .2), rng.uniform(.06, .16), True)
        put(x, thud(170, .12, .8), at + .12, rng.uniform(.1, .3), True)
    save("mic_loop", x, .5, True)

    # One footstep: a light heel on a hard floor, short, with only a little of the room.
    x = np.zeros(int(.16 * SR))
    put(x, thud(125, .1, .6), 0, .55)
    put(x, noise(.06, 700, 6000, -3) * env(.06, .002, .015), .008, .3)
    save("footstep", room(x, .5, .18, 150, 4000), .5)

    # Wallace digs in his split belly (squelch), tears a rotten chunk out (rip), throws it
    # (throw), and it lands on you (splat).
    x = np.zeros(int(.8 * SR))
    for k in range(6):
        at = k * .12 + rng.uniform(0, .04)
        put(x, noise(.12, 180, 1400, -2) * env(.12, .008, .035), at, rng.uniform(.5, 1))
        put(x, modes(.07, [(rng.uniform(260, 520), .018, 1), (rng.uniform(700, 1100), .01, .4)]), at + .02, rng.uniform(.2, .45))
    save("squelch", room(x, .5, .2, 120, 3000), .55)
    x = np.zeros(int(.7 * SR))
    for at in np.cumsum(rng.uniform(.004, .03, 60)):
        if at < .45:
            put(x, noise(.02, 900, 6000, -2) * env(.02, .001, .004), at, rng.uniform(.2, 1) * (.4 + at))
    put(x, thud(95, .3, .7), .46, .7)
    put(x, noise(.2, 200, 1600, -2) * env(.2, .005, .05), .46, .5)
    save("rip", room(x, .5, .2, 120, 3500), .6)
    n = int(.4 * SR)
    sweep = sum(noise(.4, lo, lo * 2.2, -1) * np.exp(-((np.linspace(0, 1, n) - c) / .16) ** 2)
                for lo, c in ((300, .2), (600, .45), (1100, .7)))
    save("throw", sweep * np.sin(np.pi * np.linspace(0, 1, n)) ** 2, .45)
    x = np.zeros(int(.9 * SR))
    put(x, thud(85, .3, 1.0), 0, .7)
    put(x, noise(.35, 250, 4000, -2) * env(.35, .002, .07), 0, .8)
    for k in range(5):
        put(x, modes(.06, [(rng.uniform(500, 900), .012, 1)]), .18 + k * rng.uniform(.06, .12), rng.uniform(.1, .25))
    save("splat", room(x, .5, .2, 120, 3500), .7)


def stomp():
    """One heavy foot: a deep boom, the boards knocking under it, and a short slap of contact."""
    x = np.zeros(int(.45 * SR))
    put(x, modes(.45, [(68, .075, .85), (108, .05, .7), (172, .03, .48), (270, .018, .28)]), 0, 1.0)
    put(x, noise(.09, 80, 1100, -3) * env(.09, .001, .017), 0, .6)
    return x


def crunch(x, drive=3.0, steps=14, hold=4):
    """Overdriven, then coarsened: fewer levels and fewer samples, like a worn speaker."""
    y = np.tanh(x / np.max(np.abs(x)) * drive)
    y = np.round(y * steps) / steps
    return np.repeat(y[::hold], hold)[:len(y)]


def faint_echo(x, loop=False):
    """A couple of soft repeats off the far wall."""
    out = x.copy()
    for delay, g in ((.15, .22), (.3, .09)):
        put(out, x, delay, g, loop)
    return out


def talons():
    """Odette's feet: the same heavy thud for a step, for waking, and now and then where she stands."""
    global rng
    rng = np.random.default_rng(1993)
    one = room(faint_echo(np.concatenate([stomp(), np.zeros(int(.4 * SR))])), .7, .22, 40, 2500)
    save("talon", crunch(one, 2.0, 24, 2), .567)
    save("talons", crunch(one, 2.0, 24, 2), .536)
    x = np.zeros(int(7 * SR))
    put(x, stomp(), .4, 1.0, True)
    save("talons_loop", crunch(room(faint_echo(x, True), .7, .22, 40, 2500, True), 2.0, 24, 2), 0.378, True)


def heavy_step():
    """Barnaby's foot: all his weight at once, the boards giving, and the metal in his leg."""
    global rng
    rng = np.random.default_rng(1957)
    x = np.zeros(int(.6 * SR))
    put(x, modes(.55, [(46, .13, 1.0), (71, .09, .85), (118, .06, .6), (190, .035, .4)]), 0, 1.0)
    put(x, noise(.12, 60, 900, -3) * env(.12, .001, .022), 0, .75)
    put(x, modes(.2, [(310, .03, 1), (487, .022, .6), (830, .012, .35)]), .012, .16) # Metal.
    put(x, noise(.2, 90, 600, -3) * env(.2, .02, .05), .05, .22) # The floor settling.
    save("heavy_step", crunch(room(x, .7, .2, 40, 2200), 2.2, 28, 2), .8)


def dishes():
    """Washing up on night 1's shift: one wet rub of the sponge, and a splash from the tap."""
    global rng
    rng = np.random.default_rng(1958)
    s = .24
    x = noise(s, 700, 5200, -2) * env(s, .05, .07) * wobble(s, .35, 1, 38)
    x += np.sin(glide([760, 1180, 900], s)) * env(s, .06, .05) * .08 # The squeak of a clean bit.
    save("scrub", x, .5)
    s = .45
    x = noise(s, 400, 8000, -1) * env(s, .04, .2) * wobble(s, .6, 1, 24)
    for at, f in ((.03, 900), (.11, 1300), (.2, 780), (.29, 1500)):
        put(x, drip(f), at, .12)
    save("water", x, .5)


def outdoors():
    """The car park at dusk: a chorus of crickets and a gentle wind in the trees. Own seed, so the other sounds
    do not change; run just this with `python -c "import make_audio as m; m.outdoors()"` from tools/."""
    global rng
    rng = np.random.default_rng(1212)
    S = 16.0
    n = int(S * SR)
    # Crickets: each one chirps in short runs of pulses at its own pitch and pace.
    x = np.zeros(n)
    for k in range(11):
        f = rng.uniform(4200, 5600)
        pulse = int(0.016 * SR)
        t = np.arange(pulse) / SR
        beep = np.sin(2 * np.pi * f * t) * np.sin(np.pi * np.linspace(0, 1, pulse)) ** 1.5
        beep += 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.sin(np.pi * np.linspace(0, 1, pulse)) ** 1.5
        run = int(rng.integers(2, 5))
        gap = rng.uniform(0.028, 0.04)
        period = rng.uniform(0.45, 1.1)
        at = rng.uniform(0, period)
        amp = rng.uniform(0.25, 0.7)
        while at < S:
            for j in range(run):
                put(x, beep, at + j * gap, amp * rng.uniform(0.85, 1.0), wrap=True)
            at += period * rng.uniform(0.92, 1.08)
    x = band(x, 3000, 8000, 0.5)
    x += noise(S, 5000, 9500) * 0.012 * wobble(S, 0.3, 1, 0.5) # the hiss of the grass
    save("crickets_loop", x, 0.5, True)
    # Wind: low rushing swells with a thin whistle through the trees.
    gust = wobble(S, 0.15, 1.0, 0.35)
    w = noise(S, 60, 700, -5) * gust ** 1.5
    w += 0.5 * noise(S, 500, 2400, -3) * wobble(S, 0.0, 1.0, 0.5) ** 2
    w += 0.06 * noise(S, 1500, 3200) * wobble(S, 0.0, 1.0, 0.25) ** 3
    save("wind_loop", w, 0.5, True)


def sally():
    """Her giggle as she reaches the hall outside the guard post: Pippin's, higher, three notes, a long echo."""
    global rng
    rng = np.random.default_rng(1958)
    x = np.zeros(int(1.6 * SR))
    for k in range(3):
        f = 820 * .95 ** k * rng.uniform(.97, 1.03)
        s = .13
        ha = vowel([f, f * 1.12, f * .86], s, ((700, 1), (1500, .6), (3100, .3)), .04)             * np.sin(np.pi * np.linspace(0, 1, int(s * SR))) ** .8
        put(x, ha, .02 + k * .165 + .008 * k * k, .92 ** k)
    save("barn_giggle", room(drive(x, 1.5), 2, 1.3, 300, 3500), .14)


def siren_far():
    """A civil-defence siren wailing across the woods, a long way off: two slightly mistuned horns rising and falling,
    heavily muffled and echoing. Own seed; run just this with `python -c "import make_audio as m; m.siren_far()"` from tools/."""
    global rng
    rng = np.random.default_rng(1963)
    S = 9.0
    x = np.zeros(int(S * SR))
    for k, (f0, f1, detune) in enumerate([(300, 480, 1.0), (305, 470, 1.013)]):
        up = glide([f0 * detune, f1 * detune, f0 * detune, f1 * detune * 0.97, f0 * detune * 0.9], 6.5)
        horn = sum(np.sin(h * up + rng.uniform(0, 6.28)) / h ** 1.1 for h in range(1, 10))
        horn = horn * (0.75 + 0.25 * np.sin(2 * np.pi * 5.5 * secs(6.5)))  # a little tremble from the speaker
        horn *= np.sin(np.pi * np.linspace(0, 1, len(horn))) ** 0.8
        put(x, horn, 0.3 + 0.12 * k, 1.0 if k == 0 else 0.8)
    x = drive(x, 2.2) + noise(S, 200, 1500) * 0.03
    x = band(x, 140, 1800, 0.5)  # far away: the highs are gone
    save("siren_far", room(x, 3.5, 0.55, 150, 1600), 0.6)


def bulb_pop():
    """The light going out: a sharp pop, a thump, and the filament ticking as it cools."""
    x = np.zeros(int(0.5 * SR))
    put(x, noise(0.05, 1500, 9000) * env(0.05, 0.0003, 0.008), 0, 1.0)
    put(x, thud(70, 0.3, 0.4), 0, 0.9)
    put(x, click(3000, 0.04), 0.09, 0.25)
    put(x, click(2400, 0.04), 0.17, 0.15)
    save("barn_bulb_pop", x, 0.8)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    loops()
    shots()
    voices()
    scares()
    extras()
    talons()
    heavy_step()
    numbers()
    dishes()
    sally()
    outdoors()
    bulb_pop()
    print(len(os.listdir(OUT)), "files;", len(LOOPS), "loops:", LOOPS)
