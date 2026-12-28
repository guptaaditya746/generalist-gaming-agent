"""Draw the charts of README.md and NOTES.md from the saved numbers in results/."""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import demo  # noqa: E402
from figure_style import BLUE, GREEN, GREY, ORANGE, finish  # noqa: E402
from gaming_agent.stats import wilson  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIGURES = ROOT / "docs" / "figures"


def load(name):
    return json.loads((ROOT / "results" / name).read_text())


def points(axis, x, rows, colour, label, marker="o"):
    """Shares in percent with their 95% intervals. rows = (hits, total)."""
    share = np.array([100 * h / n for h, n in rows])
    ends = 100 * np.array([wilson(h, n) for h, n in rows])
    axis.errorbar(x, share, yerr=np.abs(ends.T - share), color=colour, fmt=marker, ms=8, lw=2, capsize=4, label=label)


def kaggle():
    runs = load("kaggle/fingerprint.json")["runs"]
    names = {"dense, our keys": "every picture,\nour keys", "dense, shuffled keys": "every picture,\nSHUFFLED keys",
             "sparse, our keys": "one picture per key,\nour keys", "sparse, first press only": "one picture per key,\nfirst press only",
             "sparse, shuffled keys": "one picture per key,\nSHUFFLED keys"}
    figure, axis = plt.subplots(figsize=(11, 4.9))
    for shift, run, colour, marker, label in ((-0.12, "E08b", ORANGE, "o", "first run"),
                                              (0.12, "repeat", BLUE, "s", "repeat with new key patterns")):
        rows = [(runs[run]["methods"][m]["hits"], runs[run]["labelled"]) for m in names]
        x = np.arange(5) + shift
        points(axis, x, rows, colour, f"{label} ({runs[run]['labelled']} windows)", marker)
        for a, (hits, total) in zip(x, rows):
            axis.annotate(f"{hits}/{total}", (a, 100 * hits / total), xytext=(-8 if shift < 0 else 8, 0),
                          textcoords="offset points", ha="right" if shift < 0 else "left", va="center", fontsize=9.5)
    axis.set_xticks(range(5), names.values())
    axis.set(xlim=(-0.5, 4.5), ylim=(0, 100), ylabel="player found (% of windows)",
             title="Real practice game: our key rhythm finds the ship more often than a shuffled one")
    axis.legend(frameon=False, loc="upper right")
    finish(figure, FIGURES / "kaggle_fingerprint.png", "Found = within 70 pixels of a colour-based label. One game, same start in both runs. "
                                                       "95% Wilson intervals, treating windows as independent.")


def worlds():
    saved = load("demo/demo.json")
    names = [n for n in saved["worlds"] if n != "no player"]
    figure, axis = plt.subplots(figsize=(11, 4.7))
    for shift, key, colour, marker in ((-0.2, "our keys", ORANGE, "o"), (0, "first press only", BLUE, "s"),
                                       (0.2, "shuffled keys", GREY, "D")):
        points(axis, np.arange(len(names)) + shift, [(saved["worlds"][n][key]["hits"], saved["worlds"][n][key]["of"]) for n in names],
               colour, key, marker)
    axis.set_xticks(range(len(names)), names)
    axis.set(ylim=(0, 105), ylabel="player found (% of worlds)", title="Made-up game: where the fingerprint works and where it fails")
    axis.legend(frameon=False, loc="upper right")
    finish(figure, FIGURES / "worlds.png", f"MADE-UP game, {saved['worlds_per_kind']} random worlds of each kind, 8 key presses. 95% Wilson intervals.")


def presses():
    saved = load("demo/demo.json")
    rows = saved["presses"]
    x = [int(n) for n in rows]
    figure, axis = plt.subplots(figsize=(8, 4.5))
    for key, colour, marker, label in (("our keys", ORANGE, "o", "points at the player"),
                                       ("every 4th picture", GREEN, "^", "the same, with every 4th picture only"),
                                       ("sure and right", BLUE, "s", "right AND sure (p ≤ 0.05)")):
        points(axis, x, [(r[key]["hits"], r[key]["of"]) for r in rows.values()], colour, label, marker)
        axis.plot(x, [100 * r[key]["share"] for r in rows.values()], color=colour, lw=1.2)
    axis.set_xticks(x)
    axis.set(ylim=(0, 105), xlabel="number of key presses (0.2 seconds each)", ylabel="% of worlds",
             title="Being sure needs more key presses than being right")
    axis.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 0.08))
    finish(figure, FIGURES / "presses.png", f"MADE-UP game, normal world, {saved['worlds_per_kind']} random worlds per point. 95% Wilson intervals.")


