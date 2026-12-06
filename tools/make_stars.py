"""The halls' star wallpaper, a seamless tile: assets/surfaces/stars.png.
Run with Blender's python (it needs numpy)."""
import math
import os
import random
import struct
import zlib

import numpy as np

N = 512
rng = random.Random(7)
nrng = np.random.default_rng(7)
y, x = np.mgrid[0:N, 0:N].astype(float)
img = np.zeros((N, N, 3)) + (44, 66, 98)
img[(x % 64) < 3] += (7, 9, 11) # Faint pinstripes.


def star(cx, cy, r, turn, colour):
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            dx, dy = x - cx - ox, y - cy - oy
            dist = np.hypot(dx, dy)
            if dist.min() > r + 2:
                continue
            step = math.pi / 5
            a = np.abs((np.arctan2(dy, dx) - turn) % (2 * step) - step) # 0 mid-notch, step at a tip.
            tip, notch = np.array((r, 0.0)), np.array((0.45 * r * math.cos(step), 0.45 * r * math.sin(step)))
            f = step - a # Angle from the tip.
            px, py = dist * np.cos(f), dist * np.sin(f)
            e = notch - tip
            side = (e[0] * (py - tip[1]) - e[1] * (px - tip[0])) / np.hypot(*e)
            cover = np.clip(0.5 - side * np.sign(e[0] * -tip[1] - e[1] * -tip[0]) * -1, 0, 1)[..., None]
            img[:] = img * (1 - cover) + np.array(colour) * cover


# Big and small stars in a half-drop repeat.
for i in range(4):
    for j in range(4):
        cx, cy = i * 128 + 40, j * 128 + 40 + (i % 2) * 64
        star(cx, cy, 25, -math.pi / 2 + rng.uniform(-0.2, 0.2), (196, 170, 106))
        star(cx + 66, cy + 52, 10, -math.pi / 2 + rng.uniform(-0.5, 0.5), (160, 168, 170))

# Age: seamless blotches and grain.
spec = np.fft.fft2(nrng.standard_normal((N, N)))
fx = np.fft.fftfreq(N) * N
blot = np.fft.ifft2(spec * np.exp(-(fx[None, :] ** 2 + fx[:, None] ** 2) / 40.0)).real
blot /= blot.std()
img *= (1 + 0.09 * blot - 0.1 * np.clip(blot - 1, 0, 2))[..., None]
img += nrng.normal(0, 4, (N, N))[..., None]
data = np.clip(img, 0, 255).astype(np.uint8)


def chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


out = os.path.join(os.path.dirname(__file__), "..", "assets", "surfaces", "stars.png")
with open(out, "wb") as f:
    f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + row.tobytes() for row in data), 9)) + chunk(b"IEND", b""))
