"""Synthetic regressions for CLI, locked-test feature access and receipt checks."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src.setups import k_selection as ks, normalized_sensitivity as ns
from src.setups.supplementary_receipts import verify
from tests.test_supplementary import make_data, read_rows, write_rows, store_true_labels, SUMMARY_FIELDS

ROOT = Path(__file__).resolve().parents[1]


class UnavailableCLI(unittest.TestCase):
    def test_small_and_empty_populations_are_successful_unavailable_reports(self):
        for size in (0, 30):
            with self.subTest(size=size), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                if size:
                    summary, _ = make_data(directory)
                    rows = read_rows(summary)[:size]
                    write_rows(summary, rows)
                    store_true_labels(summary)
                else:
                    summary = root / "summary.csv"
                    summary.write_text(",".join(SUMMARY_FIELDS) + "\n", encoding="utf-8")
                out = root / "out"
                result = subprocess.run([sys.executable, "-B", "-m",
                    "src.setups.normalized_sensitivity", "--summary", str(summary),
                    "--out", str(out)], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                printed = json.loads(result.stdout)
                saved = json.loads((out / "report.json").read_text())
                self.assertTrue(printed["status"].startswith("unavailable"))
                self.assertEqual(saved["analysis_corners"], size)
                self.assertNotIn("count_based", printed)
                self.assertFalse((out / "labels.csv").exists())
                self.assertTrue(verify(out / "hashes.txt")["exact"])


class LockedFeatures(unittest.TestCase):
    def test_split_only_and_full_run_never_decode_test_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            summary, corners = make_data(directory)
            test_ids = {"108", "109", "208", "209"}
            rows = read_rows(summary)
            for row in rows:
                if row["match_id"] in test_ids:
                    row["att_z1"] = "LOCKED_TEST_DO_NOT_DECODE"
            write_rows(summary, rows)
            decode = ns.decode_counts
            def guarded(row):
                self.assertNotIn(row["match_id"], test_ids)
                return decode(row)
            def evaluated(k, train, validation):
                self.assertEqual((len(train), len(validation)), (144, 48))
                return dict(k=k, train_n=len(train), validation_n=len(validation),
                            train_sizes=[len(train)], train_stability=None,
                            validation_clusters=None, silhouette=None, reasons=["synthetic probe"])
            with patch.object(ns, "decode_counts", side_effect=AssertionError("split-only must not decode")):
                ks.run(summary, corners, str(Path(directory) / "split"), split_only=True)
            with patch.object(ns, "decode_counts", side_effect=guarded) as calls, \
                    patch.object(ks, "evaluate_k", side_effect=evaluated) as evaluate:
                report = ks.run(summary, corners, str(Path(directory) / "full"))
                self.assertEqual(calls.call_count, 192)
                self.assertEqual(evaluate.call_count, 7)
                self.assertEqual(report["partitions"]["test"]["corners"], 48)
                self.assertIsNone(report["selected_k"])


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.artifact = self.root / "report.json"
        self.artifact.write_bytes(b'{"n": 581}\r\n')
        self.digest = hashlib.sha256(self.artifact.read_bytes()).hexdigest()
        self.receipt = self.root / "hashes.txt"
        self.receipt.write_text(self.digest + "  report.json\n", encoding="utf-8")

    def test_exact_and_backslash_paths(self):
        self.assertTrue(verify(self.receipt)["exact"])
        (self.root / "nested").mkdir()
        (self.root / "nested/report.json").write_bytes(self.artifact.read_bytes())
        self.receipt.write_text(self.digest + "  nested\\report.json\n")
        self.assertTrue(verify(self.receipt)["exact"])

    def test_newline_equivalence_is_not_exact_verification(self):
        self.artifact.write_bytes(self.artifact.read_bytes().replace(b"\r\n", b"\n"))
        result = verify(self.receipt)
        self.assertFalse(result["exact"])
        self.assertEqual(result["checks"][0]["status"], "newline_equivalent_only")
        self.assertNotEqual(result["checks"][0]["actual_sha256"], self.digest)

    def test_cli_preserves_bytes_and_rejects_nonexact_verification(self):
        command = [sys.executable, "-B", "-m", "src.setups.supplementary_receipts",
                   "--receipt", str(self.receipt)]
        exact = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(exact.returncode, 0, exact.stderr)
        changed = self.artifact.read_bytes().replace(b"\r\n", b"\n")
        self.artifact.write_bytes(changed)
        converted = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(converted.returncode, 0)
        self.assertEqual(json.loads(converted.stdout)["checks"][0]["status"],
                         "newline_equivalent_only")
        self.assertEqual(self.artifact.read_bytes(), changed)

    def test_alteration_and_missing_artifact_are_rejected(self):
        self.artifact.write_bytes(b'{"n": 582}\r\n')
        self.assertEqual(verify(self.receipt)["checks"][0]["status"], "mismatch")
        self.artifact.unlink()
        self.assertEqual(verify(self.receipt)["checks"][0]["status"], "missing")

    def test_missing_hash_empty_receipt_and_duplicate_paths_are_rejected(self):
        for text in ("", "report.json\n", self.digest + "  ./report.json\n" +
                     self.digest + "  report.json\n"):
            self.receipt.write_text(text)
            with self.assertRaises(ValueError):
                verify(self.receipt)

    def test_paths_cannot_escape_receipt_folder(self):
        for name in ("../report.json", "/report.json", "C:/report.json"):
            self.receipt.write_text(self.digest + "  " + name + "\n")
            with self.assertRaises(ValueError):
                verify(self.receipt)


if __name__ == "__main__":
    unittest.main()
