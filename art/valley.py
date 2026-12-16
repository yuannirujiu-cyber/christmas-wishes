"""Paint a snowy alpine night with layered atmospheric perspective. No stock imagery."""

from lights import *

rnd.seed(5214)
np.random.seed(15)
W, H = 1800, 1080
size = (W * S, H * S)


def noise(w, h):
    field = Image.fromarray(np.random.normal(0, 1, (h, w)).astype("f"))
    return np.asarray(field.resize(size, Image.Resampling.BICUBIC))


def terrain(w):
    a = np.random.normal(0, 1, w)
    return np.interp(np.linspace(0, w - 1, W * S), np.arange(w), a)


def pines(d, x, y, h, shade, snow):
    span = h * R(0.12, 0.23)
    line(d, [(x, y - h), (x, y)], shade, h * 0.021)
    for i in range(19):
        t = (i + 1) / 21
        for side in (-1, 1):
            r = span * (0.075 + t) * R(0.66, 1.17) * side
            top = y - h + h * t * 0.95
            end = top + h * R(0.036, 0.093) * (1 + t)
            poly(d, [(x, top - h * 0.08), (x + r, end), (x, top + h * 0.06)], shade)
            if h < 30:
                continue
            for j in range(5):
                f = R(0.22, 1.05)
                a = x + r * f
                b = top + (end - top) * f
                k = h * R(0.019, 0.067)
                poly(
                    d,
                    [
                        (a - r * 0.5, b - h * 0.042),
                        (a + k * side * 0.74, b - k * R(-0.5, 0.42)),
                        (a, b + k * 0.53),
                        (x, top),
                    ],
                    col(shade, R(0.95, 1.05)),
                )
                if rnd.random() < snow:
                    lit = (shade[0] + 16, shade[1] + 23, shade[2] + 31)
                    poly(
                        d,
                        [
                            (a - r * 0.48, b - h * 0.062),
                            (a + side * k * 0.52, b - k * 0.15),
                            (a - side * k * 0.26, b - k * 0.24),
                        ],
                        col(lit, R(0.75, 1.07)),
                    )


Y, X = np.ogrid[: H * S, : W * S]
x, y = (X / (W * S)).astype("f"), (Y / (H * S)).astype("f")
cloud = sum(noise(6 * 2**i, 5 * 2**i) * (0.63**i) for i in range(7))
sky = np.zeros((H * S, W * S, 3), "f")
sky[:] = (3, 10, 25)
sky += np.exp(-((x - 0.72) ** 2 / 0.103 + (y - 0.48) ** 2 / 0.125))[:, :, None] * (9, 28, 54)
sky += np.exp(-((x - 0.36) ** 2 / 0.3 + (y - 0.78) ** 2 / 0.037))[:, :, None] * (14, 33, 58)
belt = np.exp(-((y - 0.8 + 0.84 * x) ** 2 / 0.042))
sky += np.maximum(0, 1 + 0.32 * cloud[:, :, None]) * belt[:, :, None] * (3, 6.5, 15)
sky += cloud[:, :, None] * (1.2, 1.95, 3.6)
halo(sky, 1260, 765, 1000, (44, 66, 80), 0.49, 1.5)
halo(sky, 178, 798, 564, (24, 41, 58), 0.57, 1.9)
cosmos = Image.new("RGB", size)
stars = ImageDraw.Draw(cosmos)
for k in range(4900):
    px = R(0, W)
    py = R(0, 810) if k < 2400 else G(890 - 0.54 * px, 84)
    tone = rnd.choice([(158, 193, 232), (255, 222, 177), (189, 219, 246), (224, 240, 255)])
    dot(stars, px, py, 0.18 + rnd.random() ** 4 * 0.74, col(tone, R(0.09, 0.83)))
for k in range(61):
    px, py = R(0, W), R(12, 823)
    tint = rnd.choice([(155, 206, 255), (255, 202, 132), (187, 215, 255)])
    if k % 4 == 0:
        flare(stars, px, py, R(3, 9), tint, 0.07)
    else:
        dot(stars, px, py, R(0.8, 1.42), tint)
    halo(sky, px, py, R(7, 23), col(tint, 0.48), 1, 3)
sky += bloom(cosmos, [(2, 0.47), (8, 0.55)])

# Rocky ridges, fading behind a band of blue mist.
for k in range(3):
    ridge = 742 + 34 * k - 21 * np.sin(x[0] * 11 + 3 * k) - np.abs(0.48 - x[0]) * 150
    for i in range(7):
        ridge += terrain(11 * 2**i) * 32 * 0.52**i
    distance = Y / S - ridge
    edge = np.clip(distance / 45, 0, 1)[:, :, None]
    rock = (1 - edge) * (36 - k * 9, 65 - k * 12, 97 - k * 16) + edge * (
        47 - k * 9,
        77 - k * 13,
        103 - k * 15,
    )
    if k == 0:
        face = np.clip(np.gradient(ridge) * 0.83 + 0.08, 0.04, 0.59)
        rock += face[None, :, None] * (1 - edge) ** 4 * (47, 53, 57)
    sky = np.where(distance[:, :, None] > 0, rock + cloud[:, :, None] * 2.2, sky).astype("f")
    del rock, edge, distance

