"""Turn tools/calls.json into assets/audio/call_N.wav and subtitles in assets/calls.json.

Run make_call_voices.ps1 first, then this with Blender's Python, like make_audio.py.
It has its own random seed, so it never changes the other sounds. Name nights
(make_calls.py 1) to leave the recordings of the others as they are.
"""
import json
import os
import sys

import numpy as np

import make_audio as a
from make_audio import SR, band, drive, modes, noise, put, secs, thud, tone, wobble

START = 5.2 # Two rings and the receiver being lifted.
RIPE = 0.93 # Playback pitch: lower and more tired than the stock voice.


def ring():
    """Two brass gongs and a clapper, in a dusty case."""
    s = 1.5
    x = np.zeros(int((s + .8) * SR))
    for k in range(int(s * 22)):
        f = (1330, 1580)[k % 2]
        put(x, modes(.5, [(f, .12, 1), (f * 2.3, .06, .5), (f * 3.9, .03, .3)]), k / 22, a.rng.uniform(.7, 1))
    return x / np.max(np.abs(x))


def lift():
    x = np.zeros(int(.5 * SR))
    put(x, thud(190, .12, .9), 0)
    put(x, modes(.2, [(900, .02, .5), (1700, .01, .4)]), .05)
    put(x, thud(140, .15, .7), .22, .8)
    return x / np.max(np.abs(x))


def sigh():
    """A long breath let out: soft noise through an open mouth, falling away."""
    s = 1.3
    n = int(s * SR)
    t = np.linspace(0, 1, n)
    air = noise(s + .001, 300, 900)[:n] + .6 * noise(s + .001, 900, 2200)[:n]
    x = air * np.minimum(t / .18, 1) * (1 - t) ** 1.6
    return x / np.max(np.abs(x)) * .45


def line(x, bad=0.0):
    """Down eight miles of old copper wire."""
    x = band(x, 330, 3100, .2)
    x = drive(x, 2.6 + bad * 3)
    return x * (1 - .25 * bad * (noise(len(x) / SR + .001, 1, 9)[:len(x)] > .6))


def ruin(x, k):
    """Night 4: drop-outs, repeats, sagging tape, and a little of it backwards."""
    n = len(x)
    t = np.arange(n)
    sag = 900 * np.sin(2 * np.pi * t / SR * 1.1 + k) + 260 * np.sin(2 * np.pi * t / SR * 5.3)
    x = np.interp(np.clip(t + sag, 0, n - 1), t, x)
    for _ in range(max(2, int(n / SR * 1.1))):
        i = a.rng.integers(int(.3 * SR), max(int(.31 * SR), n - int(.5 * SR)))
        size = int(a.rng.uniform(.05, .13) * SR)
        what = a.rng.integers(0, 4)
        if what == 0:
            x[i:i + size] = x[i:i + size][::-1].copy()
        elif what == 1:
            for r in (1, 2, 3):
                end = min(i + (r + 1) * size, n)
                x[i + r * size:end] = x[i:i + max(0, end - i - r * size)]
        else:
            x[i:i + size] *= .05
            put(x, noise(size / SR, 400, 5000), i / SR, .12)
    return x


def main():
    a.rng = np.random.default_rng(1987)
    with open(os.path.join(a.HERE, "calls.json"), encoding="utf8") as f:
        calls = json.load(f)
    subtitles = {}
    for night, lines in calls.items():
        bad = night == "4"
        spoken, at = [], START
        subtitles[night] = []
        for k, (text, gap) in enumerate(lines):
            if text == "*sighs*": # Heard, never captioned.
                breath = sigh()
                spoken.append((at, band(breath, 250, 3100, .2)))
                at += len(breath) / SR + gap
                continue
            v = a.voice(f"call_{night}_{k}")
            v = np.interp(np.arange(0, len(v) - 1, RIPE), np.arange(len(v)), v)
            v = v / np.max(np.abs(v))
            if bad:
                v = ruin(v, k)
            spoken.append((at, line(v, 1.0 if bad else 0.0)))
            subtitles[night].append([round(at, 2), round(len(v) / SR, 2), text])
            at += len(v) / SR + gap
        total = at + (5.0 if bad else 1.6)
        x = np.zeros(int(total * SR))
        n = len(x)
        wire = noise(total + .001, 350, 3000, -2)[:n] * (.035 if bad else .012)
        wire += tone(total + .001, 60, .01)[:n] + tone(total + .001, 180, .008)[:n]
        crackle = (a.rng.random(n) > (.9993 if bad else .99985)) * a.rng.uniform(-1, 1, n) * .5
        wire += band(crackle, 500, 4000)
        wire[:int((START - .5) * SR)] = 0
        hang = at + (3.6 if bad else .4)
        wire[int(hang * SR):] = 0
        x += wire
        for start, v in spoken:
            put(x, v, start, .55)
        put(x, ring(), .2, .34)
        put(x, ring(), 2.7, .34)
        put(x, lift(), START - .62, .4)
        if bad:
            # Someone answers the question, and it is not the caller.
            put(x, line(a.bell(1180, 2.5)), at - .9, .16)
            host = a.toy(a.voice("goodnight"), .82, 250, 2800, .008)
            put(x, line(host / np.max(np.abs(host))), at + .5, .42)
            subtitles[night].append([round(at + .5, 2), round(len(host) / SR, 2), "Goodnight."])
        put(x, lift()[::-1], hang, .35)
        if not sys.argv[1:] or night in sys.argv[1:]:
            a.save("call_" + night, x, .7)
        print("call", night, round(total, 1), "s")
    with open(os.path.join(a.HERE, "..", "assets", "calls.json"), "w", encoding="utf8") as f:
        json.dump(subtitles, f, indent=1)


if __name__ == "__main__":
    main()
