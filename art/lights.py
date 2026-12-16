"""Light and lens primitives shared by the two offline illustrations."""

from pathlib import Path
from math import cos, sin, pi, sqrt, tau
import random as rnd
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
S = 2
R = rnd.uniform
G = rnd.gauss


def point(p):
    return tuple(round(v * S) for v in p)


def col(rgb, a=1):
    return tuple(max(0, min(255, round(i * a))) for i in rgb)


def dot(d, x, y, r, c):
    if r * S < 0.73:
        d.point(point((x, y)), c)
    else:
        d.ellipse(point((x - r, y - r, x + r, y + r)), c)


def line(d, pts, fill, width=0.6):
    d.line([point(p) for p in pts], fill, max(1, round(width * S)))


def poly(d, pts, c):
    d.polygon([point(p) for p in pts], fill=c)


def rgb(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def flare(d, x, y, r, c, angle=0, blades=4):
    for n in range(blades):
        a = angle + tau * n / blades
        dx, dy = cos(a), sin(a)
        length = r * (1 if n % 2 else 0.78)
        poly(
            d,
            [
                (x - r * dy * 0.068, y + r * dx * 0.068),
                (x + length * dx, y + length * dy),
                (x + r * dy * 0.068, y - r * dx * 0.068),
                (x - dx * r * 0.18, y - dy * r * 0.18),
            ],
            col(c, 0.64),
        )
    dot(d, x, y, r * 0.087, c)


def halo(a, x, y, r, tint, aspect=1, power=1):
    """Add an elliptical falloff in place, centered at (x, y)."""
    x, y, r = x * S, y * S, max(1, r * S)
    l, rgt = max(0, int(x - r)), min(a.shape[1], int(x + r + 1))
    t, b = max(0, int(y - r * aspect)), min(a.shape[0], int(y + r * aspect + 1))
    if l >= rgt or t >= b:
        return
    f, g = np.ogrid[t:b, l:rgt]
    val = (
        np.maximum(1 - np.sqrt(((g - x) / r) ** 2 + ((f - y) / r / aspect) ** 2), 0).astype("f")
        ** power
    )
    a[t:b, l:rgt] += val[:, :, None] * np.array(tint, dtype="f")


def bloom(im, passes):
    """Integrate light at several distances. Downsample wide radii first."""
    out = np.asarray(im, dtype="f").copy()
    for radius, amplitude in passes:
        scale = max(1, int(S * radius / 3))
        tmp = im
        if scale > 1:
            tmp = im.resize((im.width // scale, im.height // scale), Image.Resampling.BOX)
        tmp = tmp.filter(ImageFilter.GaussianBlur(radius * S / scale))
        if scale > 1:
            tmp = tmp.resize(im.size, Image.Resampling.BILINEAR)
        out += np.asarray(tmp, dtype="f") * np.asarray(amplitude, dtype="f")
    return out
