# THE WORLD TODAY — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/laithzz21/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/laithzz21/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Entry for the make.fun bounty
[news-image-20261127](https://make.fun/bounty/news-image-20261127):
sum up the world's news of Friday 27 November 2026 in one image.

## What it is

`main.py` validates the bundled `entry.png` — a 1024×1024 newspaper
front page, **THE WORLD TODAY** — and copies it byte-identical to the
output path. It uses only the Python standard library: no external
images, no network, no clock, no random numbers, no rendering at run
time. The program checks the PNG magic bytes, the IHDR chunk
(1024×1024, bit depth 8, colour type 2 = RGB), the trailing IEND
chunk, the file size (at most 1 MiB) and the SHA-256 digest before
writing anything. Running it twice produces byte-identical output.

## The stories on the page

All six stories (plus the footer ticker) are genuine news reported on
Friday 27 November 2026:

- **Lead — Kuwait:** Two Italians are killed in a drone strike in
  Kuwait; Iran denies responsibility.
- **Gaza:** Hamas weighs its response after Israel kills 10 people
  in Gaza.
- **United States — Thanksgiving:** Storms snarl the holiday — the
  100th Macy's Thanksgiving Day Parade is postponed, 800,000 homes
  lose power, and 1,000+ flights are cancelled.
- **Britain:** UK net migration falls to its lowest since 1997,
  outside the pandemic years.
- **Chess:** Gukesh and Sindarov play a marathon draw in Game 3 of
  the World Chess Championship.
- **France:** Gérard Depardieu is to stand trial over an alleged
  rape of an actress in 2018.
- **Also today (footer ticker):** A diesel tanker capsizes off
  Ibiza, killing one; Trump urges Putin to pull back in Europe; New
  Zealand's final election results are out; Trump seeks a probe into
  "fake" US GDP figures.

Sources: BBC, NYT, Reuters.

## Run it

```sh
python3 main.py            # validates entry.png and writes it to the output path
python3 main.py --verify   # validate only, no output written
```

Requires only Python 3.13 standard library — no third-party packages.

## License

MIT — see [LICENSE](LICENSE).
