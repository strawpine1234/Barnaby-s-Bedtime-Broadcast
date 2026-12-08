"""Hank's fur textures (numpy, same method as sally_tex.py): a warm tan coat and a dark brown one for ears and saddle."""
import numpy as np, bpy
exec("\n".join(open("C:/Users/antho/Desktop/FNAF Fangame/blender/barn/sally_tex.py").read().split("\n")[:26]))  # save/noise/smooth/mix

def fur(name, c0, c1, seed, w=256):
    n = noise(w, w, 3.0, seed); blot = noise(w, w, 9.0, seed + 2)
    # fine hair: noise stretched along one axis reads as short combed strands
    rs = np.random.RandomState(seed + 5).rand(w, w)
    k = np.exp(-((np.fft.fftfreq(w)[None, :] * 0.5) ** 2 + (np.fft.fftfreq(w)[:, None] * 40.0) ** 2) * 40)
    hair = np.real(np.fft.ifft2(np.fft.fft2(rs) * k)); hair = (hair - hair.min()) / (hair.max() - hair.min() + 1e-9)
    t = smooth(0.15, 0.85, 0.5 * n + 0.5 * hair)
    col = mix(c0, c1, t) * (0.93 + 0.14 * blot[..., None])
    save(name, np.dstack([col, np.ones((w, w))]))

fur("t_hound", (0.54, 0.38, 0.21), (0.72, 0.54, 0.32), 71)
fur("t_hound_dk", (0.20, 0.12, 0.07), (0.32, 0.20, 0.11), 73)
fur("t_hound_cream", (0.78, 0.66, 0.46), (0.93, 0.84, 0.66), 75)
result = {"saved": ["t_hound", "t_hound_dk", "t_hound_cream"]}
