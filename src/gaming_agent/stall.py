"""Notice when a key does nothing: remember which view followed which key."""
from collections import Counter, defaultdict

import numpy as np


class StallDetector:
    """A map of views. Two pictures count as the same view if they differ by less than `threshold` on average."""

    def __init__(self, threshold, repeats=2):
        self.threshold = threshold
        self.repeats = repeats               # how often a key must fail before we say so
        self.views = []
        self.here = None                     # number of the view we are in
        self.outcomes = defaultdict(Counter)  # (view, key) -> how often each next view followed

    def _name(self, picture):
        """Number of the most similar known view; a new number if none is similar enough."""
        if self.views:
            difference = np.abs(np.array(self.views) - picture).mean(axis=(1, 2))
            if difference.min() <= self.threshold:
                return int(difference.argmin())
        self.views.append(picture)
        return len(self.views) - 1

    def see(self, picture, key=None):
        """Give the new picture and the key pressed just before it. Returns 'no effect', 'round trip' or None."""
        before, self.here = self.here, self._name(picture)
        if before is None or key is None:
            return None
        self.outcomes[before, key][self.here] += 1
        if self.outcomes[before, key][self.here] < self.repeats:
            return None
        if self.here == before:
            return "no effect"
        went_back = any(self.here == start and before in ends for (start, _), ends in self.outcomes.items())
        return "round trip" if went_back else None
