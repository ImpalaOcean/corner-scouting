"""Supplementary protocol A: normalized-feature sensitivity (not run in the primary analysis).

Compares count-based k-means with k-means on counts divided by their joint total, on
exactly the same 80%-coverage corners. This is a sensitivity to observed-player totals;
it cannot establish that spatially selective camera missingness is controlled.
Protocol: docs/supplementary-protocols.md (Protocol A).

Usage:
  python -m src.setups.normalized_sensitivity \
      --summary docs/spatial-results/membership/setup_summary_k4_cov0.8.csv \
      --out outputs/utkarsh-normalized-sensitivity
"""
import argparse
import csv
import hashlib
import json
import os

from .cluster import adjusted_rand_index, kmeans, stability

ZONES = range(1, 10)
COUNT_COLUMNS = [f"att_z{z}" for z in ZONES] + [f"def_z{z}" for z in ZONES]
TERCILES = ("low", "middle", "high")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def key_order(row):
    """Same ordering the pipeline uses: (match_id, corner_event_id)."""
    try:
        match = (0, int(row["match_id"]))
    except ValueError:
        match = (1, row["match_id"])
    return match, row["corner_event_id"]


def decode_counts(row):
    """Decode the existing count fields only when this partition needs features."""
    return [int(float(row[c])) for c in COUNT_COLUMNS]


def load_eligible(path, *, with_counts=True):
    """Eligible rows in pipeline order. B defers feature decoding until after splitting.

    Reading/hashing a combined CSV still reads the complete artifact bytes. Setting
    with_counts=False prevents access to its numeric count fields, not file I/O.
    """
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row["status"] != "ok":
                continue
            if with_counts:
                row["counts"] = decode_counts(row)
                row["total"] = sum(row["counts"])
            rows.append(row)
    rows.sort(key=key_order)
    return rows


def normalize(counts):
    """Counts divided by their joint total; None when the total is zero."""
    total = sum(counts)
    if total == 0:
        return None
    return [c / total for c in counts]


