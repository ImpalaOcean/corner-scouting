# corner-scouting

https://drive.google.com/drive/folders/1VqjDC-j2P2vSXZmH6q83Rtac_39KSRYG?usp=drive_link
Analyzing team corner-kick tendencies and outcomes using StatsBomb open data. This project produces reproducible analyses and per-team scouting dossiers focused on corner-kick tendencies, outcomes, and recommendations.

Team members

- Utkarsh Kohli (101423390)
- Diego Fuentes (101322494)
- Asaad Faris Husein (101238276)
- Ebtesam Aloubid (101260655)
- Mohamed Hamail (100834454)
- Mohammed Hassan (101264727)


Deadlines

- Proposal deadline: October 19, 11:59 PM
- Final paper deadline: December 18, 11:59 PM

Planned outputs

- Corner table (aggregated corner events and outcomes per team)
- Team statistics (corner creation, success rates, shot generation from corners)
- Static setup groups (common player/ball placements and roles on corners)
- Scouting dossier (team-by-team PDF or notebook summarizing tendencies and recommendations)

Installation and execution

From the repository root in PowerShell, using Python 3.11:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src/systems/requirements.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m src.systems.run --manifest tests/fixtures/corner_batch/manifest.json --output outputs/systems-fixture --parquet --bootstrap 0
```

The fixture needs no downloads and produces one invented corner across two matches, with Python/SQL agreement. Choose a new output folder on each run.

See [the execution guide](docs/reproducibility.md) for real-data and dossier commands, [the experiment protocol](docs/systems-experiments.md) for the historical full-corpus checks and benchmarks, and [the measured systems results](docs/systems-results.md) for their findings. [Shared evidence](docs/evidence-access.md) lists verified downloads and checksums. The [final reproducibility review](docs/final-reproducibility-review.md) records the December 10 checks against integrated main; it does not certify the final paper build.
