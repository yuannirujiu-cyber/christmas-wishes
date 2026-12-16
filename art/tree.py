"""Render a pine tree from 3-D branch whorls, glass balls, light strands and stardust."""

from lights import *

rnd.seed(1225)
np.random.seed(1225)
W = 1200
CX = 600
size = (S * W, S * W)
fir = Image.new("RGBA", size)
draw = ImageDraw.Draw(fir)
emission = Image.new("RGB", size)
lamps = ImageDraw.Draw(emission)
ribbon = Image.new("RGB", size)
threads = ImageDraw.Draw(ribbon)


# Fork every shoot into fans of needles, with slightly upturned branch tips.
def spray(x, y, dx, dy, level, brightness, snow):
    side = 1 if dx > 0 else -1
    length = (dx * dx + dy * dy) ** 0.5
    if level == 0:
        shade = col((13, 41, 43), brightness)
        warm = rnd.random() < 0.155
        if warm:
            shade = col((88, 68, 38), brightness)
        end = (x + dx, y + dy)
        line(draw, [(x, y), end], shade, 1.1)
        for j in range(9):
            f = j / 10
            a = x + dx * f
            b = y + dy * f
            nx = R(0.18, 0.59) * dx + R(-4, 4)
            ny = R(0.18, 0.59) * dy + R(-6, 6)
            color = col(shade, R(0.6, 2.15))
            if snow and ny < 0 and rnd.random() < 0.73:
                color = col((111, 139, 150), R(0.36, 0.93) * brightness)
            line(draw, [(a, b), (a + nx, b + ny)], color, R(0.4, 0.95))
        if rnd.random() < 0.058:
            dot(lamps, *end, R(0.2, 1.2), col((252, 156, 62), R(0.5, 1)))
        return
    n = 9 if level == 2 else 7
    line(draw, [(x, y), (x + dx, y + dy)], col((36, 34, 29), brightness), level * 1.6)
    for j in range(n + 1):
        f = (j + R(-0.32, 0.32)) / n
        a = x + dx * f
        b = y + dy * f + sin(pi * f) * length * 0.058
        s = 1 if j % 2 else -1
        t = (1.24 - f * 0.67) * R(0.8, 1.16)
        nx = dx * R(0.1, 0.37) + t * s * length * 0.13 * side
        ny = dy * R(0.06, 0.23) + t * s * length * 0.22 - length * 0.115
        if level == 2:
            nx *= 0.89
            ny *= 0.63
        spray(
            a,
            b,
            nx,
            ny,
            level - 1,
            brightness * R(0.68, 1.35),
            snow or (s == -1 and rnd.random() < 0.2),
        )


def ball(x, y, r, color, speckled=False):
    # Painted reflections: a cool rim, a nearby window, and the tree lights below.
    x, y = point((x, y))
    r *= S
    rad = int(r) + 2
    h, v = np.mgrid[-rad : rad + 1, -rad : rad + 1].astype("f") / r
    dist = v * v + h * h
    z = np.sqrt(np.clip(1 - dist, 0, 1))
    normal = -v * 0.44 - h * 0.75 + z * 0.32
    luma = 0.38 + 0.52 * normal + 0.38 * normal**2 + 0.62 * (1 - z) ** 2
    spec = (
        np.exp(-((v + 0.39) ** 2 + (h + 0.49) ** 2) * 24)
        + np.exp(-((v - 0.72) ** 2 + (h - 0.03) ** 2) * 21) * 0.52
    )
    fire = np.exp(-((h - 0.58 + v * v * 0.26) ** 2) * 22) * (0.2 + 0.6 * np.clip(v, 0, 1))
    a = (
        luma[:, :, None] * color
        + spec[:, :, None] * (255, 230, 182)
        + fire[:, :, None] * (255, 150, 62)
    )
    a += (np.random.normal(0, 33 if speckled else 7, dist.shape) * np.clip(luma, 0.35, 1))[
        :, :, None
    ]
    tile = rgb(a)
    mask = Image.fromarray(np.uint8(dist <= 1) * 255)
    fir.paste(tile, (x - rad, y - rad), mask)
    for i in range(int(r * 0.35)):
        t = R(-1, 1)
        u = R(-0.6, 0.6)
        if t * t + u * u < 0.88:
            dot(
                lamps,
                (x + t * r) / S,
                (y + u * r) / S,
                R(0.35, 0.9),
                col((255, 174, 63), R(0.35, 1)),
            )
    dot(lamps, (x - 0.4 * r) / S, (y - 0.49 * r) / S, r * 0.082, (255, 238, 191))
    draw.rectangle(
        (x - r * 0.19, y - r * 1.18, x + r * 0.19, y - r * 0.95), fill=(174, 119, 50)
    )


