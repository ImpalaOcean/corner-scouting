# Additional cutoff-safe dossier examples

Current status (December 10): the implementation is integrated through PR #37. The text below preserves the December 7 execution record and its then-uncommitted source identity. For commands on current main, use the [execution guide](reproducibility.md); for the verified historical ZIP, use [shared evidence](evidence-access.md). Do not apply the archived source patch over integrated main or rewrite archived selection receipts.

Completed locally December 7, 2026 on `codex/additional-cutoff-safe-dossiers`,
based on main `2352b53545cf71768e3907891b10eaedc37ecac3`. Source/test changes
are uncommitted; the exact module/test hashes and dirty status are frozen in
each plan and the batch `execution-plan.json`. The base SHA alone does not
identify the new implementation.

Mohamed Hamail remains dossier owner. This task preserves the existing cutoff-safe
implementation and records Diego's additional-example selection/integration work.
No primary extraction, prediction, spatial or benchmark result was regenerated.

## Selection extension and source documents

This is a **new extension agreed before generation** in Diego's December 7
instruction, not the unchanged historical first-fixture policy. Existing
receipt-verified dossiers initialize a set of competition/season/stable-team IDs.
Using projected dates, identities and corner coverage only, the selector scans
Premier League 2015/16 fixtures by ISO date then numeric match ID. Both teams
must have at least ten corner-observed training matches, thirty training corners
and one validation corner in strictly earlier competition-season history.
It keeps the earliest qualifying fixture adding an uncovered team and stops at
at least five supported teams. A sixth team is retained. No outcome-based
fixture replacement, eligibility relaxation or competition expansion is allowed.

The prior completion plan and blank reader documents exist on paper #29. They
were read with `git show`, without switching or modifying the paper worktree,
at commit `6c6f6f0bfca754ec54061058f76482fb7ae10dc1`:

| Document | SHA-256 |
| --- | --- |
| `docs/dossier-completion-plan.md` | `eb917530e7e5e2b4b41d1e5190c94f055eb62d91415173a8bb4eb3f44c26a3f6` |
| `docs/dossier-reader-evaluation-form.md` | `7095086975ab2f8f0c1efadb315f4e4cbfe37e73464d1edae3aaa9384fdde8d6` |
| `docs/dossier-reader-recording-template.md` | `efc060306c1c56e3d5bad11d64f64aa414d82647d9820bc867e5324a6b4c2905` |

Read-only snapshots and source commit/hash records are retained in the local
`additional-dossiers-records-2026-12-07/` workspace folder and copied into the
generated handoff. Do not interpret an earlier proposed plan as prior execution.

## Verified examples

Original repository output root: `outputs/dossier-five-team-examples/`.
The original Aston Villa-Arsenal dossier remains in
`outputs/dossier-first-cutoff-safe-prematch/`; its original bytes and receipts
verify. Two additional fixtures add four teams, giving **three fixtures and six
distinct teams**, not five fixtures or five separately rendered reports.
Acceptance of that packaging against the proposal remains a team decision.

| Fixture | Whole-date cutoff | Status | Past-only selection matches: train/validation/refit-only | Alpha | Beta |
| --- | --- | --- | --- | ---: | ---: |
| 3754117 Aston Villa-Arsenal | 2015-12-13 | Original, preserved | 93/31/32 | 1000 | 1000 |
| 3754166 Everton-Leicester City | 2015-12-19 | New | 96/32/32 | 50 | 100 |
| 3754051 Watford-Liverpool | 2015-12-20 | New | 100/33/34 | 20 | 500 |

The remaining past 20% is not scored and is not used for parameter selection;
all strictly past rows are then used for final fitting. The unchanged grid is
`[0,1,2,5,10,20,50,100,200,500,1000]`. Original alpha/beta hit its upper edge;
neither new example selects a grid edge. No grid was expanded after results.

| Team (stable ID) | Historical matches/corners | Selection-training matches/corners | Validation corners | Unknown deliveries |
| --- | --- | --- | ---: | ---: |
| Aston Villa (59) | 15/63 | 10/40 | 6 | 1 |
| Arsenal (1) | 15/94 | 10/69 | 11 | 5 |
| Everton (29) | 16/92 | 10/57 | 13 | 14 |
| Leicester City (22) | 16/75 | 10/48 | 17 | 4 |
| Watford (23) | 16/65 | 10/35 | 13 | 3 |
| Liverpool (24) | 16/117 | 10/72 | 26 | 15 |

