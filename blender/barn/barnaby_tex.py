"""Tape 1 Barnaby's textures (numpy, same method as sally_tex.py)."""
import numpy as np, bpy
exec("\n".join(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/sally_tex.py").read().split("\n")[:26]))  # save/noise/smooth/mix

def fur(name, c0, c1, seed, w=256):
    n = noise(w, w, 3.0, seed); blot = noise(w, w, 9.0, seed + 2)
    rs = np.random.RandomState(seed + 5).rand(w, w)
    k = np.exp(-((np.fft.fftfreq(w)[None, :] * 0.5) ** 2 + (np.fft.fftfreq(w)[:, None] * 40.0) ** 2) * 40)
    hair = np.real(np.fft.ifft2(np.fft.fft2(rs) * k)); hair = (hair - hair.min()) / (hair.max() - hair.min() + 1e-9)
    t = smooth(0.15, 0.85, 0.5 * n + 0.5 * hair)
    save(name, np.dstack([mix(c0, c1, t) * (0.95 + 0.10 * blot[..., None]), np.ones((w, w))]))

def weave(name, base, seed, twill=False, depth=0.14, w=256):
    y, x = np.mgrid[0:w, 0:w]
    if twill: th = 0.5 + 0.5 * np.sin((x + y) * 2 * np.pi / 8)
    else: th = 0.5 + 0.25 * np.sin(x * 2 * np.pi / 4) + 0.25 * np.sin(y * 2 * np.pi / 4)
    n = noise(w, w, 1.0, seed); blot = noise(w, w, 10.0, seed + 1)
    v = 1.0 - depth / 2 + depth * (0.6 * th + 0.4 * n)
    col = np.array(base)[None, None, :] * (v * (0.96 + 0.08 * blot))[..., None]
    save(name, np.dstack([col, np.ones((w, w))]))

fur("t_badger_white", (0.86, 0.84, 0.78), (0.98, 0.96, 0.91), 81)
fur("t_badger_dark", (0.05, 0.05, 0.055), (0.13, 0.12, 0.13), 83)
weave("t_denim", (0.17, 0.27, 0.46), 91, twill=True, depth=0.3)
weave("t_redshirt", (0.72, 0.07, 0.07), 93, depth=0.16)
weave("t_creamshirt", (0.95, 0.89, 0.73), 95, depth=0.10)
weave("t_felt", (0.74, 0.60, 0.37), 97, depth=0.2)
fur("t_suede", (0.40, 0.23, 0.11), (0.52, 0.32, 0.17), 99)
result = {"saved": 7}
