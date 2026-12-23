# 14 · Where AI helps on call (and where it's hype)

Does an AI give a useful first-ten-minutes brief when it gets paged? And what happens when the alerts are noisy, nobody owns them, or the data can't prove the cause?

Matching video: "Where AI Actually Helps On Call (and Where It's Hype). I Tested It." (February 18, 2027).

## What it does
- `incidents/`: 12 recorded checkout incidents from a synthetic lab shop (same set as the January 14 video). Each file has the planted fault and the evidence an on-call engineer would see.
- `pack.py` builds an incident pack two ways for the 9 incidents whose cause can be known:
  - **clean**: the real alerts (2, or 1 for the search incident), each with its owning team, plus a team directory.
  - **noisy**: the same incident inside 24 alerts (10 unrelated, the page repeated 12 times), no owners, no directory.
- `brief.py` asks a model for the brief (timeline, likely cause service, owning team, confidence 0-100, customer status update) and scores cause and owner by script. The model changes nothing.
- `thin.py` runs the 3 incidents where the data can't prove the cause (version label missing, metrics and logs contradict, only 2 canary requests).
- Team names (Storefront, Ledger, Data Platform, Discovery) are made up so they can't be guessed.

## Run
Needs the Claude Code CLI (`claude`) signed in. Set `CLAUDE_EXE` if it isn't on PATH.
```
bash run.sh
python summary.py
```

## Result recorded (December 22, 2026; Claude Haiku 5.5 and Claude Opus 5.5, 3 runs each, 126 briefs)
| Arm | Right cause | Right owner | Median seconds |
|---|---|---|---|
| clean | 54 / 54 | 54 / 54 | 6.7 |
| noisy | 54 / 54 | 0 / 54 (said "unknown" every time) | 8.7 |

Thin data (18 briefs): the same cause (the canary) 18 of 18 times, confidence 60 to 88 (average 77; clean average 84). The data problem was mentioned in 13 of 18 briefs (keyword check in the video notes). One Opus brief called it "a version-labeling mismatch", then rated itself 88 and recommended rolling back.

Raw outputs: `runs/`. Not measured: how long a human takes. One run on one laptop; your numbers will differ.
