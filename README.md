# corner-scouting


New link: https://drive.google.com/drive/folders/19wPP8zwQFnJyhBdQj70LaV7_fFPiye0b?usp=sharing
Analyzing team corner-kick tendencies and outcomes using StatsBomb open data. This project produces reproducible analyses and per-team scouting dossiers focused on corner-kick tendencies, outcomes, and recommendations.

Team members (approved paper author order, as supplied by Diego)

- Diego Fuentes
- Utkarsh Kohli
- Asaad Faris Husein
- Ebtesam Aloubid
- Mohamed Hamail
- Mohammed Hassan

All authors: Carleton University, Ottawa, Canada.


Deadlines

- Proposal deadline: October 19, 11:59 PM
- Final paper deadline: December 18, 11:59 PM

Planned outputs

- Corner table (aggregated corner events and outcomes per team)
- Team statistics (corner creation, success rates, shot generation from corners)
- Static setup groups (common player/ball placements and roles on corners)
- Scouting dossier (team-by-team PDF or notebook summarizing tendencies and recommendations)

Installation and execution

Choose one quickstart route. For standard-library-only extraction:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -B src/run_corner_batch.py --manifest tests/fixtures/corner_batch/manifest.json --output outputs/python-fixture --window 15 --short-limit 15
```

It produces two manifest matches, one invented corner, one shot and zero goals;
the zero-corner match remains in the manifest. CSV extraction needs no optional
package. The optional SQL route below additionally checks Python/SQL agreement.

For the optional SQL route, from the repository root in PowerShell using Python 3.11:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src/systems/requirements.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m src.systems.run --manifest tests/fixtures/corner_batch/manifest.json --output outputs/systems-fixture --parquet --bootstrap 0
```

The fixture needs no downloads and produces one invented corner across two matches, with Python/SQL agreement. Choose a new output folder on each run.

For module navigation, the separate draft-paper build and pending integration
status, see [the submission handoff](docs/submission-handoff.md). The
[submission checklist](docs/submission-checklist.md) keeps final approval separate
from Mo's scoped reproduction sign-off. No final-paper readiness follows from a
successful fixture or test suite.

See [the execution guide](docs/reproducibility.md) for real-data and dossier commands, [the experiment protocol](docs/systems-experiments.md) for the historical full-corpus checks and benchmarks, and [the measured systems results](docs/systems-results.md) for their findings. [Shared evidence](docs/evidence-access.md) lists verified downloads and checksums. The [final reproducibility review](docs/final-reproducibility-review.md) records the December 10 checks against integrated main; it does not certify the final paper build.

OLD LINK: https://drive.google.com/drive/folders/1VqjDC-j2P2vSXZmH6q83Rtac_39KSRYG?usp=drive_link
