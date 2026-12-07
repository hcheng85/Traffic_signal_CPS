"""Regression checks for the fixed-downstream reward/feature experiment."""
import numpy as np

from scripts.network_physics_credit import reward_cost, exposure
from scripts.network_learning_study import FIXED
from traffic_cps.network import Corridor, B2
from traffic_cps.network_service import imitation_observation


def test_reward_subtraction_on_paired_paths():
    # Same external B2 arrivals, clock and initial state, different J1 actions.
    a, b = Corridor(offset=11), Corridor(offset=11)
    rng = np.random.default_rng(192)
    for arrivals in rng.poisson(.16, size=(120, 3)):
        histories = []
        for env, prefer_switch in ((a, False), (b, True)):
            legal = env.signals[0].legal_actions()
            action = int(legal[1] and (prefer_switch or not legal[0]))
            info = env.step((action, FIXED.act(env.view(1))), arrivals)
            full = reward_cost(info, "global", env.cfg.dt)
            relevant = reward_cost(info, "relevant", env.cfg.dt)
            removed = (info["road_mass"][B2] + info["source"][2])*env.cfg.dt
            np.testing.assert_allclose(full - relevant, removed, atol=1e-10)
            histories.append((full, relevant, removed))
        np.testing.assert_allclose(histories[0][2], histories[1][2], atol=1e-10)
        np.testing.assert_allclose(histories[1][0]-histories[0][0],
                                   histories[1][1]-histories[0][1], atol=1e-10)


def test_features_same_width_and_finite_over_signal_cycle():
    env = Corridor(offset=7)
    for _ in range(116):
        raw = imitation_observation(env, "augmented")
        derived = imitation_observation(env, "derived")
        assert raw.shape == derived.shape == (71,)
        np.testing.assert_array_equal(raw[:53], derived[:53])
        assert not raw[53:].any() and np.isfinite(derived).all()
        legal, main, edge, restricted, strong = exposure(env)
        assert 0 <= strong <= restricted <= main <= legal <= 1
        assert 0 <= edge <= main
        env.step((FIXED.act(env.view(0)), FIXED.act(env.view(1))), np.array([.2, .2, .2]))
