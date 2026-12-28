"""README and NOTES must match the saved numbers, and no competition data may be in the repo."""
import json
import pathlib
import re
import subprocess

import demo
import numpy as np

from gaming_agent.stats import all_in_group_by_chance, sign_test, wilson

ROOT = pathlib.Path(__file__).resolve().parents[1]
README, NOTES, RESULTS = ((ROOT / name).read_text() for name in ("README.md", "NOTES.md", "results/README.md"))


def saved(name):
    return json.loads((ROOT / "results" / name).read_text())


KAGGLE, AUDIT, SMOKE, REFERENCE, DEMO, LEARNED = (saved(n) for n in (
    "kaggle/fingerprint.json", "kaggle/stall_audit.json", "kaggle/smoke_tests.json", "kaggle/reference_baseline.json",
    "demo/demo.json", "learned/learned.json"))
FIRST, REPEAT, OLD = KAGGLE["runs"]["E08b"], KAGGLE["runs"]["repeat"], KAGGLE["runs"]["E08"]
WORLDS = DEMO["worlds"]


def hits(run, method, radius="70"):
    return run["methods"][method]["hits_by_radius"][radius]


def percent(value):
    return f"{100 * value['hits'] / value['of']:.0f}%"


def last_loss(longest_delay):
    """Mean of the last saved training loss over the three starts."""
    training = json.loads((ROOT / "results/learned/learned.json").read_text())["training"]
    return f"{np.mean([t['loss'][-1][1] for t in training if t['longest_delay'] == longest_delay]):.2f}"


def test_every_decimal_number_is_known():
    """A new decimal number in the text must be added here together with its source."""
    known = {"3.10", "3.12",                                           # Python versions
             "0.429",                                                  # name of the public notebook, not a result
             str(REFERENCE["public_score"]),
             f"{max(DEMO['example']['scores']):.2f}", f"{sorted(DEMO['example']['scores'])[-2]:.2f}",
             "0.93", "0.071", "0.78",                                  # seed 0, see test_seed_0
             "0.02", "0.5", "0.05", "0.55", "0.85",                      # stall threshold, its false alarms, p limit, time in the chart, coasting in the notebooks
             f"{sign_test(9, 0):.3f}", f"{sign_test(8, 0):.3f}",
             str(FIRST["first_window_error_px"][3]),
             last_loss(6), last_loss(14)}
    for text in (README, NOTES, RESULTS):
        found = set(re.findall(r"\d+\.\d+", re.sub(r"https?://\S+", "", text)))
        assert not found - known


def test_real_table_in_the_readme():
    for label, method, mark in (("Every picture, our keys", "dense, our keys", "**"),
                                ("Every picture, shuffled keys (control)", "dense, shuffled keys", ""),
                                ("One picture per key, our keys", "sparse, our keys", ""),
                                ("One picture per key, first press only", "sparse, first press only", ""),
                                ("One picture per key, shuffled keys (control)", "sparse, shuffled keys", "")):
        a, b = FIRST["methods"][method], REPEAT["methods"][method]
        assert (f"| {mark}{label}{mark} | {mark}{a['hits']} of 16{mark} | {mark}{b['hits']} of 16{mark} | "
                f"{a['median_error_px']:.0f} pixels |") in README
    assert FIRST["labelled"] == REPEAT["labelled"] == 16


def test_real_claims():
    assert (hits(OLD, "sparse, our keys"), hits(OLD, "sparse, first press only"), OLD["labelled"], OLD["windows"]) == (5, 4, 20, 25)
    assert hits(OLD, "sparse, shuffled keys") == 1
    assert FIRST["windows"] == REPEAT["windows"] == 22
    against = [[run["dense_against"][m] for run in (FIRST, REPEAT)] for m in ("dense, shuffled keys", "sparse, first press only")]
    assert [[tuple(x.values()) for x in pair] for pair in against] == [[(9, 0), (8, 0)], [(6, 0), (7, 0)]]
    assert [hits(r, "dense, our keys", d) for d in ("40", "100") for r in (FIRST, REPEAT)] == [11, 10, 12, 10]
    assert [round(r["methods"]["dense, our keys"]["median_error_px"]) for r in (FIRST, REPEAT)] == [28, 28]
    assert FIRST["first_window_error_px"][3] == REPEAT["first_window_error_px"][3]
    low, high = wilson(11, 16)
    assert f"{100 * low:.0f}% to {100 * high:.0f}%" in NOTES


