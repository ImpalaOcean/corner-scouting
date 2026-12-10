"""Descriptive check: do the clusters differ in how many players were visible?

The proposal asks to control for visible-player counts to check for
camera-driven clusters. This reads a setup_summary.csv (one row per corner,
written by `python -m src.setups`) and, for the usable corners, prints per
cluster: size, visible players (mean, sd, min, max) and box coverage (mean).
It also prints eta-squared: the share of the variance in visible_players that
is explained by cluster membership (0 = none, 1 = all). It is descriptive only:
it refits nothing and gives no verdict, because more visible players naturally
means higher zone counts.

Usage: python -m src.setups.cluster_visibility outputs/<setups run>/setup_summary.csv
"""
import csv
import statistics
import sys
from collections import defaultdict


def summarize(path):
    groups = defaultdict(lambda: ([], []))
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row["status"] != "ok" or row["cluster_id"] == "":
                continue
            players, cover = groups[int(row["cluster_id"])]
            players.append(float(row["visible_players"]))
            cover.append(float(row["box_coverage"]))
    rows = []
    for cluster in sorted(groups):
        players, cover = groups[cluster]
        rows.append(dict(cluster=cluster, n=len(players),
                         mean_players=statistics.fmean(players),
                         sd_players=statistics.pstdev(players),
                         min_players=min(players), max_players=max(players),
                         mean_box_coverage=statistics.fmean(cover)))
    everyone = [p for players, _ in groups.values() for p in players]
    eta = None
    if len(everyone) > 1 and statistics.pvariance(everyone) > 0:
        grand = statistics.fmean(everyone)
        between = sum(len(p) * (statistics.fmean(p) - grand) ** 2 for p, _ in groups.values())
        total = sum((x - grand) ** 2 for x in everyone)
        eta = between / total
    return rows, eta


def main():
    rows, eta = summarize(sys.argv[1])
    print("| Cluster | n | Visible players mean (sd) | min-max | Mean box coverage |")
    print("|---|---:|---|---|---:|")
    for r in rows:
        print(f"| {r['cluster']} | {r['n']} | {r['mean_players']:.2f} ({r['sd_players']:.2f}) | "
              f"{r['min_players']:.0f}-{r['max_players']:.0f} | {r['mean_box_coverage']:.3f} |")
    print("eta-squared (visible players explained by cluster): "
          + ("undefined" if eta is None else f"{eta:.3f}"))


if __name__ == "__main__":
    main()
    