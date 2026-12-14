import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import R, SRC
from PIL import Image
import numpy as np

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
F = 6  # feather px

def inpaint(a, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    def row(y):  # avg of 3 rows outward
        ys = [min(max(y + d, 0), H - 1) for d in (0, -1 if y < y0 else 1, -2 if y < y0 else 2)]
        return a[ys, x0:x1].mean(0)
    def col(x):
        xs = [min(max(x + d, 0), W - 1) for d in (0, -1 if x < x0 else 1, -2 if x < x0 else 2)]
        return a[y0:y1, xs].mean(1)
    hasT, hasB, hasL, hasR = y0 > 0, y1 < H, x0 > 0, x1 < W
    u = ((np.arange(w) + 1) / (w + 1))[None, :, None]
    v = ((np.arange(h) + 1) / (h + 1))[:, None, None]
    L = col(x0 - 1) if hasL else None
    Rr = col(x1) if hasR else None
    T = row(y0 - 1) if hasT else None
    B = row(y1) if hasB else None
    if L is None: L = (1 - v[:, 0]) * T[0] + v[:, 0] * B[0]
    if Rr is None: Rr = (1 - v[:, 0]) * T[-1] + v[:, 0] * B[-1]
    if T is None: T = (1 - u[0]) * L[0] + u[0] * Rr[0]
    if B is None: B = (1 - u[0]) * L[-1] + u[0] * Rr[-1]
    C00, C10, C01, C11 = (T[0] + L[0]) / 2, (T[-1] + Rr[0]) / 2, (B[0] + L[-1]) / 2, (B[-1] + Rr[-1]) / 2
    P = ((1 - v) * T[None] + v * B[None] + (1 - u) * L[:, None] + u * Rr[:, None]
         - ((1 - u) * (1 - v) * C00 + u * (1 - v) * C10 + (1 - u) * v * C01 + u * v * C11))
    # light grain to match source texture
    P += np.random.normal(0, 0.8, P.shape)
    a[y0:y1, x0:x1] = P

def pushpull(img, known):
    h, w = known.shape
    if min(h, w) <= 2:
        k = known[..., None]
        m = (img * k).sum((0, 1)) / max(k.sum(), 1)
        out = img.copy(); out[~known] = m; return out
    h2, w2 = (h + 1) // 2, (w + 1) // 2
    pad = lambda a: np.pad(a, ((0, h2*2-h), (0, w2*2-w)) + ((0, 0),) * (a.ndim - 2), mode="edge")
    ip, kp = pad(img * known[..., None]), pad(known.astype(float))
    s = ip.reshape(h2, 2, w2, 2, 3).sum((1, 3)); c = kp.reshape(h2, 2, w2, 2).sum((1, 3))
    small = np.where(c[..., None] > 0, s / np.maximum(c, 1e-9)[..., None], 0)
    filled = pushpull(small, c > 0)
    chans = [np.asarray(Image.fromarray(filled[..., i].astype(np.float32), mode="F").resize((w, h), Image.BILINEAR)) for i in range(3)]
    up = np.stack(chans, -1)
    out = img.copy(); out[~known] = up[~known]
    return out

def feather(box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    def ramp(n, lo_edge, hi_edge):
        r = np.ones(n)
        k = np.linspace(0, 1, F + 2)[1:-1]
        if not lo_edge: r[:F] = k
        if not hi_edge: r[-F:] = np.minimum(r[-F:], k[::-1])
        return r
    rx = ramp(w, x0 == 0, x1 == W); ry = ramp(h, y0 == 0, y1 == H)
    return (np.outer(ry, rx) * 255).astype(np.uint8)

manifest = {}
for n, regs in R.items():
    orig = np.asarray(Image.open(f"{SRC}/{n}.png").convert("RGB")).astype(np.float64)
    mask = np.zeros((H, W), bool)
    for b in regs.values():
        x0, y0, x1, y1 = b
        mask[max(y0-2,0):y1+2, max(x0-2,0):x1+2] = True
    base = pushpull(orig, ~mask)
    base[mask] += np.random.normal(0, 0.7, base[mask].shape)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(f"{OUT}/s{n}_base.jpg", quality=90)
    for k, b in regs.items():
        x0, y0, x1, y1 = b
        crop = orig[y0:y1, x0:x1].astype(np.uint8)
        im = Image.fromarray(crop).convert("RGBA")
        im.putalpha(Image.fromarray(feather(b)))
        lossy = (n == 2 and k.startswith("photo")) or (n == 5 and k in ("c1","c2","c3"))
        im.save(f"{OUT}/s{n}_{k}.webp", quality=92, method=6) if lossy else im.save(f"{OUT}/s{n}_{k}.webp", lossless=True, method=6)
print("ok")
