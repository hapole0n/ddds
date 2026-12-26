"""Delays, directions, positions."""

import numpy as np
import pytest

from dronehear import FS, SPEED_OF_SOUND
from dronehear.locate import Locator, angle_between, cross, direction, gcc_phat, propagate, square
from dronehear.scene import PLACES, flight, nodes, received
from dronehear.synth import coloured, drone, wind


def test_delay_of_a_quarter_of_a_sample(rng):
    s = coloured(rng, FS, lambda f: np.ones_like(f))
    d = SPEED_OF_SOUND / FS
    x = propagate(s, np.array([10.0, 10.0 + 3.25 * d]))
    lag, cc = gcc_phat(x[0], x[1], 0.001)
    assert lag[np.argmax(cc)] * FS == pytest.approx(3.25, abs=0.07)


def test_sound_falls_with_distance(rng):
    x = propagate(drone(rng, FS), np.array([10.0, 20.0]))
    assert x[0].std() / x[1].std() == pytest.approx(2, rel=1e-6)


@pytest.mark.parametrize("angle", [-60, -20, 0, 35, 70])
def test_direction_from_two_microphones(angle, rng):
    a = np.radians(angle)
    mics = np.array([[-0.25, 0], [0.25, 0]])
    r = np.linalg.norm(mics - 50 * np.array([-np.sin(a), np.cos(a)]), axis=1)
    x = propagate(drone(rng, FS), r)
    assert direction(x[0], x[1], 0.5) == pytest.approx(angle, abs=1.5)


def test_front_and_back_look_the_same_to_two_microphones(rng):
    mics = np.array([[-0.25, 0], [0.25, 0]])
    s = drone(rng, FS)
    both = []
    for y in (40, -40):
        x = propagate(s, np.linalg.norm(mics - np.array([-20, y]), axis=1))
        both.append(direction(x[0], x[1], 0.5))
    assert both[0] == pytest.approx(both[1], abs=1e-9)


@pytest.mark.parametrize("place", [(3.0, 2.0), (-25.0, 14.0), (10.0, -70.0)])
def test_position_from_exact_delays(place):
    loc = Locator(square(20), 400)
    q = np.array(place)
    t = np.linalg.norm(loc.mics - q, axis=1) / SPEED_OF_SOUND
    assert np.allclose(loc.solve(t[loc.pairs[:, 1]] - t[loc.pairs[:, 0]]), q, atol=0.05)


def test_one_wrong_delay_is_outvoted():
    loc = Locator(square(20), 400)
    q = np.array([-25.0, 14.0])
    t = np.linalg.norm(loc.mics - q, axis=1) / SPEED_OF_SOUND
    d = t[loc.pairs[:, 1]] - t[loc.pairs[:, 0]]
    d[2] += 0.01
    assert np.linalg.norm(loc.solve(d) - q) < 0.5


def test_position_from_sound(rng):
    loc = Locator(square(20), 400)
    q = np.array([12.0, 31.0])
    x = propagate(drone(rng, FS), np.linalg.norm(loc.mics - q, axis=1), 75, 45, rng)
    assert np.linalg.norm(loc(x) - q) < 1


def test_wind_does_not_pull_the_answer_to_zero():
    """The mistake described in the README: without the fade the cut edges of the window win."""
    rng = np.random.default_rng(4)
    loc = Locator(square(1), 400)
    q = np.array([-30.0, 20.0])
    x = propagate(drone(rng, FS), np.linalg.norm(loc.mics - q, axis=1), 30)
    x = x + np.array([wind(rng, FS) for _ in range(4)]) * 0.3
    assert angle_between(loc(x), q) < 3


def test_lines_of_sight_cross_at_the_target():
    q = np.array([25.0, 48.0])
    d = q - PLACES
    assert np.allclose(cross(PLACES, np.arctan2(d[:, 1], d[:, 0])), q, atol=1e-5)


def test_doppler_shift_of_a_source_that_comes_closer():
    t = np.arange(2 * FS) / FS
    v = 30.0
    x = received(np.sin(2 * np.pi * 1000 * t), 200 - v * t)[FS:]
    peak = np.argmax(np.abs(np.fft.rfft(x * np.hanning(FS))))
    assert peak == pytest.approx(1000 / (1 - v / SPEED_OF_SOUND), abs=1.5)


def test_flight_has_one_row_per_microphone(rng):
    f = flight(rng, nodes(PLACES), seconds=2)
    assert f.signals.shape == (12, 2 * FS)
    assert np.allclose(f.path[0], (-150, 40))
