# Action-conditioned tracking — working manuscript

## Abstract

Correlations between actions and visual changes can identify controllable objects. The practice-game result needs a cross-game test. We propose a paired study of learned tracker with fallback against every-frame motion rule. The primary question is whether the change improves hit rate at fixed coverage on unseen groups.

## Methods

Tune using distinct training games. Use paired starts and identical tolerances and report a shuffled-key control. The proposed search varies fallback confidence over 0.5, 0.7, 0.9. We select the best mean development gain, resolving ties by the listed order. Each game contributes equally to the exploratory estimate.

Divide correctly localised accepted windows by accepted labelled windows at matched coverage. Report excluded windows separately.

## Planned results

| Comparison | Independent groups | Reference | Candidate | Signed gain | Interval |
| --- | --- | --- | --- | --- | --- |
| hit rate at fixed coverage | pending | pending | pending | pending | pending |

Figure 1 will show the held-out paired gain with a zero reference line. Report the study-specific checks alongside the [replay report](REMOTE.md). Keep synthetic controls separate from measured evidence.

## Limitations

Dropping hard frames can inflate precision. Show coverage and a sensitivity analysis treating unlabelled windows as misses. The development search adds selection uncertainty. The group bootstrap conditions on the already selected setting. Report how many groups were available and whether confirmation used genuinely fresh data.

## Reference

[Contingency-aware exploration](https://arxiv.org/abs/1811.01483)
