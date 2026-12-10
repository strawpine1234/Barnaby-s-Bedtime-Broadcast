"""Makes Barnaby's spurs (standard library only): two quick cowboy steps, each a muffled boot heel under a jingle of
real coins. python blender/barn/spur_jingle.py  writes assets/alley/spurs.wav.
coins_cc0.wav is three 0.55 s jingles cut from "Coin sounds" on OpenGameArt (opengameart.org/content/coin-sounds),
public domain (CC0)."""
import array, math, os, random, struct, wave

RATE = 44100
r = random.Random(1882)
buf = [0.0] * int(1.2 * RATE)
HERE = os.path.dirname(os.path.abspath(__file__))
with wave.open(os.path.join(HERE, "coins_cc0.wav")) as src:
    assert src.getframerate() == RATE and src.getnchannels() == 1
    coins = array.array("h", src.readframes(src.getnframes()))
PIECE = len(coins) // 3

RING = int(0.52 * RATE)                                             # how much of each jingle is heard

def ching(at, which, loud):
    """One of the three jingles, brought to the same level as the others."""
    part = coins[which * PIECE:which * PIECE + RING]
    fade = int(0.14 * RATE)
    top, start = max(abs(v) for v in part), int(at * RATE)
    for i, v in enumerate(part[:len(buf) - start]):
        buf[start + i] += loud * v / top * min(1.0, (len(part) - i) / fade)

def heel(at, loud):
    start, soft = int(at * RATE), 0.0
    for i in range(int(0.12 * RATE)):
        t = i / RATE
        soft += (r.uniform(-1, 1) - soft) * 0.08                  # muffled: a sole on a wooden floor
        buf[start + i] += loud * (soft * 2.2 * math.exp(-t / 0.018) + 0.6 * math.sin(math.tau * 105 * t) * math.exp(-t / 0.035))

for step, (at, loud) in enumerate(((0.02, 1.0), (0.64, 0.85))):
    heel(at, loud * 0.22)                                          # only just there, under the metal
    ching(at + 0.01, step, loud)

def reverb(dry, tail=1.1, wet=0.45, ring=0.9):
    """A big empty room: echoes that crowd together and die away over `ring` seconds, losing their top end as they go."""
    out = dry + [0.0] * int(tail * RATE)
    late = [0.0] * len(out)
    send = [0.0] * int(0.025 * RATE) + out                          # the first wall is a moment away
    for delay in (0.0297, 0.0371, 0.0411, 0.0437, 0.0533, 0.0617):
        n = int(delay * RATE)
        back, line, soft = 10.0 ** (-3.0 * delay / ring), [0.0] * n, 0.0
        for i in range(len(out)):
            echo = line[i % n]
            soft += (echo - soft) * 0.6
            line[i % n] = send[i] + soft * back
            late[i] += echo / 6.0
    for delay in (0.0050, 0.0017):                                  # smeared, so the echoes are not heard one by one
        n = int(delay * RATE)
        line = [0.0] * n
        for i in range(len(late)):
            old = line[i % n]
            line[i % n] = late[i] + old * 0.7
            late[i] = old - late[i] * 0.7
    fade = int(0.25 * RATE)
    return [(d + wet * w) * min(1.0, (len(out) - i) / fade) for i, (d, w) in enumerate(zip(out, late))]

buf = reverb(buf)
scale = 0.8 / max(abs(v) for v in buf)
out = os.path.join(HERE, "..", "..", "assets", "alley", "spurs.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(v * scale * 32767)) for v in buf))
print("wrote spurs.wav", round(len(buf) / RATE, 2), "seconds")
