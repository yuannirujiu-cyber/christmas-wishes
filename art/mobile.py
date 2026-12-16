"""Smaller device assets and a tall crop with an undistorted sky."""

from lights import OUT, Image, ImageFilter

fir = Image.open(OUT / "fir.webp")
fir.resize((960, 960), Image.Resampling.LANCZOS).save(
    OUT / "fir-mobile.webp", quality=91, method=6
)
valley = Image.open(OUT / "midnight.webp")
tile = valley.crop((105, 0, 1113, 1728))
glow = valley.crop((770, 0, 1778, 1728))
mask = Image.linear_gradient("L").rotate(90).resize(tile.size)
tile = Image.composite(glow, tile, mask)
# Gather the lights of both villages towards the outer edges of the scene.
foot = Image.new("RGB", (1008, 1728))
for i in range(1008):
    t = i / 1008
    u = t * t * (3 - 2 * t)
    start = round(113 + 967 * t + 1575 * u)
    foot.paste(valley.crop((start, 0, start + 1, 1728)), (i, 0))
foot = foot.filter(ImageFilter.GaussianBlur(0.56))
fade = Image.linear_gradient("L").resize((1008, 360))
mask = Image.new("L", (1008, 1728), "black")
mask.paste(fade, (0, 860))
mask.paste(255, (0, 1220, 1008, 1728))
Image.composite(foot, tile, mask).save(OUT / "valley-mobile.webp", quality=90, method=6)
