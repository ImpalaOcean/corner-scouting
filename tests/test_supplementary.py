import csv
import json
import os
import random
import tempfile
import unittest

from src.setups import k_selection as ks
from src.setups import normalized_sensitivity as ns
from src.setups.cluster import kmeans

SUMMARY_FIELDS = (["match_id", "corner_event_id", "status", "visible_players", "cluster_id"]
                  + ns.COUNT_COLUMNS)
CORNER_FIELDS = ["match_id", "corner_event_id", "competition_id", "season_id", "match_date"]


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_rows(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def store_true_labels(path, k=4):
    """Write the count-based k-means labels into cluster_id so the reproduction check can pass."""
    eligible = ns.load_eligible(path)
    labels, _ = kmeans([r["counts"] for r in eligible], k)
    by_key = {(r["match_id"], r["corner_event_id"]): lab for r, lab in zip(eligible, labels)}
    rows = read_rows(path)
    for r in rows:
        key = (r["match_id"], r["corner_event_id"])
        if key in by_key:
            r["cluster_id"] = str(by_key[key])
    write_rows(path, rows)


def make_data(tmp, test_shift=0):
    """Two competitions, 10 matches each, 12 corners per match, three count patterns."""
    rng = random.Random(1)
    patterns = [[3] * 9 + [0] * 9, [0] * 9 + [3] * 9, [1, 0] * 9]
    summary, corners = [], []
    for comp, base in (("43", 100), ("55", 200)):
        for m in range(10):
            match_id = str(base + m)
            for i in range(12):
                counts = list(patterns[rng.randrange(3)])
                counts[rng.randrange(18)] += rng.randrange(2)
                key = f"{match_id}-{i:02d}"
                row = dict(match_id=match_id, corner_event_id=key, status="ok",
                           visible_players=10 + rng.randrange(8), cluster_id=0)
                row.update(dict(zip(ns.COUNT_COLUMNS, counts)))
                summary.append(row)
                corners.append(dict(match_id=match_id, corner_event_id=key,
                                    competition_id=comp, season_id="1",
                                    match_date=f"2024-06-{m + 1:02d}"))
    summary.append(dict(match_id="100", corner_event_id="100-excluded", status="excluded",
                        visible_players=3, cluster_id="", **{c: "" for c in ns.COUNT_COLUMNS}))
    s_path, c_path = os.path.join(tmp, "summary.csv"), os.path.join(tmp, "corners.csv")
    for path, fields, rows in ((s_path, SUMMARY_FIELDS, summary), (c_path, CORNER_FIELDS, corners)):
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    store_true_labels(s_path)
    return s_path, c_path


class HelperTests(unittest.TestCase):
    def test_split_counts_use_integer_round_half_up(self):
        self.assertEqual(ks.split_counts(40), (24, 8, 8))
        self.assertEqual(ks.split_counts(5), (3, 1, 1))
        self.assertEqual(ks.split_counts(3), (2, 1, 0))
        for n in range(0, 60):
            self.assertEqual(sum(ks.split_counts(n)), n)

    def test_partitions_are_chronological_and_whole_matches(self):
        matches = [(f"2024-06-{d:02d}", str(d)) for d in range(10, 0, -1)]
        parts = ks.assign_partitions(matches)
        self.assertEqual([parts[str(d)] for d in range(1, 11)],
                         ["train"] * 6 + ["validation"] * 2 + ["test"] * 2)

    def test_same_date_ties_break_by_match_id(self):
        parts = ks.assign_partitions([("2024-06-01", "9"), ("2024-06-01", "10")])
        self.assertEqual(parts["9"], "train")

    def test_silhouette_values(self):
        far = [[0.0], [0.1], [10.0], [10.1]]
        self.assertGreater(ks.silhouette(far, [0, 0, 1, 1]), 0.95)
        self.assertIsNone(ks.silhouette(far, [0, 0, 0, 0]))
        self.assertIsNone(ks.silhouette([[0.0], [5.0]], [0, 1]))  # all singletons

    def test_singleton_point_scores_zero_when_labels_are_valid(self):
        # Hand calculation for points 0.0, 0.1 (label 0) and 9.0 (label 1, a singleton):
        # point 0.0: a = 0.1, b = 9.0 -> (9.0 - 0.1) / 9.0
        # point 0.1: a = 0.1, b = 8.9 -> (8.9 - 0.1) / 8.9
        # point 9.0: singleton -> 0
        expected = ((9.0 - 0.1) / 9.0 + (8.9 - 0.1) / 8.9 + 0.0) / 3
        value = ks.silhouette([[0.0], [0.1], [9.0]], [0, 0, 1])
        self.assertAlmostEqual(value, expected, places=12)
        self.assertAlmostEqual(expected, 0.6592176, places=6)


    def test_silhouette_needs_between_2_and_n_minus_1_labels(self):
        pts = [[0.0], [1.0], [2.0], [3.0]]
        self.assertIsNone(ks.silhouette(pts, [0, 0, 0, 0]))   # one label
        self.assertIsNone(ks.silhouette(pts, [0, 1, 2, 3]))   # all singletons
        self.assertIsNotNone(ks.silhouette(pts, [0, 0, 0, 1]))  # 2 labels
        self.assertIsNotNone(ks.silhouette(pts, [0, 0, 1, 2]))  # exactly n-1 labels
        self.assertIsNone(ks.silhouette([[0.0], [1.0]], [0, 1]))  # n=2, 2 labels > n-1
        self.assertIsNone(ks.silhouette([[0.0]], [0]))

    def test_degenerate_ari_is_excluded_not_computed(self):
        self.assertIn("degenerate", ns.safe_ari([0, 0, 0], [0, 0, 0]))
        self.assertIn("degenerate", ns.safe_ari([0, 1, 0], [0, 0, 0]))
        self.assertEqual(ns.safe_ari([0, 1, 0, 1], [1, 0, 1, 0]), 1.0)

    def test_select_prefers_smaller_k_on_ties_and_needs_stability(self):
        rows = [dict(k=2, train_stability=0.9, silhouette=0.5),
                dict(k=3, train_stability=0.9, silhouette=0.5),
                dict(k=4, train_stability=0.5, silhouette=0.9),
                dict(k=5, train_stability=None, silhouette=0.95)]
        self.assertEqual(ks.select(rows), 2)
        self.assertIsNone(ks.select([dict(k=2, train_stability=0.1, silhouette=0.5)]))

    def test_normalize_and_zero_total(self):
        self.assertIsNone(ns.normalize([0] * 18))
        shares = ns.normalize([1, 3] + [0] * 16)
        self.assertAlmostEqual(sum(shares), 1.0)
        self.assertAlmostEqual(shares[1], 0.75)

    def test_tercile_ties_stay_together(self):
        labels, q1, q2 = ns.tercile_labels([1, 1, 1, 2, 2, 2, 3, 3, 3])
        self.assertEqual((q1, q2), (1, 2))
        self.assertEqual([labels.count(t) for t in ns.TERCILES], [3, 3, 3])
        labels, _, _ = ns.tercile_labels([5] * 6)
        self.assertEqual(labels.count("middle"), 0)

    def test_collapsed_fit_is_reported(self):
        row = ks.evaluate_k(4, [[1.0, 1.0]] * 50, [[1.0, 1.0]] * 10)
        self.assertEqual(row["clusters_found"], 1)
        self.assertIsNone(row["train_stability"])
        self.assertTrue(any("collapsed" in r for r in row["reasons"]))


class EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.summary, self.corners = make_data(self.tmp)

    def test_normalized_sensitivity_same_keys_and_zero_totals(self):
        with open(self.summary, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        rows[0].update({c: "0" for c in ns.COUNT_COLUMNS})
        with open(self.summary, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        store_true_labels(self.summary)
        report = ns.run(self.summary, os.path.join(self.tmp, "out_a"))
        self.assertEqual(report["eligible_corners"], 240)
        self.assertEqual(report["zero_total_corners"], 1)
        self.assertEqual(report["analysis_corners"], 239)
        self.assertEqual(sum(report["count_based"]["sizes"]), 239)
        self.assertEqual(sum(report["normalized"]["sizes"]), 239)
        for name in ("report.json", "labels.csv", "cluster_by_tercile.csv",
                     "zero_total_keys.csv", "hashes.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.tmp, "out_a", name)))

    def test_k_selection_rejects_corners_missing_from_corner_table(self):
        with open(self.corners, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))[1:]
        with open(self.corners, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=CORNER_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        with self.assertRaises(SystemExit):
            ks.run(self.summary, self.corners, os.path.join(self.tmp, "out_missing"))

    def test_k_selection_output_folder_must_be_new(self):
        os.makedirs(os.path.join(self.tmp, "taken_b"))
        with self.assertRaises(SystemExit):
            ks.run(self.summary, self.corners, os.path.join(self.tmp, "taken_b"))

    def test_output_folder_must_be_new(self):
        os.makedirs(os.path.join(self.tmp, "taken"))
        with self.assertRaises(SystemExit):
            ns.run(self.summary, os.path.join(self.tmp, "taken"))

    def test_k_selection_never_uses_test_partition(self):
        first = ks.run(self.summary, self.corners, os.path.join(self.tmp, "out_b1"))
        self.assertEqual(first["partitions"]["train"]["matches"]
                         + first["partitions"]["validation"]["matches"]
                         + first["partitions"]["test"]["matches"], 20)
        self.assertEqual(first["partitions"]["test"]["matches"], 4)
        # Rewrite test-partition rows with different counts; results must not change.
        with open(os.path.join(self.tmp, "out_b1", "splits.csv"), newline="") as handle:
            test_matches = {r["match_id"] for r in csv.DictReader(handle)
                            if r["partition"] == "test"}
        with open(self.summary, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        for r in rows:
            if r["match_id"] in test_matches and r["status"] == "ok":
                r["att_z1"] = "99"
        with open(self.summary, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        second = ks.run(self.summary, self.corners, os.path.join(self.tmp, "out_b2"))
        self.assertEqual(first["rows"], second["rows"])
        self.assertEqual(first["selected_k"], second["selected_k"])

    def test_protocol_a_unavailable_below_40_corners(self):
        rows = read_rows(self.summary)
        for r in rows[30:]:
            r["status"] = "excluded"
            r["cluster_id"] = ""
        write_rows(self.summary, rows)
        store_true_labels(self.summary)
        out = os.path.join(self.tmp, "out_small")
        report = ns.run(self.summary, out)
        self.assertEqual(report["analysis_corners"], 30)
        self.assertTrue(report["status"].startswith("unavailable"))
        self.assertNotIn("count_based", report)
        self.assertFalse(os.path.exists(os.path.join(out, "labels.csv")))

    def test_empty_tercile_cells_are_unavailable_not_zero(self):
        rows = read_rows(self.summary)
        for r in rows:
            if r["status"] == "ok":
                r["visible_players"] = "12"
        write_rows(self.summary, rows)
        out = os.path.join(self.tmp, "out_tercile")
        report = ns.run(self.summary, out)
        self.assertEqual(report["terciles"]["visible_players"]["empty_terciles"],
                         ["middle", "high"])
        cells = read_rows(os.path.join(out, "cluster_by_tercile.csv"))
        vp = [c for c in cells if c["tercile_variable"] == "visible_players"]
        for c in vp:
            if c["tercile"] == "low":
                self.assertTrue(c["n"].isdigit())
            else:
                self.assertEqual(c["n"], ns.UNAVAILABLE_EMPTY_TERCILE)
        for c in cells:  # a non-empty tercile always reports an observed count
            if c["tercile_variable"] == "total" and report["terciles"]["total"]["sizes"][c["tercile"]] > 0:
                self.assertTrue(c["n"].isdigit())

    def test_failed_reproduction_check_stops_before_any_analysis(self):
        rows = read_rows(self.summary)
        for r in rows:
            if r["status"] == "ok":
                r["cluster_id"] = str((int(r["cluster_id"]) + 1) % 4)
        write_rows(self.summary, rows)
        out = os.path.join(self.tmp, "out_stop")
        with self.assertRaises(SystemExit):
            ns.run(self.summary, out)
        with open(os.path.join(out, "report.json"), encoding="utf-8") as handle:
            report = json.load(handle)
        self.assertFalse(report["reproduction_check"]["identical_to_stored_labels"])
        self.assertTrue(report["status"].startswith("stopped"))
        self.assertNotIn("count_based", report)
        self.assertFalse(os.path.exists(os.path.join(out, "labels.csv")))

    def test_split_only_writes_no_scores(self):
        report = ks.run(self.summary, self.corners, os.path.join(self.tmp, "out_c"), split_only=True)
        self.assertNotIn("rows", report)
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "out_c", "splits.csv")))


if __name__ == "__main__":
    unittest.main()