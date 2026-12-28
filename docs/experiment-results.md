# Experiment log · 26 December 2026

> **Archive.** The raw log, unchanged below this note. Entries marked "queued" or "pending" have finished since. The checked numbers are in [results/](../results/README.md), and
> several statements here were corrected in [NOTES.md](../NOTES.md#corrections-to-my-earlier-notes). "Baseline" always means another author's unchanged public notebook.

[Public agent guide](https://www.kaggle.com/code/asteriospanoras/gga-best-public-agents-explained-in-pictures) describes multiple public agent variants. The guide reports substantial variation across repeated public submissions. Practice-specific solvers affect the public leaderboard, while the private games require the general agent. It highlights fast actor and background coach, correct action attribution, crop, and completing timed programs. Its comparisons do not establish which approaches currently occupy the competition's top five leaderboard positions.

- [Baseline](https://www.kaggle.com/code/adi4r86/gga-public-baseline-copy), submission 60473298, public score 0.384. User observed approximately rank 800. Private score unknown.
- [Movement fingerprint](https://www.kaggle.com/code/adi4r86/gga-movement-fingerprint), 5 of 20 within 70 pixels; single tap 4, shuffled 1. Color proxy labels.
- [Dense fingerprint](https://www.kaggle.com/code/adi4r86/gga-dense-fingerprint), 11 of 16 within 70 pixels, single tap 5, dense shuffled 2. One game and a color proxy; no gameplay score.
- [Transition memory](https://www.kaggle.com/code/adi4r86/gga-transition-experiments), smoke test accepted 43 of 43 non-skip actions, one hint. No score comparison.
- [Recurrence audit](https://www.kaggle.com/code/adi4r86/gga-recurrence-audit), three hints while stationary, none in 26 labeled moving steps. Scripted trajectory.
- [Fingerprint holdout](https://www.kaggle.com/code/adi4r86/gga-fingerprint-holdout), queued with new steering patterns. Follow-up to E08, not a distinct idea. Results pending.

Next distinct idea: E11 failure anticipation. Compare warning detection before death with time-shifted failure labels, using Kaggle recordings. No experiment implemented yet.

## Predictive coach · new experiment

[Version 1 on Kaggle](https://www.kaggle.com/code/adi4r86/gga-predictive-coach) uses the existing 125B-parameter Qwen MoE baseline. Hypothesis: explicit predictions and later visual checks can improve rule discovery without slowing the fast actor. The only intentional change adds instructions to the background coach to predict an observable outcome, check it on the next observation, and prioritize immediate action in danger. The unchanged baseline scored 0.384. Kaggle run launched; no outcome or submission yet. Compare paired runs if quota permits and inspect coach traces for prediction accuracy, latency and false beliefs. The public leaderboard is noisy and the final private games differ.

## Evidence ledger · 26 December

[Kaggle version 1](https://www.kaggle.com/code/adi4r86/gga-evidence-ledger) queued. Qwen 125B MoE baseline with a bounded per-game ledger of coach proposals and subsequent sent inputs. Prompt asks for selective low-cost tests and an outcome review. Coach reviews are explicitly unverified. The ledger does not yet verify accepted matching actions, automate outcome detection, enforce probing costs, or provide a controlled score comparison. A 36-second Blarglike smoke run checks the model starts and accepts actions. Public baseline remains 0.384; daily submission quota is exhausted at this check.

Fingerprint holdout finished: 10/16 within 70 pixels, dense shuffled 2/16, one-tap 3/16. Median errors 27.8, 635.6 and 305.15 pixels respectively. Single practice game, color proxy labels. This supports a controlled tracking follow-up, not a demonstrated game-score gain.

Transition-memory smoke accepted 43/43 actions and emitted one hint. Three coach calls took 29.89 seconds in aggregate. It does not establish that the hint improved play. Model startup reached ready after 553 seconds, leaving limited headroom under the 15-minute startup limit.

Predictive coach remains queued. Compare its completed logs with ledger and baseline, checking action acceptance, model readiness, coach timing, false claims and score when available. Do not equate smoke tests with leaderboard evaluation.
