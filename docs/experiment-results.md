# Experiment results · 26 December 2026

[Public agent guide](https://www.kaggle.com/code/asteriospanoras/gga-best-public-agents-explained-in-pictures) describes multiple public agent variants. The guide reports substantial variation across repeated public submissions. Practice-specific solvers affect the public leaderboard, while the private games require the general agent. It highlights fast actor and background coach, correct action attribution, crop, and completing timed programs. Its comparisons do not establish which approaches currently occupy the competition's top five leaderboard positions.

- [Baseline](https://www.kaggle.com/code/adi4r86/gga-public-baseline-copy), submission 60473298, public score 0.384. User observed approximately rank 800. Private score unknown.
- [Movement fingerprint](https://www.kaggle.com/code/adi4r86/gga-movement-fingerprint), 5 of 20 within 70 pixels; single tap 4, shuffled 1. Color proxy labels.
- [Dense fingerprint](https://www.kaggle.com/code/adi4r86/gga-dense-fingerprint), 11 of 16 within 70 pixels, single tap 5, dense shuffled 2. One game and a color proxy; no gameplay score.
- [Transition memory](https://www.kaggle.com/code/adi4r86/gga-transition-experiments), smoke test accepted 43 of 43 non-skip actions, one hint. No score comparison.
- [Recurrence audit](https://www.kaggle.com/code/adi4r86/gga-recurrence-audit), three hints while stationary, none in 26 labeled moving steps. Scripted trajectory.
- [Fingerprint holdout](https://www.kaggle.com/code/adi4r86/gga-fingerprint-holdout), queued with new steering patterns. Follow-up to E08, not a distinct idea. Results pending.

Next distinct idea: E11 failure anticipation. Compare warning detection before death with time-shifted failure labels, using Kaggle recordings. No experiment implemented yet.
