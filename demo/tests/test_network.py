"""The network in numpy, the features and the alarm."""

import numpy as np
import pytest

from dronehear import FS
from dronehear.classifier import FEATURES, Net, dataset, features
from dronehear.evaluate import at_false_alarms, intervals, roc
from dronehear.scene import Alarm, listen
from dronehear.synth import background, drone


def test_gradients_agree_with_finite_differences(rng):
    X, y = rng.standard_normal((30, 5)), rng.integers(0, 4, 30)
    net = Net(hidden=6)
    net.init(X, 4)
    grads = net.gradients(X, y)[1]
    for w, g in zip(net.weights, grads, strict=True):
        i = tuple(int(rng.integers(s)) for s in w.shape)
        old = w[i]
        w[i] = old + 1e-6
        up = net.gradients(X, y)[0]
        w[i] = old - 1e-6
        down = net.gradients(X, y)[0]
        w[i] = old
        assert (up - down) / 2e-6 == pytest.approx(g[i], abs=1e-6)


def test_features_do_not_depend_on_loudness(rng):
    x = drone(rng, FS)
    assert len(features(x)) == len(FEATURES)
    assert np.allclose(features(x), features(1000 * x), atol=1e-6)


@pytest.fixture(scope="module")
def net():
    X, y, _ = dataset(np.random.default_rng(1), 400)
    return Net().fit(X, y)


def test_a_small_training_already_separates_loud_drones(net, rng):
    X = [features(background(rng, FS, "wind") + 2 * drone(rng, FS)) for _ in range(20)]
    Z = [features(background(rng, FS, "wind")) for _ in range(20)]
    assert net.predict(np.array(X))[:, 3].mean() > 0.8
    assert net.predict(np.array(Z))[:, 3].mean() < 0.2


def test_wrong_labels_teach_nothing():
    X, y, _ = dataset(np.random.default_rng(1), 300)
    shuffled = np.random.default_rng(2).permutation(y)
    T, u, _ = dataset(np.random.default_rng(3), 200)
    p = Net().fit(X, shuffled, epochs=40).predict(T)[:, 3]
    assert 0.3 < roc(p[u == 3], p[u != 3])[2] < 0.7


def test_save_and_load(net, tmp_path, rng):
    net.threshold = 0.7
    net.save(tmp_path / "m.npz")
    assert Net.load(tmp_path / "m.npz").threshold == 0.7
    X = np.array([features(drone(rng, FS))])
    assert np.allclose(Net.load(tmp_path / "m.npz").predict(X), net.predict(X), atol=1e-4)


def test_shipped_model_knows_silence_from_a_drone(rng):
    from importlib.resources import files

    net = Net.load(files("dronehear") / "model.npz")
    p = net.predict(np.array([features(background(rng, FS, "car")), features(drone(rng, FS))]))[:, 3]
    assert p[0] < 0.5 < p[1]


def test_program_uses_the_threshold_of_the_model(net, rng):
    x = background(rng, 4 * FS, "wind") + drone(rng, 4 * FS)
    net.threshold = 0.0
    assert listen(x, net)[-1]["alarm"]
    net.threshold = 1.0
    assert not listen(x, net)[-1]["alarm"]


def test_interval_holds_the_value(rng):
    pos, neg = rng.normal(1, 1, 300), rng.normal(0, 1, 300)
    lo, hi = intervals(pos, neg, 0.01, 200)["auc_95"]
    assert lo < roc(pos, neg)[2] < hi


def test_roc_of_known_scores():
    assert roc(np.array([2.0, 3.0]), np.array([0.0, 1.0]))[2] == 1
    assert roc(np.array([0.0, 1.0]), np.array([2.0, 3.0]))[2] == 0
    assert roc(np.array([1.0, 3.0]), np.array([0.0, 2.0]))[2] == 0.75


def test_threshold_lets_one_percent_through(rng):
    neg = rng.standard_normal(10_000)
    cut, hit = at_false_alarms(neg + 5, neg, 0.01)
    assert (neg > cut).mean() == pytest.approx(0.01, abs=1e-3)
    assert hit > 0.99


def test_alarm_needs_three_of_five_and_ignores_one_peak():
    a = Alarm()
    assert not any(a(p) for p in (0.9, 0.1, 0.1, 0.1, 0.1, 0.9, 0.1))
    a = Alarm()
    assert [a(p) for p in (0.9, 0.1, 0.9, 0.9)] == [False, False, False, True]
    assert [a(0.0) for _ in range(5)][-1] is False
