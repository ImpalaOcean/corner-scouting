# Final README and reproducibility review

Reviewer: Mohammed Hassan. Completed December 10, 2026, ahead of the December 14 requested review.

## Reviewed revisions and scope

- Integrated main: `b94be6f1ee5fef44d1a7c2994e6a98e6077d23ea`, including additional dossier selection (#37) and the Windows receipt-path fix (#38).
- Draft paper #29 inspected at `3d8e43380dd4c8aa2035a86a2601b7e39a2fc966`.
- Review covers README commands, reproduction instructions, CLI availability and shared evidence access. Pending PRs #39–#42 are outside this integrated-main check.

No corpus extraction, repeated benchmarks, statistical experiments or reader responses were generated. Frozen November results and original receipts were preserved. This review does not approve the whole paper or accept unresolved proposal deviations.

## Checks completed

| Check | Result |
| --- | --- |
| Full integrated-main unit suite | 263 tests passed in 18.816 seconds; no skips |
| CLI help checks | 18 entry points/subcommands exited successfully |
| Download-free fixture workflow | Complete: two matches, one invented corner, Python/SQL agreement, Parquet and analysis outputs |
| Standalone reference/SQL/compare commands | All three documented fixture commands executed successfully; zero comparison mismatches |
| Optional figure dependency | `pip --dry-run` resolved `src/setups/requirements-figures.txt`; no install or figure rendering performed |
| Shared ZIP access and integrity | Three downloads, matching ZIP hashes and byte counts, successful CRC checks; 260 systems, 106 primary and 63 six-team inventory hashes verified |

The CLI checks covered ingestion, reference extraction, systems run/extract/compare, experiment driver and its three subcommands, analysis and its compare/report subcommands, setups, dossier and its select/select-additional/build subcommands, and the evidence publisher. Help checks establish parser availability; they do not execute all those workflows. The fixture is a software smoke check, not real-football evidence or a repeat of the historical clean-checkout experiment.

Commands executed from the repository root with the existing Python 3.11.9 environment (DuckDB 1.4.3, pyarrow 23.0.1):

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m src.systems.run --manifest tests/fixtures/corner_batch/manifest.json --output outputs/final-repro-review-2026-12-10/fixture --parquet --bootstrap 0
.\.venv\Scripts\python.exe -m pip install --dry-run -r src/setups/requirements-figures.txt
```

Local logs and download verification receipts are under `outputs/final-repro-review-2026-12-10/`, outside Git. Shared artifact links and portable checksums are committed in [evidence-access.md](evidence-access.md).

## Documentation corrections

- Added a repository-root PowerShell quickstart using the checked-in, download-free fixture.
- Replaced the standalone example's uncreated `data/ingested/sample/batch_manifest.json` with the fixture manifest; documented the actual integrated sample manifest location.
- Distinguished original sample limitations from completed full-corpus comparisons, clean reproduction and timings.
- Added the integrated additional-dossier workflow and build loop, clarified optional document receipts, and removed worktree-specific environment advice.
- Explained exact-byte/code binding of dossier plans, matched-input requirements and why archived receipts must not be edited for current code.
- Replaced active-looking upload/review blockers with the resolved status while preserving historical execution records.

## Paper handoff and limits

At the inspected #29 head, `paper/README.md` and `paper/OVERLEAF.md` still describe the November 28 v4/eight-page build snapshot and pending additional dossiers. Diego's latest update reports the additional examples and a checked nine-page build. The paper owner should label those instructions as historical or refresh them to the actual final source/build/archive after remaining integrations. This review did not compile or authenticate the reported new PDF, and the historical Overleaf ZIP should not be presented as the final submission artifact.

No blocking discrepancy was found in the checked systems commands, fixture or downloaded evidence. The focused documentation corrections complete the requested reproducibility review at the revisions above. Later integration/build changes require their own final owner checks. Human dossier evaluation, scientific section approvals, final author details and explicit proposal-scope decisions remain separate team responsibilities.
