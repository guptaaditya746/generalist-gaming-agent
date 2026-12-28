"""Find the player in a MADE-UP game by its reaction to key presses. CPU only.

Usage:
  python scripts/demo.py                    # one example, then many random worlds; writes to demo_output/
  python scripts/demo.py --example --seed 7            # only one example, another world
  python scripts/demo.py --example --world copycat     # a world that fools the method

The numbers say nothing about a real game.
"""
import argparse
import json
import os
import pathlib
import sys
import time
from multiprocessing import Pool

for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_key, "1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402

from gaming_agent import maze  # noqa: E402
from gaming_agent.fingerprint import after_first_press, all_patterns, center, expected_speed, find_player, fit_all, speeds  # noqa: E402
from gaming_agent.stall import StallDetector  # noqa: E402
from gaming_agent.stats import wilson  # noqa: E402
from gaming_agent.tracking import find_dots, follow_back  # noqa: E402
from gaming_agent.world import Rules, draw, play  # noqa: E402

WORLDS = {"normal": Rules(), "camera follows": Rules(camera="follows"), "crowded": Rules(others=24),
          "copycat": Rules(copycat=True), "weak keys": Rules(push=0.15), "late reaction": Rules(delay=12),
          "no player": Rules(player=False)}
HIT = 5            # pixels: a guess this close to the player counts as found
MAX_JUMP = 8       # pixels between two pictures
THRESHOLDS = (0.001, 0.003, 0.005, 0.007, 0.009, 0.011, 0.013, 0.016, 0.02, 0.03, 0.05)


def one_world(rules, seed, presses=8):
    """Press a random balanced pattern in one world. Which methods point at the player?"""
    rng = np.random.default_rng([seed, 2])
    patterns = all_patterns(presses)
    pressed = rng.integers(len(patterns))
    keys = patterns[pressed]
    path = play(keys, rules, seed)
    dots = [find_dots(picture) for picture in draw(path, seed)]
    tracks, every_4th = follow_back(dots, MAX_JUMP), follow_back(dots[::4], 2.5 * MAX_JUMP)
    answer = find_player(tracks, keys)
    wrong_row = (pressed + rng.integers(1, len(patterns))) % len(patterns)     # a pattern we did not press
    shuffled = int(fit_all(tracks, presses)[wrong_row].argmax()) if tracks.shape[1] else -1

    def found(some_tracks, track):
        return bool(track >= 0 and np.linalg.norm(some_tracks[-1, track] - path[-1, 0]) < HIT)

    right = found(tracks, answer.track)
    row = {"our keys": right, "shuffled keys": found(tracks, shuffled),
           "first press only": found(tracks, after_first_press(tracks, keys)),
           "every 4th picture": found(every_4th, find_player(every_4th, keys, every=4).track),
           "player tracked all the time": bool((np.linalg.norm(tracks - path[:, :1], axis=2) < HIT).all(axis=0).any()),
           "sure": bool(answer.sure()), "sure and right": bool(answer.sure() and right)}
    return row, (path, tracks, keys, answer)


def _task(job):
    return one_world(*job)[0]


def share(values):
    hits, total = int(sum(values)), len(values)
    low, high = wilson(hits, total)
    return {"hits": hits, "of": total, "share": round(hits / total, 3), "low": round(low, 3), "high": round(high, 3)}


def study(worlds):
    """Every kind of world, and different numbers of key presses in the normal world."""
    kinds = [(name, rules, 8) for name, rules in WORLDS.items()] + [(n, WORLDS["normal"], n) for n in (4, 6, 10)]
    jobs = [(rules, seed, presses) for _, rules, presses in kinds for seed in range(worlds)]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        rows = pool.map(_task, jobs, chunksize=10)
    table = {}
    for i, (name, _, _) in enumerate(kinds):
        part = rows[i * worlds:(i + 1) * worlds]
        table[name] = {key: share([row[key] for row in part]) for key in part[0]}
    presses = {str(n): table[n] for n in (4, 6)} | {"8": table["normal"], "10": table[10]}
    return {name: table[name] for name in WORLDS}, presses


def stall_study(mazes=20):
    """Press keys in made-up mazes. How often does the detector notice that a key did nothing?"""
    out = {}
    for threshold in THRESHOLDS:
        seen = {True: [], False: []}
        for seed in range(mazes):
            detector = StallDetector(threshold)
            for picture, key, moved in maze.walk(seed):
                alarm = detector.see(picture, key) == "no effect"
                if key:
                    seen[moved].append(alarm)
        out[str(threshold)] = {"blocked steps noticed": share(seen[False]), "false alarms while moving": share(seen[True])}
    return out


