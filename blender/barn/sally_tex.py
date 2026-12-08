"""Sally's textures, painted with numpy and saved as PNG into blender/barn/tex/ (same method as ricky_tex.py)."""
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
    r = np.random.RandomState(seed).rand(h, w)
    fx = np.fft.fftfreq(w)[None, :]; fy = np.fft.fftfreq(h)[:, None]
    f = np.exp(-((fx ** 2 + fy ** 2) * (scale ** 2)))
    n = np.real(np.fft.ifft2(np.fft.fft2(r) * f))
    return (n - n.min()) / (n.max() - n.min() + 1e-9)

def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def mix(c0, c1, t):
    return np.array(c0)[None, None, :] * (1 - t[..., None]) + np.array(c1)[None, None, :] * t[..., None]

def pigskin(name, seed, w=256):
    """Warm pink skin: soft blotches, tiny pores and fine bristle dots."""
    n = noise(w, w, 3.0, seed); fine = noise(w, w, 0.6, seed + 1); blot = noise(w, w, 8.0, seed + 2)
    col = mix((0.88, 0.42, 0.52), (0.97, 0.58, 0.67), smooth(0.2, 0.8, 0.6 * n + 0.4 * fine))
    col = col * (0.94 + 0.10 * blot[..., None]) + np.array((0.05, 0.0, 0.0))[None, None, :] * smooth(0.55, 0.9, blot)[..., None]
    pores = noise(w, w, 0.35, seed + 3) > 0.8
    col = col * (1 - 0.14 * pores[..., None])
    save(name, np.dstack([col, np.ones((w, w))]))

def gingham(name, base, check, seed, k=16, w=256):
    """Classic two-tone gingham: stripes each way, darker where they cross, woven grain."""
    y, x = np.mgrid[0:w, 0:w] / w
    sx = (np.floor(x * k) % 2 == 0).astype(float); sy = (np.floor(y * k) % 2 == 0).astype(float)
    t = 0.5 * sx + 0.5 * sy                        # 0 white, 0.5 one stripe, 1 both
    col = mix((0.97, 0.95, 0.90), check, 0.62 * t * (1.0 + 0.0 * x))
    col = col * (1 - 0.12 * (t == 1.0)[..., None])
    weave = 0.94 + 0.06 * np.sin(x * w * 2.0 * np.pi / 2.0) * np.sin(y * w * 2.0 * np.pi / 2.0)
    n = noise(w, w, 1.2, seed)
    save(name, np.dstack([col * weave[..., None] * (0.95 + 0.05 * n[..., None]), np.ones((w, w))]))

def cotton(name, seed, w=256):
    n = noise(w, w, 1.0, seed); y, x = np.mgrid[0:w, 0:w] / w
    weave = 0.93 + 0.07 * np.sin(x * w * np.pi) * np.sin(y * w * np.pi)
    col = mix((0.86, 0.82, 0.74), (0.97, 0.95, 0.90), smooth(0.2, 0.8, n)) * weave[..., None]
    save(name, np.dstack([col, np.ones((w, w))]))

def shoe(name, seed, w=256):
    n = noise(w, w, 2.0, seed); fine = noise(w, w, 0.7, seed + 1)
    col = mix((0.38, 0.05, 0.07), (0.62, 0.10, 0.11), smooth(0.25, 0.8, 0.5 * n + 0.5 * fine))
    cr = np.abs(noise(w, w, 1.6, seed + 2) - 0.5) < 0.012
    col = col * (1 - 0.35 * cr[..., None])
    save(name, np.dstack([col, np.ones((w, w))]))

def hairtex(name, seed, w=256):
    """Streaked ginger hair: long fine strands in lighter and darker runs."""
    y, x = np.mgrid[0:w, 0:w] / w
    n = noise(w, w, 1.5, seed); fine = noise(w, w, 0.5, seed + 1)
    streak = 0.5 + 0.5 * np.sin((x * 70 + n * 5) * np.pi)
    t = 0.45 * streak + 0.35 * n + 0.2 * fine
    col = mix((0.66, 0.38, 0.12), (0.96, 0.7, 0.28), smooth(0.25, 0.8, t))
    save(name, np.dstack([col, np.ones((w, w))]))

pigskin("t_pig", 41)
hairtex("t_hair", 49)
gingham("t_gingham", None, (0.78, 0.10, 0.14), 43)
cotton("t_cotton", 45)
shoe("t_shoe", 47)
result = {"saved": ["t_pig", "t_gingham", "t_cotton", "t_shoe", "t_hair"]}