These are historical counts, not target-match results. All six teams satisfy
the training thresholds and have pooled, unsmoothed and shrunk delivery/shot
estimates available. Unknowns remain in descriptive and shot denominators;
delivery model probabilities condition on the five known categories. Each
report contains historical-frequency intervals and source corner IDs.

## Reproduction and evidence

Use the original project's absolute `.venv/Scripts/python.exe` from this feature
worktree. Assign `$Repo`, `$Python`, `$Records` and a **new** `$NewOutput` for the
machine in use; do not overwrite the completed batch. Original input locators:

- `$Repo/outputs/leagues-2015-16-corners/corner_summary.csv`, SHA-256
  `425f08f3d659391ede373b77ea15da95c468b435b1a53f299f6064758bb627d8`.
- `$Repo/data/ingested/leagues-2015-16/coverage_manifest.json`, SHA-256
  `29d3072a74efbf775b69d85c7ebeab3db027a83ae9ca1e7d9132352bc6132fb6`.

```powershell
& $Python -B -m unittest discover -s tests -p 'test_prematch*.py' -v
& $Python -B -m unittest discover -s tests -p 'test_analysis*.py' -v
& $Python -B -m unittest discover -s tests -p 'test_evaluation.py' -v
& $Python -B -m src.dossier select-additional `
  --corners "$Repo/outputs/leagues-2015-16-corners/corner_summary.csv" `
  --coverage-manifest "$Repo/data/ingested/leagues-2015-16/coverage_manifest.json" `
  --existing-dossier "$Repo/outputs/dossier-first-cutoff-safe-prematch" `
  --output $NewOutput --reference-record "$Records/reference-documents.json"
# After the entire selection/execution plan has been frozen:
foreach ($item in (Get-Content "$NewOutput/execution-plan.json" -Raw | ConvertFrom-Json).plans) {
  & $Python -B -m src.dossier build --selection $item.path
  if ($LASTEXITCODE -ne 0) { throw "Dossier failed; no replacement fixture is authorized." }
}
```

Test results before generation: **28 dossier tests** (14 existing, 14 added),
**37 analysis/regression tests**, and **21 evaluation tests**, all passed
(86 total, no skips). Existing full-main Windows receipt-path failure is outside
this focused run; a clean full-repository integration pass is not claimed.
Synthetic outcome-invariance probes hold fixture identities/dates/coverage fixed.
Separate tests exclude target-date/later rows from fitting. No invariance to
arbitrary calendar changes is claimed.

Each new folder contains `dossier.md`, `dossier.json`, `historical_corners.csv`,
`history_roles.csv` and `provenance.json`. Batch plans bind source hashes,
cutoffs, code hashes and settings (15 seconds, short limit15,1000 bootstrap draws,
seed5118) before fitting. `verification.json` checks hashes, source histories,
eligibility/counts, selection records and exact Markdown rendering without
rerunning fitting or intervals. Its SHA-256 and all dossier file hashes are
listed in `handoff/manifest.json`. The batch is local generated evidence, not
included in Git. Full-file source hashes include future bytes for identity;
future rows are excluded from every analytical calculation.

## Reader handoff and limitations

`handoff/README.md` lists exact local report paths/hashes for Mohamed and Asaad.
The original blank instrument and recording template are copied byte-for-byte;
separate blank records are supplied per reader and stable team view. No answers
are entered and #33's blocked reader validator is not used. Human reading,
discussion, approval of the reader protocol and usefulness evaluation remain
pending. These internal teammate reviews cannot establish coach usefulness.

Suitable verified pre-cutoff league360 evidence is not supplied; every setup
section stays unavailable and no retrospective tournament centers are loaded.
Disabled downloads do not measure provider availability. Frequencies and model
estimates have different denominators; intervals describe historical frequencies,
not model uncertainty. Historical provider publication timing is unverified.
The examples are related uses of one corpus/pipeline, not independent prediction
replications. Target-match outcomes were not inspected or scored. The selection
extension and additional artifacts still need source/owner review; no overall
submission-readiness or proposal-scope approval follows from reaching six teams.
