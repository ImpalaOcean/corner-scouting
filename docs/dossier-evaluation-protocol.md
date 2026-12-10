# Dossier evaluation protocol (Asaad and Mohamed)

Status: **draft for agreement**, version 2, 2026-11-29. It becomes final when
Mohamed and Asaad both approve it on the PR. No responses are collected before
then, and sections 2 to 5 do not change after the first response.

This replaces the earlier proposal in `docs/dossier-evaluation-plan.md`,
which is left unchanged because the paper evidence index records its hash.

## Instrument

The questions are the reader form in `docs/dossier-reader-evaluation-form.md`
(PR #29): checklist items R1 to R8 answered yes, no, unsure or NA with the
report section or supporting IDs; four free text prompts; clarity and
usefulness rated 1 to 5 with reasons; missing information; and an independent
completion confirmation. This protocol does not add or reword items.

Readers record answers either in the Markdown template
(`docs/dossier-reader-recording-template.md`, one copy per reader and
competition/season/team/fixture view) or in the equivalent CSV made by
`src.analysis.reader_eval`, which uses the same item text word for word (checked by
`tests/test_reader_eval.py`). The CSV is recommended because it checks
completeness and compares readers without anyone retyping answers.

## 1. Predictive accuracy: scoped out for dossiers

The question "do the dossier's model expectations predict the upcoming
fixture?" is **not** evaluated, and the paper says so explicitly. No rolling
fixture by fixture scoring is planned.

Reasons: only a handful of fixtures get dossiers, and a single fixture holds
only a few corners to score; a meaningful rolling check would have to be
predeclared and run over many fixtures, which the timeline does not allow.
The paper reports predictive accuracy only from the season level test (80
league teams, 3,154 locked test corners), states that the dossier reuses those
formulas on strictly earlier history, and does **not** claim the dossiers
themselves were validated as predictions. Readers never see target outcomes.

## 2. What is evaluated

Every dossier Mohamed builds for the paper with `python -m src.dossier
build`, selected outcome blind (dates and coverage only), covering at least
five distinct teams, plus the original Aston Villa and Arsenal dossier
unchanged. Each dossier folder holds exactly one Markdown report; every file's
SHA-256 is frozen with the form.

The review unit is one competition/season/team/fixture view, identified by
`competition_id:season_id:team_id:fixture`. A paired-fixture report supplies two
separate team views, each with its own complete question group. Both views may
share a report path and hash. The frozen three-fixture handoff therefore has six
team views per reader and twelve individual records across the two readers.
Folders, display names and shared report hashes are not substitutes for team identity.

## 3. Readers

* **Core readers:** Mohamed and Asaad, independently. Both helped build the
  system, so they are internal, not naive, readers; the paper says so.
* **Optional extra readers:** none planned. If any are added, they must be
  named before the form is frozen, use the same form, and be reported
  individually.

## 4. Procedure

1. Mohamed builds all dossiers and shares the folders.
2. One person freezes the form once and shares the folder:

       python -m src.analysis.reader_eval form --dossier <every dossier folder> --output outputs/reader-eval-form

3. Each reader copies `reader_form.csv` as `reader_<name>.csv` and fills it
   alone. Leave nothing defaulted to yes. No discussion of answers until both
   readers have finished.
4. Each reader runs this until it reports 0 problems:

       python -m src.analysis.reader_eval check --form reader_<name>.csv --form-folder outputs/reader-eval-form

5. One person runs:

       python -m src.analysis.reader_eval summarize --form-folder outputs/reader-eval-form --forms reader_asaad.csv reader_mohamed.csv --output outputs/reader-eval-results

   It refuses forms that differ from the frozen form or are incomplete, then
   copies both original responses unchanged into `responses/` with their
   hashes before writing `checklist_agreement.csv`, `disagreements.csv` and
   `ratings.csv`.
6. Readers discuss each checklist disagreement and record the outcome in a
   separate record (item, both initial answers, agreed change or reason,
   anything unresolved, both confirmations), as the recording template
   describes. Initial answers are never edited.
7. An item still answered no after discussion is a dossier defect. Mohamed
   decides whether to fix it; a fix means a rebuilt dossier, and the paper
   reports results for the version that was read.

## 5. Reporting in the paper

* Participation: who read which team views, and any missing or NA items.
* Per checklist item: team views answered yes by both readers, and first round
  disagreements.
* P1: whether each reader's answer matches the report, agreed together.
* P3, P4 and missing information: short themes, with the full answers kept in
  the evidence folder.
* Clarity and usefulness: every rating per reader and team view, no averages,
  no tests. These are internal ordinal ratings, not a validated scale or a
  coach endorsement.
* Limitations: few dossiers, two internal readers, a form written by the
  team that built the reports, and no outcome based scoring (section 1).

## 6. Timeline

| Step | Owner | By |
| --- | --- | --- |
| Agree this protocol on the PR | Mohamed and Asaad | December 1 |
| Build at least five team dossiers; freeze the form | Mohamed | December 3 |
| Independent reading and `check` | Mohamed and Asaad | December 4 |
| `summarize`, discussion record, paper text | Asaad with Mohamed | December 5 |

## Hardening and instrument dependency

Diego's hardening preserves Asaad's implementation credit. CSV schema version 4
freezes the same checklist/prompts/ratings and the metadata required by the agreed
form; no new rating criteria are added. The two agreed blank documents are
included byte-for-byte from paper #29 commit
`6c6f6f0bfca754ec54061058f76482fb7ae10dc1`.
`src/analysis/reader_instrument_v4.json` records document hashes, the team-view unit
and exact item text.
Fidelity tests fail on missing documents, rather than skipping. `check` requires
the frozen master folder; reader/date metadata and the name/date confirmation
must be supplied by the reader. Competition/season/team/fixture identities and
cutoff are frozen from the structured dossier. Each team receives all 17 items, including optional reading
time: six team views give 102 CSV rows per reader. Completeness checks compare
every frozen field and reject an omitted entire team group. Summary denominators
count team views; disagreements and ratings carry the stable view identity.
Keep all earlier forms/responses unchanged; schema version 4 must
be frozen before any new administration and must not be used to relabel prior
responses. Reader approval and usefulness evaluation remain pending.

The draft substantive protocol remains version 2 pending reader approval; version 4
identifies the hardened CSV transport/instrument schema, not newly approved questions
or a completed human evaluation. Document fidelity hashes use canonical LF text;
the instrument receipt uses canonical JSON so checkout newline conversion is harmless.
