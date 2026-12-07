"""Clock-aligned partial release and causal service features for the fixed-J2 corridor."""
import numpy as np

from .core import Phase
from .network import A1, A2
from .network_learning import observation
from .network_theory import fixed_green_windows

FIXED_GREEN = 24
RELEASE_PROBES = (1, 4, 8, 12)
FEATURE_NAMES = (
    "window_starts_in", "window_closes_in", "next_window_opens_in",
    "first_overlap_slack", "existing_head_queue", "existing_by_close",
    *(f"{quantity}_{duration}s" for duration in RELEASE_PROBES for quantity in
      ("can_release", "first_window_overlap", "next_window_overlap")),
)


def fixed_offset(signal):
    """Recover the current fixed-time cycle position from the phase and clock."""
    cfg = signal.config
    clearance = cfg.yellow + cfg.all_red
    half = FIXED_GREEN + clearance
    starts = (0, FIXED_GREEN, FIXED_GREEN + cfg.yellow,
              half, half + FIXED_GREEN, half + FIXED_GREEN + cfg.yellow)
    return (starts[int(signal.phase)] + signal.elapsed) % (2 * half)


def ballistic(density, cfg, horizon, *, projected=False):
    """Mass per step from today's cells under free-flow translation (vf dt = dx).

    For features outside this model's domain, project above-critical cells to
    critical density before translating. No future CTM flux is used.
    """
    if not np.isclose(cfg.free_speed * cfg.dt, cfg.dx) or horizon < cfg.n_cells:
        raise ValueError("expected one cell per step and a full arrival sequence")
    sequence = np.zeros(horizon)
    cells = np.minimum(density, cfg.critical_density) if projected else density
    sequence[:cfg.n_cells] = cells[::-1] * cfg.dx
    return sequence


def partial_plans(age, side_mass, horizon, gmin, gmax, clearance, mu):
    """Test each legal first A duration, then complete B and use max greens.

    The no-switch-within-horizon plan is included when legal. A first
    duration of zero means immediate switch. No optimization of later greens.
    """
    if not gmin <= age < gmax or side_mass > mu * gmax:
        raise ValueError("requires a legal initial A decision and feasible side service")
    side_duration = max(gmin, int(np.ceil(side_mass / mu - 1e-10)))
    plans = []
    for first in range(min(horizon, gmax-age) + 1):
        seq = [0] * first + [-1] * clearance + [1] * side_duration + [-1] * clearance
        movement = 0
        while len(seq) < horizon:
            seq.extend([movement] * gmax + [-1] * clearance)
            movement = 1 - movement
        plans.append(seq[:horizon])
    return np.asarray(plans, dtype=np.int8)


def service_features(env):
    """Causal fixed-window probes, not an optimizer's action, value or label.

    Each probe takes the next reachable J1 mainline green (current if A
    green, otherwise switch when legal), serves A for a prescribed duration
    within the legal bounds, and measures its marginal departures in each
    of the first two downstream green windows with service of existing A2
    mass. The instantaneous receiving fraction remains in the raw features.
    """
    cfg = env.cfg
    clearance = cfg.yellow + cfg.all_red
    signal = env.signals[0]
    phase, age = signal.phase, signal.elapsed
    earliest = {Phase.A_GREEN: 0, Phase.A_YELLOW: clearance - age + cfg.green_min + clearance,
                Phase.CLEAR_TO_B: cfg.all_red - age + cfg.green_min + clearance,
                Phase.B_GREEN: max(0, cfg.green_min - age) + clearance,
                Phase.B_YELLOW: clearance - age, Phase.CLEAR_TO_A: cfg.all_red - age}[phase]
    min_time = max(0, cfg.green_min - age) if phase == Phase.A_GREEN else cfg.green_min
    max_time = cfg.green_max - age if phase == Phase.A_GREEN else cfg.green_max
    offset = fixed_offset(env.signals[1])
    horizon = 4 * (FIXED_GREEN + clearance) + FIXED_GREEN
    windows = np.asarray(fixed_green_windows(offset, FIXED_GREEN, clearance, horizon), dtype=int)[:2]
    (opens, closes), (reopens, _) = windows
    horizon = int(windows[-1, -1])
    local = ballistic(env.density[A1], cfg, horizon, projected=True)
    existing = ballistic(env.density[A2], cfg, horizon, projected=True)
    mu = cfg.saturation_rate * cfg.dt
    travel = cfg.n_cells
    durations = np.clip(RELEASE_PROBES, min_time, max_time)
    found = min(np.flatnonzero(local > 1e-12), default=horizon)
    slack = closes - travel - max(earliest, found)
    scale = FIXED_GREEN * mu
    result = [opens/FIXED_GREEN, closes/FIXED_GREEN, reopens/FIXED_GREEN,
              np.clip(slack/FIXED_GREEN, -2., 2.), existing[0]/mu, existing[:closes].sum()/scale]
    stock = np.zeros(len(durations))
    transfers = np.zeros((len(durations), horizon))
    # Stop once all probed release intervals close.
    for tick in range(min(horizon, earliest + max(durations))):
        stock += local[tick]
        release = np.minimum(stock, mu) * (tick >= earliest) * (tick < earliest + durations)
        stock -= release
        transfers[:, tick] = release
    flows = np.zeros((len(durations) + 1, horizon))
    flows[:, :] = existing
    flows[:-1, travel:] += transfers[:, :-travel]
    stock = np.zeros(len(flows))
    departed = np.zeros((len(durations), 2))
    for tick in range(horizon):
        stock += flows[:, tick]
        for window, (lo, hi) in enumerate(windows):
            if lo <= tick < hi:
                service = np.minimum(stock, mu)
                stock -= service
                departed[:, window] += service[:-1] - service[-1]
                break
    probes = np.column_stack((transfers.sum(axis=1), departed)) / scale
    return np.asarray([*result, *probes.ravel()], dtype=np.float32)


def imitation_observation(env, mode):
    """Match network width across local, raw-augmented and derived variants."""
    if mode not in ("local", "augmented", "derived"):
        raise ValueError("unknown imitation observation")
    raw = observation(env, mode="local" if mode == "local" else "both")
    derived = service_features(env) if mode == "derived" else np.zeros(len(FEATURE_NAMES), np.float32)
    return np.concatenate((raw, derived))
