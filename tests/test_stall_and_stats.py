import numpy as np
import pytest

from gaming_agent import maze
from gaming_agent.stall import StallDetector
from gaming_agent.stats import all_in_group_by_chance, sign_test, wilson

A, B = np.zeros((4, 4)), np.ones((4, 4))


def test_a_key_must_fail_twice():
    detector = StallDetector(threshold=0.1)
    assert [detector.see(A), detector.see(A, "left"), detector.see(A, "left")] == [None, None, "no effect"]
    assert detector.see(A, "up") is None          # another key is a new try


def test_going_there_and_back_is_a_round_trip():
    detector = StallDetector(threshold=0.1)
    detector.see(A)
    answers = [detector.see(B, "right"), detector.see(A, "left"), detector.see(B, "right"), detector.see(A, "left")]
    assert answers == [None, None, "round trip", "round trip"]


def test_threshold_decides_what_counts_as_the_same_view():
    strict, loose = StallDetector(0.001), StallDetector(0.5)
    for detector in (strict, loose):
        detector.see(A)
        detector.see(A + 0.01, "up")
    assert strict.see(A + 0.02, "up") is None
    assert loose.see(A + 0.02, "up") == "no effect"


def test_the_maze_tells_the_truth():
    before = None
    for picture, key, moved in maze.walk(seed=0, torches=0):
        if key:
            assert moved == (not np.array_equal(picture, before))
        before = picture


def test_formulas_against_known_values():
    assert wilson(11, 16) == pytest.approx((0.444, 0.858), abs=0.001)
    assert wilson(0, 10)[0] == 0
    assert sign_test(9, 0) == pytest.approx(2 / 2 ** 9)
    assert sign_test(5, 5) == 1 and sign_test(0, 0) == 1
    assert all_in_group_by_chance(1, 3, 4) == 0.75
