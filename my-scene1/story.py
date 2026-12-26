"""Black Snow: all 8 scenes. Run once to build my-story/, then render my-story."""

import json, shutil, subprocess
from math import sin, cos, pi
from pathlib import Path
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.animation import gesture
from engine.characters import pose
from engine.characters.presets import dew, pip, ren
from engine.core import V, lerp, ease
from engine.environments import terrain, pine, bank

PART1 = 44.6  # seconds used from the first voice file (scenes 1 to 6)
LINES1 = [
    (0.05, 2.85, "Dew was throwing black ash on white snow."),
    (3.38, 4.64, "The whole village said,"), (4.98, 6.16, "He's gone mad!"),
    (6.86, 7.28, "You see,"), (7.56, 9.07, "the village had no water."),
    (9.50, 13.56, "If they didn't plant in seven days, there would be no food all year."),
    (14.08, 15.20, "Pip laughed."), (15.46, 17.28, "Water from ash?"),
    (17.56, 19.18, "You'll just get dirty snow!"),
    (19.54, 20.13, "Move!"), (20.32, 20.92, "said Ren."), (21.14, 22.69, "Fire melts snow."),
    (23.07, 25.90, "And he lit a huge fire."),
    (26.38, 29.34, "The flames roared, and water started flowing."),
    (29.80, 31.44, "Everyone cheered for Ren."), (31.88, 34.30, "Dew quietly kept throwing ash."),
    (34.75, 36.64, "But by night,"), (36.89, 37.88, "the wood was gone."),
    (38.40, 39.33, "The fire died,"), (39.60, 40.87, "and the water froze."),
    (41.37, 42.77, "Now they had no wood"), (43.00, 44.19, "and no water."),
]
SCENE7 = ("Then the morning sun came out, and a river rushed down from Dew's snow! Wait, what? "
          "Just like a black shirt gets hotter in the sun, black ash soaks up sunlight.")
SCENE8 = 'The next day, Pip and Ren were throwing ash too. The villagers said, "Great. Two more madmen!"'


def spread(words, a, b, text):
    parts = text.split()
    total = sum(len(w) for w in parts)
    t = a
    for w in parts:
        end = t + (b - a) * len(w) / total
        words.append({"w": w, "s": round(t, 3), "e": round(end, 3)})
        t = end


def build():
    here, out = Path("my-scene1"), Path("my-story")
    out.mkdir(exist_ok=True)
    voices = sorted(here.glob("ElevenLabs*.mp3"))
    words = []
    for a, b, text in LINES1:
        spread(words, a, b, text)
    times = {"length": PART1, "s8": None}
    inputs = ["-i", str(voices[0])]
    graph = f"[0:a]atrim=0:{PART1},asetpts=PTS-STARTPTS"
    if len(voices) > 1:  # second ElevenLabs file = scenes 7 and 8
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                  "format=duration", "-of", "csv=p=0", str(voices[1])]))
        first = len(words)
        spread(words, PART1 + 0.1, PART1 + d, SCENE7 + " " + SCENE8)
        s8 = words[first + len(SCENE7.split())]["s"]
        times = {"length": round(PART1 + d + 0.8, 1), "s8": s8}
        inputs += ["-i", str(voices[1])]
        graph += "[a];[a][1:a]concat=n=2:v=0:a=1"
    graph += f",apad=whole_dur={times['length']}[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph,
                    "-map", "[o]", str(out / "voice.mp3")], check=True)
    (out / "words.json").write_text(json.dumps(words))
    (out / "times.json").write_text(json.dumps(times))
    shutil.copyfile(__file__, out / "scene.py")


HOME = V(-0.35, 0, 1.6)
PIP = V(-1.9, 0, -1.6)
REN = V(1.9, 0, -2.0)
FIRE = V(2.3, 0, 0.3)
rng = np.random.default_rng(3)
FLY = rng.random((70, 3))
DOWN = rng.random((420, 3))