# Distant conifers, three distinct planes.
landscape = rgb(sky)
for k in range(3):
    ld = ImageDraw.Draw(landscape)
    for _ in range(1170 // (k + 1)):
        px = R(-15, W + 15)
        py = 844 - 45 * (px / W - 0.36) ** 2 + 18 * k - 29 * cos(px / 193 + k * 0.81)
        h = R(15, 41 + k * 29) * (1 + 0.45 * cos(px / 97 + k * 0.93))
        pines(
            ld, px, py, h, col((25 - 6 * k, 45 - 9 * k, 69 - 11 * k), R(0.92, 1.14)), 0.03 * k
        )
    landscape = landscape.filter(ImageFilter.GaussianBlur((1.14 - 0.25 * k) * S))

snow = np.asarray(landscape, dtype="f").copy()
fine = noise(1850, 1060)
for k in range(4):
    drift = [
        814 + 11 * np.sin(9 * x - 0.5),
        843 - 23 * np.cos(x * 12 - 2),
        884 - 39 * np.cos(x * 9 + 0.17),
        983 - 62 * np.cos(x * 8 - 1.1),
    ][k]
    fall = Y / S - drift - cloud * 1.9
    weight = np.clip(fall / 82, 0, 1)
    surface = (1 - weight[:, :, None]) * (48 - k * 7, 79 - k * 9, 113 - k * 10) + weight[
        :, :, None
    ] * (15 - k * 3, 32 - k * 5, 59 - k * 7)
    surface += np.exp(-np.abs(fall[:, :, None]) * R(0.09, 0.24)) * (4, 6, 9)
    snow = np.where(
        fall[:, :, None] > 0,
        surface + cloud[:, :, None] * (1.23, 1.65, 2.1) + fine[:, :, None] * 1.7,
        snow,
    ).astype("f")
    del surface, weight, fall

landscape = rgb(snow)
ld = ImageDraw.Draw(landscape)
for edge in (0, W):
    for k in range(34):
        dx = rnd.random() ** 1.75
        px = edge + dx * 308 * (1 if edge == 0 else -1)
        h = R(83, 314) * (1 - dx * 0.72)
        pines(ld, px, 824 + R(4, 33), h, col((8, 22, 36), R(0.79, 1.23)), 0.33)
    for k in range(7):
        px = edge + R(0, 125) * (1 if edge == 0 else -1)
        pines(
            ld,
            px,
            870 + R(-12, 13),
            R(170, 485) * (1 - abs(px - edge) / 242),
            col((4, 13, 24), R(0.83, 1.32)),
            0.47,
        )

# A miniature hamlet seen through the trees.
village = Image.new("RGB", size)
windows = ImageDraw.Draw(village)
for m in range(196):
    px = R(84, 1777)
    py = 817 + 18 * sin(px / 220) + G(0, 3.8)
    dot(windows, px, py, R(0.6, 2.5), col((255, 201, 134), R(0.39, 0.94)))
for tx, ty, s in [
    (342, 842, 0.42),
    (298, 847, 0.61),
    (228, 854, 1.1),
    (165, 857, 0.64),
    (1577, 835, 0.64),
    (1624, 852, 1.1),
]:

    def p(a, b):
        return tx + a * s, ty + b * s

    def box(a, b, w, h, c, d=ld):
        poly(d, [p(a, b), p(a, b + h), p(a + w, b + h), p(a + w, b)], c)

    box(6, -65, 8, 37, (12, 23, 39))
    box(-29, -29, 61, 31, (34, 27, 27))
    poly(ld, [p(-28, -29), p(-8, -53), p(11, -29)], (30, 29, 32))
    poly(ld, [p(14, -24), p(-8, -53), p(18, -53), p(39, -24)], (98, 115, 138))
    line(ld, [p(-36, -24), p(-9, -56), p(19, -56), p(41, -25)], (127, 152, 174), 4 * s)
    line(ld, [p(-9, -55), p(15, -24), p(40, -24)], (150, 166, 176), 3 * s)
    for a, b in [(-22, -22), (-6, -22), (14, -21), (-12, -39)]:
        for dx in (0, 4):
            for dy in (0, 6):
                box(a + dx, b + dy, 3, 5, (255, 181, 83), windows)
    for j in range(14):
        dot(windows, *p(j * 5 - 31, -25), 0.91 * s, (255, 182, 90))
    pines(ld, *p(43, 1), s * 79, (6, 18, 33), 0.63)

night = np.asarray(landscape, dtype="f").copy()
night += bloom(
    village, [(2, (1.37, 0.86, 0.34)), (5, (2.6, 1.66, 0.95)), (19, (3.1, 1.4, 0.55))]
)
for j in range(5400):
    px, py = R(0, W), R(824, 1080)
    if j % 34 == 0:
        halo(night, px, py, R(3, 9), (43, 56, 76), 0.82, 1.9)
    halo(night, px, py, R(0.4, 1.92), col((190, 201, 231), R(0.04, 0.78)), 0.72, 1.2)
# Blue hour, with a darker left side for lettering and vignetting near the foot.
night *= 1 - 0.25 * np.exp(-((x - 0.284) ** 2 / 0.07 + (y - 0.504) ** 2 / 0.16))[:, :, None]
night *= 1 - 0.74 * np.clip((y - 0.84) / 0.16, 0, 1)[:, :, None]
night += fine[:, :, None] * 0.93
rgb(night).resize((2880, 1728), Image.Resampling.LANCZOS).save(
    OUT / "midnight.webp", quality=91, method=6
)
