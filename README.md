<h1 align="center">Generalist Gaming Agent</h1>

[Research guide](research/README.md) · [Paper draft](research/manuscript.md) · [Remote runs](research/REMOTE.md)

<p align="center"><i>Dropped into an unknown game, can an agent find its own character by watching what reacts to its key presses?</i></p>

<p align="center"><a href="https://www.kaggle.com/competitions/generalist-gaming-agent"><img alt="Kaggle: Generalist Gaming Agent" src="https://img.shields.io/badge/Kaggle-Generalist%20Gaming%20Agent-20beff"></a> <img alt="status: competition open until 1 March 2027" src="https://img.shields.io/badge/status-competition%20open-f2a900"> <a href="https://github.com/guptaaditya746/generalist-gaming-agent/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/guptaaditya746/generalist-gaming-agent/actions/workflows/ci.yml/badge.svg"></a> <img alt="python: 3.10+" src="https://img.shields.io/badge/python-3.10+-3776ab"></p>

<p align="center"><img src="docs/figures/kaggle_fingerprint.png" alt="How often each method found the ship in a real practice game, in two runs" width="90%"></p>

**TL;DR.** Press left and right in a fixed rhythm and see which object moves in time with it. In one real practice game this found the ship in 11 of 16 tries,
and in 10 of 16 when I repeated it with new rhythms. With a shuffled rhythm, the control, it was 2 of 16 both times. **The idea works in this one game.**
I have not shown that it wins points, or that it works in other games. On a made-up game I show where it fails.

**Preparing for an interview?** Read [NOTES.md](NOTES.md): every idea with a picture, results, failures, questions with answers.

## The problem

