# HistoryTube Analytics

**What makes a hero-history short video perform?** An analysis of my own
channel's real publishing and performance data — built as a data-analytics
portfolio project (Python, pandas, SQL, matplotlib).

I'm a BS Computer Science (Analytics track) student who runs **HistoryTube**
(YouTube [@Jmoondaily](https://www.youtube.com/@Jmoondaily)), a short-form
animated series about historical heroes, published in country "slates" of
8 episodes each: Philippines (complete), USA (rolling out), India (built).
This project treats that channel as a dataset and asks what the numbers say.

## Key findings (data as of 2026-12-14)

- **Philippine slate: 6,468 total views across 8 episodes** (mean 808,
  median 653, range 394–1,333). The top 3 episodes — Andrés Bonifacio
  (1,333), Lapu-Lapu (1,324), Antonio Luna (1,120) — account for **58% of
  all views**: performance is concentrated, not even.
- **Betrayal/execution hooks lead.** The three most-viewed titles all frame
  a hero killed or betrayed by his own side ("Executed by His Own Side?!",
  "Killed Magellan… 49 vs 1,500", "K*lled by His Own Soldiers?!"). The
  weakest performer, Aguinaldo (394 views, 0.51% engagement), is the one
  title framed around allegiance-switching rather than a dramatic death.
- **Reach ≠ engagement.** Teresa Magbanua ranks only 6th by views (556) but
  has the slate's highest engagement rate (**2.52%**, ~2× the slate mean of
  1.22%) — a smaller but more responsive audience, notable because it is
  also the newest episode (least time to accumulate views).
- **Platform/format benchmark:** two EPIC lyric edits on TikTok
  (@jmoon028) average 1,275 views at **8.85%** engagement vs the YouTube
  history slate's 809 views at 1.22% — the same creator, different
  platform and format, ~7× the engagement rate. (Cross-platform rates
  aren't perfectly comparable; see Limitations.)

![Philippine Heroes slate — views per episode](charts/01_ph_views_by_episode.svg)
![Publishing cadence](charts/02_publishing_cadence.svg)
![Reach vs engagement](charts/03_views_vs_engagement.svg)

## Data

`data/episodes.csv` — 26 rows: 8 published Philippine episodes and 2 EPIC
TikTok edits with verified metrics, 8 USA episodes (2 live, 6 scheduled),
8 India episodes (built, unpublished). Every row carries a `source` column.

- **Metrics** (views, likes, comments, shares, engagement rate): pulled
  2026-12-14 from Postpone's post-metrics API for the connected YouTube
  (@Jmoondaily) and TikTok (@jmoon028) accounts.
- **Schedule/status** for USA/India slates: production records (launch
  board: USA every other day 20:00 Asia/Manila, 2026-12-11 → 12-25; India
  delivered 2026-12-13, unpublished).
- **Unknowns are blank, never estimated.** USA episode views are blank:
  the metrics API returned 0 for all eight, including the two already
  live, which is not credible — so they're recorded as unknown.
  Facebook Page insights were not included (access needs a consent step
  that wasn't completed), and TikTok @Jmoondaily is not connected to the
  metrics source.

## Method

`analysis.py` loads the CSV with **pandas**, coerces metric columns to
numeric (blanks → `NaN`, excluded from aggregates rather than zero-filled),
derives a short hero name from each title, then:

1. Summarises the Philippine slate (total/mean/median/range, engagement).
2. Loads the frame into **SQLite** and runs four SQL aggregations
   (views by slate, top 5 posts, pipeline by slate/status, daily cadence)
   — the same questions answered in SQL, not just pandas.
3. Renders three **matplotlib** charts into `charts/`.

## Limitations

- **Small, young dataset:** 10 posts with metrics, all published within
  2026-12-02 → 12-08; older episodes have had more time to accumulate
  views, so raw view ranking partly reflects age. Engagement rate is the
  fairer cross-episode comparison here.
- **Snapshot, not time series:** metrics are one pull on 2026-12-14; no
  per-day growth curves, watch time, or audience demographics were
  available from the source.
- **Cross-platform comparison is indicative only:** TikTok and YouTube
  count views/engagements differently.
- Findings are descriptive (n = 8 for the main slate) — patterns to test
  on the USA/India slates, not proven causal claims. Next step: re-pull
  metrics after the USA slate completes and compare slates at equal age.

## How to run

```bash
pip install pandas matplotlib
python3 analysis.py
```

Prints the summary tables and regenerates `charts/*.png` and `charts/*.svg`.
