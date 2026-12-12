"""Makes the arcade cabinets' sounds: one soft, bitcrushed ping at several pitches, and a few short phrases of
pings. Writes assets/audio/arcade_*.wav (and a listening copy in dev/preview/arcade_sounds.wav)."""
import math, os, random, struct, wave

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
PREVIEW = os.path.join(os.path.dirname(__file__), "..", "dev", "preview", "arcade_sounds.wav")


def ping(freq, dur=0.11, decay=34.0, chirp=0.12, drop=0.0):
    """A rounded blip. drop > 0 slides the pitch down as it fades."""
    n = int(SR * dur)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = freq * (1.0 + chirp * math.exp(-t * 600.0)) * (1.0 - drop * t / dur)
        ph += f / SR
        p = ph % 1.0
        w = 0.7 * math.sin(2 * math.pi * ph) + 0.3 * (4 * abs(p - 0.5) - 1.0)
        out.append(w * min(1.0, t / 0.004) * math.exp(-t * decay))
    for i in range(min(300, n)):
        out[-1 - i] *= i / 300
    return out


def crush(samples, hold=4, bits=5):
    levels = 2 ** (bits - 1) - 1
    return [round(samples[i - i % hold] * levels) / levels for i in range(len(samples))]


def finish(samples, peak=0.45):
    top = max(abs(x) for x in samples) or 1.0
    return [x / top * peak for x in samples]


def phrase(notes, gap=0.0):
    out = []
    for note in notes:
        out += note + [0.0] * int(SR * gap)
    return out


def write(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x)) * 32767)) for x in samples))


rnd = random.Random(1982)
sounds = {
    "arcade_ping": ping(1480.0),                                        # a hit
    "arcade_ping_hi": ping(2200.0, 0.09, 40.0),                         # a pickup
    "arcade_ping_lo": ping(930.0, 0.08, 44.0),                          # a shot, a jump, a button
    "arcade_hurt": ping(520.0, 0.16, 18.0, 0.1, 0.55),                  # something went wrong
    "arcade_win": phrase([ping(f, 0.09, 30.0) for f in (880.0, 1109.0, 1480.0, 1760.0)]),
    "arcade_lose": phrase([ping(f, 0.13, 22.0, 0.05, 0.2) for f in (660.0, 520.0, 392.0)]),
    "arcade_glitch": phrase([ping(rnd.choice((440, 587, 740, 988, 1320, 1760, 2349, 3136)), 0.045, 50.0) for _ in range(16)]),
}
final = {name: finish(crush(s)) for name, s in sounds.items()}
for name, s in final.items():
    write(os.path.join(OUT, name + ".wav"), s)
order = ["arcade_ping_lo", "arcade_ping", "arcade_ping_hi", "arcade_hurt", "arcade_win", "arcade_lose", "arcade_glitch"]
write(PREVIEW, phrase([final[n] for n in order], 0.45))
print("wrote", len(final), "sounds")
