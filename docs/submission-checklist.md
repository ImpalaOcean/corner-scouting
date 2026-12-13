# Submission checklist

Original review context: December 10, 2026 main `b94be6f` and paper `3d8e433`.
Integration status refreshed against main `ffddd09040b100a3eda7ae8562f01e13bcd0c892`
and draft #29 `905a5f9d29282b0847e4ec890587069f2c3a3c04`. A tick requires its stated evidence; neither a PR title, compiled PDF
nor planned deadline establishes completion. This checklist does not change the
paper or approve outstanding scope.

## Source, PDF and public repository

- [x] Public repository exists: https://github.com/ImpalaOcean/corner-scouting.
  The inspected `paper/main.tex` in #29 contains that URL; line numbers vary by revision.
- [ ] Confirm the URL remains clickable in the final PDF and that the public
  release/tag contains the methods actually cited. Final release SHA/tag: pending.
- [ ] Freeze final paper source commit, complete source ZIP and internal manifest;
  record ZIP filename, bytes and SHA-256. Final source ZIP: pending.
- [ ] Record final PDF filename, bytes, SHA-256, pages, build engine/package versions
  and source correspondence. Final submission PDF: pending. Historical eight-page
  v4 and the separate nine-page dossier candidate remain preserved, not approved
  substitutes for the eventual final version.
- [ ] Resolve bibliography/figure execution provenance qualifications, check all
  citations, table denominators, figure labels, cross-references and reading order.
- [ ] Inspect every final page and log for clipping, float order, empty columns,
  unresolved references and overflow. Recheck the recorded small bibliography
  vertical-box warning. Confirm course page policy, including references.
- [ ] Confirm no author placeholders or invented ACM conference metadata remain;
  preserve required acmart sigconf format without padding/manipulated geometry.

## People, decisions and evidence

- [ ] Obtain confirmed author names/order, affiliations and contribution statements
  from the team. README member/role lists and Git authorship are not confirmation.
- [x] Ingestion/coverage owner review and Mo's scoped systems review are recorded
  on #29. These do not approve the whole submission or replace final section review.
- [ ] Apply/review Asaad's conditional prediction edits using their actual source
  artifacts; keep the floor-probability and conditional-interval caveats. Do not
  treat reported reruns or a resolved commit identifier as verified execution.
- [ ] Obtain final spatial wording review; qualify .5 primary versus .8/.9 checks,
  observed-player normalization, supplementary k selection, missing 360 and
  retrospective-only fits. Preserve original primary results.
- [ ] Obtain actual protocol approval/execution evidence if available; otherwise
  retain the honest historical gap and record any later exploratory acceptance.
  No backdated approval or prospective-freeze claim.
- [x] #34 threshold evidence merged into main at
  `4c51919f49bc2a2c83919cbe6d1aad306a62dd4a`: .8/.9 checks retain 581/473 usable
  corners while preserving the .5/k4 primary. Only the threshold-evidence gap is
  closed; supplementary observed-total normalization and k-selection are also
  merged through #35/#36. Camera-control interpretation and scope decisions
  remain unresolved. Mo's earlier reviewed revisions/test counts are unchanged.
- [x] Reviewed software/documentation integrations #39 into #33, #40 into #36,
  #41 into #35, #42 and #43/#44 are merged. Implementation integration is not
  reader-protocol approval, historical execution authentication or scope acceptance.
  Keep #29 draft until its own human and submission gates are satisfied.
- [ ] Obtain team decisions on bounded corpus/proposal scale, Ligue1 source gap,
  kloppy/lab schema differences, omitted duration/shot-location/context/maps,
  visibility/k differences and dossier packaging. Document accepted deviations;
  do not relabel missing implementation as equivalence or completed evaluation.
- [x] Three saved fixture reports cover six eligible team views, through merged
  #37. Repeated builds do not increase that count.
- [ ] Mohamed/team accept the three-fixture packaging; this does not demonstrate
  usefulness. Suitable verified pre-cutoff 360 remains unavailable for the examples.
- [ ] Confirm reader protocol/instrument and collect independently completed
  Mohamed/Asaad records for matching team views. Preserve any existing originals;
  do not migrate/rewrite answers. Validate completeness before discussion.
- [ ] Keep initial responses and later discussion/resolutions separate. Report
  these as two internal readers involved in the project, not independent coaches,
  football ground truth or fixture-level predictive scoring. No responses were
  inspected or filled by this documentation task.
- [x] The finalized Diego–Asaad extraction audit is already documented separately
  with enriched-source-consistency and undefined-kappa limitations. Do not expose
  original reviewer sheets or confuse it with the pending dossier reader evidence.

