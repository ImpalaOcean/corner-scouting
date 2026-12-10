"""Supplementary protocol B: k=2-8 selection on train/validation; test data untouched.

Retrospective and supplementary; the primary k stays 4. Protocol:
docs/supplementary-protocols.md (Protocol B).

Usage:
  python -m src.setups.k_selection \
      --summary docs/spatial-results/membership/setup_summary_k4_cov0.8.csv \
      --corners outputs/utkarsh-corners/corner_summary.csv \
      --out outputs/utkarsh-k-selection
Add --split-only to write only the split file (and stop) so it can be checked first.
"""
import argparse
import csv
import json
import math
import os

from .cluster import kmeans, nearest, sq_dist, stability
from .normalized_sensitivity import key_order, load_eligible, sha256

KS = range(2, 9)
STABILITY_THRESHOLD = 0.6


def split_counts(n):
    """Integer round-half-up of 0.6n and 0.2n; the remainder is test."""
    train = (6 * n + 5) // 10
    val = (2 * n + 5) // 10
    return train, val, n - train - val


def match_order(item):
    date, match_id = item
    try:
        return date, (0, int(match_id))
    except ValueError:
        return date, (1, match_id)


def assign_partitions(matches):
    """matches: iterable of (match_date, match_id). Returns {match_id: partition}."""
    ordered = sorted(set(matches), key=match_order)
    n_train, n_val, _ = split_counts(len(ordered))
    result = {}
    for i, (_, match_id) in enumerate(ordered):
        result[match_id] = "train" if i < n_train else "validation" if i < n_train + n_val else "test"
    return result


def silhouette(points, labels):
    """Ordinary pairwise Euclidean silhouette. Requires between 2 and n-1 occupied labels
    (n points); otherwise None (this includes all-one-label and all-singleton cases)."""
    clusters = {}
    for i, label in enumerate(labels):
        clusters.setdefault(label, []).append(i)
    if not 2 <= len(clusters) <= len(points) - 1:
        return None
    dist = lambda i, j: math.sqrt(sq_dist(points[i], points[j]))
    total = 0.0
    for i in range(len(points)):
        own = clusters[labels[i]]
        if len(own) == 1:
            continue
        a = sum(dist(i, j) for j in own if j != i) / (len(own) - 1)
        b = min(sum(dist(i, j) for j in idx) / len(idx)
                for label, idx in clusters.items() if label != labels[i])
        top = max(a, b)
        total += 0.0 if top == 0 else (b - a) / top
    return total / len(points)


def evaluate_k(k, train, validation):
    labels, centers = kmeans(train, k)
    row = dict(k=k, train_n=len(train), validation_n=len(validation),
               clusters_found=len(centers),
               train_sizes=[labels.count(c) for c in range(len(centers))],
               train_stability=None, validation_clusters=None, silhouette=None, reasons=[])
    if len(centers) < k:
        row["reasons"].append("collapsed fit (fewer than k non-empty clusters)")
        return row
    row["train_stability"] = stability(train, labels, k, seed=0)
    if row["train_stability"] is None:
        row["reasons"].append("stability unavailable (train n < 10k)")
    assigned = [nearest(v, centers) for v in validation]
    row["validation_clusters"] = len(set(assigned))
    row["silhouette"] = silhouette(validation, assigned)
    if row["silhouette"] is None:
        row["reasons"].append("silhouette unavailable (needs 2 to n-1 occupied labels among validation points)")
    return row


def select(rows):
    """Highest rounded silhouette among k with stability >= 0.6; ties to smaller k."""
    qualifying = [r for r in rows if r["train_stability"] is not None
                  and r["train_stability"] >= STABILITY_THRESHOLD
                  and r["silhouette"] is not None]
    if not qualifying:
        return None
    return max(qualifying, key=lambda r: (round(r["silhouette"], 6), -r["k"]))["k"]


