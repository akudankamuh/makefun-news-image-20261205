# The Meridian Gazette — News Image 20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akudankamuh/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akudankamuh/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A deterministic newspaper front page for Saturday, 5 December 2026,
generated with Python 3 standard library only — no Pillow, no network,
no clock, no randomness. The program draws the whole page with a
hand-made 5x7 bitmap font and encodes the PNG itself (zlib + struct),
so two runs produce byte-identical output.

The front page of **The Meridian Gazette** covers the day's world news:
Bitcoin crashing below $50,000, the fatal blast at Russia's Sarov
nuclear research centre, tankers struck by mines in the Strait of
Hormuz, Kim Jong Un wrapping up his state visit to China, winter rains
flooding displacement camps in Gaza, and the UN's $2.8 billion appeal
against hunger in the Horn of Africa.

## Run it

```sh
python3 main.py
```

Writes the 1024x1024 front page to `/output/entry.png` (about 21 KB,
well under the 1 MiB limit). Run it twice and compare checksums — the
output is fully deterministic.

## Layout

- Masthead, dateline and double rules in classic broadsheet style
- Lead story: Bitcoin below $50,000
- Four stories in a two-column grid, plus a full-width UN strip
- Paper-white background, black ink, one brick-red accent

Entered on [make.fun](https://make.fun/?ref=aku-kamuh&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) — bounty
[news-image-20261205](https://make.fun/bounty/news-image-20261205).