## Reproduction, access and release

- [x] Standard-library offline example and destination protection were checked;
  see [handoff](submission-handoff.md). This is a fixture check, not corpus parity.
- [x] Mo completed the December 10 reproducibility review at main `b94be6f`
  and inspected paper `3d8e433`: see [his review receipt](final-reproducibility-review.md)
  and [actual sign-off](https://github.com/ImpalaOcean/corner-scouting/pull/29#pullrequestreview-6287504185).
  This is scoped sign-off, not testing of final submission or later integrations.
- [ ] Final approved source after remaining integrations receives its own release
  checks; preserve separate evidence levels and optional-dependency qualifications.
- [ ] Confirm final shared-file permissions through the intended reader account,
  file-specific links, exact SHA-256 and ZIP membership/internal manifest checks.
  The links in the handoff are previously verified receipts, not fresh access tests.
- [ ] Preserve scientific result hashes and historical receipts. Label newly
  calculated fingerprints and newline equivalence separately from exact matches.
  Do not overwrite archives or silently rewrite paths/hashes.
- [ ] Confirm the intended public code license and provider attribution/terms.
  No top-level repository LICENSE is present at the inspected main; none is
  selected or invented by this task.
- [ ] Public bundle allowlist excludes raw provider data, caches, virtualenvs,
  reviewer sheets/answers and unrelated archives. Private evidence backup uses a
  confirmed restricted destination. No upload was made here.
- [ ] Owners accept the final integrated source/evidence and authorize release
  and submission. Freeze the approved source/PDF before producing a new final
  bundle; retain older builds and evidence unchanged.
- [ ] Record submission destination, authorized submitter, timestamp and receipt.
  Submission confirmation: pending. No commit, push, merge or submission occurred
  during this documentation preparation.

## December 10 review and confirmed author record

Mo's authoritative reproduction guide and evidence-access page are in PR #43
head `42f49900b8f5e0dc4531cb414869c5b399263659`. His receipt reports **263 tests
passed, no skips**, **18 successful CLI checks** with DuckDB/pyarrow available,
fixture and standalone comparison execution, and 429 inventoried hashes across
three downloaded ZIPs. These are Mo-reported checks, not rerun by this task.
Our separate minimal Python 3.13 environment recorded **8 batch tests passed,
1 optional Parquet skip**, 14 successful CLI helps and six blocked by missing
DuckDB; optional systems flags were inspected. Do not add these into a combined
test total or imply either set validated final submission. See the
[submission handoff](submission-handoff.md) and Mo's [evidence-access page](evidence-access.md).

Explicitly confirmed by Mo's linked review: **Mohammed Hassan — Carleton University**.
Author order and every other member's details remain unconfirmed. Do not populate
the manuscript author block from role lists. His supplied contribution statement
is preserved verbatim:

> implemented the independent DuckDB corner extractor, field-level Python/SQL comparison and workflow runner; completed full-corpus parity checks, clean-checkout reproduction, extraction/dossier timings and evidence packaging; documented the systems results and reviewed the systems section and reproduction instructions.

Mo did not rebuild or authenticate the new nine-page PDF. His systems and
reproducibility sign-offs do not accept outstanding scope deviations, dossier
packaging or the whole submission.

## Active December 10 status

Technical integration through #33/#39, #35/#36 and #42/#43 is merged. Prior open-PR notes and tests above are historical review records. Latest software integration:291 passed,29 optional skips,0 failures/errors. Supplemental normalization is not camera control. Reader protocol/evaluation, scope decisions, author order/details, final owner approval and submission remain pending. See [scope register](scope-decision-register.md) and [candidate build status](../paper/BUILD-STATUS.md). No final release/tag is created.

## December 12 evidence status

Joint AI-assisted internal reader feedback is complete, with deviation from independent completion disclosed; no independent agreement claim. Mohamed approves packaging from his owner role and retains R3/R7 limitations in the unchanged reports. Utkarsh spatial wording sign-off and supplied author details are recorded in the paper evidence index. Prediction receipts now verify saved artifact identity/reliability image and supplied endpoint consistency; historical execution remains author-reported. Final authorship/order, broader scope and submission approval remain pending.

Confirmed December 12 author record: **Utkarsh Kohli; Carleton University; Ottawa, Canada**. Supplied contribution, verbatim: "360 static setup analysis (src/setups), spatial results, and the supplementary protocols and analyses." [Owner source](https://github.com/ImpalaOcean/corner-scouting/pull/29#issuecomment-7665377503). This does not confirm author order or other missing members' affiliations.