def test_stall_audit_claims():
    assert len(AUDIT) == 5
    for row in AUDIT.values():
        assert (row["stuck"], row["moved"], row["stuck_hints"], row["moved_hints"]) == (123, 26, 3, 0)
    chance = all_in_group_by_chance(3, 123, 149)
    for text in (README, NOTES):
        assert f"{100 * chance:.0f}%" in text
    assert f"{100 * 123 / 149:.0f}% of steps" in NOTES


def test_smoke_test_claims():
    memory, ledger, coach = (SMOKE[f"gga-{n}"] for n in ("transition-experiments", "evidence-ledger", "predictive-coach"))
    assert (memory["actions_accepted"], memory["actions_sent"], memory["hints"]) == (43, 43, 1)
    assert (ledger["actions_accepted"], ledger["actions_sent"], ledger["proposals"]) == (41, 42, 3)
    assert coach["actions_sent"] is None and f"({coach['model_ready_after_s']} seconds)" in NOTES


def test_the_reference_score_is_never_shown_as_our_own():
    for text in (README, NOTES):
        assert "ozertuu" in text and "not my work" in text
    assert README.count("0.384") == 1


def test_made_up_table_in_the_readme():
    for label, name in (("Normal, 8 other dots", "normal"), ("The camera follows the player", "camera follows"),
                        ("Crowded, 24 other dots", "crowded"), ("One dot copies the player", "copycat"),
                        ("Weak keys", "weak keys"), ("The reaction comes later than the agent expects", "late reaction")):
        row = WORLDS[name]
        line = next(x for x in README.splitlines() if x.startswith(f"| {label} |")).replace("**", "")
        assert line == f"| {label} | {percent(row['our keys'])} | {percent(row['shuffled keys'])} | {percent(row['sure'])} |"
    assert f"| No player at all | | | {percent(WORLDS['no player']['sure'])} |" in README


def test_made_up_claims():
    assert DEMO["worlds_per_kind"] == 200
    normal, copy, crowd = WORLDS["normal"], WORLDS["copycat"], WORLDS["crowded"]
    assert f"right in {normal['sure and right']['hits']} of the {normal['sure']['hits']} cases" in README
    assert f"sure in {copy['sure']['hits']} worlds and right in only {copy['sure and right']['hits']}" in README
    tracked = [w["player tracked all the time"]["hits"] for w in (normal, crowd)]
    found = [w["our keys"]["hits"] for w in (normal, crowd)]
    assert f"{tracked[0]} and {tracked[1]} of 200 worlds, and found in {found[0]} and {found[1]}" in NOTES
    four, eight = DEMO["presses"]["4"], DEMO["presses"]["8"]
    assert f"With 4 presses yes: {percent(four['our keys'])} against {percent(four['every 4th picture'])}" in NOTES
    assert f"With 8 presses hardly: {percent(eight['our keys'])} against {percent(eight['every 4th picture'])}" in NOTES
    good = DEMO["stall"]["0.02"]
    assert f"notices {percent(good['blocked steps noticed'])} of blocked steps" in NOTES
    assert f"with {100 * good['false alarms while moving']['share']:.1f}% false alarms" in NOTES


def test_the_saved_example_comes_from_this_code():
    example = DEMO["example"]
    row, (_, _, keys, answer) = demo.one_world(demo.WORLDS["normal"], example["seed"])
    assert keys.tolist() == example["keys"] and answer.track + 1 == example["track"] and row["our keys"]
    assert np.allclose(answer.scores, example["scores"], atol=0.02)
    assert round(answer.p_value * 70) == 2 and "Only 2 of the 70" in README


