"""Turns the bird's green-screen landing into one transparent animation every app can play.
Run: python tools/bird.py tools/landing-source.mp4 shared   (needs numpy, pillow, ffmpeg, img2webp, cwebp)
Writes landing.webp (plays once, stops on the last frame), perched.webp (that last frame) and landing.json: where the feet grip,
and how far the wire gives in each frame, both as a share of the picture's width."""
import json, subprocess, sys, tempfile, pathlib
import numpy as np
from PIL import Image

def key(rgb):
    f = rgb.astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]; m = np.maximum(r, b)
    a = 1 - np.clip(((g - m) / (g + 10) - .10) / .42, 0, 1)
    return np.dstack([r, np.minimum(g, m), b, a * 255]).clip(0, 255).astype(np.uint8)

def mend(rgb, cut):
    """The wire passes in front of the tail, so cutting it out leaves a slit. Find the wire, then fill the slit from the feathers either side."""
    h, w = cut.shape[:2]; top = int(h * .64); f = rgb[top:int(h * .72)].astype(int)
    ys, xs = np.where((f[..., 1] > 60) & (f[..., 1] < 145) & (f[..., 1] - np.maximum(f[..., 0], f[..., 2]) > 45))
    ys = ys + top; ok = np.abs(ys - np.median(ys)) < 24; line = np.polyfit(xs[ok], ys[ok], 4); r = 6
    for x in range(w):
        y = int(round(np.polyval(line, x))); a, b = cut[y - r, x].astype(float), cut[y + r, x].astype(float)
        if a[3] > 90 and b[3] > 90:
            for i in range(-r + 1, r): cut[y + i, x] = a + (b - a) * (i + r) / (2 * r)
    return cut, float(np.polyval(line, 850 / 1280 * w))

def tip(cut, deep=26):
    """Where a wing leaves the top of the video it is cut flat. Round it into a wingtip."""
    span = np.where(cut[1, :, 3] > 120)[0]
    if len(span) > 6:
        for y in range(deep):
            on = np.where(cut[y, span[0] - 40 if span[0] > 40 else 0:span[-1] + 40, 3] > 40)[0] + max(span[0] - 40, 0)
            if len(on):
                c, half = (on[0] + on[-1]) / 2, (on[-1] - on[0]) / 2 * (1 - (1 - y / deep) ** 2) ** .5; x = np.arange(on[0], on[-1] + 1)
                cut[y, x, 3] = cut[y, x, 3] * np.clip(half - abs(x - c) + .5, 0, 1)
    return cut

GRIP = (850, 484)            # where the feet hold the wire, in the 1280 x 720 video
EACH = 83                    # milliseconds a drawing: five refreshes at 60 Hz, ten at 120, so phones keep time
FRAME = (46, 0, 1210, 720)   # fixed: every app places the bird by where GRIP falls inside this
CUT = range(64, 76)          # it brakes twice in the video; one beat is enough, and 62 runs straight into 76
def ease(i):
    """Braking opens both wings flat towards you, which makes the bird seem to balloon. Bring it down a little while they are open."""
    t = np.interp(i, [44, 58, 78, 92], [0, 1, 1, 0]); return 1 - .16 * t * t * (3 - 2 * t)

def shrink(cut, k):
    if k > .999: return cut
    a = cut.astype(np.float32); a[..., :3] *= a[..., 3:] / 255; h, w = a.shape[:2]; x, y = GRIP
    im = [Image.fromarray(a[..., c]).transform((w, h), Image.AFFINE, (1 / k, 0, x - x / k, 0, 1 / k, y - y / k), Image.BICUBIC) for c in range(4)]
    a = np.dstack([np.array(c) for c in im]).clip(0, 255); a[..., :3] /= np.maximum(a[..., 3:], 1) / 255
    return a.clip(0, 255).astype(np.uint8)

def main(src, out, width=1164):
    out = pathlib.Path(out); tmp = pathlib.Path(tempfile.mkdtemp())
    subprocess.run(["ffmpeg", "-v", "error", "-i", src, str(tmp / "in%04d.png")], check=True)
    frames, wire = [], []
    for i, p in enumerate(sorted(tmp.glob("in*.png"))):
        if i % 2 or i in CUT: continue   # the video shows every drawing twice
        rgb = np.array(Image.open(p).convert("RGB")); cut, y = mend(rgb, key(rgb)); frames.append(shrink(tip(cut), ease(i))); wire.append(round(y, 1))
    x0, y0, x1, y1 = FRAME; k = width / (x1 - x0)
    size = (width, round((y1 - y0) * k)); args = []
    for i, f in enumerate(frames):
        f[f[..., 3] < 10] = 0; p = tmp / f"out{i:04d}.png"
        Image.fromarray(f[y0:y1, x0:x1]).resize(size, Image.LANCZOS).save(p); args.append(str(p))
    subprocess.run(["img2webp", "-loop", "1", "-lossy", "-q", "62", "-m", "4", "-d", str(EACH), *args, "-o", str(out / "landing.webp")], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cwebp", "-quiet", "-q", "88", args[-1], "-o", str(out / "perched.webp")], check=True)
    print("frames", len(frames), "crop", (int(x0), int(y0), int(x1), int(y1)), "size", size, "bytes", (out / "landing.webp").stat().st_size, "scale", round(k, 4))
    dip = [round((y - GRIP[1]) * k / width, 5) if i >= 32 else 0 for i, y in enumerate(wire)]; dip[-1] = 0
    about = {"each": EACH, "ratio": round(size[1] / size[0], 5), "grip": [round((GRIP[0] - x0) / (x1 - x0), 4), round((GRIP[1] - y0) / (y1 - y0), 4)], "dip": dip}
    (out / "landing.json").write_text(json.dumps(about) + "\n")
    return tmp

if __name__ == "__main__": print(main(sys.argv[1], sys.argv[2]))
