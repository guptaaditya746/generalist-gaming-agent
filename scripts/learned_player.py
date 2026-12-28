"""Can a network trained on made-up worlds find the player where the hand-written rule fails? Needs torch and a GPU.

  python scripts/learned_player.py --minutes 12          # trains six small networks, then tests on worlds never seen

THE RULE, WRITTEN BEFORE THE FIRST RUN
  Main question: is the network better than the rule after the rule got its cheap fix, a wider range of delays (0 to 14)?
  Test: 500 new worlds of each of the six kinds with a player from scripts/demo.py, through the same tracking.
  The network (three random starts, average of their probabilities) counts as better only if the pooled gain is at least
  2 percentage points and its 95% interval is above zero.
  Reported without a rule: the original rule; networks that saw only delays of 0 to 6, like the original rule; wrong keys
  (does the network use our keys at all?); three kinds of worlds outside the training range; how often "sure" is right.
  "Sure" is set so that 5% of separate worlds without a player raise a false alarm.

Everything here is a MADE-UP game. Nothing is a result on a real game.
"""
import argparse
import json
import math
import os
import pathlib
import sys
import time
from dataclasses import replace
from multiprocessing import get_context

for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_key] = "1"
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import numpy as np  # noqa: E402

from demo import HIT, MAX_JUMP, WORLDS, share  # noqa: E402
from gaming_agent.fingerprint import all_patterns, find_player  # noqa: E402
from gaming_agent.tracking import find_dots, follow_back  # noqa: E402
from gaming_agent.world import Rules, draw, play  # noqa: E402

WIDE = range(0, 15)
OUTSIDE = {"very late reaction": Rules(delay=18), "almost no coasting": Rules(coast=0.4), "reversed keys": Rules(push=-0.5)}
FIRST_TEST_SEED, FIRST_ALARM_SEED = 20_000, 50_000     # the demo uses 0 to 199, trial runs used 10,000 to 10,019


def tracked_world(job):
    """One world through drawing and tracking. Both hand-written rules answer here."""
    rules, seed = job
    rng = np.random.default_rng([seed, 2])
    patterns = all_patterns(8)
    pressed = rng.integers(len(patterns))
    path = play(patterns[pressed], rules, seed)
    tracks = follow_back([find_dots(picture) for picture in draw(path, seed)], MAX_JUMP)
    near = np.linalg.norm(tracks[-1] - path[-1, 0], axis=-1) < HIT if tracks.shape[1] else np.zeros(0, bool)
    out = {"tracks": tracks.astype(np.float32), "near": near, "keys": patterns[pressed],
           "wrong keys": patterns[(pressed + rng.integers(1, len(patterns))) % len(patterns)]}
    for name, delays in (("rule", range(0, 7)), ("rule, more delays", WIDE)):
        answer = find_player(tracks, patterns[pressed], delays=delays)
        out[name] = (bool(answer.track >= 0 and near[answer.track]), bool(answer.sure()))
    return out


def train(longest_delay, seed, seconds, device, batch):
    import torch

    from gaming_agent.learned import Pointer, features, imperfect_tracking, random_worlds
    torch.manual_seed(seed)
    generator = torch.Generator(device).manual_seed(1000 + 10 * longest_delay + seed)
    net = Pointer().to(device)
    optimiser = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=0.01)
    start, steps, curve = time.time(), 0, []
    while (used := (time.time() - start) / seconds) < 1:
        for group in optimiser.param_groups:
            group["lr"] = 1e-3 * min(1, (steps + 1) / 200) * (0.02 + 0.98 * 0.5 * (1 + math.cos(math.pi * used)))
        path, exists, keys, target = random_worlds(batch, longest_delay, device, generator)
        x = features(imperfect_tracking(path, generator), exists, keys)
        with torch.autocast(device, torch.bfloat16, enabled=device == "cuda"):
            scores = net(x, exists)
        loss = nn_loss(scores, target)
        optimiser.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        optimiser.step()
        steps += 1
        if steps % 200 == 0:
            curve.append([steps * batch, round(float(loss.detach()), 4)])
    print(f"delays 0 to {longest_delay}, start {seed}: {steps} steps, {steps * batch / 1e6:.1f} million worlds, loss {curve[-1][1] if curve else None}", flush=True)
    return net.eval(), {"longest_delay": longest_delay, "start": seed, "worlds_seen": steps * batch, "loss": curve}


def nn_loss(scores, target):
    import torch
    return torch.nn.functional.cross_entropy(scores, target)


