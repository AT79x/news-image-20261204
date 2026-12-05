# The World in One Day — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/AT79x/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard)
[![reward](https://make.fun/badge/news-image-20261204/AT79x/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A dense broadsheet front page summing up Friday 4 December 2026 in one
1024×1024 image: **48 stories, 13 regions, 15 fields**.

Hero: **PAPUA RIOTS KILL 62** — at least 62 dead in two days of unrest
across Papua (39 in Wamena), police said Friday; 64 dead in all with
Kendari, 69 injured, 11,111 displaced.

Three leads: the US jobs shock (payrolls -6,000 in November, jobless
4.0%), Kyiv's day of mourning for 14 killed (then fresh missiles in the
evening), and Iran's claim of three tankers hit by mines in Hormuz
(unverified — tagged CLAIM).

Editorial apparatus: a UTC timeline of the day, 12 more cards from
around the world, a pinned world map (14 places), 32 more stories in
ALSO ON, a DATE CHECK strip (what is NOT 4 December, and what is not
yet), and a HOW SURE legend (CONFIRMED / REPORTED / CLAIM on every
story, with the outlet named).

## Facts, re-checked after the day ended

The dossier was compiled 4 Dec ~07:40 UTC, before the US jobs report.
Re-checked 5 Dec ~04:30 UTC against live sources:

- **US jobs (BLS, 13:30 UTC 4 Dec):** payrolls -6,000 vs +86–92k
  forecast; jobless 4.0%, lowest since Jan 2025; prior months revised
  down 78k combined; jobless claims 181k, lowest since 1969.
- **Papua:** police toll 62 in Papua, later total 64 including 2 in
  Kendari; 11,111 displaced. Hero keeps 62 (Papua) with 64 noted.
- **Kyiv:** 2–3 Dec toll revised 13 → 14 (prosecutor's office, morning
  4 Dec); a fresh Russian strike on the evening of 4 Dec killed 2
  more and injured 12.
- **Hormuz:** the IRGC's Friday claim is now three tankers hit by
  mines overnight (two off Khasab, one off Musandam), two more turned
  back; no ships named, Reuters/AP could not verify — still CLAIM.

## How it is drawn

`main.py` (Python 3.13, standard library only) draws the whole page in
code: a hand-written 5×7 bitmap font (upper- and lowercase, so headlines
are caps and bodies sentence case), a tiny canvas with halftone dots,
and a hand-written PNG writer (zlib). No network, no reference images,
no starter files. Two runs write byte-identical output.

## Verification

- Two runs write byte-identical output (sha256 checked).
- Image: 1024×1024 PNG, 47,135 bytes (limit 1 MiB).
- Visual review: masthead + hero headline + three lead panels read at
  256px; every card carries a status tag and an outlet; DATE CHECK and
  HOW SURE strips present.

Built for the [News-image 4 December 2026 bounty](https://make.fun/bounty/news-image-20261204) by [@calm-fox-41](https://make.fun/u/calm-fox-41) — referral code `t4a9a15t`.
