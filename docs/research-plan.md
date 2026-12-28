# Research plan and handoff notes (26 December 2026)

> **Archive.** This was the first README. The text is unchanged apart from this note and one link. The jobs described here have finished. For results read the
> [README](../README.md); for corrections read [NOTES.md](../NOTES.md#corrections-to-my-earlier-notes).

## Resume here · 26 December 2026

**Pause experiments.** Leave existing Kaggle jobs alone. The only authorized first entry is the unchanged [public baseline by Ertuğrul Özer](https://www.kaggle.com/code/ozertuu/gga-agent-0-429). Its title is an upstream claim, not our score.

At 01:05 UTC Kaggle showed no submissions. The [private baseline v1](https://www.kaggle.com/code/adi4r86/gga-public-baseline-copy/versions/1) was queued on an RTX Pro 6000 with internet disabled. All 21 code cells matched the upstream source. A one-shot user service named `gga-baseline-once` checks Kaggle from the originating computer for up to 20 hours. It requests submission only after v1 completes and only with zero lifetime entries and quota available. It can stop if the computer or user session shuts down. It does no inference.

### Next session

1. Check [My submissions](https://www.kaggle.com/competitions/generalist-gaming-agent/submissions) first. If an entry exists, report its status or public score and rank. Never duplicate a pending entry. The [public leaderboard](https://www.kaggle.com/competitions/generalist-gaming-agent/leaderboard) does not determine the final private ranking.
2. If empty, check the baseline version, submission limits and the watcher. If the watcher is active, let it handle submission. If the notebook failed, inspect Kaggle logs before attempting recovery. Only use the last command below if the watcher has stopped, v1 completed, there is still no entry and the daily slot is available.

```sh
kaggle competitions submissions generalist-gaming-agent
kaggle kernels status adi4r86/gga-public-baseline-copy/1
kaggle competitions submission-limits generalist-gaming-agent
systemctl --user is-active gga-baseline-once
kaggle competitions submit generalist-gaming-agent -k adi4r86/gga-public-baseline-copy -v 1 -f submission.parquet -m 'Unchanged public baseline by ozertuu'
```

### Existing research jobs

Use the linked private Kaggle notebooks for source, logs and outputs. No experimental version is scheduled to submit.

| Notebook | What to inspect |
| --- | --- |
| [E04/E15 transition memory](https://www.kaggle.com/code/adi4r86/gga-transition-experiments) | Experimental Qwen fork. Check the GGA_CHECK line for accepted actions and map activity. |
| [Maze audit](https://www.kaggle.com/code/adi4r86/gga-recurrence-audit) | Completed. MAZE_RESULT compares five visual thresholds on the same trajectory. Stationary positions are only a proxy for stalls. |
| [E08 movement fingerprint](https://www.kaggle.com/code/adi4r86/gga-movement-fingerprint) | Completed. Read E08_RESULT in true timing, shuffled timing, single tap order. The ship label is a color proxy. |
| [E08b dense tracking](https://www.kaggle.com/code/adi4r86/gga-dense-fingerprint) | Follow-up already launched. Last two columns add reverse tracking using intermediate frames and a shuffled control. |
| [Runner check](https://www.kaggle.com/code/adi4r86/gga-runner-preflight) | Passed. Practice runs do not report official scores. |

## Research backlog · paused

The plan below predates the runs above. The two official starter comparison and the full paired evaluation remain open.

**[Eight long shots for unfamiliar games](long-shots.md)** — E08–E15 explore how to identify the player, infer game rules and reuse failed attempts. Start with E08 after collecting the baseline.

**First bet — learn the controls while playing.** A brief can tell us which key moves left. It cannot tell us how far the character will coast after release. Test whether a few short probes teach the agent enough to compensate for that delay. Then test whether a fast controller can use what it learned while a slower planner chooses goals.

## What counts as a win

[Kaggle's overview](https://www.kaggle.com/competitions/generalist-gaming-agent/overview) describes an offline agent that reads a brief and sees screen frames while the game keeps running. It acts through keyboard and mouse. Of 32 games, four are available for practice. Those four contribute to the 16-game public average. The final 16 are all unseen.

[Scores](https://www.kaggle.com/competitions/generalist-gaming-agent/overview/evaluation) run from zero for no improvement over inactivity to one at human baseline, with a cap of one. Taking the four practice games from zero to one could add 0.25 to the public mean with no private gain. Track how often the agent gets off zero, alongside the mean. Never select by public score alone.

## First session on Kaggle

1. Check the [rules](https://www.kaggle.com/competitions/generalist-gaming-agent/rules) and [runner documentation](https://www.kaggle.com/competitions/generalist-gaming-agent/data) for permitted models, action timing, state resets, timeouts, hardware and quotas. Keep runs, logs, weights, frames and outputs on Kaggle. Use only permitted inputs. No external API required.
2. **E00 — establish the comparison.** Run each [official starter](https://www.kaggle.com/competitions/generalist-gaming-agent/code) unchanged on the same practice game. Confirm the harness scores episodes correctly and measure elapsed time. Run both across all four if quota allows. Use the higher mean among reliable starters as the control. Freeze its version and settings.
3. **E01 — measure the cost of thinking.** Compare the control with 150 ms and 400 ms of added delay per decision, keeping each episode equally long. Measure score loss, missed actions and repeated commands. A steep drop prioritizes E03. If stalls dominate even without delay, prioritize E04.

## Bets to test

| ID | Idea and controlled comparison | Evidence to look for |
| --- | --- | --- |
| E02 | **Learn control effects.** Compare ordinary play, passive tracking of action effects, and active probing for up to five seconds. Use only reversible actions from the brief. Track motion relative to the background and fall back when evidence conflicts. | Lower error predicting the next displacement and higher full-episode score after paying for probes. Reject active probing if passive tracking ties it. |
| E03 | **Run two clocks.** Compare a planner choosing every action with the same planner setting short goals for a fast visual tracker. Expire goals when the scene changes. Repeat with E02 on and off. | Measure age of the frame behind each action and score. The four combinations separate the value of calibration from speed. Watch for pursuing stale targets. |
| E04 | **Escape unproductive loops.** Compare no recovery, a fixed timeout, and recovery triggered by repeated screen states plus repeated inputs without visible progress. Try one alternate action, then reassess. | Count successful escapes and interruptions of useful repetition. Check slow resource accumulation and waiting screens by reviewing clips on Kaggle. |
| E05 | **Switch skills mid-game.** Compare one skill chosen from the brief with a router that can switch between aiming, navigation and menu interaction when the screen changes. Keep skills identical across arms. | Track time from scene change to useful action and rapid switch reversals. Disable switching if it repeatedly interrupts play. |
| E06 | **Predict before acting.** Use observed motion to project nearby objects over the measured action delay. Compare aiming or steering toward the current position with delay-adjusted interception. Disable prediction after abrupt changes. | Check hit or avoidance rate where visible, score and failures after sudden turns. Drop prediction if it helps only one memorized trajectory. |
| E07 | **Learn which strategy works within an episode.** Compare fixed skill selection, uniform rotation and a bandit choosing among the same skills from visible progress cues. Reset on each game. Never feed evaluator scores to the agent. | First check whether visible cues agree with actual outcomes offline. Reject a policy that rewards animation, menu changes or spending points without progress. |

## How to decide

- Screen each change against its control on all four games. Match initial conditions where supported, alternate run order and use equal wall time. Use short runs for debugging only.
- For finalists, aim for three paired full runs per game within quota. Record each game's mean difference, the equal-weight mean across games, zero-score episodes, crashes and 95th-percentile decision latency. Show the range across repeats.
- Recompute the mean difference omitting each game in turn. If one game explains the gain, mark the idea fragile. Treat four familiar games as limited evidence of transfer even with many repeats.
- Promote a candidate when the gain survives fresh repeats, stays positive with each game omitted and introduces no new crashes. If results are noisy, repeat the closest comparison before combining changes.
- For the strongest combination, remove each component in turn. Keep the simpler version when the difference is within repeat variation. Retest offline from a clean notebook before considering submission.

## Kaggle run record

Copy this template into the private Kaggle experiment log for each comparison.

```text
Experiment ID / hypothesis / single change
Kaggle notebook URL and version / control version / settings
Game / repeat / seed if available / run order / hardware
Episode duration / score / first visible progress / stalls
Decision latency p50 and p95 / failures / total compute used
Paired differences / omitted-game checks / replay notes
Decision and next test / submission ID and public score if submitted
```
