"""Read-only verification of supplementary SHA-256 receipts; never fits models.

Newline equivalence is reported separately and never accepted as an exact-byte
verification. Canonical fingerprints computed here are not execution receipts.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re


def verify(receipt):
    receipt = Path(receipt).resolve()
    root = receipt.parent
    seen, checks = set(), []
    for line in receipt.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64})\s+(.+)", line)
        if not match:
            raise ValueError("Missing/invalid SHA-256 receipt: " + line)
        expected, name = match.groups()
        name = name.replace("\\", "/")
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or ":" in name or not path.parts:
            raise ValueError("Receipt path must stay within its folder: " + name)
        normalized = path.as_posix()
        if normalized in seen:
            raise ValueError("Duplicate normalized receipt path: " + normalized)
        seen.add(normalized)
        target = (root / normalized).resolve()
        if not target.is_relative_to(root):
            raise ValueError("Receipt path escapes its folder: " + name)
        row = dict(path=normalized, recorded_sha256=expected.lower(),
                   actual_sha256=None, status="missing")
        if target.is_file():
            raw = target.read_bytes()
            row["actual_sha256"] = hashlib.sha256(raw).hexdigest()
            row["status"] = "exact" if row["actual_sha256"] == expected.lower() else "mismatch"
            try:
                raw.decode("utf-8")
            except UnicodeDecodeError:
                pass
            else:
                lf = raw.replace(b"\r\n", b"\n")
                if b"\r" not in lf and b"\0" not in lf:
                    row["new_canonical_lf_fingerprint"] = hashlib.sha256(lf).hexdigest()
                    variants = (lf, lf.replace(b"\n", b"\r\n"))
                    if row["status"] != "exact" and any(
                            hashlib.sha256(v).hexdigest() == expected.lower() for v in variants):
                        row["status"] = "newline_equivalent_only"
        checks.append(row)
    if not checks:
        raise ValueError("Empty receipt cannot establish verification")
    return dict(receipt=str(receipt), checks=checks,
                exact=all(r["status"] == "exact" for r in checks),
                note="New fingerprints and newline equivalence do not authenticate historical execution.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = verify(args.receipt)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Receipt verification failed: {exc}\n")
    print(json.dumps(report, indent=2))
    if not report["exact"]:
        parser.exit(1, "Exact-byte verification incomplete; inspect individual statuses.\n")


if __name__ == "__main__":
    main()