def test_seed_0_is_the_failure_described_in_the_text():
    row, (_, _, _, answer) = demo.one_world(demo.WORLDS["normal"], 0)
    assert not row["our keys"] and not row["sure"] and answer.track == 2
    assert f"match {answer.scores.max():.2f}, p = {answer.p_value:.3f}: not sure" in README
    assert f"its match is only {answer.scores[0]:.2f}" in NOTES


def test_false_alarms_are_controlled_without_a_player():
    """The rule allows 5%. With 200 worlds, up to 10% is still plausible luck."""
    assert WORLDS["no player"]["sure"]["hits"] <= 20


def test_only_aggregates_are_committed():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    bad = (".ipynb", ".log", ".csv", ".parquet", ".webm", ".mp4", ".jpg", ".jpeg", ".npz", ".npy")
    assert not [f for f in files if f.endswith(bad)]
    assert all(p.stat().st_size < 20_000 for p in (ROOT / "results").rglob("*.json"))


def test_learned_network_claims():
    gain, worlds, kinds = LEARNED["main_gain"], LEARNED["worlds"], LEARNED["main_kinds"]
    assert LEARNED["network_is_better"] and gain["points"] >= 2 and gain["low"] > 0
    total = LEARNED["worlds_per_kind"] * len(kinds)
    assert total == 3000

    def shares(name):
        found, sure = (sum(worlds[k][name][x]["hits"] for k in kinds) for x in ("found", "sure"))
        right = sum(worlds[k][name]["sure and right"] for k in kinds)
        return [f"{100 * x:.0f}%" for x in (found / total, sure / total, right / sure)]

    for label, name in (("Hand-written rule", "rule"), ("The same rule, delays up to 14", "rule, more delays"),
                        ("Network, delays up to 6 in training", "network, delays 0 to 6"),
                        ("Network, delays up to 14 in training", "network"), ("The same network, told the wrong keys", "network, wrong keys")):
        assert f"| {label} | {' | '.join(shares(name))} |" in NOTES.replace("**", "")
    network, rule, wrong = shares("network"), shares("rule, more delays"), shares("network, wrong keys")
    assert f"finds the player in {network[0]} of 3,000 new worlds, against {rule[0]}" in README
    assert f"sure in {network[1]} of the worlds and then right in {network[2]}" in README and f"it is {rule[1]} and {rule[2]}" in README
    assert f"in only {wrong[0]} of the worlds" in README
    interval = f"+{gain['points']:.0f} points [+{gain['low']:.0f}, +{gain['high']:.0f}]"
    assert interval in README and interval in NOTES
    assert f"+{LEARNED['gain_of_more_delays_alone']['points']:.0f} points, mostly" in README
    late, weak = ([percent(worlds[k][m]["found"]) for m in ("rule", "rule, more delays")] for k in ("late reaction", "weak keys"))
    assert f"({late[0]} to {late[1]})" in README and f"from {late[0]} to {late[1]}, but weak keys fall from {weak[0]} to {weak[1]}" in NOTES
    assert f"still finds {percent(worlds['weak keys']['network, wrong keys']['found'])}" in README
    outside = [percent(worlds[k]["network"]["found"]) for k in ("very late reaction", "reversed keys")]
    assert f"{outside[0]} with a very late reaction, {outside[1]} with reversed keys" in README
    odd = worlds["reversed keys"]["network"]
    assert f"sure in {odd['sure']['hits']} worlds and right in {odd['sure and right']}" in NOTES
    assert f"in {worlds['no player']['network']['sure']['hits']} of 500 worlds" in NOTES
    easy = percent(worlds["almost no coasting"]["network"]["found"])
    assert f"still works ({easy})" in README and f"still finds {easy}" in NOTES


def test_dashboard_runs_match_the_saved_results():
    import log_wandb

    results = json.loads(log_wandb.RESULTS.read_text())
    assert len(list(log_wandb.training_runs(results))) == 6
    scores = dict(log_wandb.test_runs(results))
    assert round(scores["test: network"]["found_main"], 2) == 0.86
    assert round(scores["test: rule, more delays"]["found_main"], 2) == 0.67
