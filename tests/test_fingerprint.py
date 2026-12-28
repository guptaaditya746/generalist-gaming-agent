"""Small cases with known answers."""
import numpy as np

from gaming_agent.fingerprint import all_patterns, expected_speed, find_player, fit_all
from gaming_agent.tracking import find_dots, follow_back
from gaming_agent.world import Rules, draw, play

KEYS = np.array([1, -1, -1, 1, -1, 1, 1, -1])


def tracks_with_player(keys, others=6, delay=2, coast=0.85, camera=0.0, seed=0):
    """Track 0 obeys the keys perfectly. The others fly in a straight line."""
    rng = np.random.default_rng(seed)
    steps = len(keys) * 4
    x = np.zeros((steps + 1, others + 1))
    x[1:, 0] = np.cumsum(expected_speed(keys, delay, coast))
    x[:, 1:] = rng.uniform(-1, 1, others) * np.arange(steps + 1)[:, None]
    x += camera * np.sin(np.arange(steps + 1))[:, None]
    return np.stack([x, np.zeros_like(x)], axis=2)


def test_expected_speed_by_hand():
    speed = expected_speed([1, -1], delay=1, coast=0.5)
    assert speed.tolist() == [0, 1, 1.5, 1.75, 1.875, -0.0625, -1.03125, -1.515625]


def test_patterns_are_balanced_and_complete():
    patterns = all_patterns(8)
    assert patterns.shape == (70, 8) and (patterns.sum(axis=1) == 0).all()
    assert len({tuple(p) for p in patterns}) == 70


def test_an_obeying_dot_matches_perfectly_and_the_agent_is_sure():
    answer = find_player(tracks_with_player(KEYS), KEYS)
    assert answer.track == 0 and answer.scores[0] > 0.99
    assert answer.p_value == 1 / 70 and answer.sure()


def test_camera_movement_is_removed():
    still = find_player(tracks_with_player(KEYS), KEYS).scores
    moving = find_player(tracks_with_player(KEYS, camera=30), KEYS).scores
    assert np.allclose(still, moving)


def test_works_with_every_4th_picture():
    assert find_player(tracks_with_player(KEYS)[::4], KEYS, every=4).scores[0] > 0.99


def test_opposite_movement_is_not_a_match():
    tracks = tracks_with_player(-KEYS)
    row = (all_patterns(8) == KEYS).all(axis=1).argmax()
    assert fit_all(tracks, 8)[row][0] < 0.5


def test_four_presses_are_never_enough_to_be_sure():
    keys = np.array([1, -1, -1, 1])
    answer = find_player(tracks_with_player(keys), keys)
    assert answer.track == 0 and answer.p_value >= 1 / 6 and not answer.sure()


def test_no_tracks_means_no_answer():
    answer = find_player(np.empty((33, 0, 2)), KEYS)
    assert answer.track == -1 and not answer.sure()


def test_dots_are_found_where_they_were_drawn():
    path = np.array([[[50.0, 40.0], [120.5, 100.25]]])
    dots = find_dots(draw(path, 0)[0])
    assert np.allclose(dots[np.argsort(dots[:, 0])], path[0], atol=0.5)


def test_tracks_run_forward_in_time_and_lost_dots_are_dropped():
    pictures = [np.array([[10.0, 10.0]]), np.array([[12.0, 10.0]]), np.array([[14.0, 10.0], [90.0, 90.0]])]
    tracks = follow_back(pictures, max_jump=5)
    assert tracks.shape == (3, 1, 2) and tracks[:, 0, 0].tolist() == [10, 12, 14]
    assert follow_back([np.empty((0, 2)), pictures[0]], 5).shape == (2, 0, 2)


def test_the_world_hides_nothing_strange():
    path = play(KEYS, Rules(), seed=3)
    assert path.shape == (33, 9, 2) and (path >= 5).all() and (path[..., 0] <= 235).all()
    middle = play(KEYS, Rules(camera="follows"), seed=3)[:, 0]
    assert (middle == [120, 80]).all()
    a, b = play(KEYS, Rules(player=False), seed=3), play(-KEYS, Rules(player=False), seed=3)
    assert (a == b).all()   # without a player the keys change nothing
