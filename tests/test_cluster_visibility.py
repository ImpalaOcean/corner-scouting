import contextlib
import csv
import io
import os
import tempfile
import unittest

from src.setups.cluster_visibility import main, summarize

FIELDS = ["status", "visible_players", "box_coverage", "cluster_id"]


def write_summary(rows):
    handle = tempfile.NamedTemporaryFile("w", newline="", suffix=".csv",
                                         delete=False, encoding="utf-8")
    writer = csv.DictWriter(handle, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    handle.close()
    return handle.name


def row(status, players, cover, cluster):
    return dict(status=status, visible_players=players, box_coverage=cover, cluster_id=cluster)


class SummarizeTests(unittest.TestCase):
    def run_summary(self, rows):
        path = write_summary(rows)
        self.addCleanup(os.remove, path)
        return summarize(path)

    def test_per_cluster_statistics(self):
        rows, _ = self.run_summary([
            row("ok", 10, 0.6, 0), row("ok", 20, 0.8, 0),
            row("ok", 30, 0.7, 1),
        ])
        self.assertEqual([r["cluster"] for r in rows], [0, 1])
        self.assertEqual(rows[0]["n"], 2)
        self.assertAlmostEqual(rows[0]["mean_players"], 15.0)
        self.assertAlmostEqual(rows[0]["sd_players"], 5.0)
        self.assertEqual((rows[0]["min_players"], rows[0]["max_players"]), (10, 20))
        self.assertAlmostEqual(rows[0]["mean_box_coverage"], 0.7)

    def test_only_usable_rows_with_a_cluster_are_counted(self):
        rows, _ = self.run_summary([
            row("ok", 10, 0.6, 0),
            row("no_frame", 5, 0.1, ""),
            row("low_visibility", 4, 0.2, ""),
            row("ok", 12, 0.5, ""),
        ])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["n"], 1)

    def test_eta_squared_is_one_when_clusters_explain_everything(self):
        _, eta = self.run_summary([
            row("ok", 10, 0.5, 0), row("ok", 10, 0.5, 0),
            row("ok", 20, 0.5, 1), row("ok", 20, 0.5, 1),
        ])
        self.assertAlmostEqual(eta, 1.0)

    def test_eta_squared_is_zero_when_cluster_means_are_equal(self):
        _, eta = self.run_summary([
            row("ok", 10, 0.5, 0), row("ok", 20, 0.5, 0),
            row("ok", 10, 0.5, 1), row("ok", 20, 0.5, 1),
        ])
        self.assertAlmostEqual(eta, 0.0)

    def test_eta_squared_undefined_without_variance_or_data(self):
        _, eta = self.run_summary([row("ok", 15, 0.5, 0), row("ok", 15, 0.5, 1)])
        self.assertIsNone(eta)
        rows, eta = self.run_summary([row("no_frame", 0, 0, "")])
        self.assertEqual(rows, [])
        self.assertIsNone(eta)

    def test_reads_file_with_byte_order_mark(self):
        path = write_summary([row("ok", 10, 0.5, 0)])
        self.addCleanup(os.remove, path)
        with open(path, "rb") as handle:
            data = handle.read()
        with open(path, "wb") as handle:
            handle.write(b"\xef\xbb\xbf" + data)
        rows, _ = summarize(path)
        self.assertEqual(rows[0]["n"], 1)

    def test_main_prints_table_and_eta(self):
        path = write_summary([row("ok", 10, 0.6, 0), row("ok", 20, 0.8, 1)])
        self.addCleanup(os.remove, path)
        import sys
        old = sys.argv
        sys.argv = ["cluster_visibility", path]
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                main()
        finally:
            sys.argv = old
        text = out.getvalue()
        self.assertIn("| Cluster | n |", text)
        self.assertIn("eta-squared", text)
        self.assertIn("| 0 | 1 | 10.00 (0.00) | 10-10 | 0.600 |", text)


if __name__ == "__main__":
    unittest.main()