"""Draw the figures used in the README and the two-page summary."""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from build_db import ROOT

RESULTS = ROOT / "reports" / "results"
FIGURES = ROOT / "reports" / "figures"
ON_TIME, LATE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": GRID, "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlepad": 14,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", dpi=200)
    plt.close(fig)


def legend(ax, **kwargs):
    ax.legend(frameon=False, labelcolor=INK, **kwargs)


def reviews_by_lateness():
    df = pd.read_csv(RESULTS / "11_reviews_by_lateness.csv")
    labels = [t[3:].replace(" early", "\nearly").replace(" late", "\nlate") for t in df["timing"]]
    colors = [LATE if "late" in t else ON_TIME for t in df["timing"]]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(labels, df["avg_review"], color=colors, width=0.6)
    for i, v in enumerate(df["avg_review"]):
        ax.text(i, v + 0.08, f"{v:.1f}", ha="center")
    ax.set(ylim=(0, 5), ylabel="Average review (out of 5)",
           title="Reviews collapse once a parcel is 4 or more days late")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (ON_TIME, LATE)]
    legend(ax, handles=handles, labels=["On time", "Late"], loc="upper right")
    save(fig, "reviews_by_lateness")


def same_wait():
    df = pd.read_csv(RESULTS / "12_same_wait_late_vs_on_time.csv")
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for is_late, color, label in ((False, ON_TIME, "Arrived by the promised date"),
                                  (True, LATE, "Arrived after it")):
        d = df[df["is_late"] == is_late]
        ax.plot(d["wait_from_days"], d["avg_review"], color=color, lw=2, marker="o", ms=7, label=label)
    waits = sorted(df["wait_from_days"].unique())
    ax.set_xticks(waits, [f"{w}-{w + 4}" for w in waits])
    ax.set(ylim=(1, 5), xlabel="Days from order to delivery", ylabel="Average review (1 to 5)",
           title="For the same wait, a missed promise costs over a star")
    legend(ax, loc="lower left")
    save(fig, "same_wait")


def repeat_rate():
    r = json.loads((RESULTS / "stats.json").read_text())["retention_180d"]
    fig, ax = plt.subplots(figsize=(7, 2.6))
    for y, (key, label, color) in enumerate((("late", "Late first order", LATE),
                                             ("on_time", "On-time first order", ON_TIME))):
        rate, (lo, hi) = r[key]["rate"] * 100, [x * 100 for x in r[key]["ci"]]
        ax.plot([lo, hi], [y, y], color=color, lw=2)
        ax.plot(rate, y, "o", color=color, ms=9)
        ax.text(hi + 0.08, y, f"{rate:.1f}%  ({r[key]['came_back']:,} of {r[key]['customers']:,})", va="center")
    ax.set_yticks([0, 1], ["Late first order", "On-time first order"], color=INK)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.set(xlim=(0, 4), ylim=(-0.5, 1.5), xlabel="Ordered again within 180 days (%), with 95% interval",
           title="Hardly anyone comes back, late or not")
    save(fig, "repeat_rate")


def monthly_late_rate():
    df = pd.read_csv(RESULTS / "15_monthly.csv", parse_dates=["purchase_month"])
    rate = df["late_rate"] * 100
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.plot(df["purchase_month"], rate, color=LATE, lw=2)
    for month in ("2017-11-01", "2018-03-01"):
        i = df.index[df["purchase_month"] == month][0]
        ax.plot(df["purchase_month"][i], rate[i], "o", color=LATE, ms=8)
        ax.annotate(f"{df['purchase_month'][i]:%b %Y}: {rate[i]:.0f}%", (df["purchase_month"][i], rate[i]),
                    xytext=(-8, 4), textcoords="offset points", ha="right")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set(ylim=(0, 22), ylabel="Orders delivered late (%)", xlabel="Month of purchase",
           title="Late deliveries came in spikes, not steadily")
    save(fig, "monthly_late_rate")


if __name__ == "__main__":
    FIGURES.mkdir(parents=True, exist_ok=True)
    for draw in (reviews_by_lateness, same_wait, repeat_rate, monthly_late_rate):
        draw()
