"""Draws the pictures of the README and of docs/.

python tools/pictures.py [names]            all, or some of: model banner post post_views krakow arena events_photos flight network night range
                                            comb detection place distance events scheme
python tools/pictures.py --films DIR ...    folder with the films of the release (default: films/)
python tools/pictures.py --renders DIR model   the label on the pictures of the 3D model; the renders without it are not in the repository

Needs ffmpeg, matplotlib, pillow and the package from demo/. Pictures without films need only Python.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from importlib.resources import files
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "style"))

import numpy as np  # noqa: E402
import okna as o  # noqa: E402
from dronehear import FS  # noqa: E402
from dronehear.classifier import Net  # noqa: E402
from dronehear.locate import cross  # noqa: E402
from dronehear.scene import PLACES, flight, follow, nodes  # noqa: E402
from dronehear.spectrum import comb, spectrogram, whiten  # noqa: E402
from dronehear.synth import drone, generator  # noqa: E402
from matplotlib import colormaps  # noqa: E402
from okna import BLACK, GOLD, GRID, NAVY, RED, SCOPE, SHADOW, WHITE, Box  # noqa: E402
from ostre import Ostry, kadr, klip, zapisz  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from wykres import okno, plt  # noqa: E402

ASSETS, PHOTOS, DIARY = ROOT / "docs/assets", ROOT / "docs/photos", ROOT / "docs/diary"
MODEL = ROOT / "docs/model"  # pictures of the 3D model, not photos
FILMS = ROOT / "films"
RENDERS = ROOT / "renders"  # DDDS_enclosure.png, DDDS_microphones.png, DDDS_exploded.png
PLANNED = "3D model: planned, not built yet"
CYAN, PALE = (90, 220, 230), (120, 160, 165)
RESULTS = ROOT / "demo/results.json"


def results() -> dict:
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def net() -> Net:
    return Net.load(files("dronehear") / "model.npz")


def clock(sec: float) -> str:
    return f"{int(sec) // 60:02d}:{int(sec) % 60:02d}"


def loop(frames: list, n: int) -> list:
    """Exactly n frames: forwards, then backwards, and again."""
    there = [*frames, *frames[-2:0:-1]]
    return [there[i % len(there)] for i in range(n)]


def intro(s, x, y, w, h, name, icon, title, lines, facts, status):
    """Window with the name of the project."""
    c = s.window(x, y, w, h, name, icon, menu=["File", "View", "Help"], status=status)
    s.text(c.x + 10, c.y + 4, title, "h1", NAVY)
    s.lines(c.x + 11, c.y + 50, lines, "lead", step=19)
    yy = c.b - 20 * len(facts) - 2
    for i, (ik, t) in enumerate(facts):
        s.icon(ik, c.x + 11, yy + i * 20, 16)
        s.text(c.x + 34, yy + 2 + i * 20, t, "ui")


class Sound:
    """The flight of the demo: waterfall picture, probabilities and positions at any moment."""

    TOP, HOP = 2000, 512

    def __init__(self, seed: int = 3, seconds: float = 40.0, kind: str = "wind"):
        way = {"start": (-330.0, 25.0), "end": (170.0, 72.0)}
        self.f = flight(np.random.default_rng(seed), nodes(PLACES), seconds=seconds, kind=kind, **way)
        model = net()
        self.cut = model.threshold
        self.rows = follow(self.f, model)
        self.seconds = seconds
        self.water = []
        for k in range(len(PLACES)):
            db = spectrogram(self.f.signals[4 * k], 2048, self.HOP)[:, : int(self.TOP / (FS / 2048))]
            db = whiten(db, 31)  # tones over the local noise, so gusts of wind do not hide them
            db = np.apply_along_axis(lambda v: np.convolve(v, np.ones(6) / 6, "same"), 0, db)
            self.water.append(colormaps["inferno"](np.clip((db - 1) / 9, 0, 1))[..., :3])

    def now(self, t: float) -> dict | None:
        past = [r for r in self.rows if r["t"] <= t + 1e-6]
        return past[-1] if past else None

    def waterfall(self, t: float, w: int, h: int, node: int = 0, span: float = 8.0) -> Image.Image:
        """The last seconds up to t; w and h in units, the picture has twice as many pixels."""
        a = self.water[node]
        per = FS / self.HOP
        i1 = int(t * per)
        i0 = i1 - int(span * per)
        out = np.zeros((int(span * per), a.shape[1], 3))
        lo = max(i0, 0)
        part = a[lo : min(i1, len(a))]
        out[lo - i0 : lo - i0 + len(part)] = part
        im = Image.fromarray((out.transpose(1, 0, 2)[::-1] * 255).astype(np.uint8))
        return im.resize((2 * w, 2 * h), Image.BILINEAR)


def lamp(s, b: Box, on: bool, off_text="listening"):
    s.sunken(b, RED if on else SCOPE)
    t = "DRONE" if on else off_text
    f = "uib" if on else "ui"
    s.text(b.x + (b.w - s.width(t, f)) // 2, b.y + (b.h - 13) // 2, t, f, WHITE if on else PALE)


def banner():
    fps, n = 8, 96
    pw, ph = o.Screen.picture_size(268, 226)
    radar = loop(klip(FILMS / "radar_rzeszow.mp4", 0, 6.2, fps, pw, ph, ostrosc=0.25, wolniej=1.7), n)
    # cy=0 with this zoom leaves out the label at the bottom of the film, the title of the window says the same
    post = klip(FILMS / "post_3d_model.mp4", 0, 12, fps, pw, ph, cy=0.0, zoom=1.14, denoise="hqdn3d=2:2:6:6", ostrosc=0.4)
    base = Ostry(840, 280)
    facts = [("radar", "2nd of 16, Rzeszów, March 2026"), ("camera", "2nd place, Tampere, June 2026"), ("wave", "teaching demo: demo/")]
    intro(base, 10, 10, 292, 236, "ddds", "radar", "DDDS", ["Finds small drones by the", "sound of their propellers."], facts, ["Distributed Drone Detection System"])
    out = []
    for i in range(n):
        s = base.copy()
        s.player(294, 16, 268, 226, "radar in Rzeszów, shown live", "radar", radar[i], i / (n - 1), clock(i / fps), active=False)
        s.player(566, 24, 268, 226, "3D model: planned, not built yet", "player", post[min(i, len(post) - 1)], i / (n - 1), clock(i / fps))
        s.taskbar([("radar", "ddds"), ("radar", "shown live"), ("player", "3D model, planned")], "2026", active=2)
        out.append(s.gotowa())
    print("banner", zapisz(out, ASSETS / "banner.webp", 1000 // fps, 74, kmax=1) / 1e6)


def model():
    """docs/model/ from the renders: every picture says inside that the post is not built. Metadata is left behind."""
    for name in ("enclosure", "microphones"):
        im = Image.open(RENDERS / f"DDDS_{name}.png").convert("RGB")
        tag = o.Screen(o.Screen(1, 1).width(PLANNED, "uib") + 20, 24)
        tag.raised(Box(0, 0, tag.w, tag.h))
        tag.rect(Box(2, 2, tag.w - 4, tag.h - 4), NAVY)
        tag.text(tag.w // 2, tag.h // 2, PLANNED, "uib", WHITE, anchor="mm")
        big = tag.big(4)
        im.paste(big, (260, im.height - big.height - 24))  # post_views() cuts up to 175 px from the left
        im.save(MODEL / f"model-{name}.webp", quality=88, method=6)
    s = o.Screen(1, 1)
    s.im = Image.open(RENDERS / "DDDS_exploded.png").convert("RGB")
    s.d = ImageDraw.Draw(s.im)
    s.text(2708, 1901, PLANNED, "drawing", (17, 42, 71), anchor="rs")  # over the two lines in the corner, in their letters
    s.im.save(MODEL / "model-exploded.webp", quality=90, method=6)


def post():
    """The planned listening post, a 3D model: the film around it."""
    fps, w, h = 8, 802, 452
    frames = klip(FILMS / "post_3d_model.mp4", 0, 12, fps, w, h, denoise="hqdn3d=3:3:8:8", ostrosc=0.3)
    out = []
    for i, f in enumerate(frames):
        s = Ostry(840, 541)
        s.player(14, 4, w + 10, h + 53, "planned_post.avi, 3D model, not built yet", "player", f, i / (len(frames) - 1), clock(i / fps))
        s.taskbar([("player", "planned_post.avi"), ("info", "3D model, planned")], "12.2026", active=0)
        out.append(s.gotowa())
    print("post", zapisz(out, ASSETS / "post.webp", 1000 // fps, 62, kmax=1) / 1e6)


def post_views():
    """Two close views of the 3D model and the exploded view. The crops keep the label of model() whole."""
    s = Ostry(840, 352)
    photo_window(s, 8, 8, 408, 306, "microphones.bmp", "wave", MODEL / "model-microphones.webp", 0.42, 0.5, status=["3D model: planned, not built yet"], active=False)
    photo_window(s, 424, 8, 408, 306, "enclosure.bmp", "sun", MODEL / "model-enclosure.webp", 0.5, 0.5, status=["3D model: planned, not built yet"])
    s.taskbar([("wave", "microphones.bmp"), ("sun", "enclosure.bmp")], "12.2026", active=1)
    Image.fromarray(s.gotowa()).save(ASSETS / "post-close.webp", quality=88, method=6)
    s = Ostry(840, 678)
    photo_window(s, 2, 2, 836, 674, "exploded_view.bmp, 3D model", "motor", MODEL / "model-exploded.webp", status=["3D model: planned, not built yet", "click: full size"])
    Image.fromarray(s.gotowa()).save(ASSETS / "post-exploded.webp", quality=90, method=6)


def pair(name, left, right, n, fps, date, h=300, quality=80):
    """Two film windows side by side. left, right: (title, icon, frames made for w x h units)."""
    out = []
    for i in range(n):
        s = Ostry(840, h + 40)
        for x, (title, icon, frames) in ((8, left), (424, right)):
            s.player(x, 8, 408, h - 12, title, icon, frames[i % len(frames)], i / (n - 1), clock(i / fps), active=x > 8)
        s.taskbar([(left[1], left[0]), (right[1], right[0])], date, active=1)
        out.append(s.gotowa())
    print(name, zapisz(out, ASSETS / f"{name}.webp", 1000 // fps, quality) / 1e6)


def krakow():
    w, h = o.Screen.picture_size(408, 288)
    n, fps = 44, 8
    a = loop(klip(FILMS / "spectrogram_krakow.mp4", 0, 5.1, fps, w, h, cx=0.55, ostrosc=0.4, wolniej=3.0), n)
    b = loop(klip(FILMS / "map_krakow.mp4", 0.3, 5.1, fps, w, h, ostrosc=0.25, wolniej=1.7), n)
    pair("krakow", ("sound_krakow.avi", "wave", a), ("map_simulation.avi", "globe", b), n, fps, "27.03.2026")


def yellow_boxes(path: Path, t0: float, dur: float, fps: int) -> list[tuple[float, float] | None]:
    """Centre of the yellow box that the detector drew, as a part of the width and height, or None without a box."""
    cmd = ["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", str(path), "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.uint8).reshape(-1, 360, 640, 3).astype(int)
    out = []
    for a in raw:
        m = (a[..., 0] > 120) & (a[..., 1] > 120) & (np.minimum(a[..., 0], a[..., 1]) - a[..., 2] > 75)
        m[:26, :260] = False  # text in the corner
        m[:, 620:] = False  # an advertisement
        c = np.pad(m.astype(int).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        n = c[22:, 22:] - c[:-22, 22:] - c[22:, :-22] + c[:-22, :-22]
        y, x = np.unravel_index(int(n.argmax()), n.shape)
        ys, xs = np.nonzero(m[y : y + 22, x : x + 22])
        out.append(((x + xs.mean()) / 640, (y + ys.mean()) / 360) if n.max() >= 14 else None)
    return out


def arena():
    """The detector of AeroRozum: the film, and a magnifying window that follows the drone from box to box."""
    fps, dur = 8, 9.0
    w, h = 560, 315
    film = FILMS / "nokia_arena_detector.mp4"
    frames = klip(film, 4.3, dur, fps, w, h, denoise="hqdn3d=1:1:2:2", ostrosc=0.4)
    spots = yellow_boxes(film, 4.3, dur, fps)
    n = min(len(frames), len(spots))
    seen = [i for i in range(n) if spots[i]]
    way = np.stack([np.interp(np.arange(n), seen, [spots[i][k] for i in seen]) for k in (0, 1)], 1)
    out = []
    for i, f in enumerate(frames[:n]):
        s = Ostry(840, 412)
        s.player(8, 8, w + 10, h + 53, "arena.avi", "camera", f, i / (n - 1), clock(i / fps), active=False)
        c = s.window(588, 40, 244, 250, "zoom x4", "camera_photo", status=["follows the yellow box"])
        b = Box(c.x + 1, c.y + 1, c.w - 2, c.h - 2)
        cw, ch = b.w / 2, b.h / 2
        x = min(max(way[i][0] * f.width - cw / 2, 0), f.width - cw)
        y = min(max(way[i][1] * f.height - ch / 2, 0), f.height - ch)
        s.foto(b, f.resize((2 * b.w, 2 * b.h), Image.LANCZOS, box=(x, y, x + cw, y + ch)))
        s.taskbar([("camera", "arena.avi"), ("camera_photo", "zoom x4")], "10.06.2026", active=1)
        out.append(s.gotowa())
    print("arena", len(seen), "boxes in", n, "frames", zapisz(out, ASSETS / "arena.webp", 1000 // fps, 62) / 1e6)


def photo_window(s, x, y, w, h, title, icon, path, cx=0.5, cy=0.5, zoom=1.0, status=None, active=True):
    c = s.window(x, y, w, h, title, icon, active, status=status)
    b = Box(c.x + 1, c.y + 1, c.w - 2, c.h - 2)
    s.foto(b, kadr(Image.open(path), b.w, b.h, cx, cy, zoom))


def events_photos():
    s = Ostry(840, 352)
    photo_window(s, 8, 8, 410, 306, "rzeszow.jpg", "photos", PHOTOS / "rzeszow-stage.webp", 0.5, 0.35, status=["Rzeszów, 8 March 2026: 2nd of 16"], active=False)
    photo_window(s, 424, 8, 408, 306, "tampere.jpg", "cup", PHOTOS / "tampere-award.webp", 0.5, 0.42, status=["Tampere, 11 June 2026: 2nd place, with AeroRozum"])
    s.taskbar([("photos", "rzeszow.jpg"), ("cup", "tampere.jpg")], "2026", active=1)
    Image.fromarray(s.gotowa()).save(ASSETS / "stages.webp", quality=88, method=6)
    s = Ostry(840, 352)
    photo_window(s, 8, 8, 548, 306, "four_detectors.jpg", "camera", PHOTOS / "tampere-detectors.webp", 0.5, 0.5, status=["Nokia Arena: colour, close up, heat, and the probability of a drone in time"], active=False)
    photo_window(s, 562, 8, 270, 306, "ddds_in_tampere.jpg", "photos", PHOTOS / "tampere-three.webp", 0.5, 0.62, status=["DDDS in Tampere"])
    s.taskbar([("camera", "four_detectors.jpg"), ("photos", "ddds_in_tampere.jpg")], "06.2026", active=1)
    Image.fromarray(s.gotowa()).save(ASSETS / "tampere.webp", quality=88, method=6)


def night():
    w, h = o.Screen.picture_size(408, 288)
    n, fps = 50, 8
    a = loop(klip(FILMS / "two_in_the_morning.mp4", 0, 5.5, fps, w, h, ostrosc=0.25, wolniej=1.5), n)
    b = loop(klip(FILMS / "capybara_krakow.mp4", 0, 4.6, fps, w, h, cy=0.6, ostrosc=0.25, wolniej=1.7), n)
    pair("night", ("2_am.avi", "moon", a), ("capybara.avi", "capybara", b), n, fps, "03.2026")


def range_test():
    w, h = 300, 330
    fps, n = 8, 48
    a = klip(FILMS / "range_test.mp4", 0, n / fps, fps, w, h, cy=0.45, ostrosc=0.3)
    out = []
    for i, f in enumerate(a):
        s = Ostry(840, 440)
        s.player(8, 8, w + 10, h + 53, "range_test.avi", "camera", f, i / (len(a) - 1), clock(i / fps))
        photo_window(s, 326, 8, 506, h + 53, "warsaw.jpg", "photos", PHOTOS / "warsaw-oleh-kateryna.webp", 0.5, 0.5, status=["Warsaw, 19-21 June 2026: Kateryna Zinchuk and Oleh Kropyva"], active=False)
        s.taskbar([("camera", "range_test.avi"), ("photos", "warsaw.jpg")], "06.2026", active=0)
        out.append(s.gotowa())
    print("range", zapisz(out, ASSETS / "range_test.webp", 1000 // fps, 74) / 1e6)


class Map:
    """Metres to units of a window, x to the right, y up."""

    def __init__(self, b: Box, centre, metres_wide: float):
        self.b, self.c, self.k = b, centre, b.w / metres_wide

    def __call__(self, p) -> tuple[int, int]:
        return round(self.b.x + self.b.w / 2 + (p[0] - self.c[0]) * self.k), round(self.b.y + self.b.h / 2 - (p[1] - self.c[1]) * self.k)


def clip_line(s, b: Box, p, q, fill, width=1):
    """A line that stays inside the box."""
    a = np.linspace(np.array(p, float), np.array(q, float), 600)
    ok = (a[:, 0] >= b.x) & (a[:, 0] < b.r) & (a[:, 1] >= b.y) & (a[:, 1] < b.b)
    a = a[ok]
    if len(a) > 1:
        s.d.line([tuple(np.rint(a[0]).astype(int)), tuple(np.rint(a[-1]).astype(int))], fill=fill, width=width)


def node_mark(s, xy, on):
    x, y = xy
    s.d.polygon([(x, y - 6), (x - 6, y + 5), (x + 6, y + 5)], fill=GOLD if on else SCOPE, outline=GOLD)


def drone_mark(s, xy, colour):
    x, y = xy
    for dx, dy in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        s.d.line([(x, y), (x + dx, y + dy)], fill=colour)
        s.d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], outline=colour)


def flight_film():
    snd = Sound()
    fps, dt = 8, 0.4
    out = []
    n = int(snd.seconds / dt)
    for i in range(1, n + 1):
        t = i * dt
        r = snd.now(t)
        s = Ostry(840, 382)
        c = s.window(8, 8, 392, 334, "what three places hear", "wave", active=False, status=["tones up to 2 kHz, last 8 s", "synthetic"])
        each = c.h // 3
        for k in range(3):
            b = Box(c.x + 1, c.y + 1 + k * each, c.w - 112, each - 4)
            s.foto(b, snd.waterfall(t, b.w, b.h, k))
            s.text(b.r + 7, b.y + 2, f"place {k + 1}", "uib")
            p = float(r["p"][k]) if r else 0.0
            s.text(b.r + 7, b.y + 20, f"drone: {p:.2f}", "ui", RED if p > snd.cut else BLACK)
            s.progress(Box(b.r + 6, b.y + 40, 100, 16), p, RED if p > snd.cut else NAVY)
        c = s.window(406, 8, 426, 334, "where it is", "radar", status=["dashed: true path", "cross: found from the sound"])
        b = Box(c.x + 1, c.y + 1, c.w - 2, c.h - 2)
        s.scope_grid(b, 8, 6)
        m = Map(b, (-65, 50), 540)
        path = snd.f.path[:: FS // 2]
        for u, v in zip(path[::2], path[1::2], strict=False):
            s.d.line([m(u), m(v)], fill=PALE)
        if r:
            for p0, a in zip(PLACES, r["angles"], strict=True):
                if r["alarm"]:
                    clip_line(s, b, m(p0), m(p0 + 500 * np.array([np.cos(a), np.sin(a)])), (40, 130, 120))
        for k, p0 in enumerate(PLACES):
            x, y = m(p0)
            node_mark(s, (x, y), bool(r and r["p"][k] > snd.cut))
            s.text(x + 9, y - 6, str(k + 1), "ui", GOLD)
        q = snd.f.path[min(int(t * FS), len(snd.f.path)) - 1]
        drone_mark(s, m(q), WHITE)
        if r and r["alarm"]:
            x, y = m(r["place"])
            if b.x + 8 < x < b.r - 8 and b.y + 8 < y < b.b - 8:
                s.d.line([(x - 7, y), (x + 7, y)], fill=RED, width=2)
                s.d.line([(x, y - 7), (x, y + 7)], fill=RED, width=2)
            miss = np.linalg.norm(r["place"] - r["true"])
            s.text(b.x + 8, b.b - 18, f"miss {miss:.1f} m" if miss < 100 else "miss over 100 m", "monob", CYAN)
        lamp(s, Box(b.r - 92, b.y + 6, 86, 22), bool(r and r["alarm"]))
        s.taskbar([("wave", "what three places hear"), ("radar", "where it is")], f"{t:4.1f} s", active=1)
        out.append(s.gotowa())
    print("flight", zapisz(out, ASSETS / "flight.webp", 1000 // fps, 60) / 1e6)
    return out


# an invented area, metres
TOWN = {"nodes": [(-2600, -1400), (-900, -1700), (900, -1600), (2700, -1200), (-2900, 300), (-1200, 0), (700, 200), (2500, 500), (-2000, 1700), (-200, 1700), (1700, 1800)],
        "objects": [("hospital", (-300, -650), 1.0), ("water works", (1750, -500), 0.8), ("substation", (-1900, 900), 0.7)],
        "river": [(-3600, 1100), (-2500, 1250), (-1500, 850), (-500, 950), (600, 1250), (1600, 900), (2600, 1300), (3600, 1100)],
        "roads": [[(-3600, -900), (-1500, -500), (-300, -350), (1500, -150), (3600, -300)], [(-300, -2400), (-250, -350), (0, 900), (100, 2400)]],
        "drones": [((-3700, 2300), (-300, -650), 33.0), ((3700, -2000), (1750, -500), 24.0)],
        "range": 1500.0}


def network():
    """Planned part: how several nodes would work together. Pure geometry with invented numbers."""
    rng = np.random.default_rng(6)
    N = np.array(TOWN["nodes"], float)
    fps, dt, steps = 8, 0.95, 88
    out = []
    for i in range(steps):
        t = i * dt
        s = Ostry(840, 412)
        c = s.window(8, 8, 566, 364, "planned: a network of nodes in an invented area", "globe", status=["circle: assumed range 1.5 km", "invented map, nothing here is built"])
        b = Box(c.x + 1, c.y + 1, c.w - 2, c.h - 2)
        page, frame = s, b
        s, b = o.Screen(b.w, b.h, SCOPE), Box(0, 0, b.w, b.h)  # the map is drawn apart, so nothing leaves its window
        m = Map(b, (0, 0), 7000)
        r = TOWN["range"] * m.k
        found = []
        for (a, z, v) in TOWN["drones"]:
            a, z = np.array(a, float), np.array(z, float)
            way = z - a
            far = np.linalg.norm(way)
            p = a + way / far * min(v * t * 1.6, far * 0.86)
            hear = np.linalg.norm(N - p, axis=1) < TOWN["range"]
            left = (far - np.linalg.norm(p - a)) / v
            found.append((p, hear, left))
        busy = np.any([h for _, h, _ in found], axis=0)
        for k, q in enumerate(N):
            x, y = m(q)
            box = [x - r, y - r, x + r, y + r]
            s.d.ellipse(box, outline=(48, 120, 112) if busy[k] else GRID, fill=(12, 48, 52) if busy[k] else None)
        s.d.line([m(q) for q in TOWN["river"]], fill=(24, 84, 128), width=5)
        for road in TOWN["roads"]:
            s.d.line([m(q) for q in road], fill=(84, 92, 92), width=2)
        for k in range(len(N)):
            for j in range(k):
                if np.linalg.norm(N[k] - N[j]) < 2050:
                    s.d.line([m(N[k]), m(N[j])], fill=(30, 74, 80))
        table = []
        for d, (p, hear, left) in enumerate(found):
            name = "AB"[d]
            goal, value = TOWN["objects"][[0, 1][d]][0], TOWN["objects"][[0, 1][d]][2]
            idx = np.flatnonzero(hear)
            if len(idx):
                ang = np.arctan2(p[1] - N[idx, 1], p[0] - N[idx, 0]) + np.radians(rng.normal(0, 1.0, len(idx)))
                for k, a in zip(idx, ang, strict=True):
                    clip_line(s, b, m(N[k]), m(N[k] + 1500 * np.array([np.cos(a), np.sin(a)])), (40, 130, 120))
                place = cross(N[idx], ang) if len(idx) > 1 else None
                sure = min(0.95, 0.5 + 0.15 * len(idx))
                table.append((value * sure * 60 / (60 + left), name, goal, left, sure, len(idx)))
                if place is not None and np.linalg.norm(place - p) < 400:
                    x, y = m(place)
                    s.d.ellipse([x - 11, y - 11, x + 11, y + 11], outline=RED, width=2)
            x, y = m(p)
            if b.x + 8 < x < b.r - 8 and b.y + 8 < y < b.b - 8:
                drone_mark(s, (x, y), WHITE)
                s.text(x + 13, y - 14, name, "uib", WHITE)
        for (name, q, _) in TOWN["objects"]:
            x, y = m(q)
            s.rect(Box(x - 5, y - 5, 10, 10), (90, 150, 240))
            s.text(x + 9, y - 6, name, "small", WHITE)
        for k, q in enumerate(N):
            node_mark(s, m(q), bool(busy[k]))
        m_im = s.im
        s = page
        s.im.paste(m_im, (frame.x, frame.y))
        c = s.window(580, 8, 252, 364, "planned: operator", "warning", active=False, status=["alerts only, people decide"])
        s.text(c.x + 8, c.y + 6, "Ranking", "leadb", NAVY)
        s.lines(c.x + 8, c.y + 28, ["value of the place, time left,", "confidence of the detection"], "small", SHADOW, step=13)
        y = c.y + 62
        for rank, (score, name, goal, left, sure, count) in enumerate(sorted(table, reverse=True), 1):
            b2 = Box(c.x + 6, y, c.w - 12, 88)
            s.sunken(b2, WHITE)
            s.rect(Box(b2.x + 2, b2.y + 2, b2.w - 4, 20), RED if rank == 1 else GOLD)
            s.text(b2.x + 8, b2.y + 5, f"{rank}. drone {name}", "uib", WHITE if rank == 1 else BLACK)
            s.text(b2.r - 8, b2.y + 5, f"{score:.2f}", "uib", WHITE if rank == 1 else BLACK, anchor="ra")
            s.lines(b2.x + 8, b2.y + 27, [f"towards: {goal}", f"time left: {left:.0f} s", f"confidence: {sure:.2f}, nodes: {count}"], "ui", step=18)
            y += 96
        if not table:
            s.text(c.x + 8, y + 4, "Nothing heard.", "ui", SHADOW)
        s.taskbar([("globe", "invented area"), ("warning", "operator")], "planned", active=0)
        out.append(s.gotowa())
    print("network", zapisz(out, ASSETS / "network.webp", 1000 // fps, 76) / 1e6)


def comb_chart():
    rng = np.random.default_rng(8)
    fig, axes = plt.subplots(2, 1, figsize=(7.6, 4.4), sharex=True)
    f = np.linspace(0, FS / 2, 1025)
    for ax, (name, x) in zip(axes, (("Drone, blades at 210 Hz", drone(rng, FS, 210.0)), ("Generator, 50 Hz", generator(rng, FS))), strict=True):
        w = whiten(spectrogram(x))
        score, f0 = comb(w)
        k = int(np.argmax(score))
        ax.plot(f, w[k], lw=1.2)
        for h in range(1, 11):
            ax.axvline(h * f0[k], color="#d02020", lw=0.9, alpha=0.7)
            ax.axvline((h + 0.5) * f0[k], color="#808080", lw=0.9, ls=":")
        ax.set(xlim=(100, 2100), ylim=(-12, 32), ylabel="dB over the noise")
        ax.set_title(f"{name}: best comb at {f0[k]:.0f} Hz, score {np.mean(score):.1f} dB")
    axes[-1].set_xlabel("frequency, Hz   (red: harmonics, dotted: gaps between them)")
    okno(fig, ASSETS / "comb.png", "comb.png", "chart", ["score = level on the harmonics minus level in the gaps", "synthetic sound"])


def detection_chart():
    r = results()["classification"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.5))
    for name, label in (("network", "small network"), ("comb", "comb score alone")):
        a.plot(np.maximum(r[name]["fpr"], 5e-4), r[name]["tpr"], label=f"{label}, area {r[name]['auc']:.3f}")
        v = list(r[name]["by_snr"].values())
        b.plot(np.arange(-17.5, 15, 5), v, "o-", label=label)
    a.axvline(0.01, color="#808080", ls=":", lw=1)
    a.set(xscale="log", xlim=(1e-3, 1), ylim=(0, 1.02), xlabel="false alarms, part of windows", ylabel="drones found", title="ROC, drone at -20 to 15 dB")
    b.set(ylim=(0, 1.02), xlabel="drone against background, dB", title="Found at 1% false alarms")
    a.legend(fontsize=8.5, loc="upper left", bbox_to_anchor=(0.02, 0.6))
    b.legend(fontsize=8.5, loc="center right")
    okno(fig, ASSETS / "detection.png", "detection.png", "chart", [f"{r['windows']} synthetic windows of one second", "not used in training"])


def place_chart():
    r = results()
    q = r["four_microphones"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.5))
    for side, v in q["sides_m"].items():
        a.plot(q["r_m"], np.maximum(v["error_m"], 0.01), "o-", label=f"square {side} m")
        b.plot(q["r_m"], np.maximum(v["error_deg"], 0.01), "o-", label=f"square {side} m")
    a.set(yscale="log", xlabel="distance to the drone, m", ylabel="median error, m", title="Position: the size decides")
    b.set(yscale="log", xlabel="distance to the drone, m", ylabel="median error, degrees", title="Direction: small is enough")
    a.legend(fontsize=8.5)
    okno(fig, ASSETS / "place.png", "place.png", "chart", ["four microphones known to 1 cm, a drone that hangs still", "synthetic sound"])


def distance_chart():
    r = results()["distance"]
    fig, ax = plt.subplots(figsize=(7.6, 3.2))
    ax.plot(r["r_m"], r["found"], "o-")
    for x, y, s in zip(r["r_m"], r["found"], r["snr_db"], strict=True):
        ax.annotate(f"{s:.0f} dB", (x, y), textcoords="offset points", xytext=(0 if x > 15 else -12, 8), fontsize=8.5)
    ax.set(ylim=(0, 1.12), xlabel="distance, m", ylabel="windows with the drone found", title="One second windows at 1% false alarms")
    okno(fig, ASSETS / "distance.png", "distance.png", "chart", ["assumed: drone 75 dB at 1 m, background 45 dB", "says nothing about DDDS"])


def events_map():
    d = json.loads((ROOT / "tools/data/outlines.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(7.6, 6.3))
    ax.set_facecolor("#9fc4d8")
    for p in d["polygons"]:
        a = np.array(p["points"])
        here = p["name"] in {"Poland", "Finland"}
        ax.fill(a[:, 0], a[:, 1], facecolor="#f7e7bd" if here else "#e6e6e0", edgecolor="#808080", lw=0.7)
    for _, x, y, text, dx, dy, ha in (
        ("Rzeszów", 22.0, 50.04, "Rzeszów, 6-8 March\n2nd of 16", 14, -4, "left"),
        ("Kraków", 19.94, 50.06, "Kraków, 26-28 March\nno prize", -14, -4, "right"),
        ("Tampere", 23.76, 61.5, "Tampere, 9-11 June\n2nd place, with AeroRozum", -14, -6, "right"),
        ("Warsaw", 21.01, 52.23, "Warsaw, 19-21 June\ntook part, range test", 14, 0, "left"),
    ):
        ax.plot(x, y, "o", ms=9, mfc="#d02020", mec="#000000", mew=0.8, zorder=5)
        ax.annotate(text, (x, y), textcoords="offset points", xytext=(dx, dy), ha=ha, va="center", fontsize=11, fontweight="bold", zorder=6,
                    bbox={"fc": "#ffffff", "ec": "#808080", "lw": 0.8, "pad": 3})
    ax.set(xlim=(7, 36), ylim=(48.6, 63.2), xticks=[], yticks=[])
    ax.set_aspect(1 / np.cos(np.radians(56)))
    ax.grid(False)
    okno(fig, ASSETS / "events.png", "events_2026.bmp", "globe", ["DDDS in 2026", "outlines: Natural Earth"])


ALL = {"model": model, "banner": banner, "post": post, "post_views": post_views, "krakow": krakow, "arena": arena, "events_photos": events_photos, "flight": flight_film, "network": network, "night": night, "range": range_test,
       "comb": comb_chart, "detection": detection_chart, "place": place_chart, "distance": distance_chart, "events": events_map}


def main() -> None:
    global FILMS, RENDERS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", metavar="name")
    ap.add_argument("--films", type=Path, default=FILMS)
    ap.add_argument("--renders", type=Path, default=RENDERS)
    a = ap.parse_args()
    FILMS, RENDERS = a.films, a.renders
    if not a.names and not RENDERS.is_dir():
        del ALL["model"]  # its result is in docs/model/
    for name in a.names or ALL:
        ALL[name]()
        print(name, "done", flush=True)


if __name__ == "__main__":
    main()
