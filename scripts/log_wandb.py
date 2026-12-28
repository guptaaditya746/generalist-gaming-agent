"""Send the saved results of the learned player to Weights & Biases: settings, loss curves and scores, nothing else.

Usage: WANDB_API_KEY=... python scripts/log_wandb.py     (needs: pip install wandb)
Running it again updates the same runs, because every run has a fixed id.
"""
import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results/learned/learned.json"
METHODS = ("rule", "rule, more delays", "network, delays 0 to 6", "network", "network, wrong keys")


def training_runs(results):
    """One run per trained network: (name, settings, [(worlds seen, loss), ...])."""
    for t in results["training"]:
        name = f"train: delays 0 to {t['longest_delay']}, start {t['start']}"
        yield name, {"longest_delay": t["longest_delay"], "start": t["start"], "worlds_seen": t["worlds_seen"]}, t["loss"]


def test_runs(results):
    """One run per method: (name, scores). The mean covers the six main kinds of world, as in the README."""
    for method in METHODS:
        found = {kind: methods[method]["found"]["share"] for kind, methods in results["worlds"].items()}
        main = [found[kind] for kind in results["main_kinds"]]
        yield f"test: {method}", {"found_main": sum(main) / len(main), **{f"found/{k}": v for k, v in found.items()}}


def main():
    import wandb

    results = json.loads(RESULTS.read_text())
    quiet = wandb.Settings(console="off", save_code=False, disable_git=True, x_disable_meta=True, x_disable_stats=True,
                           silent=True, host="private")

    def start(name, kind, config):
        run_id = "".join(c if c.isalnum() else "-" for c in name)
        return wandb.init(project="generalist-gaming-agent", id=run_id, name=name, group=kind, resume="allow", settings=quiet,
                          config={"data": "made-up worlds, not a real game", **config})

    for name, settings, curve in training_runs(results):
        with start(name, "training", settings) as run:
            run.define_metric("loss", step_metric="worlds_seen")
            for seen, loss in curve:
                run.log({"worlds_seen": seen, "loss": loss})
    for name, scores in test_runs(results):
        with start(name, "test", {"worlds_per_kind": results["worlds_per_kind"]}) as run:
            run.summary.update(scores)
    print("done")


if __name__ == "__main__":
    main()
