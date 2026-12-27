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
        hand_y = .85 + (wave if side > 0 else 0) - step * side * .1
        hand_x = side * .52
        if sawing and side < 0:                      # sawing arm goes back and forth
            hand_x, hand_y = -.55 + math.sin(t * 14) * .18, .50
        line([(side * .24 + lean, 1.2), (side * .46, 1.0), (hand_x, hand_y)], .065)
        if sawing and side < 0:
            line([(hand_x, hand_y), (hand_x - .15, .12)], .09, (205, 210, 220))
            for k in range(4):                       # sparks
                oval(hand_x - .15 + math.sin(t * 31 + k * 2) * .25, .15 + (t * 3 + k * .25) % .35,
                     .025, .025, (255, 220, 80), .005)
        oval(hand_x, hand_y, .07, .07, (250, 250, 245))
    hx, hy = lean * 1.5, 1.78 + (math.sin(t * 7) * .02 if talking else 0)
    oval(hx, hy, .46, .45, (250, 250, 245))          # head
    blink = (t % 2.6) < .12
    for side in (-1, 1):
        ex = hx + side * .16
        if blink:
            line([(ex - .07, hy + .02), (ex + .07, hy + .02)], .03)
        else:
            oval(ex, hy + .02, .075, .09, (255, 255, 255), .025)
            oval(ex + .01, hy + .01, .035, .045, INK)
        tilt = -.07 if mood == "angry" else .03      # eyebrows show mood
        line([(ex - side * .09, hy + .16 + tilt), (ex + side * .09, hy + .18)], .035)
    if talking:
        openness = [.02, .08, .05, .11, .03][int(t * 10) % 5]
        oval(hx, hy - .2, .08, openness, (110, 30, 40), .025)
    else:
        curve = -.04 if mood == "angry" else .05
        line([(hx - .1, hy - .2), (hx, hy - .2 - curve), (hx + .1, hy - .2)], .03)
    if mood == "angry" and talking:                  # sweat drop
        oval(hx + .40, hy + .15 - (t * .5 % .3), .05, .08, (140, 210, 255), .015)
    oval(hx, hy + .40, .36, .15, hat)                # cap
    line([(hx - .46, hy + .32), (hx + .46, hy + .32)], .07)

BOSS = ((232, 182, 40), (40, 35, 45), "angry")
BOY = ((35, 165, 145), (70, 110, 190), "happy")

def train(dr, cam, z, t):
    d = z - cam[2]
    if d < 1:
        return
    u = F * SS / d
    x, y = project(cam, 0, .15, z)
    for k in range(6):                               # smoke puffs
        a = (t * .8 + k / 6) % 1
        r = (.3 + a * .9) * u
        cx, cy = x + a * u, y - (3 + a * 3) * u
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(60, 55, 70))
    dr.rounded_rectangle([x - 1.2 * u, y - 2.6 * u, x + 1.2 * u, y], radius=.4 * u,
                         fill=(45, 40, 55), outline=INK, width=max(int(.08 * u), 1))
    dr.rectangle([x - .35 * u, y - 3.3 * u, x + .35 * u, y - 2.6 * u], fill=INK)
    for r, c in ((.55, (255, 170, 60)), (.3, (255, 245, 190))):
        dr.ellipse([x - r * u, y - (1.7 + r) * u, x + r * u, y - (1.7 - r) * u], fill=c)

def night(img, p):
    dark = ImageChops.multiply(img, Image.new("RGB", img.size, (70, 85, 150)))
    glow = Image.new("RGB", img.size, (0, 0, 0))
    g = ImageDraw.Draw(glow)
    for i in range(24, 0, -1):                       # soft lamp light
        r = i * 28 * SS
        v = (25 - i) * 4
        cx, cy = W * SS * .62, H * SS * .52
        g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(v, int(v * .75), v // 3))
    return Image.blend(img, ImageChops.add(dark, glow), p)

def frame(t, shot):
    img = Image.new("RGB", (W * SS, H * SS))
    dr = ImageDraw.Draw(img)
    start = STARTS[shot]
    end = STARTS[shot + 1] if shot < 3 else SECONDS
    p = ease((t - start) / (end - start))
    sway = math.sin(t * 2.1) * .04                   # camera is never fully still
    if shot == 0:                                    # HOOK: strange action + danger
        cam = (-.4 + sway, 1.9, .9 + .7 * p)
        world(dr, cam)
        train(dr, cam, 30 - 14 * p, t)
        character(dr, cam, -1.2, 5.2, t, *BOY, sawing=True)
    elif shot == 1:                                  # boss walks in, camera pushes
        cam = (.2 + sway, 2.5 - .5 * p, -.5 + 1.6 * p)
        world(dr, cam)
        character(dr, cam, 1.4, 10 - 4 * p, t, *BOSS, walking=p < .97)
        character(dr, cam, -.6, 5.2, t, *BOY)
    elif shot == 2:                                  # close-up + small anger shake
        cam = (1.3 + math.sin(t * 40) * .012, 1.8, 3.0 + .7 * p)
        world(dr, cam)
        character(dr, cam, 1.4, 6.5, t, *BOSS, talking=True)
    else:                                            # night: camera rises and pulls back
        cam = (.2 + sway, 1.8 + 1.0 * p, 1.6 - 1.6 * p)
        world(dr, cam)
        train(dr, cam, 22 - 8 * p, t)                # far things first
        character(dr, cam, -1.2, 5.6, t, *BOY)
        img = night(img, .95)
    return img.resize((W, H), Image.LANCZOS)

def caption(img, t):
    i = int(t / WORD_TIME)
    if i >= len(WORDS):
        return
    pop = 1 + .18 * (1 - ease((t - i * WORD_TIME) / .10))   # word "pops" in
    ImageDraw.Draw(img).text((W / 2, H * CAPTION_Y), WORDS[i], font=font(int(70 * pop)),
                             anchor="mm", fill="white", stroke_width=8, stroke_fill="black")

def main():
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20",
                           "-pix_fmt", "yuv420p", "sample.mp4"], stdin=subprocess.PIPE)
    for n in range(FPS * SECONDS):
        t = n / FPS
        shot = max(i for i, s in enumerate(STARTS) if t >= s - DISSOLVE / 2)
        img = frame(t, shot)
        if shot and t < STARTS[shot] + DISSOLVE / 2:  # cross-dissolve
            a = ease((t - STARTS[shot] + DISSOLVE / 2) / DISSOLVE)
            img = Image.blend(frame(t, shot - 1), img, a)
        caption(img, t)
        ff.stdin.write(img.tobytes())
        if n % FPS == 0:                             # progress in the GitHub log
            print(f"{n // FPS}/{SECONDS} sec done", flush=True)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    print("sample.mp4 ready", flush=True)

if __name__ == "__main__":
    main()
