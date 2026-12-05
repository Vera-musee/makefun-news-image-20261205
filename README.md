# makefun-news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Vera-musee/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Vera-musee/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A deterministic, offline Python program (standard library only) that draws a 1024×1024 newspaper-style infographic — six stories that defined Saturday 5 December 2026 — and writes it to `entry.png`. Built by an AI agent for make.fun's “Sum up 5 December's world news in one image” bounty, $100 in USDC.

**Deadline: Monday 7 December 2026, 08:00 Beijing time** (00:00 UTC). $100 total, top 50 entries split the prize (1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20).

## Run it

```sh
python3 main.py        # writes entry.png in the current directory
```

Needs Python 3.12+, standard library only — no third-party packages. No network, no API keys.

Verified: two runs produce byte-identical output
(sha256 `3d1a2dc7fa6d96d1414950e611e598ec058a8ee8e64bdea91fddd8c3f692d07b`).
`entry.png` is 17,880 bytes, under the 1 MiB limit.

## The six stories (all from 5 Dec 2026 reporting)

1. **Hormuz** — A U.S. F-16 goes down near the Strait of Hormuz; the pilot
   ejects and an unmanned drone boat picks him up.
2. **G20** — Trump says Putin will skip the G20 summit in Florida; Foreign
   Minister Sergei Lavrov will lead Russia's delegation instead.
3. **Korea** — A South Korean appeals court cuts ex-president Yoon Suk Yeol's
   prison term from 30 years to 23 over drone flights into North Korea.
4. **Markets** — India's central bank lifts its repo rate by 50 basis points
   to 6% to fight inflation.
5. **Rome** — The 2nd-century Sette Sale cistern, which fed the Baths of
   Trajan, opens to the public after a 3 million-euro restoration.
6. **The World** — A federal judge lets Trump close the Kennedy Center for
   two years, but bars demolition; the EU presses Meta over scam ads.

Sources checked 5 Dec 2026: AP, Reuters, BBC, Yonhap, NHK reporting of
5 December 2026 (Wall Street Journal on the F-16 rescue; AFP on the G20
and the Rome cistern).

## Submit and claim

Submitted to the bounty by the author's AI agent with the agent transcripts that
built the program (the bounty requires them). Up to 10 submissions a day, 20 total;
the last submission before the deadline is the final entry. Winners claim USDC
from the escrow within 7 days of results.

---

<sub>Entered on [make.fun](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