def tercile_labels(values):
    """low: v <= q1; middle: q1 < v <= q2; high: v > q2, with q1/q2 the values at
    1-based sorted positions ceil(n/3) and ceil(2n/3). Equal values share a tercile."""
    n = len(values)
    ordered = sorted(values)
    q1 = ordered[-(-n // 3) - 1]
    q2 = ordered[-(-2 * n // 3) - 1]
    labels = ["low" if v <= q1 else "middle" if v <= q2 else "high" for v in values]
    return labels, q1, q2


def safe_ari(a, b):
    """ARI, or a reason string when either labelling has fewer than 2 clusters
    (degenerate; excluded under the protocol, never computed)."""
    if len(set(a)) < 2 or len(set(b)) < 2:
        return "degenerate: a labelling has fewer than 2 clusters (excluded under this protocol)"
    return adjusted_rand_index(a, b)


def fit(vectors, k):
    labels, centers = kmeans(vectors, k)
    collapsed = len(centers) < k
    stab = None if collapsed else stability(vectors, labels, len(centers), seed=0)
    return dict(labels=labels, sizes=[labels.count(c) for c in range(len(centers))],
                clusters_found=len(centers), collapsed=collapsed, stability=stab)


def public(info):
    return {k: v for k, v in info.items() if k != "labels"}


UNAVAILABLE_EMPTY_TERCILE = "unavailable (empty tercile)"


def write_receipts(out):
    with open(os.path.join(out, "hashes.txt"), "w", encoding="utf-8") as handle:
        for name in sorted(os.listdir(out)):
            if name != "hashes.txt":
                handle.write(f"{sha256(os.path.join(out, name))}  {name}\n")


def write_json(out, report):
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)


def write_zero_keys(out, zero):
    with open(os.path.join(out, "zero_total_keys.csv"), "w", newline="",
              encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["match_id", "corner_event_id"])
        for r in zero:
            writer.writerow([r["match_id"], r["corner_event_id"]])


def run(summary, out, k=4):
    """Runs Protocol A. Stops (SystemExit) if the count-based reproduction check on all
    eligible corners does not match the stored labels; reports 'unavailable' when
    fewer than 10k corners remain after removing zero totals."""
    if os.path.exists(out):
        raise SystemExit(f"{out} already exists; choose a new output folder")
    os.makedirs(out)
    rows = load_eligible(summary)
    report = dict(protocol="A normalized-feature sensitivity", k=k,
                  input=dict(path=summary, sha256=sha256(summary)),
                  eligible_corners=len(rows))
    if not rows:
        report.update(status="unavailable: no eligible corners (n = 0)",
                      zero_total_corners=0, analysis_corners=0,
                      reproduction_check=dict(identical_to_stored_labels=None,
                                              ari_vs_stored=None,
                                              reason="no eligible corners"))
        write_zero_keys(out, [])
        write_json(out, report)
        write_receipts(out)
        return report
    stored = [int(r["cluster_id"]) for r in rows]
    full = fit([r["counts"] for r in rows], k)
    identical = full["labels"] == stored
    report["reproduction_check"] = dict(
        identical_to_stored_labels=identical,
        ari_vs_stored=safe_ari(full["labels"], stored),
        note="count-based refit on all eligible corners versus the stored cluster_id")
    if not identical:
        report["status"] = "stopped: reproduction check failed; no further analysis was run"
        write_json(out, report)
        write_receipts(out)
        raise SystemExit(report["status"])

    kept = [r for r in rows if r["total"] > 0]
    zero = [r for r in rows if r["total"] == 0]
    report["zero_total_corners"] = len(zero)
    report["analysis_corners"] = len(kept)
    write_zero_keys(out, zero)
    if len(kept) < 10 * k:
        report["status"] = f"unavailable: n = {len(kept)} < 10k = {10 * k}"
        write_json(out, report)
        write_receipts(out)
        return report
    report["status"] = "completed"

    counts = [r["counts"] for r in kept]
    shares = [normalize(c) for c in counts]
    count_fit = fit(counts, k)
    norm_fit = fit(shares, k)
    report["count_based"] = public(count_fit)
    report["normalized"] = public(norm_fit)
    stored_kept = [int(r["cluster_id"]) for r in kept]
    report["count_based_vs_stored_ari"] = safe_ari(count_fit["labels"], stored_kept)
    if count_fit["collapsed"] or norm_fit["collapsed"]:
        report["ari_normalized_vs_count"] = "degenerate: collapsed fit (excluded under this protocol)"
    else:
        report["ari_normalized_vs_count"] = safe_ari(count_fit["labels"], norm_fit["labels"])

    variables = dict(visible_players=[float(r["visible_players"]) for r in kept],
                     total=[float(r["total"]) for r in kept])
    tercile = {}
    report["terciles"] = {}
    for name, values in variables.items():
        labels, q1, q2 = tercile_labels(values)
        tercile[name] = labels
        report["terciles"][name] = dict(
            q1=q1, q2=q2, sizes={t: labels.count(t) for t in TERCILES},
            empty_terciles=[t for t in TERCILES if labels.count(t) == 0])

    with open(os.path.join(out, "labels.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["match_id", "corner_event_id", "total", "visible_players",
                         "stored_cluster", "count_cluster", "normalized_cluster",
                         "tercile_visible_players", "tercile_total"])
        for i, r in enumerate(kept):
            writer.writerow([r["match_id"], r["corner_event_id"], r["total"],
                             r["visible_players"], stored_kept[i], count_fit["labels"][i],
                             norm_fit["labels"][i], tercile["visible_players"][i],
                             tercile["total"][i]])
    with open(os.path.join(out, "cluster_by_tercile.csv"), "w", newline="",
              encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["labelling", "tercile_variable", "tercile", "cluster", "n"])
        for labelling, fitted in (("count_based", count_fit), ("normalized", norm_fit)):
            for name, labels in tercile.items():
                for t in TERCILES:
                    for c in range(fitted["clusters_found"]):
                        if labels.count(t) == 0:
                            cell = UNAVAILABLE_EMPTY_TERCILE
                        else:
                            cell = sum(1 for lab, ter in zip(fitted["labels"], labels)
                                       if lab == c and ter == t)
                        writer.writerow([labelling, name, t, c, cell])
    write_json(out, report)
    write_receipts(out)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--summary", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args()
    report = run(args.summary, args.out, args.k)
    print(json.dumps({k: report[k] for k in (
        "status", "eligible_corners", "zero_total_corners", "analysis_corners", "count_based",
        "normalized", "ari_normalized_vs_count", "reproduction_check") if k in report}, indent=2))


if __name__ == "__main__":
    main()
