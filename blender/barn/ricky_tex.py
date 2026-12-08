"""Ricky's textures, painted with numpy and saved as PNG into blender/barn/tex/."""
import numpy as np, bpy
OUT = "C:/Users/antho/Desktop/FNAF Fangame/blender/barn/tex/"

def save(name, rgba):
    h, w = rgba.shape[:2]
    img = bpy.data.images.get(name) or bpy.data.images.new(name, w, h, alpha=True)
    if img.size[0] != w or img.size[1] != h: img.scale(w, h)
    lin = np.clip(rgba, 0, 1).astype(np.float32).copy()
    lin[..., :3] = lin[..., :3] ** 2.2 # painted as sRGB, stored linear so Blender writes it back unchanged
    img.pixels.foreach_set(lin.ravel())
    img.filepath_raw = OUT + name + ".png"; img.file_format = "PNG"; img.save()
    return img

def noise(w, h, scale, seed):
    """Tileable smooth noise 0..1."""
    r = np.random.RandomState(seed).rand(h, w)
    fx = np.fft.fftfreq(w)[None, :]; fy = np.fft.fftfreq(h)[:, None]
    f = np.exp(-((fx ** 2 + fy ** 2) * (scale ** 2)))
    n = np.real(np.fft.ifft2(np.fft.fft2(r) * f))
    n = (n - n.min()) / (n.max() - n.min() + 1e-9)
    return n

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def mix(c0, c1, t):
    return np.array(c0)[None, None, :] * (1 - t[..., None]) + np.array(c1)[None, None, :] * t[..., None]

def feather(name, kind, seed):
    w, h = 128, 256
    u = (np.arange(w) + 0.5) / w; v = (np.arange(h) + 0.5) / h
    U, V = np.meshgrid(u, v)                     # row index = v (root at row 0)
    d = np.abs(U - 0.5) * 2
    n1 = noise(w, h, 4.0, seed); n2 = noise(w, h, 1.2, seed + 1)
    # barbs sweep from the rachis down and out
    phase = d * 4.0 - V * 5.0 + n1 * 0.6
    barb = 0.5 + 0.5 * np.sin(phase * 2 * np.pi)
    fine = 0.5 + 0.5 * np.sin((d * 14.0 - V * 9.0 + n2 * 1.2) * 2 * np.pi)
    P = {
     "russet": ((0.40, 0.11, 0.04), (0.78, 0.33, 0.07), (0.10, 0.04, 0.02)),
     "copper": ((0.62, 0.30, 0.09), (0.95, 0.70, 0.36), (0.20, 0.07, 0.03)),
     "gold":   ((0.78, 0.46, 0.06), (1.00, 0.78, 0.22), (0.05, 0.03, 0.02)),
     "tail":   ((0.02, 0.07, 0.05), (0.05, 0.42, 0.28), (0.01, 0.02, 0.03)),
     "wing":   ((0.20, 0.07, 0.03), (0.52, 0.22, 0.06), (0.04, 0.03, 0.03)),
    }[kind]
    base, bright, dark = P
    col = mix(base, bright, 0.25 + 0.55 * smooth(0.1, 0.9, V * 0.6 + n2 * 0.5))
    col = col * (0.88 + 0.12 * barb[..., None]) * (0.94 + 0.06 * fine[..., None])
    lace = smooth(0.62, 0.98, d)
    if kind in ("russet", "copper", "wing"):
        col = col * (1 - 0.65 * lace[..., None]) + np.array(dark)[None, None, :] * 0.65 * lace[..., None]
    if kind == "gold":                           # the black stripe down the middle
        stripe = smooth(0.42, 0.18, d) * smooth(0.1, 0.35, V) * smooth(1.0, 0.8, V)
        col = col * (1 - stripe[..., None]) + np.array(dark)[None, None, :] * stripe[..., None]
    if kind == "tail":                           # green-blue-violet gloss
        sh = 0.5 + 0.5 * np.sin(V * 9 + d * 3 + n2 * 4)
        col = mix((0.03, 0.12, 0.08), (0.10, 0.55, 0.40), sh) * (0.8 + 0.2 * barb[..., None])
        col = col + np.array((0.12, 0.02, 0.2))[None, None, :] * (smooth(0.7, 1.0, sh) * 0.5)[..., None]
        eye = np.exp(-(((V - 0.78) / 0.07) ** 2 + (d / 0.5) ** 2))
        col = col * (1 - 0.8 * eye[..., None]) + np.array((0.02, 0.05, 0.2))[None, None, :] * 0.8 * eye[..., None]
    rach = np.exp(-(d / 0.03) ** 2) * (1.0 - 0.5 * V)
    col = col * (1 - 0.7 * rach[..., None]) + np.array(bright)[None, None, :] * 0.7 * rach[..., None] * 1.0
    tipdark = smooth(0.82, 1.0, V) * (0.35 if kind in ("russet", "wing") else 0.0)
    col = col * (1 - tipdark[..., None])
    # ragged edge: thin splits between barb groups, a frayed rim
    band = np.floor(V * h / 5).astype(int)
    r = np.random.RandomState(seed + 3).rand(band.max() + 1)[band]
    alpha = (d < 0.80 + 0.22 * r).astype(float) * smooth(1.02, 0.92, d)
    save(name, np.dstack([col, alpha]))