# Back-to-front layers with hanging baubles and scattered warm lights.
poly(draw, [(CX, 150), (CX - 265, 916), (CX, 995), (CX + 265, 916)], (6, 20, 27))
for k in range(21, -1, -1):
    p = k / 21
    base = 154 + 776 * (p**1.08)
    width = 12 + (p**1.15) * 330
    count = round(7 + 23 * p)
    row = [tau * (j + R(0, 0.52)) / count for j in range(count)]
    for angle in sorted(row, key=sin):
        fx, depth = cos(angle), sin(angle)
        y = base + G(0, 9 * p + 3)
        dx = fx * width * R(0.87, 1.09)
        dy = width * (0.19 + 0.082 * depth) * R(0.54, 1.05) + R(-7, 13)
        a = CX + dx * 0.18
        b = y + dy * 0.09
        spray(a, b, dx * 0.82, dy * 0.91, 2, (0.94 + 0.21 * depth) * R(0.67, 1.36), False)
    for j in range(int(17 + 160 * p)):
        a = R(0, pi)
        x = CX + cos(a) * width * R(0.6, 1.11)
        y = base + G(0, 14 + 11 * p) + width * (0.16 + 0.09 * sin(a))
        dot(lamps, x, y, R(0.25, 1.22), col((255, 190, 90), R(0.32, 1)))
    for j in range(1 + round(4 * p)):
        a = pi * (j + R(0.05, 0.86)) / (1 + round(4 * p))
        x = CX + cos(a) * width * R(0.67, 0.92)
        y = base + width * (0.2 + 0.06 * sin(a)) + R(-6, 17)
        if k > 0:
            ball(
                x,
                y,
                (0.65 + p * 0.47) * R(8, 21),
                rnd.choice(
                    [
                        (208, 140, 55),
                        (245, 190, 98),
                        (240, 198, 126),
                        (235, 211, 170),
                        (175, 44, 25),
                        (170, 27, 20),
                    ]
                ),
                rnd.random() < 0.5,
            )

# Strands hanging in soft scallops on top of the pine.
for k in range(16):
    h = k / 15
    w = 13 + 329 * h**1.2
    y = 185 + 772 * h
    for j in range(int(w * 0.142) + 4):
        t = -1 + 2 * j / (int(w * 0.142) + 3)
        px = CX + t * w + G(0, 3.5)
        py = y + w * 0.19 * (1 - t * t) + sin(t * 7 - k * 0.97) * w * 0.047 + G(0, 4)
        r = R(1.25, 3.88) * (0.72 + 0.35 * h)
        c = rnd.choice(
            [(255, 167, 54), (255, 150, 36), (255, 209, 117), (255, 229, 170), (255, 189, 83)]
        )
        dot(lamps, px, py, r, c)
        dot(lamps, px, py, r * 0.62, (255, 249, 216))
        if rnd.random() < 0.09:
            flare(lamps, px, py, R(10, 26), (255, 197, 112), R(-0.35, 0.35))

# Soft motes, including a few crossing the silhouette of the tree.
for j in range(1900):
    t = rnd.random() ** 0.88
    y = 160 + t * 852
    x = CX + (rnd.choice([-1, 1]) * (R(0.4, 1.12) * (16 + 345 * t**1.24) + abs(G(0, 56))))
    radius = 0.25 + rnd.random() ** 3 * 2.15
    color = rnd.choice([(255, 182, 77), (244, 213, 162), (255, 136, 43)])
    if j % 57 == 0:
        flare(lamps, x, y, R(6, 22), color, 0.06)
    else:
        dot(lamps, x, y, radius, col(color, R(0.22, 0.88)))


def spool(t, phase=0):
    a = 3.63 * t * tau - 1.74 + phase
    w = 10 + 489 * t**1.19
    h = 136 + 916 * t**0.86
    return CX + w * cos(a), h + w * sin(a) * 0.111, sin(a)