def run(summary, corners_path, out, split_only=False):
    if os.path.exists(out):
        raise SystemExit(f"{out} already exists; choose a new output folder")
    eligible = load_eligible(summary, with_counts=False)
    with open(corners_path, newline="", encoding="utf-8-sig") as handle:
        info = {(r["match_id"], r["corner_event_id"]): r for r in csv.DictReader(handle)}
    missing = [r for r in eligible if (r["match_id"], r["corner_event_id"]) not in info]
    if missing:
        raise SystemExit(f"{len(missing)} eligible corners not found in the corner table")

    groups = {}
    for r in eligible:
        meta = info[(r["match_id"], r["corner_event_id"])]
        r["competition"] = (meta["competition_id"], meta["season_id"])
        r["match_date"] = meta["match_date"]
        groups.setdefault(r["competition"], set()).add((meta["match_date"], r["match_id"]))
    partition = {}
    for competition, matches in groups.items():
        for match_id, part in assign_partitions(matches).items():
            partition[(competition, match_id)] = part
    for r in eligible:
        r["partition"] = partition[(r["competition"], r["match_id"])]

    os.makedirs(out)
    split_path = os.path.join(out, "splits.csv")
    with open(split_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["competition_id", "season_id", "match_id", "match_date",
                         "partition", "eligible_corners"])
        seen = {}
        for r in eligible:
            seen.setdefault((r["competition"], r["match_id"]), [r["match_date"], r["partition"], 0])[2] += 1
        for (competition, match_id), (date, part, n) in sorted(
                seen.items(), key=lambda kv: (kv[0][0], match_order((kv[1][0], kv[0][1])))):
            writer.writerow([competition[0], competition[1], match_id, date, part, n])
    split_hash = sha256(split_path)
    totals = {p: dict(matches=sum(1 for v in partition.values() if v == p),
                      corners=sum(1 for r in eligible if r["partition"] == p))
              for p in ("train", "validation", "test")}
    report = dict(protocol="B k=2-8 train/validation selection (supplementary, retrospective)",
                  inputs=dict(summary=dict(path=summary, sha256=sha256(summary)),
                              corners=dict(path=corners_path, sha256=sha256(corners_path))),
                  eligible_corners=len(eligible), split_file_sha256=split_hash,
                  partitions=totals, primary_k=4,
                  test_partition="no test features decoded, fitted, cluster-assigned or scored",
                  input_access="combined CSV bytes read/hashed; identifiers, status and dates used for partition bookkeeping")
    if not split_only:
        # Access count fields only after filtering; locked-test features stay undecoded.
        from .normalized_sensitivity import decode_counts
        train = [decode_counts(r) for r in eligible if r["partition"] == "train"]
        validation = [decode_counts(r) for r in eligible if r["partition"] == "validation"]
        rows = [evaluate_k(k, train, validation) for k in KS]
        report["rows"] = rows
        report["selected_k"] = select(rows)
        if report["selected_k"] is None:
            report["note"] = "no k met stability >= 0.6 with an available silhouette"
        with open(os.path.join(out, "k_table.csv"), "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["k", "train_n", "train_sizes", "train_stability", "validation_n",
                             "validation_clusters", "silhouette", "reasons"])
            for r in rows:
                writer.writerow([r["k"], r["train_n"], r["train_sizes"],
                                 "" if r["train_stability"] is None else r["train_stability"],
                                 r["validation_n"],
                                 "" if r["validation_clusters"] is None else r["validation_clusters"],
                                 "" if r["silhouette"] is None else round(r["silhouette"], 6),
                                 "; ".join(r["reasons"])])
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    with open(os.path.join(out, "hashes.txt"), "w", encoding="utf-8") as handle:
        for name in sorted(os.listdir(out)):
            if name != "hashes.txt":
                handle.write(f"{sha256(os.path.join(out, name))}  {name}\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--summary", required=True)
    parser.add_argument("--corners", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--split-only", action="store_true")
    args = parser.parse_args()
    report = run(args.summary, args.corners, args.out, args.split_only)
    print(json.dumps({k: report[k] for k in report if k not in ("inputs", "rows")}, indent=2))
    for r in report.get("rows", []):
        print(r["k"], r["train_stability"], r["silhouette"], r["reasons"])


if __name__ == "__main__":
    main()
