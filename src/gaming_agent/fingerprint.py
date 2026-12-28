"""The movement fingerprint: the player is the object that moves in time with our keys.

1. Press a balanced pattern, for example  right left left right left right right left.
2. Predict how an object would move if it obeyed: it reacts after a delay and then coasts.
3. Give every object a score: the correlation of its real speed with the predicted speed.
4. Compare with patterns we did NOT press. If those fit as well, say "I don't know".
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

import numpy as np

DELAYS = range(0, 7)            # frames; the agent tries all of them
COASTS = (0.7, 0.85, 0.95)      # share of speed kept per frame; the agent tries all of them
MIN_MOTION = 0.3                # pixels per frame; smaller movement counts as noise
FRAMES_PER_KEY = 4


def all_patterns(presses):
    """Every order of equally many left (-1) and right (+1) presses. 8 presses give 70 patterns."""
    rows = []
    for right in combinations(range(presses), presses // 2):
        row = -np.ones(presses, int)
        row[list(right)] = 1
        rows.append(row)
    return np.array(rows)


def expected_speed(keys, delay, coast):
    """Speed in every frame of an object that obeys the keys after `delay` frames and then coasts."""
    pressed = np.repeat(np.asarray(keys, float), FRAMES_PER_KEY)
    pressed = np.concatenate([np.zeros(delay), pressed])[:len(pressed)]
    speed, out = 0.0, []
    for key in pressed:
        speed = coast * speed + key
        out.append(speed)
    return np.array(out)


def center(speed):
    """Remove the average over time: a steady drift tells us nothing about the keys."""
    return speed - speed.mean(axis=-1, keepdims=True)


@lru_cache
def expected_for_all_patterns(presses, every, delays=DELAYS):
    """Expected speeds, shape (patterns, delays x coasts, steps). `every` = frames between two pictures we use."""
    table = np.array([[expected_speed(keys, d, c) for d in delays for c in COASTS] for keys in all_patterns(presses)])
    table = center(table.reshape(*table.shape[:2], -1, every).mean(axis=-1))
    return table / np.linalg.norm(table, axis=-1, keepdims=True)


def speeds(tracks):
    """Sideways speed, shape (tracks, steps). The median over all tracks is the camera, so we subtract it."""
    speed = np.diff(tracks[..., 0], axis=0)
    return (speed - np.median(speed, axis=1, keepdims=True)).T


def fit_all(tracks, presses, every=1, delays=DELAYS):
    """Correlation of every pattern (rows) with every track (columns), at the best delay and coasting. 1 = perfect."""
    speed = center(speeds(tracks) / every)
    size = np.maximum(np.linalg.norm(speed, axis=1), MIN_MOTION * np.sqrt(speed.shape[1]))
    return (expected_for_all_patterns(presses, every, delays) @ (speed / size[:, None]).T).max(axis=1)


@dataclass
class Answer:
    track: int           # number of the chosen track, -1 if nothing could be tracked
    p_value: float       # share of all patterns that fit some object at least as well as ours
    scores: np.ndarray   # correlation of each track with our keys

    def sure(self, limit=0.05):
        return self.track >= 0 and self.p_value <= limit


def find_player(tracks, keys, every=1, delays=DELAYS):
    """Choose the track that fits our keys best, and compare with every other pattern."""
    if tracks.shape[1] == 0:
        return Answer(-1, 1.0, np.array([]))
    fit = fit_all(tracks, len(keys), every, delays)
    ours = fit[(all_patterns(len(keys)) == keys).all(axis=1).argmax()]
    p_value = float(np.mean(fit.max(axis=1) >= ours.max() - 1e-9))
    return Answer(int(ours.argmax()), p_value, ours)


def after_first_press(tracks, keys):
    """The simple rival: the track whose speed changes most in the direction of the first key press."""
    if tracks.shape[1] == 0:
        return -1
    speed = speeds(tracks)
    return int(((speed[:, FRAMES_PER_KEY - 1] - speed[:, 0]) * keys[0]).argmax())
