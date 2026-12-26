"""Synthesis, spectra, the comb score, wav files."""

import numpy as np
import pytest

from dronehear import FS
from dronehear.audio import read_wav, resample, write_wav
from dronehear.spectrum import comb, comb_score, running_median, spectrogram, whiten
from dronehear.synth import BACKGROUNDS, band_power, drone, generator, harmonics, mix, trimmer


def test_band_power_of_a_sine_is_half_of_its_squared_amplitude():
    t = np.arange(FS) / FS
    assert band_power(3 * np.sin(2 * np.pi * 1000 * t)) == pytest.approx(4.5, rel=1e-6)
    assert band_power(3 * np.sin(2 * np.pi * 50 * t)) < 1e-6


@pytest.mark.parametrize("make", [*BACKGROUNDS.values(), drone, trimmer])
def test_every_sound_has_power_one_in_the_band(make, rng):
    assert band_power(make(rng, FS)) == pytest.approx(1, rel=1e-6)


def test_mix_adds_the_drone_at_the_asked_level():
    quiet = mix(np.random.default_rng(7), FS, "wind", -200)
    loud = mix(np.random.default_rng(7), FS, "wind", 6)
    assert band_power(loud - quiet) == pytest.approx(10**0.6, rel=1e-3)


def test_harmonics_sit_on_multiples_and_stop_below_nyquist(rng):
    x = harmonics(rng, np.full(FS, 1500.0), 24, 1.0)
    strong = np.flatnonzero(np.abs(np.fft.rfft(x)) > 100)
    assert strong.tolist() == [1500, 3000, 4500, 6000, 7500]


def test_spectrogram_finds_a_tone():
    t = np.arange(FS) / FS
    db = spectrogram(np.sin(2 * np.pi * 1000 * t))
    assert np.all(db.argmax(1) * FS / 2048 == 1000)


def test_running_median_follows_a_line_and_ignores_a_peak():
    line = np.linspace(0, 100, 401)
    peak = line.copy()
    peak[200] += 50
    assert np.allclose(running_median(line, 41)[24:-24], line[24:-24])
    assert whiten(peak[None])[0, 200] > 48


def test_running_median_is_the_plain_median(rng):
    a = rng.standard_normal((3, 200))
    plain = np.array([[np.median(r[np.clip(np.arange(i - 20, i + 21), 0, 199)]) for i in range(200)] for r in a])
    assert np.array_equal(running_median(a, 41), plain)


def test_comb_reads_the_blade_frequency(rng):
    x = drone(rng, FS, 220.0)
    score, f0 = comb(whiten(spectrogram(x)))
    assert np.median(f0) == pytest.approx(220, rel=0.12)
    assert score.mean() > 5


def test_comb_prefers_a_drone_to_a_generator(rng):
    a = np.mean([comb_score(drone(rng, FS)) for _ in range(20)])
    b = np.mean([comb_score(generator(rng, FS)) for _ in range(20)])
    assert a > b + 2


@pytest.mark.parametrize("width", [1, 2, 3, 4])
def test_wav_with_every_sample_width(tmp_path, width):
    import wave

    v = np.array([0.0, 0.5, -0.5, 0.25])
    if width == 1:
        raw = np.round(v * 128 + 128).astype(np.uint8).tobytes()
    else:
        raw = b"".join(int(q * 2 ** (8 * width - 1)).to_bytes(width, "little", signed=True) for q in v)
    with wave.open(str(tmp_path / "x.wav"), "wb") as w:
        w.setparams((1, width, FS, 0, "NONE", ""))
        w.writeframes(raw)
    assert np.allclose(read_wav(tmp_path / "x.wav")[0], v, atol=1e-2)


def test_wav_two_channels_there_and_back(tmp_path, rng):
    x = rng.standard_normal((2, 5000))
    write_wav(tmp_path / "x.wav", x)
    y = read_wav(tmp_path / "x.wav")
    assert y.shape == x.shape
    assert np.allclose(y / np.abs(y).max(), x / np.abs(x).max(), atol=1e-4)


def test_resampling_keeps_a_tone():
    t = np.arange(48_000) / 48_000
    y = resample(np.sin(2 * np.pi * 440 * t), 48_000)
    assert len(y) == FS
    assert np.allclose(y, np.sin(2 * np.pi * 440 * np.arange(FS) / FS), atol=1e-6)
