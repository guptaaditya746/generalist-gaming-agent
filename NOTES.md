# Interview notes: Generalist Gaming Agent

Short notes for revision. The [README](README.md) shows the project. This file explains it.
Every result comes from a file in [results/](results/README.md). **Real** results come from one practice game on Kaggle. **Made-up** results come from
a small game written for this repo and say nothing about real games.

**Contents:** [1 Project](#1-the-project-in-five-sentences) · [2 Pipeline](#2-the-pipeline-in-one-picture) · [3 Key ideas](#3-key-ideas) ·
[4 Results](#4-results-including-the-failures) · [5 Limits](#5-limits) · [6 Questions](#6-interview-questions) · [7 Interview kit](#7-interview-kit) ·
[8 Code to explain](#8-functions-to-explain-line-by-line)

## 1. The project in five sentences

1. A Kaggle competition asks for one agent that plays 32 games, 28 of them unknown, using only the screen, the keyboard and the mouse.
2. I worked on one small question: how does the agent find its own character? My answer: press a rhythm and look for the object that moves in time with it.
3. In one real practice game this found the ship in 11 of 16 windows, and in 10 of 16 in a repeat with new rhythms; a shuffled rhythm gave 2 of 16 both times.
4. I rebuilt the idea in simple code, added a rule for saying "I don't know", and tested it in made-up worlds, including worlds where it fails.
5. I have not shown that it improves a game score, and my only submission is another author's unchanged notebook.

## 2. The pipeline in one picture

```mermaid
flowchart LR
    A["Keys<br/>eight presses,<br/>half left, half right"] --> C["Expected speed<br/>delay + coasting"]
    B["Screen<br/>20 pictures<br/>per second"] --> D["Dots<br/>find bright spots"]
    D --> E["Tracks<br/>follow each dot<br/>back in time"]
    E --> F["Real speed<br/>minus camera"]
    C --> G["Correlation<br/>per dot"]
    F --> G
    G --> H["Best dot"]
    H --> I["Test against<br/>all 70 rhythms"]
    I --> J["Sure or<br/>not sure"]
```

Code: `world.py` makes the pictures, `tracking.py` finds and follows dots, `fingerprint.py` does the rest.

## 3. Key ideas

### 3a. The movement fingerprint

```mermaid
flowchart LR
    A["Many ships<br/>look the same"] --> B["I steer:<br/>left right right left"]
    B --> C["One ship wiggles<br/>in my rhythm"]
    C --> D["That one is me"]
```

- It needs no colour, no shape and no training data. So it could also work in a game nobody has seen.
- It is a small **experiment**: we change something (the keys) and look at what reacts. Just watching cannot tell cause from coincidence.

### 3b. Delay and coasting

![Nine dots, their speeds, and their match with the keys](results/demo/example.png)

- A character does not react at once (**delay**) and does not stop at once (**coasting**).
- Expected speed, frame by frame: `speed = coast × speed + key`, with key −1 for left and +1 for right.
- We do not know the delay or the coasting. So we try 7 delays and 3 coasting values and keep the best match.
- The price: more tries also give wrong dots more chances to match. The test in 3e takes care of that, because it gives every other rhythm the same chances.

### 3c. Correlation, and removing the camera

```mermaid
flowchart LR
    A["Speed of<br/>each dot"] --> B["Subtract the median<br/>of all dots<br/>= camera"]
    B --> C["Subtract the dot's<br/>own average<br/>= steady drift"]
    C --> D["Correlation with<br/>expected speed<br/>-1 to +1"]
```

- If the camera moves, everything moves. The **median** speed is the camera, because most things only move with it.
- If the camera follows the player, the player stands still on the screen and the background moves. After subtracting the median, the player moves again. In the made-up game this works: 98%.
- **Correlation** asks "same shape?", not "same size?". So a slow character can match as well as a fast one.

### 3d. The shuffled control

```mermaid
flowchart LR
    A["Same pictures,<br/>same tracks"] --> B["Match with<br/>OUR rhythm"]
    A --> C["Match with a<br/>SHUFFLED rhythm"]
    B --> D["11 of 16"]
    C --> E["2 of 16"]
    D --> F["The gap comes<br/>from the timing"]
    E --> F
```

- The method always points at something. Perhaps it just likes big, fast objects. Then it would also find the ship with a wrong rhythm.
- The control changes only one thing, the order of the keys. So the gap can only come from the timing.

### 3e. When to say "I don't know"

```mermaid
flowchart LR
    A["Best match with<br/>our rhythm"] --> C["How many of the 70<br/>rhythms match any dot<br/>at least as well?"]
    B["All 70 orders of<br/>4 left + 4 right"] --> C
    C --> D["2 of 70 = 3%<br/>sure"]
    C --> E["15 of 70 = 21%<br/>not sure"]
```

- This is a **permutation test**. If nobody obeys the keys, our rhythm is just one of 70 equal ones, so it is among the best 5% in at most 5% of cases.
- It is only valid if the rhythm is drawn at random. My notebooks used a few fixed patterns and one shuffle per window; the demo draws at random.
- Four presses have only 6 orders. The smallest possible share is then 1 of 6 = 17%, so the agent can never be sure:

![Being right and being sure, for 4 to 10 key presses](docs/figures/presses.png)

### 3f. Tracking backwards

```mermaid
flowchart RL
    A["Now<br/>where is each dot?"] --> B["One picture earlier<br/>nearest dot?"]
    B --> C["... and so on"]
    C --> D["First picture"]
```

- We start at the newest picture because we need to know where the player is **now**.
- If no dot is near enough, the track is removed. If two dots touch, the tracker can continue with the wrong one:

![A failure: the black line jumps when two dots touch](docs/figures/example_failure.png)

Here the player is dot 1. Its track (black) jumps at 0.55 seconds, so its match is only 0.78, and dot 3 wins by luck. The agent is wrong, but it says "not sure".

### 3g. Noticing a stall

```mermaid
flowchart LR
    A["Picture before"] --> B["Press a key"]
    B --> C["Picture after"]
    C --> D{"Same view<br/>as before?"}
    D -->|"yes, twice"| E["This key has no<br/>effect here"]
    D -->|no| F["Remember:<br/>view + key<br/>gives new view"]
```

![Stall detector at eleven thresholds](docs/figures/stall.png)

- "Same view" needs a **threshold**, because scenery flickers. Too strict: a flickering torch looks like progress. Too loose: a real step looks like nothing.
- In made-up mazes there is a good middle: at 0.02 it notices 85% of blocked steps, with 0.5% false alarms. This value fits **these** mazes and was chosen after looking.
- A key must fail twice, so the first blocked press is always missed.
- The memory also finds **round trips**: press left, press right, back at the start.

### 3h. Intervals and paired tests for small numbers

```mermaid
flowchart LR
    A["11 of 16<br/>= 69%"] --> B["Wilson interval<br/>44% to 86%"]
    C["Same window,<br/>two methods"] --> D["Count windows where<br/>only one is right<br/>9 against 0"]
    D --> E["Like a coin with<br/>9 heads in a row<br/>p = 0.004"]
```

- **Wilson interval:** a range for a share that stays sensible with few tries.
- **Sign test:** both methods saw the same windows, so only windows where they disagree count.
- Both assume independent windows. Ours follow each other in one game, so the real uncertainty is larger.

## 4. Results, including the failures

### The real practice game

![Hits in both runs](docs/figures/kaggle_fingerprint.png)

| Run | Windows (with label) | Every picture | Shuffled | One picture per key | First press only |
|---|--:|--:|--:|--:|--:|
| E08, first try | 25 (20) | not built yet | 1 (one picture per key) | 5 | 4 |
| E08b, every picture | 22 (16) | **11** | 2 | 4 | 5 |
| Repeat with new rhythms | 22 (16) | **10** | 2 | 3 | 3 |

- **Our keys against shuffled keys,** same tracks: only ours right 9 times, only shuffled 0 times (p = 0.004). In the repeat 8 against 0 (p = 0.008).
- **Every picture against first press only:** 6 against 0 and 7 against 0. This compares two different trackers, so it does not show that the rhythm beats one press.
- **The limit of 70 pixels does not matter much.** With 40 pixels it is still 11 and 10; with 100 pixels 12 and 10.
- **All or nothing.** Middle error 28 pixels in both runs. When it fails, it is mostly hundreds of pixels away. That is why "I don't know" is useful.

### The made-up game

![Six kinds of world](docs/figures/worlds.png)

- **What makes it fail:** many dots, weak keys, a copycat, or a delay longer than the 6 frames it tries.
- **Tracking is the main limit in the normal and the crowded world.** The player was tracked without a mix-up in 180 and 136 of 200 worlds, and found in 177 and 127.
- **Does every picture help?** With 4 presses yes: 82% against 54%. With 8 presses hardly: 88% against 86%. So the demo does **not** explain the large gap in the real game.

### A learned rival

```mermaid
flowchart LR
    A["Millions of random<br/>made-up worlds<br/>(we know the answer)"] --> B["Each dot = one token:<br/>its speed + our keys"]
    B --> C["Attention: the dots<br/>are compared"]
    C --> D["One score per dot,<br/>and one for 'nobody'"]
    D --> E["Highest score<br/>= the player"]
```

![The network against the rule](docs/figures/learned.png)

The rule for success was fixed and published before the first real run: at least +2 points over the improved hand-written rule, with an interval above zero.

| Six kinds of world, 3,000 new worlds | Found | Says "sure" | Right when sure |
|---|--:|--:|--:|
| Hand-written rule | 59% | 39% | 86% |
| The same rule, delays up to 14 | 67% | 37% | 87% |
| Network, delays up to 6 in training | 76% | 64% | 96% |
| **Network, delays up to 14 in training** | **86%** | 72% | 96% |
| The same network, told the wrong keys | 17% | 7% | 29% |

- **Passed:** +19 points [+18, +21].
- **More delays are not free for the rule.** Late reactions go from 4% to 81%, but weak keys fall from 36% to 23%: more delays mean more chances to fit by luck.
- **Why can the network win?** The rule only asks which dot follows the keys best. The network also learns how other dots usually move, and it compares all dots at once.
- **Home advantage:** I built both the training and the test worlds. The copycat is always two pictures late in both, so "take the earlier one of two similar dots" is enough. A copycat with another delay is not tested.
- **Outside the training range it breaks in two of three tests:** 18% with a reaction after 18 pictures, 11% with reversed keys. With almost no coasting it still finds 94%. And it can be sure and wrong there: with reversed keys it was sure in 26 worlds and right in 8.
- **Without a player** it says "sure" in 14 of 500 worlds. The limit was set to allow 5%.

**On the [W&B dashboard](https://wandb.ai/aditya_wandb/generalist-gaming-agent)** (private): 11 runs in two groups.

```mermaid
flowchart LR
    A["GPU run"] --> B["results/learned/<br/>learned.json"]
    B --> C["scripts/<br/>log_wandb.py"]
    C --> D["Group 'training':<br/>6 loss curves"]
    C --> E["Group 'test':<br/>5 methods, one score<br/>per kind of world"]
```

- **How to read it:** group the runs by "Group". For training, plot `loss` against `worlds_seen`. For the tests, sort by `found_main`, the mean of the six main kinds.
- **What to look for:** networks trained with delays up to 14 have a *higher* loss (about 0.98 against 0.77), yet they win the test. Their training worlds are harder, so the two losses can't be compared.
- **Limit:** the runs were sent after training, from the saved file. There are only three loss points per network, and no live view.

### Failures and mistakes

| What went wrong | What I learned |
|---|---|
| E08 found the ship in 5 of 20 windows, a single press in 4 | Look at the control and the simple rival first. Without them, 5 of 20 may look like a start |
| From E08 to E08b I changed several things at once | Change one thing at a time, or you cannot say what helped |
| The stall audit could not fail: 3 warnings, 83% of steps were "standing still" | Compare with random warnings. All three land there by chance in 56% of cases |
| The audit limited warnings to one every 12 seconds, in a game of 39 seconds | At most 4 warnings were possible, so it could not measure how many stalls it finds |
| Labels came from a colour detector, not from a person as planned | Say clearly what the "truth" is |
| The score of a match was not saved | I cannot test "I don't know" on the real runs. Save scores, not only answers |

### Corrections to my earlier notes

- **"Fingerprint holdout" was too strong a name.** Only the key patterns were new. The game and the starting scene were the same: the first window has the same error in both runs, 27.7 pixels. I now call it a repeat.
- **"None in 26 moving steps"** is true for the stall audit, but the chance of this without any skill is 56%.
- **The predictive coach** was listed as something to compare. Its run only loaded the model (426 seconds). No game was played, so there is nothing to compare.
- **The evidence ledger** was listed as queued. It finished: 41 of 42 actions accepted, three predictions written, no score.
- **The transition memory** smoke test had 43 of 43 actions accepted and one hint. That shows it runs, not that it helps.

### The reference score

My only submission is the public notebook "GGA Agent 0.429" by ozertuu, **unchanged**. Public score: 0.384. It is a reference point and not my work. The details are in
[docs/notebooks.md](docs/notebooks.md). No version with my ideas was submitted.

## 5. Limits

- **One game, one starting scene, 16 labelled windows per run.** This says little about 28 unknown games.
- **No effect on the score is shown.** Pressing a rhythm also costs time and may be dangerous in a game.
- **Only sideways movement.** Games with a mouse, jumps or turn-based moves need something else.
- **Windows without a label were left out** (5 of 25, then 6 of 22 twice). These may be the hard ones.
- **The new code never saw a real game.** It finds bright dots on a dark screen. The notebooks followed corner points with OpenCV, with one fixed coasting value (0.85) and no search for the delay.
- **The made-up game is friendly:** identical round dots, a simple background, and physics that my prediction can describe.

## 6. Interview questions

Answer out loud in under 90 seconds, then open the model answer. Do not learn them by heart: the next question is usually "why?".

**1. What did you want to find out, and what is the answer?**
<details><summary>Model answer</summary>

Can an agent find its own character in an unknown game by pressing keys in a rhythm? In one practice game, yes, most of the time: 11 of 16 windows, and 10 of 16 in a repeat. With a shuffled rhythm it was 2 of 16. I have not shown it for other games, and I have not shown that it improves the score.

</details>

**2. Why not simply detect the player with a vision model?**
<details><summary>Model answer</summary>

A vision model can guess, and it is a good rival that I did not test. But in a game with many similar ships, the picture alone does not say which one I control. Pressing a key and looking at the reaction does. It is also cheap, needs no training and runs on a CPU.

</details>

**3. Explain the fingerprint simply.**
<details><summary>Model answer</summary>

I press left and right in a known order. I compute how fast an object would move if it obeyed, with a delay and some coasting. Then I follow all objects on the screen and compute the correlation of their speed with my prediction. The object with the highest correlation is my candidate.

</details>

**4. Why a balanced pattern?**
<details><summary>Model answer</summary>

With equally many left and right presses, the character ends up roughly where it started, so testing disturbs the game less. And a steady drift does not look like the pattern. If I pressed only right, any object that speeds up to the right would match.

</details>

**5. What does the shuffled control show?**
<details><summary>Model answer</summary>

It uses the same pictures and the same tracks. Only the order of the keys is different. If the method just preferred large or fast objects, it would find the ship with shuffled keys too. It did so in 2 of 16 windows, against 11 with the real order. So the timing carries the information.

</details>

**6. How do you decide that you are sure?**
<details><summary>Model answer</summary>

With a permutation test. Four left and four right presses can be ordered in 70 ways. I compute the best match for all 70. If at most 5 percent of them match at least as well as mine, I say "sure". I count the best match over all objects, so having many objects does not make it unfair.

</details>

**7. Is that test always valid?**
<details><summary>Model answer</summary>

It controls false alarms when nobody obeys the keys and I drew the rhythm at random. In my made-up worlds without a player it was sure in 6 percent, near the expected 5. It does not protect against a copycat. A copycat does react to my rhythm, so the test is right that something reacts, but the object can be the wrong one.

</details>

**8. Your sample is 16 windows. Is that enough?**
<details><summary>Model answer</summary>

Enough to see a very large gap, not to know the exact rate. The 95 percent interval for 11 of 16 is 44 to 86 percent. The windows come from one game, one after another, so they are not independent and the true uncertainty is larger. More windows of the same game would not help much. I need more games.

</details>

**9. Was your repeat a real holdout?**
<details><summary>Model answer</summary>

Only partly. The code was frozen and only the key patterns changed, so I did not tune on it. But it was the same game with the same starting scene. It shows that the result does not depend on the exact patterns. It does not show that it works in another game. I first called it a holdout and corrected that.

</details>

**10. Why did the first version fail, and what fixed it?**
<details><summary>Model answer</summary>

It looked at only one picture per key press and found the ship in 5 of 20 windows. The second version used every picture, followed points backwards from now and let neighbouring points support each other. It found 11 of 16. I changed several things together, so I cannot say which one mattered. My made-up game does not reproduce the gap with eight presses. I would test each change alone.

</details>

**11. How do you deal with a moving camera?**
<details><summary>Model answer</summary>

I subtract the median speed of all objects. Most objects move only with the camera, so the median is the camera. It even works if the camera follows the player: then the background moves against my keys, and after the subtraction the player moves with them. It fails if more than half of the objects react to my keys.

</details>

**12. Tell me about a result that looked good but was not.**
<details><summary>Model answer</summary>

The stall detector. It gave three warnings, all while the player stood still, and none in 26 moving steps. But the player stood still in 83 percent of all steps. Three random warnings would all land there with 56 percent probability. I should have checked that before running it, and used a walk with about half moving steps.

</details>

**13. How would you choose the threshold of the stall detector?**
<details><summary>Model answer</summary>

By plotting detections and false alarms for many thresholds on walks where I know the truth, and then testing the choice on new walks. In my mazes about 0.02 is good. In a real game the flicker is different, so I would measure how much the screen changes when I press nothing, and set the threshold just above that.

</details>

**14. What is your leaderboard score?**
<details><summary>Model answer</summary>

I have no score for my own work. I submitted one public notebook by another author, unchanged, as a reference. It got 0.384. My experiments are about one component, and I did not claim points for it. A fair next step is the same agent with and without my component, on the same games.

</details>

**15. You trained a network that beats your rule by 19 points. Why not use only that?**
<details><summary>Model answer</summary>

Because it won at home. I built the training worlds and the test worlds, and they follow the same kind of rules. I tried three rules it had never seen. With less coasting it still worked, but with a very late reaction or reversed keys it found the player in only 18% and 11% of the worlds. My rule fails there too, but I can read why. To trust the network, I would test it on real recordings with labels made by a person, and train on more varied worlds, for example with copycats of different delays. What I do take from it: the information is in the tracks, and my simple rule does not use all of it.

</details>

**16. What would you do next?**
<details><summary>Model answer</summary>

First, the other practice games, with labels made by a person. Second, change one thing at a time: every picture, backwards tracking, neighbour support. Third, save the match scores and check if "not sure" catches the misses. Only then would I connect it to an agent and compare scores, because pressing a rhythm costs time.

</details>

**17. How is the code tested?**
<details><summary>Model answer</summary>

Small cases with known answers: a dot that obeys perfectly must get a correlation of 1, and the test must control false alarms when nobody obeys. Another test compares the numbers in the README and these notes with the saved files. CI runs lint, tests and the demo on Python 3.10 and 3.12.

</details>

**18. What does the test cost in a real game, and when would it not work?**
<details><summary>Model answer</summary>

It costs eight key presses, a little less than two seconds, and the game does not wait. In a dangerous moment that can lose a life. So I would do it once at the start and again only when the agent loses track of itself. It only works if left and right move something. For a mouse, a jump or a turn-based game I would need other test actions, and I have not built them.

</details>

## 7. Interview kit

```mermaid
flowchart LR
    A["Question<br/>which object<br/>is me?"] --> B["Idea<br/>press a rhythm,<br/>find who follows"]
    B --> C["Control<br/>shuffle the rhythm"]
    C --> D["Result<br/>11 of 16<br/>against 2 of 16"]
    D --> E["Limit<br/>one game,<br/>no score yet"]
```

**60-second pitch** (practise it, then use your own words)

> In a Kaggle competition, an agent has to play games it has never seen, from the screen only. Before it can steer, it must know which object it controls. My idea was to press left and right in a
> fixed rhythm and look for the object that moves in the same rhythm. My first version was hardly better than a single key press. The second one, which follows objects through every picture, found the ship in
> 11 of 16 tries. The important part is the control: with the same pictures but a shuffled rhythm it was only 2 of 16. I repeated it with new rhythms and got 10 of 16. This was one game, so I do not claim that it works
> everywhere or that it wins points. I then rebuilt the idea in simple Python with a made-up game, where I can test it in hundreds of random worlds. There I added a rule for saying "I don't know", and I can
> show where it breaks, for example when another object copies the player.

**CV bullet points** (use only what you can explain)

- Designed a method that lets a game agent find its own character from the timing of its key presses; in one practice game it located the player in 11 of 16 windows against 2 of 16 for a shuffled-timing control, and in 10 of 16 in a repeat.
- Built a NumPy simulation with 7 kinds of game worlds to test the method, including failure cases, with a permutation test that lets the agent say "not sure".
- Trained a small attention network on millions of simulated game worlds (PyTorch, one GPU, ten minutes); with a success rule fixed in advance it found the player in 86% of new simulated worlds against 67% for the improved rule, and I documented where it fails outside its training range.
- Re-checked my own experiment and showed that an apparently perfect stall detector could be explained by chance (56%).
- Packaged the work with tests, CI on two Python versions and checks that tie every reported number to a saved file.

**Be ready for these follow-ups**
- *"What was your part?"* The experiments and the idea test. The start-up code and the colour detector in the notebooks are by others ([list](docs/notebooks.md)). If you worked with an AI assistant, say so openly, then explain one decision and its reason.
- *"So you have no score?"* Correct. Explain what you measured instead and why that comes first.
- *"Which result surprised you?"* That the first version was no better than one key press, and that the stall test could not have failed.

**Sharing:** this repo is public since 28 December 2026. The rules forbid sharing competition code privately outside your team until the competition ends (1 March 2027). Publishing it for all participants on Kaggle is allowed.

## 8. Functions to explain line by line

| Function | File | Say this |
|---|---|---|
| `expected_speed` | `src/gaming_agent/fingerprint.py` | Shift the keys by the delay, then `speed = coast × speed + key` |
| `speeds` | `src/gaming_agent/fingerprint.py` | Difference between pictures, minus the median = camera removed |
| `fit_all` | `src/gaming_agent/fingerprint.py` | Correlation of every rhythm with every dot, best delay and coasting |
| `find_player` | `src/gaming_agent/fingerprint.py` | Take the best dot; the p-value is the share of rhythms that fit as well |
| `follow_back` | `src/gaming_agent/tracking.py` | Start now, link to the nearest dot in the picture before, drop lost dots |
| `StallDetector.see` | `src/gaming_agent/stall.py` | Count which view followed which key; warn at the second failure |
| `wilson`, `sign_test` | `src/gaming_agent/stats.py` | Range for a share; coin-flip test for windows where two methods disagree |
| `Pointer` | `src/gaming_agent/learned.py` | One token per dot, attention between dots, one score per dot and one for "nobody" |
| `random_worlds` | `src/gaming_agent/learned.py` | Draw the rules at random and simulate thousands of worlds at once; the answer is known |
| `one_world` | `scripts/demo.py` | One random world: press, draw, track, answer, compare with the truth |
