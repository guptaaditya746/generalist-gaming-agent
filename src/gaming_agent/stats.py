"""Three small formulas for honest reporting."""
from math import comb, sqrt


def wilson(hits, total, z=1.96):
    """95% interval for a share, for example 11 of 16. Works for small numbers and for 0 hits."""
    share = hits / total
    middle = share + z * z / (2 * total)
    spread = z * sqrt(share * (1 - share) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return max(0.0, (middle - spread) / scale), min(1.0, (middle + spread) / scale)


def sign_test(only_a, only_b):
    """Two methods saw the same windows. How likely is a split this uneven if both are equally good? Two-sided."""
    n, few = only_a + only_b, min(only_a, only_b)
    return min(1.0, 2 * sum(comb(n, k) for k in range(few + 1)) / 2 ** n) if n else 1.0


def all_in_group_by_chance(alarms, group, total):
    """Alarms placed at random: how likely do all of them fall into this group?"""
    return comb(group, alarms) / comb(total, alarms)
