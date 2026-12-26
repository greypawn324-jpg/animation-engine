
from math import sin, pi
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.animation import gesture
from engine.characters import pose
from engine.characters.presets import dew, pip, ren
from engine.core import V, lerp, ease
from engine.environments import terrain, pine, bank


def world(m):
    terrain(m, np.linspace(-70, 70, 100), np.linspace(-65, 45, 95),
            lambda x, z: np.maximum(-z - 4, 0) * (0.15 + 0.07 * np.sin(x * 0.48 + z * 0.2)))
    rng = np.random.default_rng(7)
    for i in range(60):
        x, z = rng.uniform(-22, 22), rng.uniform(-24, -8)
        pine(m, V(x, -0.1, z), rng.uniform(4, 11), i)
    for x, z in [(-4.5, -3), (4.5, -3.5)]:
        bank(m, V(x, 0.05, z), (1.6, 0.6, 1.3))


shot = Shot(
    "throw", 0,
    [
        (0.0, (1.6, 4.6, 13.0), (0.2, 1.9, 0.0), 46),
        (3.0, (0.9, 4.1, 11.6), (0.2, 1.9, 0.3), 45),
        (6.0, (0.2, 3.7, 10.4), (0.2, 2.0, 0.8), 44),
    ],
    light="dawn", shadow=((0, 0, 0), 17), sd=0.33,
)

rng = np.random.default_rng(3)
FLY = rng.random((70, 3))
DOWN = rng.random((220, 3))
HOME = V(-0.35, 0, 1.6)


def animate(m, t):
    swing = (t * 0.8) % 1                      # one throw every 1.25 s
    up = ease(0.1, 0.45, swing) - ease(0.65, 1.0, swing)
    hand = HOME + lerp(V(0.55, 1.3, 0.1), V(1.0, 2.25, 0.55), up)
    other = HOME + V(-0.5, 1.45, 0.15)
    face = "blink" if 2.0 < t < 2.14 else "determined" if t < 3.2 else "smile"
    pose(m, t, dew, HOME, yaw=0.15, turn=0.2 - 0.3 * gesture(t, 3.3, 5.6),
         nod=0.08 * sin(5 * t), hands=[other, hand], expression=face)

    look = "neutral" if t < 3.0 else "surprised"
    for spec, pos, yaw, late in [(pip, V(-1.9, 0, -1.6), 0.35, 0.0), (ren, V(1.9, 0, -2.0), -0.4, 0.15)]:
        hop = 0.22 * gesture(t, 3.0 + late, 3.6 + late)
        pose(m, t, spec, pos, yaw=yaw, bob=hop, expression=look)

    for a, b, c in FLY:                        # ash in the air
        p = (swing - 0.35 - 0.3 * a) / 0.4
        if 0 <= p <= 1:
            start = HOME + V(1.05, 2.25, 0.6)
            pos = start + V((0.3 + 1.0 * b) * p, 0.9 * p - 3.1 * p * p, (c - 0.3) * 1.2 * p)
            m.ball(pos, 0.035 + 0.025 * a, 35, n=6, m=4)
    for a, b, c in DOWN:                       # ash on the snow
        if c * 6 < t + 0.6:
            r, q = np.sqrt(a), b * 2 * pi
            pos = HOME + V(1.55 + 0.95 * r * np.cos(q), 0.02, 0.6 + 0.9 * r * np.sin(q))
            m.ball(pos, (0.09, 0.02, 0.09), 35, n=6, m=4)

    m.air.snow(m.eye, t)


scene = Scene(
    length=6, shots=[shot], world=world, cast=(dew, pip, ren), animate=animate,
    cues=[(0.3, "wind"), (1.0, "click"), (2.25, "click"), (3.05, "thump"), (3.5, "chime")],
)
