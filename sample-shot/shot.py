"""8 second test: hook, walk, angry close-up, night. Lessons from 4 reference Shorts."""
import math, random, subprocess
from PIL import Image, ImageChops, ImageDraw, ImageFont

# Numbers measured from the reference Shorts
W, H, FPS, SECONDS = 1080, 1920, 30, 8
WORD_TIME, CAPTION_Y, DISSOLVE = 0.30, 0.707, 0.25
STARTS = [0, 2.0, 4.2, 6.2]      # a new shot about every 2 seconds
SS = 2                      # draw 2x bigger, then shrink = smooth edges
F, HORIZON = 1100, 0.40     # lens strength, horizon height
WORDS = ("He sawed a gap into the railroad His boss was furious You broke my line "
         "But that night the gap saved it all").split()
INK = (25, 20, 25)

def ease(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)

def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))

def font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size)

def project(cam, x, y, z):
    d = max(z - cam[2], 0.6)
    return ((W / 2 + F * (x - cam[0]) / d) * SS, (H * HORIZON + F * (cam[1] - y) / d) * SS)

def quad(dr, cam, pts, color):
    dr.polygon([project(cam, *p) for p in pts], fill=color)

def world(dr, cam):
    top = int(H * HORIZON * SS)
    for y in range(0, top, 8):                       # sky gradient
        c = mix((45, 105, 195), (190, 215, 240), y / top)
        dr.rectangle([0, y, W * SS, y + 8], fill=tuple(map(int, c)))
    dr.rectangle([0, top, W * SS, H * SS], fill=(188, 112, 78))
    near = cam[2] + 0.7
    rnd = random.Random(4)
    for i in range(60, -1, -1):                      # far to near
        z0, z1 = i * 2.0, i * 2.0 + 2.0
        if z1 <= near:
            continue
        z0 = max(z0, near)
        fog = min(i / 55, 0.85)
        def tint(c):
            return tuple(map(int, mix(c, (200, 190, 225), fog)))
        for k, c in enumerate([(120, 40, 45), (185, 65, 40), (232, 108, 45), (205, 75, 45), (240, 135, 60)]):
            def edge(n, level):                      # shared corners = no holes
                return 3.2 + level * .15 + ((n * 7 + level * 3) % 5) * .12
            quad(dr, cam, [(edge(i, k), k * 1.5, z0), (edge(i + 1, k), k * 1.5, z1),
                           (edge(i + 1, k + 1), (k + 1) * 1.5, z1), (edge(i, k + 1), (k + 1) * 1.5, z0)], tint(c))
        quad(dr, cam, [(-6, 0, z0), (-3, 0, z0), (-3, 0, z1), (-6, 0, z1)], tint((40, 80, 180)))
        if i * 2.0 + 0.9 > near:                     # wooden sleeper
            a = max(i * 2.0 + 0.4, near)
            quad(dr, cam, [(-1.5, .02, a), (1.5, .02, a), (1.5, .02, i * 2 + .9), (-1.5, .02, i * 2 + .9)], tint((95, 60, 45)))
        for x in (-0.8, 0.8):                        # steel rails
            quad(dr, cam, [(x - .08, .14, z0), (x + .08, .14, z0), (x + .08, .14, z1), (x - .08, .14, z1)], tint((75, 70, 90)))
        for _ in range(14):                          # pebbles
            x, z = rnd.uniform(-2.6, 2.8), rnd.uniform(i * 2.0, i * 2.0 + 2)
            if near < z < cam[2] + 25:
                px, py = project(cam, x, .03, z)
                r = F * SS * .05 / (z - cam[2])
                dr.ellipse([px - r, py - r * .6, px + r, py + r * .6], fill=tint((140, 100, 90)))

def character(dr, cam, x, z, t, shirt, hat, mood, walking=False, talking=False, sawing=False):
    d = z - cam[2]
    if d < 1:
        return
    u = F * SS / d                                   # pixels per world unit
    fx, fy = project(cam, x, 0.15, z)
    step = math.sin(t * 2 * math.pi * 1.8) if walking else 0
    bob = abs(step) * .07 if walking else math.sin(t * 2.4) * .015   # breathing
    def P(px, py):
        return (fx + px * u, fy - (py + bob) * u)
    def oval(px, py, rx, ry, fill, line=.035):
        a, b = P(px - rx, py + ry), P(px + rx, py - ry)
        dr.ellipse([a, b], fill=fill, outline=INK, width=max(int(line * u), 1))
    def line(pts, width, fill=INK):
        dr.line([P(*p) for p in pts], fill=fill, width=max(int(width * u), 1), joint="curve")
    dr.ellipse([fx - .55 * u, fy - .09 * u, fx + .55 * u, fy + .09 * u], fill=(85, 50, 45))  # shadow
    for side in (-1, 1):                             # legs with knees
        swing = step * side * .22
        line([(side * .13, .75), (side * .17 + swing * .6, .40), (side * .2 + swing, max(swing, 0) * .3 - bob)], .07)
    lean = .05 if walking else 0
    oval(lean, 1.02, .30, .38, shirt)                # body
    line([(lean, 1.33), (lean, .72)], .03)
    wave = math.sin(t * 5) * .08 if talking else 0
    for side in (-1, 1):                             # arms
        hand_
