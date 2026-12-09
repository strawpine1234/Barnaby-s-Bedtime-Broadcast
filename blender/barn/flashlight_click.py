"""Makes preview recordings of the flashlight switch from scratch (standard library only; nothing downloaded).
python blender/barn/flashlight_click.py <folder>   ->   click_a.wav and click_b.wav: on, pause, off.
The chosen switch (A) is also written to tests/alley_roam/ as torch_on.wav and torch_off.wav."""
import math, os, random, struct, sys, wave

RATE = 44100

def strike(buf, at, loud, rings, noise, noise_ms, seed):
    """One part of the switch hitting another: a burst of hiss plus a few quickly dying tones."""
    r = random.Random(seed)
    start, last = int(at * RATE), 0.0
    for i in range(int(0.09 * RATE)):
        t = i / RATE
        n = r.uniform(-1, 1)
        hiss, last = (n - last) * 0.5, n                           # thinned, so it snaps rather than thuds
        v = noise * hiss * math.exp(-t / (noise_ms / 1000.0))
        for freq, amp, ms in rings:
            v += amp * math.sin(math.tau * freq * t) * math.exp(-t / (ms / 1000.0))
        buf[start + i] += v * loud * min(1.0, i / 12.0)

def click(buf, at, style, on):
    pitch = 1.0 if on else 0.86                                    # switching off sounds a little duller
    if style == "a":          # small crisp push button: a tick, then the latch catching
        rings = [(3100 * pitch, 0.35, 3.0), (5200 * pitch, 0.18, 1.8), (900 * pitch, 0.2, 5.0)]
        strike(buf, at, 0.55, rings, 0.9, 1.4, 1 if on else 3)
        strike(buf, at + (0.028 if on else 0.022), 0.9, rings, 0.9, 1.8, 2 if on else 4)
    else:                     # heavy metal torch: a deeper clunk with a short ring from the barrel
        rings = [(180 * pitch, 0.7, 14.0), (1250 * pitch, 0.4, 9.0), (2650 * pitch, 0.22, 16.0)]
        strike(buf, at, 0.4, rings, 0.7, 2.5, 5 if on else 7)
        strike(buf, at + (0.045 if on else 0.036), 0.85, rings, 0.8, 3.0, 6 if on else 8)

for style in "ab":
    buf = [0.0] * int(1.5 * RATE)
    click(buf, 0.15, style, True)
    click(buf, 0.9, style, False)
    top = max(abs(v) for v in buf)
    with wave.open(f"{sys.argv[1]}/click_{style}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(v / top * 0.8 * 32767)) for v in buf))
    print(style, "peak before scaling", round(top, 2))

def save(path, buf, scale):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(v * scale * 32767)) for v in buf))

pair = []
for on in (True, False):
    buf = [0.0] * int(0.14 * RATE)
    click(buf, 0.0, "a", on)
    pair.append(buf)
scale = 0.8 / max(abs(v) for b in pair for v in b)             # one scale, so off stays a shade softer than on
roam = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tests", "alley_roam")
for name, buf in zip(("torch_on", "torch_off"), pair):
    save(os.path.join(roam, name + ".wav"), buf, scale)
