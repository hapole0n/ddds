"""Synthetic sounds: a small multirotor, wind, a passing car, a generator, and a garden trimmer kept for an unfair test.

Every function takes a numpy Generator and a number of samples and returns a signal with power 1 in 100-4000 Hz.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from . import FS

BAND = (100.0, 4000.0)  # the band in which powers and signal to noise ratios are counted, Hz
Rng = np.random.Generator


def band_power(x: np.ndarray, band: tuple[float, float] = BAND) -> float:
    """Mean power of x inside a band, by Parseval's theorem."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / FS)
    keep = (f >= band[0]) & (f <= band[1])
    return float(2 * np.sum(np.abs(X[keep]) ** 2) / len(x) ** 2)


def unit(x: np.ndarray) -> np.ndarray:
    """Scale x to power 1 in the band."""
    return x / np.sqrt(band_power(x) + 1e-20)


def coloured(rng: Rng, n: int, shape: Callable[[np.ndarray], np.ndarray]) -> np.ndarray:
    """Gaussian noise whose amplitude spectrum follows shape(frequency)."""
    f = np.fft.rfftfreq(n, 1 / FS)
    X = (rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))) * shape(np.maximum(f, 1.0))
    X[0] = 0
    return np.fft.irfft(X, n)


def wander(rng: Rng, n: int, seconds: float) -> np.ndarray:
    """Slow random curve with standard deviation about 1 that changes over the given time."""
    knots = max(4, int(np.ceil(n / FS / seconds)) + 3)
    t = np.linspace(0, knots - 1, n)
    return np.interp(t, np.arange(knots), rng.standard_normal(knots))


def harmonics(rng: Rng, f0: np.ndarray, count: int, slope: float) -> np.ndarray:
    """Sum of harmonics of a frequency that changes in time; the k-th one is about k**-slope strong."""
    first = np.exp(2j * np.pi * np.cumsum(f0) / FS)
    top = float(f0.max())
    out = np.zeros(len(f0))
    power = np.ones(len(f0), complex)
    for k in range(1, count + 1):
        if k * top > FS / 2 * 0.95:
            break
        power *= first
        start = rng.uniform(0, 2 * np.pi)
        out += k**-slope * rng.uniform(0.6, 1.4) * (np.cos(start) * power.imag + np.sin(start) * power.real)
    return out


def drone(rng: Rng, n: int, blade_hz: float | None = None) -> np.ndarray:
    """Four rotors close to one blade passing frequency, each with its own small changes of speed, and rotor noise."""
    base = rng.uniform(130, 420) if blade_hz is None else blade_hz
    common = 1 + 0.03 * wander(rng, n, 0.8)
    out = np.zeros(n)
    for _ in range(4):
        f0 = base * rng.uniform(0.96, 1.04) * common * (1 + 0.006 * wander(rng, n, 0.25))
        out += unit(harmonics(rng, f0, 24, rng.uniform(0.7, 1.3)))
    hiss = coloured(rng, n, lambda f: (f / 1500) / (1 + (f / 1500) ** 2))
    return unit(unit(out) + rng.uniform(0.4, 0.9) * unit(hiss))


def wind(rng: Rng, n: int) -> np.ndarray:
    """Noise that falls with frequency and comes in gusts."""
    x = coloured(rng, n, lambda f: f ** -rng.uniform(1.0, 1.6))
    return unit(x * np.exp(0.5 * wander(rng, n, 0.6)))


def car(rng: Rng, n: int) -> np.ndarray:
    """Tyre noise around 800 Hz with a low engine note that slowly changes."""
    centre, width = rng.uniform(600, 1100), rng.uniform(0.5, 0.9)
    tyres = coloured(rng, n, lambda f: np.exp(-(np.log(f / centre) ** 2) / (2 * width**2)) / np.sqrt(f))
    f0 = rng.uniform(35, 90) * (1 + rng.uniform(-0.15, 0.15) * np.linspace(0, 1, n))
    return unit(unit(tyres) + rng.uniform(0.3, 1.0) * unit(harmonics(rng, f0, 30, 1.2)))


def generator(rng: Rng, n: int) -> np.ndarray:
    """A small power generator: many harmonics of 25 or 50 Hz, almost constant, with mechanical noise."""
    f0 = rng.choice([25.0, 50.0]) * rng.uniform(0.97, 1.03) * (1 + 0.002 * wander(rng, n, 1.0))
    noise = coloured(rng, n, lambda f: 1 / np.sqrt(f))
    return unit(unit(harmonics(rng, f0, 80, rng.uniform(0.5, 1.0))) + rng.uniform(0.3, 0.8) * unit(noise))


def trimmer(rng: Rng, n: int) -> np.ndarray:
    """A garden trimmer with a two-stroke engine: one harmonic comb at 110-190 Hz. Never used in training."""
    f0 = rng.uniform(110, 190) * (1 + 0.04 * wander(rng, n, 0.7))
    noise = coloured(rng, n, lambda f: 1 / np.sqrt(f))
    return unit(unit(harmonics(rng, f0, 40, rng.uniform(0.6, 1.1))) + rng.uniform(0.3, 0.8) * unit(noise))


BACKGROUNDS: dict[str, Callable[[Rng, int], np.ndarray]] = {"wind": wind, "car": car, "generator": generator}
CLASSES = (*BACKGROUNDS, "drone")


def background(rng: Rng, n: int, kind: str) -> np.ndarray:
    """One named background with a weaker second one under it, power 1 in the band."""
    other = rng.choice([k for k in BACKGROUNDS if k != kind])
    return unit(BACKGROUNDS[kind](rng, n) + 10 ** (rng.uniform(-20, -6) / 20) * BACKGROUNDS[str(other)](rng, n))


def mix(rng: Rng, n: int, kind: str, snr_db: float | None = None) -> np.ndarray:
    """A background, and a drone over it when snr_db is given (drone power against background power, 100-4000 Hz)."""
    x = background(rng, n, kind)
    return x if snr_db is None else x + 10 ** (snr_db / 20) * drone(rng, n)
