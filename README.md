[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/qx45624sa/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/qx45624sa/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# The World in One Day — Sunday 6 December 2026

A program that sums up the world's news of Sunday 6 December 2026 in
one image. It reads 23 real, sourced stories from `data.json` and draws
a 1024x1024 PNG: a world map with a numbered marker per story, a lead
story with two sentences of sourced fact, and the stories grouped into
five sections — War & Security, Politics & Diplomacy, Economy &
Technology, Climate & Science, and Sport, Culture & Society. Every
story on the page names its source and its date.

![The world in one day, Sunday 6 December 2026](output/entry.png)

## The day in brief

- **War & Security:** gunmen seize hostages at the Reko Diq mine in
  Pakistan, killing eight; Russian strikes kill 12 across Ukraine and
  target the Kaniv dam; Iran blames US friendly fire for the F-16 lost
  over the Strait of Hormuz; a new storm floods 12 displaced camps in
  Gaza; the US Army prepares its first military execution in 65 years
  at Fort Hood.
- **Politics & Diplomacy:** Gambians vote with marbles as Barrow seeks
  a third term; the EU approves 10 billion euros in arms for Ukraine;
  Washington proposes trilateral talks before Christmas; Modi joins
  India's police chiefs on the final day of their conference.
- **Economy & Technology:** Indonesia shows a $194 billion pipeline at
  the New Asia Forum in Bali; SpiceJet grounds scheduled flights for
  six days; an Indian-flagged tanker is hit off Fujairah and all 33
  crew are safe.
- **Climate & Science:** damaging winds sweep Tasmania; a magnitude
  3.3 aftershock rattles Southern California; the outback heads for
  46C.
- **Sport, Culture & Society:** Chelsea thrash Liverpool 3-0, Villa
  fight back from 3-0 to draw 3-3, the Sixers win the WBBL title by
  one wicket, and Sydney gathers at Bondi for the We Are One concert.

## Run it

```sh
python3 main.py
```

Python 3.13, standard library only — no network, no extra packages.
Writes `output/entry.png` (1024x1024, under 1 MiB). Running it twice
produces a byte-identical file. Set `MAKEFUN_OUTPUT_DIR` to choose a
different output directory.

## Sources

Every story's source, URL and publish date are in `data.json` and
listed in full in `NEWS.md`.
