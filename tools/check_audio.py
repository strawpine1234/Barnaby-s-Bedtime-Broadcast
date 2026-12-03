"""Measure every sound, and draw spectrograms to the PNG named on the command line."""
import glob, os, struct, sys, wave, zlib
import numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
W, H, COLS = 300, 110, 6
tiles = []
print("%-18s %6s %6s %6s %7s %6s" % ("name", "sec", "peak", "rms dB", "centre", "seam"))
for p in sorted(glob.glob(A + "/*.wav")):
    with wave.open(p) as f:
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768.0
    sp = np.abs(np.fft.rfft(x)); fr = np.fft.rfftfreq(len(x), 1 / 44100)
    # How large the wrap-around jump is next to the usual step between samples.
    seam = abs(x[0] - x[-1]) / (np.percentile(np.abs(np.diff(x)), 99) + 1e-9)
    n = os.path.basename(p)[:-4]
    print("%-18s %6.2f %6.2f %6.1f %7.0f %6.2f" % (n, len(x) / 44100, np.abs(x).max(), 20 * np.log10(x.std()), (sp**2 * fr).sum() / (sp**2).sum(), seam if "_loop" in n else 0))
    N = 2048
    at = np.linspace(0, max(len(x) - N, 0), W - 4).astype(int)
    y = np.pad(x, (0, N))
    S = np.array([np.abs(np.fft.rfft(y[a:a + N] * np.hanning(N))) for a in at]).T
    rows = np.geomspace(2, 600, H - 4).astype(int)[::-1]
    img = np.clip((20 * np.log10(S[rows] + 1e-5) + 50) / 100, 0, 1)
    t = np.full((H, W), 0.25); t[:H - 4, :W - 4] = img; tiles.append(t)
while len(tiles) % COLS: tiles.append(np.zeros((H, W)))
g = np.vstack([np.hstack(tiles[i:i + COLS]) for i in range(0, len(tiles), COLS)])
raw = b"".join(b"\0" + r.tobytes() for r in (g * 255).astype(np.uint8))
c = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
open(sys.argv[1], "wb").write(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", g.shape[1], g.shape[0], 8, 0, 0, 0, 0)) + c(b"IDAT", zlib.compress(raw)) + c(b"IEND", b""))
