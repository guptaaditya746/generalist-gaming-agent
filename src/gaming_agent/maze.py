"""A small MADE-UP maze to test the stall detector. We know the truth: did the player move or not?"""
import numpy as np

ROWS, COLUMNS, CELL = 9, 16, 4
MOVES = {"up": (-1, 0), "left": (0, -1), "down": (1, 0), "right": (0, 1)}


def make_maze(rng, walls=0.2):
    maze = rng.random((ROWS, COLUMNS)) < walls
    maze[[0, -1]] = maze[:, [0, -1]] = True
    maze[4, 8] = False                       # the player starts here
    return maze


def draw(maze, place, torches, rng):
    """Walls are grey, the player is white, and the torches on the walls flicker all the time."""
    picture = maze * 0.4
    picture[torches[:, 0], torches[:, 1]] = rng.uniform(0.3, 1.0, len(torches))
    picture[place] = 1.0
    return np.kron(picture, np.ones((CELL, CELL)))


def walk(seed, steps=120, torches=6):
    """Press each direction six times in a row, again and again. Yields (picture, key, moved)."""
    rng = np.random.default_rng(seed)
    maze, place = make_maze(rng), (4, 8)
    walls = np.argwhere(maze)
    lights = walls[rng.choice(len(walls), torches, replace=False)]
    yield draw(maze, place, lights, rng), None, None
    for step in range(steps):
        key = list(MOVES)[(step // 6) % 4]
        goal = (place[0] + MOVES[key][0], place[1] + MOVES[key][1])
        moved = not maze[goal]
        if moved:
            place = goal
        yield draw(maze, place, lights, rng), key, moved
