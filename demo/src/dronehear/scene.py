"""A drone that flies past several groups of four microphones, analysed twice a second."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np

from . import FS, SPEED_OF_SOUND
from .classifier import WINDOW, Net, features
from .locate import Locator, cross, square
from .synth import CLASSES, background, drone

PLACES = np.array([[-60.0, 0.0], [60.0, 0.0], [0.0, 110.0]])  # three invented listening places, m
STEP = FS // 2  # a new decision every half a second


def received(source: np.ndarray, distance: np.ndarray) -> np.ndarray:
    """Sound of a moving source. distance: how far it is at the moment when each sample leaves it.

    The arrival time of every sample is known, the sending time of what is heard now is read back from it. That gives
    the Doppler shift by itself.
    """
    n = len(source)
    k = 4
    fine = np.fft.irfft(np.fft.rfft(source), n * k) * k
    now = np.arange(n)
    arrival = now + distance / SPEED_OF_SOUND * FS
    sent = np.interp(now, arrival, now, left=-1.0)
    x = np.interp(sent * k, np.arange(n * k), fine) / np.interp(sent, now, distance)
    return np.where(sent < 0, 0.0, x)


@dataclass
class Flight:
    signals: np.ndarray  # one row per microphone
    path: np.ndarray  # position at every sample, m
    mics: np.ndarray
    noise: np.ndarray  # the background alone, one row per microphone


def flight(
    rng: np.random.Generator,
    mics: np.ndarray,
    seconds: float = 24.0,
    start=(-150.0, 40.0),
    end=(150.0, 70.0),
    level_db: float = 75.0,
    noise_db: float = 45.0,
    kind: str = "wind",
    placement: float = 0.01,
) -> Flight:
    """Straight flight at constant speed. The background is of one kind, made anew for every microphone."""
    n = int(seconds * FS)
    path = np.linspace(start, end, n)
    source = 10 ** (level_db / 20) * drone(rng, n)
    real = mics + rng.normal(0, placement, mics.shape)
    sound = np.array([received(source, np.linalg.norm(path - m, axis=1)) for m in real])
    noise = 10 ** (noise_db / 20) * np.array([background(rng, n, kind) for _ in real])
    return Flight(sound + noise, path, mics, noise)


class Alarm:
    """On after `need` positive windows among the last `last`, off again when fewer than half of `need` are left."""

    def __init__(self, threshold: float = 0.5, need: int = 3, last: int = 5):
        self.threshold, self.need = threshold, need
        self.recent: deque[bool] = deque(maxlen=last)
        self.on = False

    def __call__(self, p: float) -> bool:
        self.recent.append(p > self.threshold)
        hits = sum(self.recent)
        self.on = hits >= self.need or (self.on and hits > self.need // 2)
        return self.on


def windows(x: np.ndarray):
    """Start samples of the windows of one second, every half a second."""
    return range(0, x.shape[-1] - WINDOW + 1, STEP)


def listen(x: np.ndarray, net: Net) -> list[dict]:
    """One channel: probability of a drone, the likeliest class and the state of the alarm for every window."""
    alarm, rows = Alarm(net.threshold), []
    for i in windows(x):
        p = net.predict(features(x[i : i + WINDOW]))[0]
        alarm(float(p[-1]))
        rows.append({"t": (i + WINDOW) / FS, "p": float(p[-1]), "class": CLASSES[int(p.argmax())], "alarm": alarm.on})
    return rows


def nodes(places: np.ndarray, side: float = 1.0) -> np.ndarray:
    """Microphones of several listening places, four in a small square at each of them."""
    return np.vstack([square(side) + p for p in np.asarray(places, float)])


def follow(f: Flight, net: Net, side: float = 1.0) -> list[dict]:
    """Every place decides and finds a direction by itself, then the directions are crossed.

    The direction comes from the middle quarter of a second only: the drone moves, and over a whole second the delay
    changes by more than a period of the sound. `true` is where the drone was in the middle of the window.
    """
    groups = f.mics.reshape(-1, 4, 2)
    places = groups.mean(1)
    loc = Locator(square(side), 400.0)
    alarm, rows = Alarm(net.threshold), []
    for i in windows(f.signals):
        mid, half = i + WINDOW // 2, FS // 8
        p = net.predict(np.array([features(f.signals[4 * k, i : i + WINDOW]) for k in range(len(places))]))[:, -1]
        way = [loc(f.signals[4 * k : 4 * k + 4, mid - half : mid + half]) for k in range(len(places))]
        angles = np.array([np.arctan2(w[1], w[0]) for w in way])
        row = {"t": (i + WINDOW) / FS, "p": p, "alarm": alarm(float(p.max())), "angles": angles}
        rows.append(row | {"place": cross(places, angles), "true": f.path[mid]})
    return rows
