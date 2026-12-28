"""Draw the README charts from reports/ and data/:  python src/charts.py"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection
from matplotlib.patheffects import withStroke

from analyze import ratings

OUT = Path("reports/figures")
NAVY, TEAL, RED, GREY, INK = "#173451", "#086c67", "#bb4725", "#8a929b", "#22272e"
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "axes.titleweight": "bold",
                     "savefig.dpi": 150, "savefig.bbox": "tight"})


def exposure_map():
    """Map plus the five most exposed capitals at each radius. Red: in the top five every time."""
    quakes = pd.read_csv("data/usgs_quakes.csv").query("magnitude >= 5 and depth_km <= 70")
    sites = pd.read_csv("data/sites.csv").merge(pd.read_csv("reports/site_exposure.csv"),
                                                on=["city", "province"])
    ranks = sites.set_index("city")[["rank_100km", "rank", "rank_200km"]]
    always = ranks.index[(ranks <= 5).all(axis=1)]
    leaders = sites[sites.city.isin(ranks.index[(ranks <= 5).any(axis=1)])]

    fig = plt.figure(figsize=(12, 8))
    grid = fig.add_gridspec(2, 3, height_ratios=[2.6, 1], hspace=.2, wspace=.45)
    ax = fig.add_subplot(grid[0, :])
    land = json.loads(Path("data/land.json").read_text("utf-8"))["polygons"]
    ax.add_collection(PolyCollection([np.array(p) for p in land], facecolor="#e6e8ea",
                                     edgecolor="white", linewidth=.4))
    ax.scatter(quakes.longitude, quakes.latitude, s=(quakes.magnitude - 4.5) ** 2 * 7,
               color=TEAL, alpha=.28, linewidth=0)
    ax.scatter(sites.longitude, sites.latitude, s=14, color=GREY, zorder=3)
    for site in leaders.itertuples():
        color = RED if site.city in always else INK
        ax.scatter(site.longitude, site.latitude, s=60, color=color, edgecolor="white", zorder=4)
        ax.annotate(site.city, (site.longitude, site.latitude), xytext=(0, -16),
                    textcoords="offset points", ha="center", color=color, weight="bold", zorder=5,
                    path_effects=[withStroke(linewidth=3, foreground="white")])
    ax.set(xlim=(94.5, 141.5), ylim=(-11.5, 6.5), xticks=[], yticks=[], aspect="equal",
           title="Shallow M5+ earthquakes, 2017 to 2026")
    for side in ax.spines.values():
        side.set_visible(False)

    for i, km in enumerate([100, 150, 200]):
        days = f"active_days_{km}km"
        top = sites.nlargest(5, days)
        bars = fig.add_subplot(grid[1, i])
        bars.barh(top.city, top[days], height=.65,
                  color=[RED if city in always else GREY for city in top.city])
        for y, value in enumerate(top[days]):
            bars.text(value + top[days].max() * .02, y, value, va="center")
        bars.invert_yaxis()
        bars.set(xticks=[], title=f"Days within {km} km")
        bars.spines[["bottom", "left"]].set_visible(False)
        bars.tick_params(axis="y", length=0)
    fig.text(.125, .05, "Earthquakes no deeper than 70 km, from USGS. Land from Natural Earth.",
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
                                (high, f"{high:.0f}, passed on\n5% of days", INK)]:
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
    a, b = ratings("a"), ratings("b")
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