The [competition](https://www.kaggle.com/competitions/generalist-gaming-agent) asks for one agent that plays 32 browser games, 28 of them unknown. It sees only the screen and a short
text. The game does not wait while it thinks. Before an agent can steer, it must know **which thing on the screen it controls**.

## Results

### Finding the player in a real practice game

One *try* (a "window") is eight key presses, less than two seconds. *Found* means: at most 70 pixels away from the ship, on a screen 1,600 pixels wide.

| Method | First run | Repeat, new rhythms | Middle error, first run |
| :-- | --: | --: | --: |
| **Every picture, our keys** | **11 of 16** | **10 of 16** | 28 pixels |
| Every picture, shuffled keys (control) | 2 of 16 | 2 of 16 | 365 pixels |
| One picture per key, our keys | 4 of 16 | 3 of 16 | 335 pixels |
| One picture per key, first press only | 5 of 16 | 3 of 16 | 292 pixels |
| One picture per key, shuffled keys (control) | 1 of 16 | 1 of 16 | 593 pixels |

- **The rhythm matters.** Same pictures, same tracks, only the order of the keys is shuffled: 11 against 2. In no window did the control win alone.
- **The first version failed.** With one picture per key press it found the ship in 5 of 20 windows, and a single key press did about as well (4 of 20).
- **I do not know which change helped.** The better version uses every picture, but it also tracks backwards and scores neighbours together. These were not tested one by one.
- **Limits.** One game, and both runs begin with the same scene. The "truth" is a colour detector, not a person. In 6 of 22 windows of each run there was no label,
  and these were left out. The windows are not independent, so the intervals in the chart are only rough.

### Noticing that a key does nothing: no answer yet

A second idea remembers which view followed which key, and warns when a key keeps leading nowhere. In one scripted walk through a maze game it gave three warnings, all while the player stood still.
That sounds good, but the player stood still in 123 of 149 checked steps. **Three random warnings would all land there 56% of the time.** So this test proves nothing.
All five settings I tried also gave the same three warnings.

### What is not my result

My only submission is another author's **unchanged** public notebook ([GGA Agent 0.429](https://www.kaggle.com/code/ozertuu/gga-agent-0-429) by ozertuu), sent as a reference point.
It scored 0.384 on the public board. **That is not my work, and my own ideas have no competition score.** [Whose code is what](docs/notebooks.md).

Saved numbers and how to rebuild them: [results/](results/README.md).

## See it on one example

**A made-up game, written for this repo. Not a competition game.** Nine identical dots move around. One of them obeys the keys, after a short delay, and keeps rolling
when the key is released. Which one?

```mermaid
flowchart LR
    A["Press a rhythm<br/>left right left ..."] --> B["Follow every dot<br/>on the screen"]
    A --> C["Predict: how would<br/>an obeying dot move?"]
    B --> D["Compare each dot<br/>with the prediction"]
    C --> D
    D --> E["Best match<br/>= probably me"]
    E --> F{"Do other rhythms<br/>fit as well?"}
    F -->|no| G["Sure"]
    F -->|yes| H["Not sure"]
```

![Nine dots, their speeds, and their match with the keys](results/demo/example.png)

1. **Follow the dots.** Only the screen is used. The positions inside the game stay hidden.
2. **Predict.** The dashed line is an object that obeys our keys with a delay and then coasts.
3. **Compare.** Dot 9 matches with a correlation of 0.91. The next best has 0.66.
4. **Ask for proof.** Eight presses, half left and half right, can be ordered in 70 ways. Only 2 of the 70 fit any dot this well (3%), and ours is one of them. So the agent says "sure".

### Many random worlds, and where it fails

<p align="center"><img src="docs/figures/worlds.png" alt="Share of made-up worlds in which the player is found, for six kinds of world" width="90%"></p>

| Made-up world | Found | Shuffled keys | Says "sure" |
| :-- | --: | --: | --: |
| Normal, 8 other dots | **88%** | 10% | 56% |
| The camera follows the player | **98%** | 20% | 58% |
| Crowded, 24 other dots | 64% | 6% | 48% |
| One dot copies the player | 56% | 10% | 64% |
| Weak keys | 40% | 6% | 8% |
| The reaction comes later than the agent expects | 4% | 9% | 7% |
| No player at all | | | 6% |

<sub>200 random worlds per row. All numbers with intervals: [demo.json](results/demo/demo.json).</sub>

- **"Sure" is worth something.** In the normal world the agent was right in 108 of the 111 cases where it was sure.
- **But not everywhere.** With weak keys it was right in only 6 of 17 sure cases, with a late reaction in 0 of 14.
- **It rarely invents a player.** With no player on the screen it says "sure" in 6% of the worlds. About 5% is what the rule allows.
- **A copycat fools it.** Then it is sure in 128 worlds and right in only 69 of them. A dot that repeats our moves has the same rhythm, so this test cannot separate the two.

### Can a small network do better?

I wrote the rule for success first, then trained a small network on a GPU for ten minutes, on millions of random made-up worlds. It sees the speed of every dot and our keys, and points at one dot, or at "nobody".

<p align="center"><img src="docs/figures/learned.png" alt="The learned network against the hand-written rule in nine kinds of made-up world" width="100%"></p>

- **It passed the rule:** it finds the player in 86% of 3,000 new worlds, against 67% for the hand-written rule. That is +19 points [+18, +21]. At least +2 was needed.
- **The rule had help.** I first let it search longer delays. That alone gave it +8 points, mostly by repairing the late reaction (4% to 81%).
- **"Sure" got better:** the network is sure in 72% of the worlds and then right in 96%. For the rule with more delays it is 37% and 87%.
- **It mostly uses our keys.** Told the wrong keys, it finds the player in only 17% of the worlds. With weak keys it still finds 39%, so there it also uses something else.
- **It has a home advantage.** The test worlds follow the same kind of rules as the training worlds. In training, the copycat is always two pictures late, just as in the test.
- **Rules it never saw:** it breaks on two of three, 18% with a very late reaction, 11% with reversed keys. The hand-written rule breaks there too. With almost no coasting it still works (94%).

**This is a made-up game.** It does not show that the network works in a real one.

The loss curves and scores are also on a [Weights & Biases dashboard](https://wandb.ai/aditya_wandb/generalist-gaming-agent) (private, needs the owner's login). `scripts/log_wandb.py` sends them there.

## Try it in one minute

No download, no GPU, no Kaggle account. About 20 seconds after the install, on 4 CPU cores.

```bash
pip install -e ".[demo]"
python scripts/demo.py                               # the example and all random worlds
python scripts/demo.py --example --seed 0            # a world where it is wrong
python scripts/demo.py --example --world copycat     # a world with a copycat
```

```
Keys:    left left left right left right right right
Answer:  dot 3 of 8, match 0.93, p = 0.071: not sure
Truth:   wrong
```

## Quick start

```bash
pip install -e ".[dev]"
ruff check . && pytest -q            # CPU only
python scripts/make_figures.py       # charts from the saved results
pip install -e ".[learn]" && python scripts/learned_player.py    # train the network again: needs a GPU, about 12 minutes
```

## Layout

```
NOTES.md               interview notes: ideas, results, limits, questions
src/gaming_agent/
  fingerprint          the main idea: match object speeds with the key rhythm
  learned              the small network, and the made-up worlds on the GPU
  tracking             find dots in a picture, follow them back in time
  world                the made-up game with identical dots
  stall, maze          notice when a key does nothing; made-up mazes to test it
  stats                intervals and two exact tests
scripts/               demo, charts, summary of the Kaggle outputs, upload to W&B
results/               saved numbers behind this page
tests/                 also check that this page matches results/
docs/                  experiment log, research plan, eight long shots, whose code is what
```

## Status and limits

- **Competition open until 1 March 2027.** Most ideas in the [research plan](docs/research-plan.md) and the [eight long shots](docs/long-shots.md) are not tested.
- **The code here is a new, simpler version.** The real results come from my Kaggle notebooks, which used OpenCV to track points. This code has never seen a real game.
- **Two versions of a public agent with my changes** were only started for about half a minute of play. They show that nothing crashes, not that anything improves.
- **Sharing.** The rules forbid sharing competition code privately outside a team while the competition runs. Public sharing with all participants is allowed.
- No competition files, pictures or recordings are in this repo.

> A learning project: one small question, tested with a control, and reported with its limits.
