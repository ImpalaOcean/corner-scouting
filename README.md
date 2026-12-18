# corner-scouting

Corner-delivery and outcome analysis from pinned StatsBomb open events, with
partial 360 setup profiles and cutoff-safe historical team dossiers.

The saved study covers **16,565 corners in 1,632 matches**. In the league holdout,
team-history shrinkage improves delivery prediction over pooled averages; the
primary shot comparison shows no clear improvement over pooling. Spatial
profiles are retrospective descriptions of incomplete snapshots. The dossiers
and joint internal feedback do not establish general scouting usefulness or
causal tactical recommendations. See the [candidate paper](paper/README.md) and
[systems results](docs/systems-results.md) for evidence and limitations.

## Paper and code versions

The team approved the paper and accepted the documented scope deviations. The approved ten-page candidate is from source `27698a9deec28a4b7666ceb8abc163acf8880f53`; its PDF is `corner-scouting-submission-candidate.pdf`, SHA-256 `0469d862cbf9c9711e6904c1bd0d103371fd8bb47a304cba4097fb4816d48d07`. Course-form submission and its receipt remain pending. See the [paper sources](paper/README.md) and [evidence guide](docs/evidence-access.md).

### Historical paper-branch snapshot

All intended implementation modules are on `main` (audit baseline
`4c1fa39320d878d34be076954e28067800c7fe89`). The following snapshot describes the earlier paper review on
**[draft PR #29](https://github.com/ImpalaOcean/corner-scouting/pull/29)**, not yet
merged into main. Its [source and build guide](paper/README.md) include all tables,
figure assets and bibliography. The author-finalized manuscript snapshot is
`82979a48a21675e1e0bf41ed0a23df3d861a6208`; the recorded candidate is ten pages. Later documentation commits
do not imply a scientific rerun or final submission approval. The PDF is a
separate course-submission artifact; older v4 archives are historical.

## Install and try a download-free example

Use Git and Python 3.11 (fresh checks used 3.11.9). From a terminal:

```powershell
git clone https://github.com/ImpalaOcean/corner-scouting.git
cd corner-scouting
python -m venv .venv
.\.venv\Scripts\python.exe -B src/run_corner_batch.py --manifest tests/fixtures/corner_batch/manifest.json --output outputs/python-fixture --window 15 --short-limit 15
```

The Python CSV route uses only the standard library. It processes two invented
matches and exports one corner, one shot and zero goals; the zero-corner match
remains in the manifest. No Drive access, provider downloads or private script
is needed. Run from the repository root. On macOS/Linux, use
`.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

For optional SQL and Parquet support, in the same environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r src/systems/requirements.txt
.\.venv\Scripts\python.exe -B -m src.systems.run --manifest tests/fixtures/corner_batch/manifest.json --output outputs/systems-fixture --parquet --bootstrap 0
```

This pins DuckDB 1.4.3 and pyarrow 23.0.1; no external database server is needed.
The invented fixture checks Python/SQL field agreement. Every destination must
be new; an existing folder is refused. Generated `outputs/`, provider `data/`
and `.venv/` are ignored by Git. To run the full software suite separately:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

The existing clean-environment **320-pass/no-skip** receipt belongs specifically
to source `ffddd09040b100a3eda7ae8562f01e13bcd0c892`. The December 13 newcomer
check ran the fixture routes and CLI helps, not a fresh full suite or corpus
experiment. Optional plot regeneration uses
`src/setups/requirements-figures.txt` (matplotlib 3.11.2); existing paper figures
do not require installing plotting packages to compile.

## Obtain source data and reproduce workflows

[Hudl/StatsBomb Open Data](https://github.com/hudl/open-data) is the provider;
respect its attribution and data-use terms. Configurations pin revision
`4b73468fc5b0f1950f9f66fada70ad3a4f9327cb`. Raw data is deliberately not in Git.
These commands download the selected provider catalogs/events into a local
cache and create manifests; they are not needed for the invented quickstart:

```powershell
.\.venv\Scripts\python.exe -B -m src.data --config configs/data/leagues-2015-16.json --parquet
.\.venv\Scripts\python.exe -B -m src.data --config configs/data/wc2022-euro2024.json --parquet
```

League 360 downloads are disabled; tournament 360 downloads are requested.
Inspect coverage manifests rather than assuming availability. Once cached,
`--offline --output NEW_DIRECTORY` replays verified data without network
access. See [acquisition and coverage](docs/data-coverage.md) and the
[existing reproduction guide](docs/reproducibility.md) for full commands,
standalone extraction/comparison and archived-path guidance. Those real-data
commands were inspected, not executed in this handoff check.

| Workflow / entry point | Existing instructions |
| --- | --- |
| Ingestion: `python -m src.data` | [Coverage](docs/data-coverage.md) |
| Python extraction: `python src/run_corner_batch.py` | [Extraction rules](docs/corner-extraction-methods.md), [actual contract](docs/data-contract.md) |
| Team summaries/prediction: `python -m src.analysis` | [Evaluation](docs/evaluation.md), [outputs](docs/analysis-outputs.md) |
| Static setups: `python -m src.setups` | [Setup entry point](src/setups/README.md), [spatial results](docs/spatial-results.md) |
| Historical dossiers: `python -m src.dossier` | [Dossier guide](src/dossier/README.md), [reproduction commands](docs/reproducibility.md#dossier-and-timing-handoff) |
| SQL/reference comparison: `python -m src.systems.run` | [Mo's reproduction guide](docs/reproducibility.md) |
| ACM paper | [Public paper source/build instructions](paper/README.md) |

The workflows use new destinations and local manifests, not Diego's absolute
paths. Saved historical manifests may retain old paths and exact byte/code
receipts. Use documented input overrides for supported evidence inspection, or
generate fresh plans from acquired inputs; do not rewrite archived receipts to
make them appear portable. Primary settings are 15 seconds/15 units, with
chronological model selection and eligibility rules in the linked methods.
Full-tournament setup fits must not enter prematch views.

## Supplementary evidence

[Evidence access and SHA-256 checksums](docs/evidence-access.md) is the single
entry point for saved primary/window results, spatial outputs, systems evidence,
short-threshold sensitivity and six-team dossiers. Current copies in the
[project evidence folder](https://drive.google.com/drive/folders/19wPP8zwQFnJyhBdQj70LaV7_fFPiye0b) were downloaded without sign-in and
hash/CRC-checked on December 13. Drive is **not required for execution from
provider data**; it supplies saved-result inspection and historical receipts.
Historical paper snapshots inside bundles are not the current manuscript.

Private reviewer responses, student numbers, caches and internal notes are not
required public dependencies. No repository-wide code license is invented;
provider terms remain separate. The team-approved scope deviations are
documented above; course-form submission and its receipt remain pending.

## Team

Approved paper author order, as supplied by Diego: Diego Fuentes; Utkarsh Kohli;
Asaad Faris Husein; Ebtesam Aloubid; Mohamed Hamail; Mohammed Hassan. All are
affiliated with Carleton University, Ottawa, Canada. Ebtesam owns ingestion,
Diego extraction/integration, Asaad analysis, Utkarsh spatial work, Mohamed
dossiers, and Mohammed Hassan (Mo) systems/reproduction; original implementation
and review credit is retained in the linked documents.
