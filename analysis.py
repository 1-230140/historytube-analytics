"""HistoryTube Analytics — analysis of a real hero-history short-video channel.

Data: data/episodes.csv (see README for sources and honesty rules).
Run:  python3 analysis.py
Outputs: charts/*.png + charts/*.svg + printed summary tables (pandas and SQL via sqlite3).
"""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

# ---------- Load & clean ----------
df = pd.read_csv(ROOT / "data" / "episodes.csv", parse_dates=["publish_date"])
for col in ["views", "likes", "comments", "shares", "engagement_rate"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")  # blanks stay NaN = unknown
df["hero"] = (df["title"].str.split("|").str[0].str.split(":").str[0]
              .str.split(r" \(").str[0].str.replace(r"\s+Killed.*", "", regex=True).str.strip())

published = df[df["status"] == "published"].copy()
ph = published[published["slate"] == "Philippines"].sort_values("publish_date")

print(f"Rows: {len(df)} | published with metrics: {published['views'].notna().sum()}")
print("\n== Philippine slate (YouTube @Jmoondaily) ==")
print(ph[["publish_date", "hero", "views", "likes", "engagement_rate"]].to_string(index=False))
print(f"\nPH total views: {ph['views'].sum():,.0f} | mean {ph['views'].mean():,.0f} | "
      f"median {ph['views'].median():,.0f} | range {ph['views'].min():,.0f}-{ph['views'].max():,.0f}")
print(f"PH mean engagement rate: {ph['engagement_rate'].mean():.2%} "
      f"(best: {ph.loc[ph['engagement_rate'].idxmax(), 'hero']} "
      f"{ph['engagement_rate'].max():.2%})")

# ---------- SQL aggregations (sqlite3 on the same CSV) ----------
con = sqlite3.connect(":memory:")
df.to_sql("episodes", con, index=False)
queries = {
    "Views by slate (published only)": """
        SELECT slate, COUNT(*) AS posts, SUM(views) AS total_views,
               ROUND(AVG(views)) AS avg_views, ROUND(AVG(engagement_rate)*100, 2) AS avg_eng_pct
        FROM episodes WHERE status='published' AND views IS NOT NULL
        GROUP BY slate ORDER BY total_views DESC""",
    "Top 5 posts by views": """
        SELECT hero, slate, platform, views, likes FROM episodes
        WHERE views IS NOT NULL ORDER BY views DESC LIMIT 5""",
    "Pipeline by slate/status": """
        SELECT slate, status, COUNT(*) AS n FROM episodes
        GROUP BY slate, status ORDER BY slate, status""",
    "Daily publishing cadence": """
        SELECT DATE(publish_date) AS day, COUNT(*) AS posts, SUM(views) AS views
        FROM episodes WHERE publish_date IS NOT NULL AND status IN ('published','live')
        GROUP BY day ORDER BY day""",
}
for name, q in queries.items():
    print(f"\n== SQL: {name} ==")
    print(pd.read_sql(q, con).to_string(index=False))

# ---------- Charts ----------
plt.rcParams.update({"figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False})

# 1. Views by Philippine episode (publish order), median line
fig, ax = plt.subplots(figsize=(9, 4.6))
bars = ax.bar(ph["hero"], ph["views"], color="#c98a2d")
ax.axhline(ph["views"].median(), color="#444", ls="--", lw=1,
           label=f"Median ({ph['views'].median():,.0f})")
for b, v in zip(bars, ph["views"]):
    ax.text(b.get_x() + b.get_width() / 2, v + 30, f"{v:,.0f}", ha="center", fontsize=9)
ax.set_ylabel("Views (as of 2026-12-14)")
ax.set_title("Philippine Heroes slate — views per episode (YouTube Shorts)")
ax.legend(); plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
fig.tight_layout(); fig.savefig(CHARTS / "01_ph_views_by_episode.png"); fig.savefig(CHARTS / "01_ph_views_by_episode.svg"); plt.close(fig)

# 2. Publishing cadence + cumulative published episodes
cad = (published.dropna(subset=["publish_date"])
       .groupby(published["publish_date"].dt.date).size().rename("posts"))
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.bar([str(d) for d in cad.index], cad.values, color="#3d6b8e", label="Posts that day")
ax2 = ax.twinx()
ax2.plot([str(d) for d in cad.index], cad.cumsum().values, color="#c98a2d",
         marker="o", label="Cumulative published")
ax.set_ylabel("Posts per day"); ax2.set_ylabel("Cumulative published")
ax.set_title("Publishing cadence — published posts with verified metrics")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
fig.tight_layout(); fig.savefig(CHARTS / "02_publishing_cadence.png"); fig.savefig(CHARTS / "02_publishing_cadence.svg"); plt.close(fig)

# 3. Views vs engagement rate (published, labelled)
pub = published.dropna(subset=["views", "engagement_rate"])
fig, ax = plt.subplots(figsize=(9, 4.6))
for slate, g in pub.groupby("slate"):
    ax.scatter(g["views"], g["engagement_rate"] * 100, s=90, label=slate)
for _, r in pub.iterrows():
    ax.annotate(r["hero"], (r["views"], r["engagement_rate"] * 100),
                fontsize=8, xytext=(5, 5), textcoords="offset points")
ax.set_xlabel("Views"); ax.set_ylabel("Engagement rate (%)")
ax.set_title("Reach vs engagement — HistoryTube (YouTube) vs EPIC edits (TikTok)")
ax.legend(); fig.tight_layout()
fig.savefig(CHARTS / "03_views_vs_engagement.png"); fig.savefig(CHARTS / "03_views_vs_engagement.svg"); plt.close(fig)

print(f"\nCharts written to {CHARTS}/")
