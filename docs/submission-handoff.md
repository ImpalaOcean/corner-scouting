# Submission navigation and paper handoff

For a new visitor, start with the [public README](../README.md), [current evidence links](evidence-access.md) and the [paper source/build guide](https://github.com/ImpalaOcean/corner-scouting/tree/codex/paper-evidence-draft/paper). Main contains the implementation; paper sources are on draft #29. The dated revision/build statuses below are historical handoff records, not the current author or reader status.

Reconciliation snapshot: paper source `82979a48a21675e1e0bf41ed0a23df3d861a6208`, inspected December 13, 2026. This is a fixed review/build snapshot, not a claim about the SHA of future documentation edits or a final submission freeze. Earlier inspected SHAs below identify historical evidence; they are not overwritten. The author-finalized ten-page candidate is recorded in [build status](../paper/BUILD-STATUS.md); earlier build/inspection statements below retain their historical scope.

This supplements Mo's [reproduction guide](reproducibility.md) and
[evidence-access page](evidence-access.md) at #43 head
`42f49900b8f5e0dc4531cb414869c5b399263659`. Those pages are the authoritative
starting point for their reviewed systems/reproduction scope; this page does not
duplicate installation, SQL recipes, bundle tables or archived-plan instructions.

## Module navigation

Use the environment's Python from the repository root. Recipes/inputs are in the
linked guides; full data and saved outputs do not arrive with a Git clone.

| Merged entry point | Purpose / instructions |
| --- | --- |
| `python -m src.data` | Pinned ingestion/cache and coverage; [coverage](data-coverage.md) |
| `python src/run_corner_batch.py` | Local provider JSON; standard-library fixture in README, [extraction rules](corner-extraction-methods.md) |
| `python -m src.analysis` | Chronological summaries/prediction; [evaluation](evaluation.md), [outputs](analysis-outputs.md) |
| `python -m src.analysis.report`, `python -m src.analysis.compare` | Report/reconcile saved analyses; report generation can refit/bootstrap, not just view files |
| `python -m src.setups` | Static frame clustering; [spatial methods](spatial-results.md) |
| `python -m src.profile_tournament_360`, `python -m src.profile_tournament_setups` | [Delivery coverage](tournament-360-delivery-coverage.md), [shared retrospective profiles](tournament-shared-cluster-team-profiles.md) |
| `python -m src.dossier` | Select/build and merged additional-team extension; use [Mo's current recipes](reproducibility.md#dossier-and-timing-handoff) |
| `python -m src.systems.run` | Optional SQL parity workflow; use [Mo's guide](reproducibility.md) |

Full-tournament spatial fits cannot enter prematch views without a separate
strictly pre-cutoff fit. Unknown deliveries, partial 360 coverage, probability
floors and conditional intervals retain their documented limitations. Fixture
success and systems parity do not establish football ground truth or usefulness.

## Dated integration boundary

Mo's historically reviewed main remains `b94be6f1ee5fef44d1a7c2994e6a98e6077d23ea`.
After that review, #34 merged at
`4c51919f49bc2a2c83919cbe6d1aad306a62dd4a`, retaining the .5/k4 primary while
adding .8/.9 threshold evidence. #35/#41 and #36/#40 now supply the merged
supplementary protocol/results and software guards. They do not establish
camera-bias control, historical execution approval or scope acceptance.

At the December 10 integration checkpoint, main `ffddd09040b100a3eda7ae8562f01e13bcd0c892` included #33/#39
(endpoint recovery/reader hardening), #42 (actual export documentation), and
#43/#44 (Mo's guides plus navigation/checklist). #37/#38 remain integrated.
At that checkpoint kloppy/lab equivalence, reader approval/evaluation and final submission were unresolved. Reader approvals and joint feedback are now supplied; final scope/submission decisions remain separate. Only #29 remains the open draft manuscript at
this recorded check; its source is not in main.

See the actual [open PRs](https://github.com/ImpalaOcean/corner-scouting/pulls)
before a later release; no final approval is inferred from this snapshot.

## Build the separate paper draft

Mo inspected historical #29 source `3d8e43380dd4c8aa2035a86a2601b7e39a2fc966`.
The historical December 10 inspected candidate source was `905a5f9d29282b0847e4ec890587069f2c3a3c04` on
`codex/paper-evidence-draft`. Use a separate checkout and its `paper/` directory;
do not switch a dirty working tree. Retain `sigconf,nonacm`, all table fragments,
figure assets and `references.bib`. The nine-page editorial candidate and its separate build receipt are described
in #29's `paper/BUILD-STATUS.md`; this is not final submission approval. November 28 v4/eight-page
archives are historical baselines, not the final submission artifact.

Use #29's existing `paper/OVERLEAF.md` with that historical/current distinction:
XeLaTeX and BibTeX/`ACM-Reference-Format`, not Biber. With a full TeX distribution,
from `paper/`, create a new output directory then use the existing build command:

```powershell
latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=NEW_ABSOLUTE_BUILD_DIRECTORY main.tex
```

This command/guide was inspected, not compiled in this reconciliation. Replace the
placeholder and quote paths containing spaces. Preserve all old archives/builds;
record source/ZIP/PDF hashes and inspect every page/log after final accepted edits.
Do not invent author or conference metadata or alter margins/fonts for page count.

## Separate check scopes

Mo's [December 10 receipt](final-reproducibility-review.md) reports **263 tests
passed with no skips** and **18 successful CLI checks**, with optional dependencies
available, against main `b94be6f`; he inspected paper `3d8e433` and explicitly did
not rebuild/authenticate its nine-page PDF. His fixture/standalone and hosted
integrity checks remain attributed to him. They were not independently replayed
for this reconciliation and do not validate later integrations/final submission.

Our preserved minimal-environment record uses a separate Python 3.13.0 environment
without optional packages: **8 batch tests passed, 1 Parquet skip**; **14 CLI help
checks passed**, six systems help checks were blocked by missing DuckDB and their
flags were source-inspected. The standard-library fixture yielded 2 matches,
1 corner/1 shot/0 goals and refused overwrite without changing bytes. These are
distinct checks, not additional cases to add to Mo's test total. No experiments,
new installs, reader responses or paper build were run during reconciliation.

The original detailed local docs and check receipts remain preserved separately.
Use the [submission checklist](submission-checklist.md) for authors, scope, reader
evidence, source/PDF identity, final access checks and submission authorization.

## December 12 evidence status

Joint AI-assisted internal reader feedback is complete, with deviation from independent completion disclosed; no independent agreement claim. Mohamed approves packaging from his owner role and retains R3/R7 limitations in the unchanged reports. Utkarsh spatial wording sign-off and supplied author details are recorded in the paper evidence index. Prediction receipts now verify saved artifact identity/reliability image and supplied endpoint consistency; historical execution remains author-reported. Final authorship/order, broader scope and submission approval remain pending.


## December 13 handoff inspection baseline

Main 4c1fa39320d878d34be076954e28067800c7fe89 and draft #29 bf47b88bf75e34f3c8a14df6e18ef27d5b93b352 were the inspected refs before the closeout/author commits. The candidate preserved at that checkpoint is ten pages; its identity and verification distinctions are in the evidence index A4/C5. Earlier nine/eight-page build references above remain historical instructions/receipts. No rebuild or hosted-candidate verification is claimed here.

The existing clean-environment receipt records 320 passed, 0 skips, 0 failures/errors at exact source ffddd09040b100a3eda7ae8562f01e13bcd0c892, including Python/SQL fixture parity and destination protection. It was not rerun for this update. Mo's separately reported 263 tests/18 CLI checks and reviewed revisions remain intact. The [current checklist](paper-completion-checklist.md) and [single scope register](scope-decision-register.md) distinguish completed handoffs from pending team decisions, author metadata and submission. Do not repeat accepted owner reviews merely for unrelated documentation changes.


## Author confirmation - December 13, 2026

Diego reports that all six authors approved the listed order and Asaad confirmed the publication name Asaad Faris Husein. All six affiliations are Carleton University, Ottawa, Canada. This confirmation is supplied by Diego in this conversation, not independently recovered from GitHub. No emails, departments or student numbers are added to public files. This closes author-name, affiliation and order gates only; scope decisions and final-submission authorization remain pending.
Historical missing-author/order requests are superseded. The new candidate/build identity is in paper/BUILD-STATUS.md; earlier PDFs remain unchanged.