def grain(name, base, hi, seed, scale=2.5, w=256, creases=0.0):
    n = noise(w, w, scale, seed); fine = noise(w, w, 0.7, seed + 1)
    t = 0.5 * n + 0.5 * fine
    col = mix(base, hi, smooth(0.25, 0.8, t))
    if creases:
        cr = np.abs(noise(w, w, 1.6, seed + 2) - 0.5) < 0.012
        col = col * (1 - creases * cr[..., None])
    save(name, np.dstack([col, np.ones((w, w))]))

def scales(name, base, hi, seed, w=256):
    y, x = np.mgrid[0:w, 0:w] / w
    k = 14
    row = np.floor(y * k); xs = x * k + (row % 2) * 0.5
    fx = xs - np.floor(xs) - 0.5; fy = (y * k - row) - 0.5
    d = np.sqrt(fx ** 2 + (fy * 1.2) ** 2)
    edge = smooth(0.25, 0.5, d)
    n = noise(w, w, 1.5, seed)
    col = mix(base, hi, 0.4 + 0.5 * (1 - edge) * (0.6 + 0.4 * n))
    col = col * (1 - 0.55 * edge[..., None])
    save(name, np.dstack([col, np.ones((w, w))]))

def bandana(name, seed, w=256):
    y, x = np.mgrid[0:w, 0:w] / w
    n = noise(w, w, 1.0, seed)
    col = mix((0.55, 0.06, 0.08), (0.7, 0.1, 0.1), n)
    # paisley-ish dots in a diamond grid
    k = 8
    for ox, oy in ((0, 0), (0.5, 0.5)):
        fx = (x * k + ox) % 1 - 0.5; fy = (y * k + oy) % 1 - 0.5
        dot = smooth(0.22, 0.14, np.sqrt(fx ** 2 + fy ** 2))
        col = col * (1 - 0.85 * dot[..., None]) + np.array((0.95, 0.9, 0.82))[None, None, :] * 0.85 * dot[..., None]
    weave = 0.93 + 0.07 * (np.sin(x * w * 1.0) * np.sin(y * w * 1.0))
    save(name, np.dstack([col * weave[..., None], np.ones((w, w))]))

for nm, kind, sd in (("f_russet", "russet", 1), ("f_copper", "copper", 5), ("f_gold", "gold", 9), ("f_tail", "tail", 13), ("f_wing", "wing", 17)):
    feather(nm, kind, sd)
grain("t_leather", (0.22, 0.10, 0.045), (0.40, 0.20, 0.09), 21, creases=0.5)
grain("t_boot", (0.36, 0.17, 0.07), (0.62, 0.34, 0.15), 25, creases=0.35)
grain("t_belt", (0.10, 0.055, 0.03), (0.2, 0.11, 0.05), 27)
scales("t_scales", (0.55, 0.38, 0.06), (0.95, 0.72, 0.18), 29)
bandana("t_bandana", 31)
# skin of the face and head: red mask drives the core's colour
result = {"saved": [i.name for i in bpy.data.images if i.name.startswith(("f_", "t_"))]}
