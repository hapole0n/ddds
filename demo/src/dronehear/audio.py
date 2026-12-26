"""Reading and writing wav files with the standard library, and one recording from the microphone."""

from __future__ import annotations

import wave

import numpy as np

from . import FS


def resample(x: np.ndarray, rate: int) -> np.ndarray:
    """From any sampling rate to the 16 kHz used here, by cutting or padding the spectrum."""
    if rate == FS:
        return x
    n = round(len(x) * FS / rate)
    return np.fft.irfft(np.fft.rfft(x)[: n // 2 + 1], n) * n / len(x)


def read_wav(path) -> np.ndarray:
    """Channels in rows, values from -1 to 1, 16 kHz. PCM with 8, 16, 24 or 32 bits."""
    with wave.open(str(path), "rb") as w:
        width, channels, rate = w.getsampwidth(), w.getnchannels(), w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), np.uint8)
    if width == 1:
        x = (raw.astype(float) - 128) / 128
    else:
        wide = np.zeros((len(raw) // width, 4), np.uint8)
        wide[:, 4 - width :] = raw.reshape(-1, width)
        x = wide.reshape(-1).view("<i4") / 2.0**31
    x = x.reshape(-1, channels).T
    return np.array([resample(c, rate) for c in x])


def write_wav(path, x: np.ndarray) -> None:
    """16 bits, 16 kHz, scaled to 90 percent of the range."""
    x = np.atleast_2d(x)
    pcm = np.round(x / (np.abs(x).max() + 1e-12) * 0.9 * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(len(x))
        w.setsampwidth(2)
        w.setframerate(FS)
        w.writeframes(pcm.T.tobytes())


def record(seconds: float) -> np.ndarray:
    """One channel from the default microphone. Needs the extra `mic`: pip install -e ".[mic]"."""
    import sounddevice as sd

    x = sd.rec(int(seconds * FS), samplerate=FS, channels=1, dtype="float32")
    sd.wait()
    return x[:, 0].astype(float)
