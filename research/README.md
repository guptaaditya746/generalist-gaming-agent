# Action-conditioned tracking

**Does confidence-aware tracking transfer to unfamiliar games?**

Proposed follow-up. Execution is pending. [Existing project](../README.md) · [Ideas and prior decisions](../docs/ideas-log.md) · [Learning notes](../NOTES.md)

## Reading and reproduction

Correlations between actions and visual changes can identify controllable objects. The practice-game result needs a cross-game test. [Read the reference](https://arxiv.org/abs/1811.01483)

Start with [the existing project entry point](../scripts/learned_player.py). Match its split, preprocessing, scorer and compute budget before changing one factor. Record the upstream revision, dataset version, reported value, reproduced value and difference. If the population or metric differs, report the two estimates separately.

## Comparison

| Choice | Proposed design |
| --- | --- |
| Reference | every-frame motion rule |
| Candidate | learned tracker with fallback |
| Outcome | hit rate at fixed coverage (higher is better) |
| Independent unit | game |
| Development grid | fallback confidence · 0.5, 0.7, 0.9 |

Tune using distinct training games. Use paired starts and identical tolerances and report a shuffled-key control.

**Source fields.** game, episode, input rhythm, target position, predicted position, confidence and visibility. Keep raw data in its authorised environment. Export only paired aggregate scores. Check missingness, duplicate IDs, group sizes, outliers, failed runs and split overlap before fitting. Keep the same cases across settings.

## Interview questions

**How is the endpoint calculated?** Divide correctly localised accepted windows by accepted labelled windows at matched coverage. Report excluded windows separately.

**What could produce a misleading win?** Dropping hard frames can inflate precision. Show coverage and a sensitivity analysis treating unlabelled windows as misses.

**Why compare in pairs?** For matched scores A and B, Var(B − A) = Var(A) + Var(B) − 2 Cov(A,B). Shared difficulty can reduce the variance of the difference. Equal group weights answer a different question from pooling all cases.

## Next decision

Check the original study criteria first. Freeze the setting on development scores. Inspect the held-out effect, its interval and the failure cases before accepting a change. Treat this replay as exploratory wherever the project specifies a different scorer, weighting or multiple-testing rule.

[Remote workflow](REMOTE.md) · [Machine-readable grid](study.json) · [Paper draft](manuscript.md)