def world(m):
    terrain(m, np.linspace(-70, 70, 100), np.linspace(-65, 45, 95),
            lambda x, z: np.maximum(-z - 4, 0) * (0.15 + 0.07 * np.sin(x * 0.48 + z * 0.2)))
    r = np.random.default_rng(7)
    for i in range(60):
        x, z = r.uniform(-22, 22), r.uniform(-24, -8)
        pine(m, V(x, -0.1, z), r.uniform(4, 11), i)
    for x, z in [(-4.5, -3), (4.5, -3.5)]:
        bank(m, V(x, 0.05, z), (1.6, 0.6, 1.3))


def ash(m, center, amount, radius=0.95):
    for a, b, c in DOWN[: int(amount)]:
        r, q = np.sqrt(a) * radius, b * 2 * pi
        m.ball(center + V(r * cos(q), 0.02 + 0.01 * c, r * sin(q)), (0.09, 0.02, 0.09), 35, n=6, m=4)


def thrower(m, t, spec, home, face, yaw=0.15):
    swing = (t * 0.8) % 1
    up = ease(0.1, 0.45, swing) - ease(0.65, 1.0, swing)
    hand = home + lerp(V(0.55, 1.3, 0.1), V(1.0, 2.25, 0.55), up)
    pose(m, t, spec, home, yaw=yaw, nod=0.08 * sin(5 * t),
         hands=[home + V(-0.5, 1.45, 0.15), hand], expression=face)
    for a, b, c in FLY:
        p = (swing - 0.35 - 0.3 * a) / 0.4
        if 0 <= p <= 1:
            start = home + V(1.05, 2.25, 0.6)
            pos = start + V((0.3 + b) * p, 0.9 * p - 3.1 * p * p, (c - 0.3) * 1.2 * p)
            m.ball(pos, 0.035 + 0.025 * a, 35, n=6, m=4)


def villager(m, t, spec, pos, face, yaw=0.0, cheer=False, hop=0.0):
    hands = None
    if cheer:
        hop = 0.25 * abs(sin(t * 6 + pos[0]))
        hands = [pos + V(-0.8, 2.7 + hop, 0.2), pos + V(0.8, 2.7 + hop, 0.2)]
    pose(m, t, spec, pos, yaw=yaw, bob=hop, hands=hands, expression=face)


def fire(m, t, size):
    if size <= 0.02:
        return
    for i in range(5):
        a = i * pi / 5
        d = V(cos(a) * 0.9, 0, sin(a) * 0.9)
        m.rod(FIRE - d + V(0, 0.12, 0), FIRE + d + V(0, 0.22, 0), 0.13, 44)
    for i in range(14):
        a, k = i * 2.4, i / 14
        h = size * (1.0 + 1.3 * (1 - k)) * (0.8 + 0.2 * sin(t * 11 + i))
        base = FIRE + V(cos(a) * 0.65 * k * size, 0.2, sin(a) * 0.65 * k * size)
        m.shape(base, [0.02, 0.28 * size, 0.18 * size, 0.01], [0, 0.25 * h, 0.6 * h, h], 72, n=8)
    m.air.smoke(FIRE + V(0, 2.2 * size, 0), t, size)


def water(m, t, start, grow, width, kind=71):
    for i in range(int(46 * grow)):
        f = i / 45
        wobble = sin(f * 9) * 0.45
        flow = 0 if kind == 73 else 0.05 * sin(t * 7 - i)
        pos = start + V(wobble - 1.2 * f, 0.03 + 0.001 * (i % 3), 7.0 * f)
        m.ball(pos, (width * (1 + flow), 0.045, 0.32), kind, n=10, m=4)


