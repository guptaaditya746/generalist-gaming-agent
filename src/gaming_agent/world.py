"""A small MADE-UP 2D game: identical white dots, one of them obeys the keys. No real game is copied here."""
from dataclasses import dataclass

import numpy as np

from gaming_agent.fingerprint import FRAMES_PER_KEY

HEIGHT, WIDTH = 160, 240     # screen size in pixels
DOT = 2.0                    # size of a dot (standard deviation of its brightness, in pixels)


@dataclass(frozen=True)
class Rules:
    """How this world behaves. The agent does not know these values."""
    others: int = 8          # dots that ignore the keys
    push: float = 0.5        # speed gained per frame while a key works
    coast: float = 0.85      # share of the speed that is left after one frame
    delay: int = 2           # frames between the key press and the first reaction
    wander: float = 0.5      # how strongly the other dots steer on their own
    camera: str = "still"    # "still" or "follows" (the player stays in the middle of the screen)
    copycat: bool = False    # one dot repeats the player's moves 2 frames later
    player: bool = True      # False: no dot obeys the keys


def signal(keys, delay):
    """The key (-1 left, +1 right) that acts in each frame."""
    frames = np.repeat(np.asarray(keys, float), FRAMES_PER_KEY)
    return np.concatenate([np.zeros(delay), frames])[:len(frames)]


def play(keys, rules, seed):
    """Positions of all dots, shape (frames + 1, dots, 2). Dot 0 is the player."""
    rng = np.random.default_rng(seed)
    frames, dots = len(keys) * FRAMES_PER_KEY, rules.others + 1
    # every other dot has its own rhythm: it changes direction every 4 to 8 frames
    steer = np.zeros((frames, dots))
    for dot in range(dots):
        t = 0
        while t < frames:
            length = rng.integers(4, 9)
            steer[t:t + length, dot] = rng.uniform(-1, 1)
            t += length
    push = steer * rules.wander
    if rules.player:
        push[:, 0] = signal(keys, rules.delay) * rules.push
    if rules.copycat:
        push[:, 1] = signal(keys, rules.delay + 2) * rules.push

    place = rng.uniform([30, 15], [WIDTH - 30, HEIGHT - 15], (dots, 2))
    drift = rng.uniform(-0.6, 0.6, (dots, 2))
    speed = np.zeros(dots)
    path = [place.copy()]
    for t in range(frames):
        speed = rules.coast * speed + push[t]
        place = place + drift
        place[:, 0] += speed
        for axis, size in ((0, WIDTH), (1, HEIGHT)):      # bounce off the edge of the screen
            out = (place[:, axis] < 5) | (place[:, axis] > size - 5)
            drift[out, axis] *= -1
            if axis == 0:
                speed[out] *= -1
            place[:, axis] = np.clip(place[:, axis], 5, size - 5)
        path.append(place.copy())
    path = np.array(path)
    if rules.camera == "follows":
        path = path - path[:, :1] + np.array([WIDTH / 2, HEIGHT / 2])
    return path


def draw(path, seed):
    """Turn positions into grey pictures, shape (frames, HEIGHT, WIDTH), with a little pixel noise."""
    path = path.astype(np.float32)
    across = np.exp(-(np.arange(WIDTH, dtype=np.float32) - path[..., :1]) ** 2 / (2 * DOT ** 2))
    down = np.exp(-(np.arange(HEIGHT, dtype=np.float32) - path[..., 1:]) ** 2 / (2 * DOT ** 2))
    pictures = np.clip(down.transpose(0, 2, 1) @ across, 0, 1)
    return pictures + 0.05 * np.random.default_rng([seed, 1]).standard_normal(pictures.shape, np.float32)
