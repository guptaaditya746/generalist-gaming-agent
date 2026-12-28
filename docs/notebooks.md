# The Kaggle notebooks: whose code is it?

The experiments ran in private Kaggle notebooks. This table separates my part from the work of others. It comes from comparing the saved notebooks with each other. That the baseline equals the public original (all 21 code cells) was checked on 26 December and is taken from my notes.
**No third-party code is in this repo.** `src/` was written new for this repo.

| Notebook | Code by others | My part | Finished? |
|---|---|---|---|
| `gga-public-baseline-copy` | Everything: [GGA Agent 0.429](https://www.kaggle.com/code/ozertuu/gga-agent-0-429) by ozertuu and the authors credited there | Nothing except a title note | Yes. The only submission |
| `gga-movement-fingerprint` (E08) | Start-up cell (nihilisticneuralnet); colour detector used for the label (huikang, through ozertuu) | Key patterns, matching, shuffled control, first-press rival, evaluation | Yes |
| `gga-dense-fingerprint` (E08b) | As above | Adds tracking through every picture, backwards in time | Yes |
| `gga-fingerprint-holdout` | As above | Same as E08b, one line changed: new key patterns | Yes |
| `gga-recurrence-audit` | Start-up cell; maze reader used for the label (huikang, through ozertuu) | Map of views and keys, hint rule, test at five thresholds | Yes |
| `gga-transition-experiments` | The whole agent (ozertuu and credited authors) | The same map of views, connected to the agent | Yes, smoke test only |
| `gga-evidence-ledger` | The whole agent | A list of predictions and later reviews in the prompt | Yes, smoke test only |
| `gga-predictive-coach` | The whole agent | One extra instruction in the prompt | The model started. No game was played |
| `gga-runner-preflight` | Start-up cell | A short check that a game starts | Yes |

**Licences.** The saved notebooks do not state a licence, so I do not know the terms of the code by others. That is one more reason not to copy it here. The competition's own data and
practice games are under the MIT licence. They are not in this repo either.