def animate(m, t):
    if t < 6.6:  # 1: Dew throws ash
        thrower(m, t, dew, HOME, "determined" if t < 3.2 else "smile")
        ash(m, HOME + V(1.55, 0, 0.6), 60 + 25 * t)
        look = "neutral" if t < 3.4 else "surprised"
        villager(m, t, pip, PIP, look, 0.35, hop=0.22 * gesture(t, 3.4, 4.0))
        villager(m, t, ren, REN, look, -0.4, hop=0.22 * gesture(t, 3.55, 4.15))
    elif t < 13.8:  # 2: no water, seven days
        for i in range(30):
            m.ball(V(-4.5 + i * 0.31, 0.02, 0.1 + 0.35 * sin(i * 0.5)), (0.3, 0.03, 0.55), 44, n=8, m=4)
        m.shape(V(0.7, 0.05, 2.2), [0.3, 0.42, 0.4], [0, 0.6, 0.62], 44, n=12)
        for i in range(7):
            lit = t > 9.6 + i * 0.5
            m.ball(V(-2.1 + 0.7 * i, 3.9, -0.5), 0.22, 72 if lit else 35, n=12, m=8)
        villager(m, t, dew, HOME + V(-0.6, 0, 0), "determined", 0.1)
        villager(m, t, pip, PIP, "neutral", 0.35)
        villager(m, t, ren, REN, "neutral", -0.4)
    elif t < 19.35:  # 3: Pip laughs
        laugh = 0.12 * abs(sin(t * 9))
        pose(m, t, pip, V(-1.1, 0, 0.6), yaw=0.3, bob=laugh, nod=-0.12,
             hands=[V(-1.6, 1.4, 0.8), V(0.0, 2.0, 1.5)], expression="smile")
        thrower(m, t, dew, V(0.9, 0, -1.2), "neutral", -0.2)
        ash(m, V(2.3, 0, -0.6), 220)
    elif t < 26.1:  # 4: Ren lights the fire
        x = lerp(1.9, 1.0, ease(19.4, 21.0, t))
        hop = 0.2 * abs(sin(t * 8)) * (1 - ease(20.6, 21.0, t))
        pose(m, t, ren, V(x, 0, -0.3), yaw=-0.1, bob=hop, expression="determined" if t < 23 else "smile",
             hands=[V(x - 0.9, 1.9, 0.3), V(x + 0.8, 1.5 + gesture(t, 22.9, 24.0), 0.4)])
        fire(m, t, ease(23.3, 25.8, t))
        villager(m, t, pip, PIP, "surprised" if t > 23.3 else "smile", 0.4)
        villager(m, t, dew, V(-0.7, 0, -2.6), "neutral")
    elif t < 34.5:  # 5: water flows, cheering
        fire(m, t, 1.15)
        water(m, t, FIRE + V(-0.2, 0, 0.9), ease(26.6, 29.4, t), 0.55)
        villager(m, t, ren, V(0.8, 0, -0.5), "smile", cheer=t > 29.8)
        villager(m, t, pip, V(-1.6, 0, -0.6), "smile", 0.3, cheer=t > 29.8)
        thrower(m, t, dew, V(-1.5, 0, 2.6), "determined", -0.1)
        ash(m, V(-0.1, 0, 3.2), 240)
    elif t < PART1:  # 6: night, fire dies, water freezes
        fire(m, t, 1.0 - ease(36.9, 39.3, t))
        water(m, t, FIRE + V(-0.2, 0, 0.9), 1, 0.55 - 0.15 * ease(38.4, 40.8, t), 73 if t > 39.6 else 71)
        sad = "surprised" if t > 38.4 else "neutral"
        villager(m, t, ren, V(0.8, 0, -0.5), sad)
        villager(m, t, pip, V(-1.6, 0, -0.6), sad, 0.3)
        ash(m, V(-0.1, 0, 3.2), 330)
    elif S8 is None or t < S8:  # 7: sunrise, river from the black snow
        rise = ease(PART1, PART1 + 2.5, t)
        m.ball(V(-5.5, lerp(0.5, 6.5, rise), -16), 1.5, 72, n=24, m=16)
        source = V(0.4, 0, -0.4)
        ash(m, source, 420, 1.9)
        water(m, t, source + V(0, 0.02, 1.2), ease(PART1 + 2.0, PART1 + 5.0, t),
              0.5 + 0.7 * ease(PART1 + 3.0, PART1 + 7.0, t))
        villager(m, t, dew, V(-2.0, 0, 1.2), "smile", 0.4)
        villager(m, t, pip, V(-2.3, 0, -2.0), "surprised", 0.3)
        villager(m, t, ren, V(2.5, 0, -1.6), "surprised", -0.4)
    else:  # 8: everyone throws ash
        ash(m, HOME + V(1.55, 0, 0.3), 260, 1.4)
        thrower(m, t, pip, V(-1.8, 0, 0.6), "determined")
        thrower(m, t + 0.6, ren, V(0.9, 0, -0.6), "determined", -0.15)
        villager(m, t, dew, V(0.1, 0, -2.8), "smile", cheer=t > S8 + 3.5)
    if not 34.5 <= t < PART1:
        m.air.snow(m.eye, t)
    else:
        m.air.snow(m.eye, t, count=250)


