# Eight long shots for unfamiliar games

[Current handoff and Kaggle jobs](../README.md) · Research paused. E08 and a partial E15 implementation have been tried. No leaderboard gain established.

**Start with E08.** Can we make the player reveal itself by giving its movement a distinctive rhythm? The first test needs only ordinary controls and a few seconds of video. If it works, E09 can use the player track to discover what objects do. E10 is the independent bet for games where nothing moves until we click.

These are speculative designs for this project. No claim of research priority. Each has a cheaper rival that might do just as well.

## E08 · Put a signature in the player's movement

Imagine a swarm of identical ships. Our ship is the one that wiggles in time with us.

- **Build** — When steering is safe, weave a short, balanced pattern of left and right taps into movement. Subtract common camera motion. Rank object tracks by how well their acceleration matches the pattern across plausible delays. Validate the winning track on a different pattern. If only the background responds, test the fixed-center camera hypothesis.
- **Try to break it** — On Kaggle, label the controlled object in a small set of practice clips before inspecting predictions. Compare against tracking the most responsive object after a single tap of equal total input time. Score the same clips with shuffled tap timestamps as a negative control.
- **Stop if** shuffled timing works as well, or the extra steering causes enough early losses to erase the tracking gain. Skip probing near hazards.

## E09 · Treat near misses as a control group

A disappearing object could be loot, a projectile or scenery scrolling away. Compare encounters where we barely touched it with those where we barely missed.

- **Build** — Group visually similar objects. Match contacts and misses by speed, direction and scene. Track subsequent changes in visible counters, player state and object survival. Keep a tentative label such as collect, avoid or unknown. Learn from naturally occurring contacts only.
- **Test** — Compare with a contact-only table. Predict the sign of the next visible outcome before it happens. Measure precision and coverage on later encounters, then test steering with and without the labels.
- **Stop if** examples are too scarce within one episode or labels change with the scene. Matched encounters can still differ in hidden ways. Abstain when evidence conflicts.

## E10 · Learn a game's economy by balancing its books

A shop item costs 40 coins. The balance falls after buying it. Is that a setback or the best move in the game?

- **Build** — Track anonymous counter regions and estimate their natural rate of change. After a purchase the agent would already make, measure the immediate cost and later change in income. Estimate payback time as cost divided by incremental income. Require stable readings and enough remaining time to earn the cost back.
- **Test** — Compare a cheapest-first policy, a policy using advertised benefits and the observed payback policy. Log predicted versus realized income over the next fixed window. Keep the same shop detection and click logic.
- **Stop if** the income boost disappears after accounting for passive growth, or chasing wealth hurts the actual objective. Use only when the brief links that resource to progress.

## E11 · Learn from the last second before failure

A reset is a free label for the preceding video. The useful clue may be a tiny flash well before impact.

- **Build** — Keep a short rolling buffer. On a confirmed death, compare the preceding frames with successful passages through similar scenes. Search for a recurring warning at several lead times. On recurrence, veto the failed action only if there is still time to respond.
- **Test** — Compare against generic nearest-hazard avoidance and against the same detector trained on randomly shifted failure times. Measure warning lead time, false alarms per minute and survival through the next encounter.
- **Stop if** the detector learns the death animation, fires after the last useful decision or mistakes level completion for failure.

## E12 · Splice successful fragments from failed attempts

One attempt clears a jump. Another opens a door. Can a third reuse both without replaying either run from the beginning?

- **Build** — Store short input fragments between visual landmarks. Match on approach velocity, visible inventory and direction as well as appearance. Join fragments from different attempts at compatible landmarks. Abort on the first unexpected transition.
- **Test** — Compare against restarting the best action sequence and retrieving a single nearest past action. Count successful joins, new landmarks reached and score after the same number of seconds.
- **Stop if** the same landmark hides incompatible states or the game rarely revisits a scene. Clear the library between games.

## E13 · Find the last safe moment to decide

Two openings look equally good, but a moving barrier will soon reveal which one is safe. Moving straight for a moment may keep both reachable.

- **Build** — Maintain a few plausible motion models. For each short initial action, count how many distinct escape routes remain feasible after the next observation. Prefer an action that preserves both routes when the models disagree. Commit once only one route remains or the deadline approaches.
- **Test** — Compare with immediate commitment and with simply waiting for the same duration. Use identical motion estimates. Measure survival at ambiguous forks, missed deadlines and lost forward progress.
- **Stop if** the policy becomes timid or the extra calculation costs more time than it preserves.

## E14 · Discover a hidden input rhythm

A control that seems unreliable may only register during a narrow animation phase, such as landing or reloading.

- **Build** — Estimate the period of a recurring visual event. Record the phase of each ordinary action and whether its intended effect followed. Once a pattern repeats, shift the next action toward the successful phase, compensating for measured latency.
- **Test** — Compare with fixed intervals and randomized phase at equal action counts. Predict the next successful window before acting. Track successful actions per second and total progress.
- **Stop if** a phase estimate from the first half fails in the second, or if waiting for a window loses more opportunities than it creates.

## E15 · Ask which experiment would change the plan

A locked door might need a key, a switch or a nearby enemy cleared. The agent should spend time resolving only disagreements that lead to different actions.

- **Build** — Keep up to three candidate rules from the brief and observed transitions. Each must predict a visible consequence. Choose a low-cost reversible action whose outcomes distinguish the candidates. Drop contradicted rules. If the candidates agree on the next move, take it immediately.
- **Test** — Give the same planner the same inference budget with ordinary exploration, random reversible probes and disagreement-guided probes. Record advance predictions, time until a useful transition and time spent testing.
- **Stop if** the planner keeps rewriting predictions after the fact, or if probes consume more time than they save. Include an unknown outcome so all candidates can be wrong.

## Which bets earn a full run?

1. Use E00's Kaggle recordings to count eligible situations first. Report zero opportunities as **untested**. Do not invent a favorable game or use external data to fill a gap.
2. Run the cheapest diagnostic above before changing the live policy. Split clips chronologically and keep the final segment unseen until predictions are fixed. During play use only the brief, permitted observations and prior actions. Keep labels and evaluator scores outside the agent.
3. Compare one intervention at a time with the same base agent. Report activation frequency, time overhead and scores on all four games, including games where the idea stayed dormant. Follow the [paired evaluation plan](../README.md#how-to-decide).
4. If E08 and E09 both work, cross them in four runs per matched block — neither, tracking only, contact learning only, both. An improvement only in the combined arm would suggest that player identification was limiting what the agent could learn from contact.
