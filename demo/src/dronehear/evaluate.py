"""All numbers of the demo in one run: `dronehear evaluate`. Everything is synthetic, the seeds are fixed."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from . import FS, SPEED_OF_SOUND
from .classifier import WINDOW, Net, dataset, features, train
from .locate import Locator, angle_between, direction, propagate, square
from .scene import PLACES, flight, follow, listen, nodes
from .synth import CLASSES, background, drone, mix, trimmer

LEVEL_DB, NOISE_DB = 75.0, 45.0  # assumed: drone at 1 m, background, both in 100-4000 Hz
PLACEMENT = 0.01  # assumed error of the position of every microphone, m


def roc(pos: np.ndarray, neg: np.ndarray, points: int = 200) -> tuple[list[float], list[float], float]:
    """False alarm rate, detection rate and the area under the curve."""
    cut = np.r_[np.inf, np.sort(np.r_[pos, neg])[::-1]]
    tpr = np.searchsorted(np.sort(-pos), -cut, side="right") / len(pos)
    fpr = np.searchsorted(np.sort(-neg), -cut, side="right") / len(neg)
    area = float(np.sum(np.diff(fpr) * (tpr[1:] + tpr[:-1]) / 2))
    pick = np.unique(np.linspace(0, len(cut) - 1, points).astype(int))
    return [round(float(v), 4) for v in fpr[pick]], [round(float(v), 4) for v in tpr[pick]], area


def intervals(pos: np.ndarray, neg: np.ndarray, rate: float, rounds: int = 1000) -> dict:
    """95 % intervals of the area and of the detection rate, by drawing the test windows again with replacement."""
    rng = np.random.default_rng(0)
    out = []
    for _ in range(rounds):
        p, n = rng.choice(pos, len(pos)), rng.choice(neg, len(neg))
        out.append((roc(p, n)[2], at_false_alarms(p, n, rate)[1]))
    lo, hi = np.quantile(out, [0.025, 0.975], axis=0)
    return {
        f"{k}_95": [round(float(a), 3), round(float(b), 3)] for k, a, b in zip(("auc", "detected"), lo, hi, strict=True)
    }


def at_false_alarms(pos: np.ndarray, neg: np.ndarray, rate: float) -> tuple[float, float]:
    """Threshold that lets through the given part of the backgrounds, and the detection rate at it."""
    cut = float(np.quantile(neg, 1 - rate))
    return cut, float((pos > cut).mean())


def classification(net: Net, count: int, seed: int) -> dict:
    X, y, snr = dataset(np.random.default_rng(seed), count, (-20, 15))
    p = net.predict(X)
    d = y == 3
    out: dict = {"windows": count}
    for name, score in (("network", p[:, 3]), ("comb", X[:, 0])):
        f, t, area = roc(score[d], score[~d])
        cut, hit = at_false_alarms(score[d], score[~d], 0.01)
        by: dict = {}
        for lo in np.arange(-20, 15, 5):
            m = d & (snr >= lo) & (snr < lo + 5)
            by[f"{lo} to {lo + 5} dB"] = round(float((score[m] > cut).mean()), 3)
        out[name] = {"auc": round(area, 4), "detected_at_1pct": round(hit, 4), "threshold_1pct": round(cut, 4)}
        out[name] |= intervals(score[d], score[~d], 0.01)
        out[name] |= {"by_snr": by, "fpr": f, "tpr": t}
    guess = p.argmax(1)
    out["confusion"] = [[int(((y == a) & (guess == b)).sum()) for b in range(4)] for a in range(4)]
    out["classes"] = list(CLASSES)
    return out


def surprises(net: Net, cut: float, count: int, seed: int) -> dict:
    """Sounds that were not in the training."""
    rng = np.random.default_rng(seed)

    def share(make) -> float:
        return round(float((net.predict(np.array([features(make()) for _ in range(count)]))[:, 3] > cut).mean()), 3)

    kinds = CLASSES[:3]
    return {
        "windows_each": count,
        "garden trimmer taken for a drone": share(lambda: trimmer(rng, WINDOW)),
        "drone with a higher blade frequency found, 450-900 Hz, 0 dB": share(
            lambda: background(rng, WINDOW, str(rng.choice(kinds))) + drone(rng, WINDOW, rng.uniform(450, 900))
        ),
    }


def alarms(net: Net, minutes: int, seed: int) -> dict:
    """False alarms on backgrounds without a drone, one minute of each kind in turn."""
    rng = np.random.default_rng(seed)
    single = starts = 0
    for i in range(minutes):
        rows = listen(background(rng, 60 * FS, CLASSES[i % 3]), net)
        single += sum(r["p"] > net.threshold for r in rows)
        on = [r["alarm"] for r in rows]
        starts += sum(b and not a for a, b in zip([False, *on], on, strict=False))
    return {"minutes": minutes, "threshold": net.threshold, "windows_over_threshold": single, "alarms_3_of_5": starts}


def distance(net: Net, cut: float, count: int, seed: int) -> dict:
    """Part of single windows in which the drone is found, against distance, for the assumed levels."""
    rng = np.random.default_rng(seed)
    out: dict = {"drone_db_at_1m": LEVEL_DB, "background_db": NOISE_DB, "r_m": [], "snr_db": [], "found": []}
    for r in (10, 20, 40, 60, 80, 120, 160, 240, 320):
        snr = LEVEL_DB - NOISE_DB - 20 * np.log10(r)
        X = np.array([features(mix(rng, WINDOW, CLASSES[i % 3], snr)) for i in range(count)])
        out["r_m"].append(r)
        out["snr_db"].append(round(float(snr), 1))
        out["found"].append(round(float((net.predict(X)[:, 3] > cut).mean()), 3))
    return out


def two_microphones(count: int, seed: int) -> dict:
    """Error of the direction for a pair 0.5 m apart, drone 50 m away, against the angle and against the noise."""
    rng = np.random.default_rng(seed)
    gap = 0.5
    mics = np.array([[-gap / 2, 0], [gap / 2, 0]])

    def one(angle: float, snr: float) -> float:
        a = np.radians(angle)
        real = mics + rng.normal(0, PLACEMENT, mics.shape)
        r = np.linalg.norm(real - 50 * np.array([-np.sin(a), np.cos(a)]), axis=1)
        level = 20 * np.log10(50)
        s = propagate(drone(rng, WINDOW), r, level, -snr, rng)
        return abs(direction(s[0], s[1], gap) - angle)

    angles, snrs = [0, 15, 30, 45, 60, 75, 85], [-20, -15, -10, -5, 0, 10]
    return {
        "spacing_m": gap,
        "count": count,
        "angle_deg": angles,
        "error_deg_at_0_db": [round(float(np.median([one(a, 0) for _ in range(count)])), 2) for a in angles],
        "snr_db": snrs,
        "error_deg_by_snr": [
            round(float(np.median([one(rng.uniform(-60, 60), s) for _ in range(count)])), 2) for s in snrs
        ],
    }


def four_microphones(count: int, seed: int) -> dict:
    """Median error of the position and of the direction against distance, for squares of three sizes."""
    rng = np.random.default_rng(seed)
    out: dict = {"r_m": [5, 10, 20, 40, 60, 80, 120], "sides_m": {}, "count": count, "placement_error_m": PLACEMENT}
    for side in (1, 4, 20):
        loc = Locator(square(side), 400.0)
        pos, ang = [], []
        for r in out["r_m"]:
            e, a = [], []
            for _ in range(count):
                th = rng.uniform(0, 2 * np.pi)
                q = r * np.array([np.cos(th), np.sin(th)])
                real = loc.mics + rng.normal(0, PLACEMENT, loc.mics.shape)
                s = propagate(drone(rng, WINDOW), np.linalg.norm(real - q, axis=1), LEVEL_DB, NOISE_DB, rng)
                p = loc(s)
                e.append(float(np.linalg.norm(p - q)))
                a.append(angle_between(p, q))
            pos.append(round(float(np.median(e)), 2))
            ang.append(round(float(np.median(a)), 2))
        out["sides_m"][str(side)] = {"error_m": pos, "error_deg": ang}
    return out


def moving(net: Net, count: int, seed: int) -> dict:
    """A drone that flies 300 m in 24 s: one wide square of four microphones against three small squares, twelve in all.

    The control: a drone that hangs still at the same places, in the same backgrounds, for the same wide square.
    """
    rng = np.random.default_rng(seed)
    calm = np.random.default_rng(seed + 1000)  # its own numbers, so that the flights do not depend on the control
    wide, ang, pos, single, still, still_far = [], [], [], [], [], []
    flights: dict = {"three_squares_of_1m": [], "one_square_of_20m": [], "one_square_of_20m_still_drone": []}
    for i in range(count):
        kind = CLASSES[i % 3]
        f = flight(rng, nodes(PLACES), kind=kind)
        centres = f.mics.reshape(-1, 4, 2).mean(1)
        first, first_wide = len(pos), len(wide)
        for r in follow(f, net):
            pos.append(np.linalg.norm(r["place"] - r["true"]))
            for c, a in zip(centres, r["angles"], strict=True):
                ang.append(angle_between(np.array([np.cos(a), np.sin(a)]), r["true"] - c))
        g = flight(rng, square(20), kind=kind)
        big = Locator(g.mics, 400.0)
        real = g.mics + calm.normal(0, PLACEMENT, g.mics.shape)
        for j in range(0, g.signals.shape[1] - WINDOW + 1, WINDOW):
            q = g.path[j + WINDOW // 2]
            wide.append(np.linalg.norm(big(g.signals[:, j : j + WINDOW]) - q))
            quiet = propagate(drone(calm, WINDOW), np.linalg.norm(real - q, axis=1), LEVEL_DB)
            still.append(np.linalg.norm(big(quiet + g.noise[:, j : j + WINDOW]) - q))
            if np.linalg.norm(q) > 80:
                still_far.append(still[-1])
            mid = j + WINDOW // 2
            single.append(np.linalg.norm(big(g.signals[:, mid - FS // 8 : mid + FS // 8]) - q))
        for name, v in zip(flights, (pos[first:], wide[first_wide:], still[first_wide:]), strict=True):
            flights[name].append(round(float(np.median(v)), 2))

    def two(v) -> list[float]:
        return [round(float(np.median(v)), 2), round(float(np.quantile(v, 0.9)), 2)]

    return {
        "flights": count,
        "microphones": {"three_squares_of_1m": 12, "one_square_of_20m": 4},
        "median_of_every_flight_m": flights,
        "median_and_90th_percentile": {
            "three_squares_of_1m_direction_deg": two(ang),
            "three_squares_of_1m_position_m": two(pos),
            "one_square_of_20m_whole_second_m": two(wide),
            "one_square_of_20m_quarter_second_m": two(single),
            "one_square_of_20m_still_drone_m": two(still),
            "one_square_of_20m_still_drone_beyond_80m_m": two(still_far),
        },
    }


def clocks(count: int, seed: int) -> dict:
    """What happens when the microphones do not share one clock: 20 m square, drone 60 m away, no noise."""
    rng = np.random.default_rng(seed)
    loc = Locator(square(20), 400.0)
    out: dict = {"clock_error_ms": [0, 0.01, 0.1, 1, 5], "error_m": []}
    for ms in out["clock_error_ms"]:
        e = []
        for _ in range(count * 4):
            th = rng.uniform(0, 2 * np.pi)
            q = 60 * np.array([np.cos(th), np.sin(th)])
            t = np.linalg.norm(loc.mics - q, axis=1) / SPEED_OF_SOUND + rng.normal(0, ms / 1000, 4)
            e.append(np.linalg.norm(loc.solve(t[loc.pairs[:, 1]] - t[loc.pairs[:, 0]]) - q))
        out["error_m"].append(round(float(np.median(e)), 2))
    return out


def run(out: Path | None = None, model: Path | None = None, quick: bool = False, say=print) -> dict:
    """Train, measure, write results.json. quick: a tenth of everything, for a check."""
    k = 10 if quick else 1
    say("training on synthetic windows")
    net = train(4000 // k)
    res: dict = {"note": "synthetic sound only; a teaching demo, not DDDS", "training_windows": 4000 // k}
    res["classification"] = classification(net, 3000 // k, 101)
    cut = net.threshold = res["classification"]["network"]["threshold_1pct"]
    if model:
        net.save(model)
    for name, job in (
        ("surprises", lambda: surprises(net, cut, 200 // k, 102)),
        ("alarms", lambda: alarms(net, 21 // k, 103)),
        ("distance", lambda: distance(net, cut, 150 // k, 104)),
        ("two_microphones", lambda: two_microphones(40 // k, 105)),
        ("four_microphones", lambda: four_microphones(30 // k, 106)),
        ("moving", lambda: moving(net, 6 // min(k, 6), 108)),
        ("clocks", lambda: clocks(50 // k, 107)),
    ):
        say(name)
        res[name] = job()
    if out:
        Path(out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return res