TIMES = Path(__file__).with_name("times.json")
T = json.loads(TIMES.read_text()) if TIMES.exists() else {"length": PART1, "s8": None}
S8 = T["s8"]


def shot(name, a, b, eye1, eye2, target, light="dawn", fov=45):
    return Shot(name, a, [(a, eye1, target, fov), (b, eye2, target, fov)],
                light=light, shadow=((0, 0, 0), 17), sd=0.33)


shots = [
    shot("throw", 0, 6.6, (1.6, 4.6, 13.0), (0.3, 3.7, 10.5), (0.2, 1.9, 0.5)),
    shot("dry", 6.6, 13.8, (-2.0, 5.5, 14.5), (0.5, 4.8, 12.5), (0.0, 2.1, 0.0), "noon"),
    shot("laugh", 13.8, 19.35, (-2.2, 3.3, 9.0), (-1.2, 3.0, 8.0), (-0.3, 2.1, 0.0), "noon"),
    shot("fire", 19.35, 26.1, (-1.5, 3.5, 11.0), (0.5, 3.9, 11.5), (0.7, 1.9, 0.0)),
    shot("flow", 26.1, 34.5, (1.5, 4.5, 11.5), (-0.5, 6.0, 13.5), (0.3, 1.3, 1.0), "dusk"),
    shot("cold", 34.5, PART1, (-1.5, 4.8, 12.5), (1.0, 4.0, 11.0), (0.5, 1.4, 0.5), "night"),
]
if T["length"] > PART1:
    shots += [
        shot("sunrise", PART1, S8, (1.0, 3.5, 12.0), (-0.5, 7.0, 14.5), (-0.5, 1.8, 0.0)),
        shot("madmen", S8, T["length"], (-1.0, 4.0, 11.0), (0.8, 4.6, 13.0), (0.1, 1.9, -0.3), "noon"),
    ]

cues = [(0.3, "wind"), (6.6, "pass"), (13.8, "pass"), (19.35, "pass"), (23.4, "thump"),
        (25.5, "rumble"), (30.0, "chime"), (34.5, "wind"), (39.6, "crack")]
if T["length"] > PART1:
    cues += [(PART1 + 0.3, "chime"), (PART1 + 2.5, "rumble"), (S8, "pass")]

scene = Scene(
    length=T["length"], shots=shots, world=world, cast=(dew, pip, ren), animate=animate, cues=cues,
    shader="""
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k==71) col=vec3(0.05,0.30,0.62);
    if(k==72) col=vec3(1.40,0.48,0.03);
    if(k==73) col=vec3(0.55,0.78,0.92);
}
""",
)

if __name__ == "__main__":
    build()