def draw_example(result, name, seed, path_out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from figure_style import BLUE, GREY, ORANGE, finish

    path, tracks, keys, answer = result
    figure, (left, middle, right) = plt.subplots(1, 3, figsize=(15.5, 4.8), gridspec_kw={"width_ratios": [1.25, 1.35, 0.9]})
    chosen = answer.track
    for k in range(tracks.shape[1]):
        colour = ORANGE if k == chosen else GREY
        left.plot(*tracks[:, k].T, color=colour, lw=2 if k == chosen else 1.2)
        left.scatter(*tracks[-1, k], color=colour, s=45, zorder=3)
        left.annotate(str(k + 1), tracks[-1, k], xytext=(6, 5), textcoords="offset points", fontsize=10)
    has_player = WORLDS[name].player
    if has_player:
        left.scatter(*path[-1, 0], s=230, facecolors="none", edgecolors="black", lw=1.6, zorder=4)
    left.set(title="1. Which dot is me?" + (" (black ring = the truth)" if has_player else " (nobody!)"),
             xlabel="screen x (pixels)", ylabel="screen y (pixels)", xlim=(0, 240), ylim=(160, 0))
    seconds = (np.arange(len(tracks) - 1) + 1) / 20
    for i, key in enumerate(keys):
        middle.axvspan(i / 5, (i + 1) / 5, color=BLUE if key > 0 else "white", alpha=0.13, lw=0)
        middle.text(i / 5 + 0.1, 0.96, "right" if key > 0 else "left", ha="center", va="top", fontsize=9,
                    transform=middle.get_xaxis_transform())
    speed = center(speeds(tracks))
    for k in range(len(speed)):
        if k != chosen:
            middle.plot(seconds, speed[k], color=GREY, lw=0.8, alpha=0.5)
    if has_player and tracks.shape[1] and np.linalg.norm(tracks[-1, chosen] - path[-1, 0]) >= HIT:
        true = np.linalg.norm(tracks[-1] - path[-1, 0], axis=1).argmin()
        middle.plot(seconds, speed[true], color="black", lw=1.4, label=f"dot {true + 1}, the real player")
    wanted = center(expected_speed(keys, 2, 0.85))
    middle.plot(seconds, wanted * np.abs(speed[chosen]).max() / np.abs(wanted).max(), color="black", ls="--", lw=1.6,
                label="expected, if it obeys")
    middle.plot(seconds, speed[chosen], color=ORANGE, lw=2.2, label=f"dot {chosen + 1}")
    low, high = middle.get_ylim()
    middle.set_ylim(low - 0.18 * (high - low), high + 0.15 * (high - low))
    middle.legend(fontsize=9, frameon=False, loc="lower left", ncol=3)
    middle.set(title="2. Who moves in time with my keys?", xlabel="seconds", ylabel="sideways speed (pixels per frame)")
    names = [f"dot {k + 1}" for k in range(len(answer.scores))]
    bars = right.barh(names, answer.scores, color=[ORANGE if k == chosen else GREY for k in range(len(names))])
    right.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    right.invert_yaxis()
    right.set_xlim(-0.8, 1.2)
    right.set_xticks([-0.5, 0, 0.5, 1])
    right.set(title=f"3. Match: dot {chosen + 1}, {'sure' if answer.sure() else 'not sure'}", xlabel="correlation (1 = perfect)")
    finish(figure, path_out, f"MADE-UP game, world '{name}', seed {seed}. Share of all 70 patterns that fit as well: "
                             f"{answer.p_value:.3f}. Not a real game.")
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--world", choices=list(WORLDS), default="normal", help="rules of the example world")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--example", action="store_true", help="only the example, no study")
    parser.add_argument("--worlds", type=int, default=200, help="random worlds of each kind")
    parser.add_argument("--out", default="demo_output")
    args = parser.parse_args()
    start = time.time()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    print("MADE-UP GAME. Nothing here is a result on a real game.\n")
    row, details = one_world(WORLDS[args.world], args.seed)
    answer, keys = details[3], details[2]
    if answer.track < 0:
        print("Every dot was lost while tracking. No answer.")
        return
    print("Keys:    " + " ".join("right" if k > 0 else "left" for k in keys))
    print(f"Answer:  dot {answer.track + 1} of {len(answer.scores)}, match {answer.scores.max():.2f}, "
          f"p = {answer.p_value:.3f}: {'sure' if answer.sure() else 'not sure'}")
    truth = ("right" if row["our keys"] else "wrong") if WORLDS[args.world].player else "nobody obeys the keys here"
    print(f"Truth:   {truth}")
    draw_example(details, args.world, args.seed, out / "example.png")
    if args.example:
        print(f"\nWrote {out / 'example.png'}")
        return

    print(f"\nNow {args.worlds} random worlds of each kind. Player found (share of worlds):\n")
    table, presses = study(args.worlds)
    columns = ("our keys", "shuffled keys", "first press only", "sure", "sure and right")
    print(f"{'world':<16}" + "".join(f"{c:>18}" for c in columns))
    for name, line in table.items():
        shown = ["-" if name == "no player" and c != "sure" else f"{100 * line[c]['hits'] / line[c]['of']:.0f}%" for c in columns]
        print(f"{name:<16}" + "".join(f"{value:>18}" for value in shown))
    example = {"seed": args.seed, "world": args.world, "keys": keys.tolist(), "track": answer.track + 1,
               "scores": np.round(answer.scores, 2).tolist(), "p_value": round(answer.p_value, 3), "right": row["our keys"]}
    result = {"warning": "made-up game; says nothing about a real game", "worlds_per_kind": args.worlds, "example": example,
              "worlds": table, "presses": presses, "stall": stall_study()}
    (out / "demo.json").write_text(json.dumps(result, indent=1) + "\n")
    print(f"\n{time.time() - start:.0f} s. Wrote {out / 'demo.json'} and {out / 'example.png'}")


if __name__ == "__main__":
    main()
