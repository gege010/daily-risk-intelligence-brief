"""Draw the README charts from reports/ and data/:  python src/charts.py"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection

OUT = Path("reports/figures")
NAVY, TEAL, RED, GREY, INK = "#173451", "#086c67", "#bb4725", "#8a929b", "#22272e"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "axes.titleweight": "bold",
                     "savefig.dpi": 150, "savefig.bbox": "tight"})


def exposure_map(top=10):
    quakes = pd.read_csv("data/usgs_quakes.csv").query("magnitude >= 5 and depth_km <= 70")
    sites = pd.read_csv("data/sites.csv").merge(pd.read_csv("reports/site_exposure.csv"),
                                                on=["city", "province"])
    sites = sites.sort_values(["active_days_150km", "quakes_150km"], ascending=False)
    leaders = sites.head(top)
    fig = plt.figure(figsize=(12, 8.4))
    grid = fig.add_gridspec(2, 1, height_ratios=[1.75, 1], hspace=.16)
    ax = fig.add_subplot(grid[0])
    land = json.loads(Path("data/land.json").read_text("utf-8"))["polygons"]
    ax.add_collection(PolyCollection([np.array(p) for p in land], facecolor="#e6e8ea",
                                     edgecolor="white", linewidth=.4))
    ax.scatter(quakes.longitude, quakes.latitude, s=(quakes.magnitude - 4.5) ** 2 * 7,
               color=TEAL, alpha=.28, linewidth=0)
    ax.scatter(sites.longitude, sites.latitude, s=16, color=INK, zorder=3)
    ax.scatter(leaders.longitude, leaders.latitude, s=70, color=RED, edgecolor="white", zorder=4)
    for rank, site in enumerate(leaders.itertuples(), 1):
        ax.annotate(f"{rank}", (site.longitude, site.latitude), xytext=(6, 5),
                    textcoords="offset points", color=RED, weight="bold", zorder=5)
    ax.set(xlim=(94.5, 141.5), ylim=(-11.5, 6.5), xticks=[], yticks=[], aspect="equal",
           title="Shallow M5+ earthquakes in ten years and the ten most exposed capitals")
    for side in ax.spines.values():
        side.set_visible(False)
    bars = fig.add_subplot(grid[1])
    names = [f"{i}  {s.city}" for i, s in enumerate(leaders.itertuples(), 1)]
    bars.barh(names, leaders.active_days_150km, color=RED, height=.65)
    for i, s in enumerate(leaders.itertuples()):
        bars.text(s.active_days_150km + .4, i,
                  f"{s.active_days_150km} days  (rank {s.rank_100km} at 100 km, {s.rank_200km} at 200 km)",
                  va="center")
    bars.invert_yaxis()
    bars.set(xticks=[], xlim=(0, leaders.active_days_150km.max() * 1.42),
             title="Days with a shallow M5+ earthquake within 150 km")
    bars.spines["bottom"].set_visible(False)
    bars.tick_params(axis="y", length=0)
    meta = json.loads(Path("data/usgs_quakes.json").read_text("utf-8"))
    fig.text(.12, .06, f"Earthquakes: USGS, {meta['first_day']} to {meta['last_day']}, 70 km deep "
             "or less. Land: Natural Earth. Black dots are the other capitals.",
             color="#59616b", fontsize=10)
    fig.savefig(OUT / "exposure_map.png")
    plt.close(fig)


def trend():
    d = pd.read_csv("reports/quake_trend.csv", parse_dates=["day"]).iloc[29:]
    fig, ax = plt.subplots(figsize=(12, 3.6))
    median, high = d.last_30_days.quantile([.5, .95])
    ax.fill_between(d.day, d.last_30_days, color=TEAL, alpha=.25, linewidth=0)
    ax.plot(d.day, d.last_30_days, color=TEAL, linewidth=1.2)
    last = d.iloc[-1]
    for value, label, color in [(median, f"{median:.0f} median", INK),
                                (last.last_30_days, f"{last.last_30_days} on {last.day:%d %b %Y}", RED),
                                (high, f"{high:.0f} exceeded on\n5% of days", INK)]:
        ax.annotate(label, (1.01, value), xycoords=("axes fraction", "data"), va="center",
                    color=color, weight="bold" if color == RED else "normal")
        if color == INK:
            ax.axhline(value, color=INK, linewidth=1, linestyle="--")
    ax.plot(last.day, last.last_30_days, "o", color=RED, markersize=8, clip_on=False)
    ax.set(title="M5+ earthquakes in the previous 30 days", ylim=(0, None),
           xlim=(d.day.iloc[0], d.day.iloc[-1]))
    fig.savefig(OUT / "quake_trend.png")
    plt.close(fig)


def rater_matrix():
    a = pd.read_csv("data/first.csv").set_index("id").sort_index()
    b = pd.read_csv("data/second.csv").set_index("id").sort_index()
    names = {"M": "Mobility", "S": "Security", "E": "Economy", "G": "Governance",
             "T": "Technology", "L": "Other"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), width_ratios=[1.25, 1])
    for ax, column, labels, title in [
            (axes[0], "kategori", list(names), "Category"),
            (axes[1], "dampak", [1, 2, 3, 4, 5], "Impact score")]:
        table = pd.crosstab(a[column], b[column]).reindex(index=labels, columns=labels,
                                                          fill_value=0).to_numpy()
        ax.imshow(np.where(table > 0, table, np.nan), cmap="Blues", vmin=0, vmax=28)
        for i, j in np.argwhere(table > 0):
            ax.text(j, i, table[i, j], ha="center", va="center", weight="bold",
                    color="white" if table[i, j] > 14 else INK if i == j else RED)
        ticks = [names.get(label, label) for label in labels]
        ax.set_xticks(range(len(labels)), ticks, rotation=35 if column == "kategori" else 0,
                      ha="right" if column == "kategori" else "center")
        ax.set_yticks(range(len(labels)), ticks)
        ax.set(title=title, xlabel="Second AI rater", ylabel="First AI rater")
        for side in ax.spines.values():
            side.set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "rater_matrix.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    exposure_map()
    trend()
    rater_matrix()