# Spiraling filaments cross over the front, and tuck behind the branches.
for j in range(9):
    strand = []
    shift = R(-0.085, 0.085)
    offset = R(-0.021, 0.021)
    for i in range(2100):
        t = 0.047 + i / 2100 * 0.953
        x, y, z = spool(t, shift)
        y += t * 460 * offset + sin(t * 27 + j) * (0.6 + 4 * t)
        if z < -0.33 or i == 2099 or (t > 0.943 + j * 0.0065 and j != 1):
            if len(strand) > 1:
                line(
                    threads,
                    strand,
                    col((255, 204, 112), 0.78 if j < 4 else 0.27),
                    0.82 if j < 4 else 0.35,
                )
            strand = []
        else:
            strand.append((x, y))
for j in range(11700):
    t = R(0.04, 1) ** 0.74
    x, y, z = spool(t)
    if z < -0.32 or (t > 0.947 and R(0.947, 1) < t):
        continue
    scatter = (6 + 14 * t) * (rnd.random() ** 2 + 0.11)
    x += G(0, scatter * 0.86)
    y += G(0, scatter)
    dot(threads, x, y, 0.3 + rnd.random() ** 3 * 1.5, col((255, 205, 113), R(0.47, 1.47)))
    if j % 173 == 0:
        flare(threads, x, y, R(9, 24), (255, 219, 138), 0.17)

# Metallic, five pointed topper.
cy = 119
outer = 55
pts = [
    (CX + sin(i * pi / 5) * rad, cy - cos(i * pi / 5) * rad)
    for i in range(10)
    for rad in [outer if i % 2 == 0 else 0.46 * outer]
]
for j in range(10):
    end = pts[(j + 1) % 10]
    poly(
        draw,
        [(CX, cy), pts[j], end],
        [
            (254, 199, 71),
            (255, 238, 152),
            (232, 144, 34),
            (255, 241, 166),
            (241, 170, 33),
            (255, 232, 126),
            (255, 187, 45),
            (255, 245, 178),
            (229, 137, 22),
            (255, 246, 186),
        ][j],
    )
    line(lamps, [pts[j], end], (255, 176, 43), 1.4)
    line(lamps, [pts[j], (CX, cy)], (210, 134, 37), 0.7)

light = bloom(
    emission,
    [
        (1.7, (0.61, 0.58, 0.57)),
        (5, (1.64, 1.06, 0.62)),
        (15, (0.98, 0.62, 0.3)),
        (52, (0.75, 0.49, 0.26)),
    ],
)
light += bloom(
    ribbon,
    [
        (1, (0.68, 0.66, 0.55)),
        (4, (1.48, 1.01, 0.46)),
        (12, (1.54, 0.91, 0.36)),
        (26, (1.1, 0.74, 0.31)),
    ],
)
halo(light, CX, cy, 235, (105, 66, 23), 1, 3.6)
halo(light, CX - 2, cy - 1, 44, (216, 164, 97), 1, 2.6)
halo(light, CX, cy, 203, (124, 90, 49), 0.012, 2.8)
halo(light, CX, cy - 55, 4, (122, 85, 27), 16, 1.9)
halo(light, CX, 1029, 535, (82, 51, 17), 0.159, 1.8)
# Combine opaque needles and additive light as premultiplied layers.
a = np.asarray(fir, dtype="f")
alpha = a[:, :, 3:4] / 255
light *= np.clip(
    np.minimum.reduce([np.arange(size[0]), np.arange(size[0])[::-1]])[None, :, None] / 115, 0, 1
)
light *= np.clip(
    np.minimum.reduce([np.arange(size[0]), np.arange(size[0])[::-1]])[:, None, None] / 115, 0, 1
)
# Filmic shoulder: keep texture inside the brightest gold filaments.
tone = a[:, :, :3] + light
knee = np.maximum(0, tone - 178)
tone = np.minimum(178, tone) + 77 * (1 - np.exp(-knee / 77))
alpha = np.maximum(alpha, np.minimum(1, np.max(light, axis=-1, keepdims=True) / 245))
im = rgb(tone / np.maximum(0.001, alpha))
im.putalpha(Image.fromarray(np.uint8(alpha[:, :, 0] * 255)))
im = im.resize((1800, 1800), Image.Resampling.LANCZOS)
im.save(OUT / "fir.webp", quality=93, method=6)
