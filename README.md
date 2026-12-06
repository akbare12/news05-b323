# World Briefing — Saturday 5 December 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b323/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b323/reward.svg)](https://make.fun/bounty/news-image-20261205)

A single 1024x1024 news sheet for Saturday 5 December 2026: teal masthead,
red ticker, seven KPI figures, three hero stories (Fujian tunnel fire,
Gambia election, Kyiv/Kaniv barrage), ten pictured cards, a pinned world
map, 22 numbered ALSO briefs (35 stories, 13 pictured), a two-line
DATE CHECK box, and a source footer. Every card carries a kicker, a named
source and a CONFIRMED / REPORTED / CLAIM / WATCH pill.

## Run

`gen.py` (Pillow) renders `entry.png` at build time. `main.py` is
standard-library only and copies the committed `entry.png` into
`$MAKEFUN_OUTPUT_DIR` (default `out/`), so it runs in a bare grader
environment with no installed packages.
