"""Features of one second of sound and a small neural network in plain numpy."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np

from . import FS
from .spectrum import comb, spectrogram, whiten
from .synth import CLASSES, mix

WINDOW = FS  # one second
EDGES = np.array([100, 200, 350, 600, 1000, 1700, 2900, 5000, 7900])  # band limits, Hz
HEAD = ("comb", "comb_std", "f0", "f0_spread", "low_tones", "tones", "flicker")
FEATURES = (*HEAD, *(f"band_{a}_{b}" for a, b in itertools.pairwise(EDGES)))


def features(x: np.ndarray) -> np.ndarray:
    """What the network sees. The loudness is left out on purpose: a far drone is quiet."""
    db = spectrogram(x)
    f = np.linspace(0, FS / 2, db.shape[1])
    white = whiten(db)
    score, f0 = comb(white)
    tones = np.clip(white, 0, 25)
    low = tones[:, (f > 100) & (f < 1000)]
    bands = np.array([db[:, (f >= a) & (f < b)].mean() for a, b in itertools.pairwise(EDGES)])
    level = db[:, (f > 100) & (f < 4000)].mean(1)
    steady = np.clip(whiten(db.mean(0)), 0, 25)[(f > 100) & (f < 1000)].mean()
    head = [score.mean(), score.std(), np.log2(np.median(f0)), np.log2(f0).std(), steady, low.mean(), level.std()]
    return np.concatenate([head, bands - bands.mean()])


@dataclass
class Net:
    """One hidden layer, softmax output, trained with Adam."""

    hidden: int = 24
    seed: int = 0
    threshold: float = 0.5  # a window counts as a drone above this probability; set by the evaluation
    mean: np.ndarray = field(default_factory=lambda: np.zeros(0))
    std: np.ndarray = field(default_factory=lambda: np.ones(0))
    weights: list[np.ndarray] = field(default_factory=list)

    def _forward(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        W1, b1, W2, b2 = self.weights
        Z = (X - self.mean) / self.std
        H = np.tanh(Z @ W1 + b1)
        S = H @ W2 + b2
        P = np.exp(S - S.max(1, keepdims=True))
        return Z, H, P / P.sum(1, keepdims=True)

    def gradients(self, X: np.ndarray, y: np.ndarray, decay: float = 1e-3) -> tuple[float, list[np.ndarray]]:
        """Cross-entropy with weight decay and its gradients."""
        Z, H, P = self._forward(X)
        n = len(y)
        W1, _, W2, _ = self.weights
        loss = -np.log(P[np.arange(n), y] + 1e-12).mean() + decay / 2 * ((W1**2).sum() + (W2**2).sum())
        D = P.copy()
        D[np.arange(n), y] -= 1
        D /= n
        B = (D @ W2.T) * (1 - H**2)
        return float(loss), [Z.T @ B + decay * W1, B.sum(0), H.T @ D + decay * W2, D.sum(0)]

    def init(self, X: np.ndarray, classes: int) -> None:
        rng = np.random.default_rng(self.seed)
        self.mean, self.std = X.mean(0), X.std(0) + 1e-9
        d, h = X.shape[1], self.hidden
        self.weights = [
            rng.standard_normal((d, h)) / np.sqrt(d),
            np.zeros(h),
            rng.standard_normal((h, classes)) / np.sqrt(h),
            np.zeros(classes),
        ]

    def fit(self, X: np.ndarray, y: np.ndarray, epochs: int = 150, batch: int = 128, rate: float = 3e-3) -> Net:
        self.init(X, len(CLASSES))
        rng = np.random.default_rng(self.seed + 1)
        m = [np.zeros_like(w) for w in self.weights]
        v = [np.zeros_like(w) for w in self.weights]
        step = 0
        for _ in range(epochs):
            order = rng.permutation(len(y))
            for i in range(0, len(y), batch):
                pick = order[i : i + batch]
                step += 1
                for j, g in enumerate(self.gradients(X[pick], y[pick])[1]):
                    m[j] = 0.9 * m[j] + 0.1 * g
                    v[j] = 0.999 * v[j] + 0.001 * g * g
                    self.weights[j] -= rate * (m[j] / (1 - 0.9**step)) / (np.sqrt(v[j] / (1 - 0.999**step)) + 1e-8)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Probabilities of the classes, one row per window."""
        return self._forward(np.atleast_2d(X))[2]

    def save(self, path) -> None:
        W1, b1, W2, b2 = (w.astype(np.float32) for w in self.weights)
        stats = {"mean": self.mean.astype(np.float32), "std": self.std.astype(np.float32)}
        np.savez(path, W1=W1, b1=b1, W2=W2, b2=b2, threshold=np.float64(self.threshold), **stats)

    @classmethod
    def load(cls, path) -> Net:
        with np.load(path) as d:
            net = cls(hidden=d["W1"].shape[1], mean=d["mean"].astype(float), std=d["std"].astype(float))
            net.threshold = float(d["threshold"])
            net.weights = [d[k].astype(float) for k in ("W1", "b1", "W2", "b2")]
        return net


def dataset(rng: np.random.Generator, count: int, snr: tuple[float, float] = (-15, 15)) -> tuple[np.ndarray, ...]:
    """Half of the windows have a drone. Returns features, class numbers and the signal to noise ratios (nan: none)."""
    X, y, s = [], [], []
    for i in range(count):
        kind = CLASSES[int(rng.integers(3))]
        level = float(rng.uniform(*snr)) if i % 2 else None
        X.append(features(mix(rng, WINDOW, kind, level)))
        y.append(3 if level is not None else CLASSES.index(kind))
        s.append(np.nan if level is None else level)
    return np.array(X), np.array(y), np.array(s)


def train(count: int = 4000, seed: int = 1) -> Net:
    """Training from nothing on synthetic windows."""
    X, y, _ = dataset(np.random.default_rng(seed), count)
    return Net().fit(X, y)
