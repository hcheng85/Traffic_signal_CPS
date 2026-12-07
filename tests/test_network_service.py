import numpy as np
import pytest

from traffic_cps.network import A1, A2, Corridor
from traffic_cps.network_service import fixed_offset, imitation_observation, partial_plans
from traffic_cps.network_theory import fixed_green_windows, queue_costs
from traffic_cps.policies import FixedTime


def test_window_clock_matches_actual_automaton_across_cycle():
    fixed = FixedTime(24)
    env = Corridor()
    for offset in range(58):
        assert fixed_offset(env.signals[1]) == offset
        current = any(lo <= 0 < hi for lo, hi in fixed_green_windows(offset))
        green, _ = env.signals[1].step(fixed.act(env.view(1)))
        assert current == (green == 0)


def test_partial_release_clock_and_existing_downstream_mass():
    plans = partial_plans(12, 4., 40, 8, 40, 5, .56)
    np.testing.assert_array_equal(plans[3, :9], [0, 0, 0, -1, -1, -1, -1, -1, 1])
    a, a2 = np.zeros(40), np.zeros(40)
    a[2:5] = [.56, .56, .30]
    a2[0] = .20
    phase = (np.arange(40) + 11) % 58
    down = np.where(phase < 24, 0, -1)[None, :]
    costs, local, flows = queue_costs(a, 4., plans[3:4], down, 10,
                                      downstream_arrivals=a2, return_flows=True)
    transfer, main, side = flows
    assert transfer[0, 2] == pytest.approx(.56)
    assert main[0, 0] == pytest.approx(.20)
    assert main[0, 12] == pytest.approx(.56)
    assert main.sum() == pytest.approx(.76)
    assert side[0, 8] == pytest.approx(.56)
    downstream_occupancy = .20 + np.cumsum(np.r_[0., (transfer-main)[0, :-1]])
    assert costs[0] - local[0] == pytest.approx(downstream_occupancy.sum())


def test_derived_inputs_mask_and_restricted_supply_alias():
    env = Corridor(offset=31)
    env.density[A1, -2:] = .03
    env.density[A2, [2, 7]] = [.14, .06]
    a = imitation_observation(env, "derived")
    for mode, width in (("local", 31), ("augmented", 53)):
        baseline = imitation_observation(env, mode)
        assert baseline.shape == a.shape
        np.testing.assert_array_equal(baseline[:width], a[:width])
        assert not np.any(baseline[53:])
    env.density[A2, [2, 7]] = [.06, .14]
    np.testing.assert_array_equal(a, imitation_observation(env, "derived"))
