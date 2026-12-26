"""Direction from two microphones and position from four, out of the differences of arrival times (GCC-PHAT)."""

from __future__ import annotations

from itertools import combinations

import numpy as np

from . import FS, SPEED_OF_SOUND

BAND = (150.0, 6000.0)
UPSAMPLE = 16


def propagate(
    source: np.ndarray, distances: np.ndarray, level_db: float = 0.0, noise_db: float | None = None, rng=None
) -> np.ndarray:
    """Sound of one still source at several microphones: 1/r loss, exact fractional delay, own noise at every one.

    level_db is the level of the source at 1 m, noise_db the level of the noise, both in 100-4000 Hz.
    """
    n = len(source)
    X = np.fft.rfft(source)
    f = np.fft.rfftfreq(n, 1 / FS)
    delay = np.asarray(distances)[:, None] / SPEED_OF_SOUND
    gain = 10 ** (level_db / 20) / np.asarray(distances)[:, None]
    out = np.fft.irfft(X * np.exp(-2j * np.pi * f * delay), n, axis=1) * gain
    if noise_db is not None:
        white = rng.standard_normal(out.shape) * np.sqrt(FS / 2 / 3900)
        out = out + 10 ** (noise_db / 20) * white
    return out


def gcc_phat(a: np.ndarray, b: np.ndarray, max_delay: float, band=BAND) -> tuple[np.ndarray, np.ndarray]:
    """Cross-correlation with the phase transform. A peak at a positive delay means that b hears the sound later.

    Both windows are faded in and out first. Without it the cut edges of strong low wind noise fall at the same
    moment in every channel, the phase transform makes them as strong as the drone, and the answer is always zero.
    """
    n = 2 * max(len(a), len(b))
    fade = np.hanning(len(a))
    G = np.fft.rfft(b * fade, n) * np.conj(np.fft.rfft(a * fade, n))
    f = np.fft.rfftfreq(n, 1 / FS)
    G = np.where((f >= band[0]) & (f <= band[1]), G / (np.abs(G) + 1e-15), 0)
    cc = np.fft.irfft(G, n * UPSAMPLE)
    reach = int(np.ceil(max_delay * FS * UPSAMPLE)) + 1
    return np.arange(-reach, reach + 1) / (FS * UPSAMPLE), np.concatenate([cc[-reach:], cc[: reach + 1]])


def direction(a: np.ndarray, b: np.ndarray, spacing: float) -> float:
    """Angle of arrival in degrees for two microphones: 0 is straight ahead, positive is on the side of a.

    Two microphones cannot tell the front from the back.
    """
    delays, cc = gcc_phat(a, b, spacing / SPEED_OF_SOUND)
    tau = delays[int(np.argmax(cc))]
    return float(np.degrees(np.arcsin(np.clip(tau * SPEED_OF_SOUND / spacing, -1, 1))))


def square(side: float) -> np.ndarray:
    """Four microphones in the corners of a square around the origin."""
    h = side / 2
    return np.array([[-h, -h], [h, -h], [h, h], [-h, h]])


class Locator:
    """Position on a plane. Every pair of microphones gives one delay, that is one hyperbola; the answer is the point
    that lies closest to all of them. Absolute differences are summed, so one wrong delay does not spoil the result."""

    def __init__(self, mics: np.ndarray, reach: float):
        self.mics, self.reach = np.asarray(mics, float), reach
        self.pairs = np.array(list(combinations(range(len(mics)), 2)))
        r, a = np.meshgrid(np.geomspace(0.3, reach, 90), np.linspace(0, 2 * np.pi, 240, endpoint=False), indexing="ij")
        self.grid = np.stack([(r * np.cos(a)).ravel(), (r * np.sin(a)).ravel()], 1)

    def delays(self, signals: np.ndarray) -> np.ndarray:
        """The strongest delay of every pair, in seconds."""
        out = []
        for i, j in self.pairs:
            longest = float(np.linalg.norm(self.mics[i] - self.mics[j])) / SPEED_OF_SOUND
            lag, cc = gcc_phat(signals[i], signals[j], longest)
            out.append(lag[int(np.argmax(cc))])
        return np.array(out)

    def misfit(self, points: np.ndarray, delays: np.ndarray) -> np.ndarray:
        """Sum of the absolute differences between expected and measured delays, for every point."""
        d = np.linalg.norm(points[:, None] - self.mics[None], axis=2) / SPEED_OF_SOUND
        return np.abs(d[:, self.pairs[:, 1]] - d[:, self.pairs[:, 0]] - delays).sum(1)

    def solve(self, delays: np.ndarray) -> np.ndarray:
        best = self.grid[int(np.argmin(self.misfit(self.grid, delays)))]
        r, a = float(np.hypot(*best)), float(np.arctan2(best[1], best[0]))
        dr, da = 0.12, np.radians(2.0)
        k = np.linspace(-1, 1, 11)
        for _ in range(40):
            rr, aa = np.meshgrid(np.minimum(r * np.exp(k * dr), self.reach), a + k * da, indexing="ij")
            pts = np.stack([(rr * np.cos(aa)).ravel(), (rr * np.sin(aa)).ravel()], 1)
            i = int(np.argmin(self.misfit(pts, delays)))
            r, a = float(rr.ravel()[i]), float(aa.ravel()[i])
            dr, da = dr * 0.75, da * 0.75
        return np.array([r * np.cos(a), r * np.sin(a)])

    def __call__(self, signals: np.ndarray) -> np.ndarray:
        return self.solve(self.delays(signals))


def angle_between(p: np.ndarray, q: np.ndarray) -> float:
    """Difference of the directions to two points, degrees."""
    d = np.degrees(np.arctan2(p[1], p[0]) - np.arctan2(q[1], q[0]))
    return float(abs((d + 180) % 360 - 180))


def cross(places: np.ndarray, angles: np.ndarray) -> np.ndarray:
    """Point closest to the lines of sight of several listening places, angles in radians from the x axis."""
    A, b = np.zeros((2, 2)), np.zeros(2)
    for p, a in zip(np.asarray(places, float), angles, strict=True):
        across = np.array([-np.sin(a), np.cos(a)])
        A += np.outer(across, across)
        b += across * (across @ p)
    return np.linalg.solve(A + 1e-9 * np.eye(2), b)
