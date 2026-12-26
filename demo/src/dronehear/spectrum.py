"""Short-time spectra and the harmonic comb score."""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from . import FS

NFFT = 2048  # 128 ms, bins of 7.8 Hz
HOP = 1024  # 64 ms
F0_GRID = np.arange(110.0, 460.0, 2.0)  # candidates for the blade passing frequency, Hz
HARMONICS = 10


def spectrogram(x: np.ndarray, nfft: int = NFFT, hop: int = HOP) -> np.ndarray:
    """Power in dB, frames in rows, frequencies in columns."""
    if len(x) < nfft:
        x = np.pad(x, (0, nfft - len(x)))
    frames = np.lib.stride_tricks.sliding_window_view(x, nfft)[::hop]
    X = np.fft.rfft(frames * np.hanning(nfft), axis=1)
    return 10 * np.log10(np.abs(X) ** 2 + 1e-12)


def running_median(a: np.ndarray, width: int, step: int = 8) -> np.ndarray:
    """Median over the last axis in a sliding window, taken at every step-th bin and joined by straight lines."""
    pad = [(0, 0)] * (a.ndim - 1) + [(width // 2, width // 2)]
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(a, pad, mode="edge"), width, axis=-1)
    knots = np.median(windows[..., ::step, :], axis=-1)
    at = np.arange(a.shape[-1]) / step
    left = np.minimum(at.astype(int), knots.shape[-1] - 2)
    part = at - left
    return knots[..., left] * (1 - part) + knots[..., left + 1] * part


def whiten(db: np.ndarray, width: int = 41) -> np.ndarray:
    """dB above the local level of the spectrum: tones stay, the slope of wind and traffic goes away."""
    return db - running_median(db, width)


@lru_cache(maxsize=4)
def _teeth(bins: int) -> tuple[np.ndarray, np.ndarray]:
    """Bin numbers of the harmonics and of the gaps between them, for every candidate frequency."""
    k = np.arange(1, HARMONICS + 1)
    step = FS / 2 / (bins - 1)
    on = np.rint(np.outer(F0_GRID, k) / step).astype(int)
    off = np.rint(np.outer(F0_GRID, k + 0.5) / step).astype(int)
    return np.clip(on, 0, bins - 1), np.clip(off, 0, bins - 1)


def comb(white: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For every frame: the best comb score in dB and its frequency in Hz.

    The score is the mean level on the harmonics minus the mean level halfway between them. The second part is what
    keeps a 50 Hz generator from passing as a 200 Hz drone: it has tones in the gaps too.
    """
    on, off = _teeth(white.shape[-1])
    peak = np.maximum(np.maximum(white[..., on], white[..., np.maximum(on - 1, 0)]), white[..., on + 1])
    gap = np.maximum(np.maximum(white[..., off], white[..., np.maximum(off - 1, 0)]), white[..., off + 1])
    score = np.clip(peak, -10, 25).mean(-1) - np.clip(gap, -10, 25).mean(-1)
    best = score.argmax(-1)
    return np.take_along_axis(score, best[..., None], -1)[..., 0], F0_GRID[best]


def comb_score(x: np.ndarray) -> float:
    """One number for a window of sound: the comb score averaged over its frames."""
    return float(comb(whiten(spectrogram(x)))[0].mean())