def stall():
    rows = load("demo/demo.json")["stall"]
    x = [float(t) for t in rows]
    figure, axis = plt.subplots(figsize=(8, 4.5))
    for key, colour, marker in (("blocked steps noticed", ORANGE, "o"), ("false alarms while moving", BLUE, "s")):
        axis.plot(x, [100 * r[key]["share"] for r in rows.values()], color=colour, marker=marker, lw=2, label=key)
    axis.set_xscale("log")
    ticks = (0.001, 0.003, 0.01, 0.03)
    axis.set_xticks(ticks, [str(t) for t in ticks])
    axis.minorticks_off()
    axis.set(ylim=(0, 105), xlabel="how different may two pictures be and still count as the same view?", ylabel="% of steps",
             title="Stall detector: too strict sees nothing, too loose cries wolf")
    axis.legend(frameon=False, loc="upper left")
    finish(figure, FIGURES / "stall.png", "MADE-UP mazes with flickering torches, 20 mazes with 120 key presses each. Average picture difference, log scale.")


def learned():
    """Left: who finds the player, per kind of world. Right: what "sure" is worth, over all six kinds with a player."""
    saved = load("learned/learned.json")
    kinds = [k for k in saved["worlds"] if k != "no player"]
    figure, (left, right) = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw={"width_ratios": [1.8, 1]})
    place = {k: len(kinds) - i - (0 if k in saved["main_kinds"] else 0.8) for i, k in enumerate(kinds)}
    looks = (("rule, more delays", ORANGE, "o", "hand-written rule, more delays"), ("network", BLUE, "s", "learned network"),
             ("network, wrong keys", GREY, "D", "the network, told the wrong keys"))
    for kind, y in place.items():
        ends = [100 * saved["worlds"][kind][m]["found"]["share"] for m in ("rule, more delays", "network")]
        left.plot(ends, [y, y], color="#d5d5d5", lw=4, zorder=1)
    for name, colour, marker, label in looks:
        left.scatter([100 * saved["worlds"][k][name]["found"]["share"] for k in kinds], place.values(), s=70, color=colour, marker=marker,
                     label=label, zorder=3 if name == "network" else 2)
    line = place["very late reaction"] + 0.9
    left.axhline(line, color=GREY, lw=1, ls="--")
    left.text(101, line - 0.12, "below: rules the network never saw in training", ha="right", va="top", fontsize=8.5, color="#666666")
    left.set_yticks(list(place.values()), kinds)
    left.set(xlim=(0, 102), ylim=(-0.5, len(kinds) + 1.1), xlabel="player found (% of worlds)", title="The network wins, but breaks on two of three unseen rules")
    left.legend(frameon=False, loc="upper center", ncols=3, fontsize=9, handletextpad=0.2, columnspacing=1.2)
    names = ("rule", "rule, more delays", "network")
    total = saved["worlds_per_kind"] * len(saved["main_kinds"])
    for x, name in enumerate(names):
        rows = [saved["worlds"][k][name] for k in saved["main_kinds"]]
        sure, good = sum(r["sure"]["hits"] for r in rows), sum(r["sure and right"] for r in rows)
        right.bar(x, 100 * good / total, color=GREEN, width=0.6, label="sure and right" if x == 0 else None)
        right.bar(x, 100 * (sure - good) / total, bottom=100 * good / total, color="#c0392b", width=0.6, label="sure but wrong" if x == 0 else None)
        right.text(x, 100 * sure / total + 1.5, f"{100 * sure / total:.0f}% sure,\n{100 * good / sure:.0f}% right", ha="center", fontsize=9.5)
    right.set_xticks(range(3), ["rule", "rule,\nmore delays", "network"])
    right.set(ylim=(0, 100), ylabel="% of worlds", title="How often sure, and right when sure")
    right.legend(frameon=False, loc="upper left", fontsize=9)
    finish(figure, FIGURES / "learned.png", f"MADE-UP game, {saved['worlds_per_kind']} new worlds of each kind. Right: the six kinds above the dashed line together.")


def failure():
    """The example with seed 0: two dots touch, the tracker mixes them up, and the answer is wrong."""
    demo.draw_example(demo.one_world(demo.WORLDS["normal"], 0)[1], "normal", 0, FIGURES / "example_failure.png")


if __name__ == "__main__":
    FIGURES.mkdir(parents=True, exist_ok=True)
    for chart in (kaggle, worlds, presses, stall, learned, failure):
        chart()
