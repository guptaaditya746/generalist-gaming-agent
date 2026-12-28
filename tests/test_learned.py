import numpy as np
import pytest

torch = pytest.importorskip("torch")

from gaming_agent.fingerprint import FRAMES_PER_KEY, all_patterns, speeds  # noqa: E402
from gaming_agent.learned import FRAMES, MOST_DOTS, Pointer, features, imperfect_tracking, random_worlds, simulate  # noqa: E402
from gaming_agent.world import HEIGHT, WIDTH, Rules, play, signal  # noqa: E402


@pytest.mark.parametrize("seed", range(5))
def test_gpu_physics_equal_the_original_game(seed):
    keys, rules = all_patterns(8)[17], Rules(copycat=True, coast=0.95)
    rng, dots = np.random.default_rng(seed), rules.others + 1     # the same random numbers in the same order as play()
    steer = np.zeros((FRAMES, dots))
    for dot in range(dots):
        t = 0
        while t < FRAMES:
            length = rng.integers(4, 9)
            steer[t:t + length, dot] = rng.uniform(-1, 1)
            t += length
    steer *= rules.wander
    steer[:, 0], steer[:, 1] = signal(keys, rules.delay) * rules.push, signal(keys, rules.delay + 2) * rules.push
    place = rng.uniform([30, 15], [WIDTH - 30, HEIGHT - 15], (dots, 2))
    drift = rng.uniform(-0.6, 0.6, (dots, 2))
    ours = simulate(*(torch.tensor(a)[None] for a in (place, drift, steer)), rules.coast)[0].numpy()
    np.testing.assert_allclose(ours, play(keys, rules, seed), atol=1e-9)


def test_player_obeys_after_the_delay_and_features_match_the_rule():
    generator = torch.Generator().manual_seed(0)
    path, exists, keys, target = random_worlds(300, 6, "cpu", generator)
    assert path.shape == (300, FRAMES + 1, MOST_DOTS, 2) and set(target.tolist()) == {0, MOST_DOTS}
    x = features(path, exists, keys)
    for i in range(20):
        here = path[i][:, exists[i]].numpy()
        np.testing.assert_allclose(x[i, exists[i], 0:2 * FRAMES:2].numpy() * 3, speeds(here), atol=1e-3)
    assert (x[..., 2 * FRAMES:][0, 0] == keys[0].repeat_interleave(FRAMES_PER_KEY)).all()


def test_swapped_tracks_keep_their_last_position():
    generator = torch.Generator().manual_seed(1)
    path = random_worlds(50, 6, "cpu", generator)[0]
    noisy = imperfect_tracking(path, generator)
    assert (noisy[:, -1] - path[:, -1]).abs().max() < 1.2 and (noisy[:, 0] - path[:, 0]).abs().max() > 5


def test_order_of_dots_does_not_matter_and_missing_dots_are_never_chosen():
    generator = torch.Generator().manual_seed(2)
    path, exists, keys, _ = random_worlds(8, 6, "cpu", generator)
    net, order = Pointer(32, 1).eval(), torch.randperm(MOST_DOTS)
    with torch.no_grad():
        a = net(features(path, exists, keys), exists)
        b = net(features(path[:, :, order], exists[:, order], keys), exists[:, order])
    torch.testing.assert_close(a[:, order], b[:, :-1], atol=1e-4, rtol=1e-4)
    assert (a[:, :-1][~exists] == -torch.inf).all()
