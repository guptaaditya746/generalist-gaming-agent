"""Find the dots in each picture and follow them backwards in time."""
import numpy as np
from scipy import ndimage


def find_dots(picture, level=0.4):
    """Centres (x, y) of all bright spots."""
    labels, count = ndimage.label(picture > level)
    y, x = np.nonzero(labels)
    spot, light = labels[y, x] - 1, picture[y, x]
    total = np.bincount(spot, light, count)
    return np.column_stack([np.bincount(spot, light * x, count), np.bincount(spot, light * y, count)]) / total[:, None]


def follow_back(dots, max_jump):
    """Start at the newest picture and link each dot to the nearest dot in the picture before.

    We start at the end because the agent needs to know where the player is NOW.
    A dot without a neighbour within max_jump pixels is lost and removed.
    Returns positions in normal time order, shape (pictures, tracks, 2).
    """
    now = dots[-1]
    tracks = [now]
    alive = np.ones(len(now), bool)
    for before in reversed(dots[:-1]):
        if not len(before) or not len(now):
            return np.empty((len(dots), 0, 2))
        distance = np.linalg.norm(now[:, None] - before[None], axis=2)
        alive &= distance.min(axis=1) <= max_jump
        now = before[distance.argmin(axis=1)]
        tracks.append(now)
    return np.array(tracks[::-1])[:, alive]