def ask(nets, worlds, keys, device):
    """Average probability of the networks: the chosen track (right or wrong) and the probability that somebody obeys."""
    import torch

    from gaming_agent.learned import features
    most = max(w["tracks"].shape[1] for w in worlds)
    paths = np.zeros((len(worlds), len(worlds[0]["tracks"]), most, 2), np.float32)
    exists = np.zeros((len(worlds), most), bool)
    for i, w in enumerate(worlds):
        k = w["tracks"].shape[1]
        paths[i, :, :k], exists[i, :k] = w["tracks"], True
    ok = exists.any(1)
    seen = torch.as_tensor(exists, device=device)
    x = features(torch.as_tensor(paths, device=device), seen, torch.as_tensor(np.array([w[keys] for w in worlds]), device=device, dtype=torch.float32))
    with torch.no_grad():
        chance = sum(net(x, seen).softmax(-1) for net in nets).cpu().numpy() / len(nets)
    pick = chance[:, :-1].argmax(1)
    right = np.array([bool(ok[i] and pick[i] < len(w["near"]) and w["near"][pick[i]]) for i, w in enumerate(worlds)])
    return right, np.where(ok, 1 - chance[:, -1], 0.0)


def pooled_gain(a, b):
    """Mean difference over kinds of worlds, with a 95% interval; the same worlds for both."""
    differences = [a[k].astype(float) - b[k].astype(float) for k in a]
    mean = np.mean([d.mean() for d in differences])
    error = math.sqrt(sum(d.var(ddof=1) / len(d) for d in differences)) / len(differences)
    return {name: round(float(100 * value), 2) for name, value in (("points", mean), ("low", mean - 1.96 * error), ("high", mean + 1.96 * error))}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--minutes", type=float, default=12, help="training time for all six networks together")
    parser.add_argument("--worlds", type=int, default=500, help="test worlds of each kind")
    parser.add_argument("--batch", type=int, default=4096, help="worlds per training step; use 64 for a quick trial on a CPU")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--out", type=pathlib.Path, default=ROOT / "results" / "learned" / "learned.json")
    args = parser.parse_args()
    import torch
    device = "cuda" if torch.cuda.is_available() else "cpu"
    kinds = {**WORLDS, **OUTSIDE}
    jobs = [(rules, FIRST_TEST_SEED + s) for rules in kinds.values() for s in range(args.worlds)]
    jobs += [(replace(WORLDS["no player"]), FIRST_ALARM_SEED + s) for s in range(2 * args.worlds)]
    with get_context("spawn").Pool(args.workers) as pool:
        waiting = pool.map_async(tracked_world, jobs, chunksize=20)       # on the CPU while the GPU trains
        nets, logs = {}, []
        for longest in (6, 14):
            trained = [train(longest, start, args.minutes * 60 / 6, device, args.batch) for start in range(3)]
            nets[longest] = [net for net, _ in trained]
            logs += [log for _, log in trained]
        worlds = waiting.get()
    alarms = worlds[len(kinds) * args.worlds:]
    right, table, sure_from = {}, {}, {}
    methods = {"network, delays 0 to 6": (nets[6], "keys"), "network": (nets[14], "keys"), "network, wrong keys": (nets[14], "wrong keys")}
    methods |= {f"network, start {i}": ([net], "keys") for i, net in enumerate(nets[14])}
    for name, (group, keys) in methods.items():
        sure_from[name] = float(np.quantile(ask(group, alarms, "keys", device)[1], 0.95))
    for i, kind in enumerate(kinds):
        part = worlds[i * args.worlds:(i + 1) * args.worlds]
        table[kind] = {}
        for name in ("rule", "rule, more delays"):
            hit, sure = (np.array([w[name][j] for w in part]) for j in (0, 1))
            right.setdefault(name, {})[kind] = hit
            table[kind][name] = {"found": share(hit), "sure": share(sure), "sure and right": int((hit & sure).sum())}
        for name, (group, keys) in methods.items():
            hit, somebody = ask(group, part, keys, device)
            sure = somebody > sure_from[name]
            right.setdefault(name, {})[kind] = hit
            table[kind][name] = {"found": share(hit), "sure": share(sure), "sure and right": int((hit & sure).sum())}
    main_kinds = [k for k in WORLDS if WORLDS[k].player]

    def gain(a, b):
        return pooled_gain({k: right[a][k] for k in main_kinds}, {k: right[b][k] for k in main_kinds})

    main_result = gain("network", "rule, more delays")
    result = {"warning": "made-up game; says nothing about a real game", "worlds_per_kind": args.worlds, "main_kinds": main_kinds,
              "main_gain": main_result, "network_is_better": bool(main_result["points"] >= 2 and main_result["low"] > 0),
              "gain_of_more_delays_alone": gain("rule, more delays", "rule"),
              "gain_of_network_with_delays_0_to_6_over_rule": gain("network, delays 0 to 6", "rule"),
              "worlds": table, "training": logs}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1) + "\n")
    torch.save([net.state_dict() for net in nets[14]], args.out.with_suffix(".pt"))
    print(json.dumps({k: result[k] for k in ("main_gain", "network_is_better", "gain_of_more_delays_alone")}, indent=1))
    for kind, line in table.items():
        print(f"{kind:<20}" + "  ".join(f"{name}: {100 * line[name]['found']['share']:.0f}%" for name in ("rule", "rule, more delays", *list(methods)[:3])))


if __name__ == "__main__":
    main()
