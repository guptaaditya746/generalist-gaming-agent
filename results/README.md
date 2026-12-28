# Results

Every result in `README.md` and `NOTES.md` comes from a file here. A test compares them.

| File | What it holds | Real or made up | Rebuild with |
|---|---|---|---|
| `kaggle/fingerprint.json` | Three runs of the movement fingerprint: hits, medians, paired counts | **real**, one practice game | `scripts/summarise_kaggle.py` |
| `kaggle/stall_audit.json` | The maze audit at five thresholds, as printed by the notebook | **real**, one scripted walk | same |
| `kaggle/smoke_tests.json` | Start-up times and accepted actions of three agent runs | **real**, but no scores | same |
| `kaggle/reference_baseline.json` | Public score of **another author's** unchanged notebook | **real**, not my work | same |
| `demo/demo.json` | 200 random worlds of each kind, and the stall detector in 20 mazes | made up | `python scripts/demo.py --out results/demo` |
| `demo/example.png` | The example picture | made up | same |
| `learned/learned.json` | A small network against the hand-written rule, 500 new worlds of each of ten kinds | made up | `python scripts/learned_player.py` (GPU, about 12 minutes; the numbers will differ a little) |

`scripts/summarise_kaggle.py FOLDER` needs the downloaded outputs of the private notebooks. They stay private: only counts and medians are stored here, no game pictures, recordings or code.

**Made-up results: what was fixed in advance?** The rules of the normal world were my first try and were not changed after seeing results. I did correct the method during development: the version that uses every
4th picture first expected too coarse a movement. The example picture uses seed 1, because it shows the idea clearly. Seed 0 fails, and that picture is in `NOTES.md`.
