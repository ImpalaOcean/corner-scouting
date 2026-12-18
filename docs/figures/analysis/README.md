# Prediction figures: provenance receipt

Asaad reports regeneration/checking on 2026-11-28. The longer revision previously
supplied here, `2352b53cf7f0`, does not resolve. His actual
[November 30 owner comment on #29](https://github.com/ImpalaOcean/corner-scouting/pull/29#issuecomment-7267470890)
identifies `2352b53`, which uniquely resolves to
`2352b53545cf71768e3907891b10eaedc37ecac3`. This is an authentic author-reported
revision, not a SHA guessed from nearby main history. It does not independently
authenticate the rerun. Run/code/input receipts, commands and environment still
need to establish that execution. The figure execution-provenance item remains
open in draft #29; resolving the reported revision does not close it.

## Result

Asaad reports that the three committed PNGs were regenerated and are **byte
identical** to the files in this folder. The reported rerun is said to plot data byte identical
to the frozen predictive run E (`6a64fbdde561`).

| Figure | SHA-256 | Plots |
| --- | --- | --- |
| `fig_paired_differences.png` | `d99bbf3e22dd888aa2c0d744b85648ff22c799b5846aaacee090033b84c5cf40` | Shrunk minus pooled, overall (`evaluation_differences.csv`) and per league (`results_by_competition.csv`), 95% match bootstrap |
| `fig_team_delivery.png` | `96c6c75db0a2248f57c130b9da1e6b6d2f37bdd003f32365618f26c2091af4c2` | Per team delivery log loss, shrunk minus pooled, with intervals (`team_evaluation.csv`) |
| `fig_window_sensitivity.png` | `e4438fd0afffd4b8633dfaa8042d06dcb1927b07d7fd8dd8481339960c6ed55f` | Shrunk minus pooled per outcome window (each window's `evaluation_differences.csv`) |

## How Asaad reports checking it (historical execution unverified)

1. Inputs: the four league corner tables match the hashes recorded in
   `docs/leagues-2015-16-window-sensitivity.md` exactly:
   15 s `425f08f3d659...627d8`, 10 s `89d636eab7f2...072e1b`,
   20 s `d93ff0e66985...a0340e`, uncapped `3e036aed9bcf...c71a356`.
2. Analysis: `python -m src.analysis` was rerun on each table with the current
   code. All 40 result files recorded in the paper evidence index (PR #29,
   `docs/paper-evidence-index.md`) for the primary and three window runs are
   byte identical, including `evaluation_differences.csv`
   (`d4761384edc1...4b71a`), `evaluation_summary.csv`, `alpha_selection.csv`,
   `team_evaluation.csv`, `team_predictions.csv`, `reliability.csv`,
   `profile_stability.csv`, `match_splits.csv`, `team_summary_v1.csv` and
   `period_summary.csv`. Only `analysis_manifest.json` and
   `input_contract.json` differ, because they record paths, times and the
   code revision.
3. Figures: `python -m src.analysis.report` was run on those outputs. Its
   rebuild step reproduced every saved overall score before plotting. The
   per league table it plots is `results_by_competition.csv`
   (`a72164d9d475...a5b3f5`); the overall and window tables are copied from the
   runs (`results_overall.csv` `2f0a76f8bdce...eada7`, `window_sensitivity.csv`
   `c8844220459...e79fa`).

Environment: Python 3.13.18, matplotlib 3.11.2, Linux. Other matplotlib
versions or fonts can change the PNG bytes without changing the plotted
values; the data hashes above are the stronger check.

## Reproduce

From a checkout with the four league corner tables in place (see
`docs/league-2015-16-runs.md`):

    python -m src.analysis --input outputs/leagues-2015-16-corners/corner_summary.csv --output outputs/analysis_w15
    python -m src.analysis --input outputs/leagues-2015-16-window-10/corner_summary.csv --output outputs/analysis_w10
    python -m src.analysis --input outputs/leagues-2015-16-window-20/corner_summary.csv --output outputs/analysis_w20
    python -m src.analysis --input outputs/leagues-2015-16-window-uncapped/corner_summary.csv --output outputs/analysis_wuncapped
    python -m src.analysis.report --run outputs/analysis_w15 --windows outputs/analysis_w10 outputs/analysis_w20 outputs/analysis_wuncapped --output outputs/report_leagues

Then compare `sha256sum outputs/report_leagues/*.png` with the table above.

## Caption suggestions

* Paired differences: "Shrunk minus pooled loss on 2015/16 league test
  matches, overall and by league. Points are mean paired differences; bars are
  95% match bootstrap intervals conditional on the selected weights. Below
  zero means the shrunk team profile predicted better."
* Team delivery: "Per team delivery log loss difference, shrunk minus pooled,
  80 teams. Descriptive: about 2 intervals per side would exclude zero by
  chance alone."
* Windows: "Shrunk minus pooled under 10 s, 15 s (primary), 20 s and uncapped
  outcome windows; same matches, robustness rather than replication."

The current PNG hashes matching the table verifies byte identity only, not the reported rerun. Diego's hardening/integration does not authenticate that execution.

December 10 closeout: resolving the revision in the author's comment partially
answers the source-version question. Do not call reproduction verified, close the
figure execution-evidence item, or infer that the incorrect longer string was
ever a valid commit. Asaad's original figures and reported execution remain
credited to him; Diego's work checks the recorded identifiers and software guards.

## Supplied December 12 receipts

Asaad supplied `asaad-prediction-evidence-2026-12-12 (1).zip`, SHA-256 `4762dce47654223fc3b8561cf2f0f3277f4aca83c922dce575bd2dfccd322c31`. All71 inventory hashes and48 output receipts match. The40 result CSVs match frozen local artifacts byte-for-byte; three report PNGs match Git. All36 analysis-code hashes match2352b53545cf71768e3907891b10eaedc37ecac3. Four endpoint files supplied for the reported December12 execution at53b63bb reconcile with saved point estimates and rounding. Reliability PNG and CSV are supplied, with PNG hash `ac773965ca4ecff26872f7ff07af1e4d9dd3d75bc8bfd2d0b0d2b77709aba33a`.

These receipts resolve the earlier absence of supplied code/input/output records. Asaad reports Python3.13.18/matplotlib3.11.2 execution in a Linux cloud workspace used by his AI assistant, not his Windows machine. We verified recorded bytes and source identities; we did not witness or rerun the historical computation, authenticate wall-clock timestamps, or independently reproduce the PNGs. No signed execution log is claimed. The earlier absence statements above are historical. See [current evidence index](../../paper-evidence-index.md).
