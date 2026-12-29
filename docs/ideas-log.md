# Ideas log (Generalist Gaming Agent)

## To try

Start with the [practice-game evidence](../NOTES.md). Freeze the tracker before opening a new game. Keep all windows from one episode together.

### 1. Does the player detector transfer across games?

Collect labelled clips from other practice games with scrolling, occlusion and delayed movement. Have two people mark the player independently, including ambiguous and off-screen cases. Compare every-frame tracking, first press and shuffled keys on the same tracks. Hold out entire games.

**Decision.** Report hit rate per game at a fixed distance tolerance, missing-label rate and a worst-case score counting unlabelled windows as misses. Require a gain over both controls in multiple unseen games.

### 2. Can a learned tracker tell when it has lost the player?

Train on simulated worlds with distractors, long delays and camera motion. Compare the learned tracker with the long-delay rule and a hybrid that falls back when confidence drops. Calibrate confidence on separate episodes and test on human-labelled real clips.

**Decision.** At equal coverage, require fewer large location errors than either standalone tracker. Plot error against coverage by game and include the cost of reacquiring the player.

### 3. Does active probing earn back the time it costs?

Integrate the detector into one controller. Compare no probing, a fixed rhythm and a short probe triggered by uncertainty. Pair starts and time limits. Count probe frames, early deaths and score on unseen episodes.

**Decision.** Adopt the trigger only if its paired score gain over both controls survives resampling episodes within games. Report each game separately so one easy game cannot hide losses.

After each run, record the date, revision, split, compute used, paired scores, uncertainty and artifact link. Move the idea to the matching section below. Keep inconclusive results labelled as such.

## Tried: worked

| Idea | Result | Note |
| --- | --- | --- |
| Match motion to key rhythm | 11/16 hits and 10/16 on repeat in one game | [Practice results](../NOTES.md) |

## Tried: did not work (and why)

| Idea | Result | Why |
| --- | --- | --- |
| Shuffle the rhythm | 2/16 hits in both runs | Shuffling removes the timing signal. This is the negative control. |
