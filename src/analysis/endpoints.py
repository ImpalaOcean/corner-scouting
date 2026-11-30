"""Unrounded paired difference interval endpoints for a saved analysis run.

Saved intervals are rounded to 4 decimals, so an endpoint near zero can print
as 0.0. This reruns the identical evaluation (same code path, data, seed and
draws as python -m src.analysis) with the final rounding step removed, and
refuses unless rounding the recovered values reproduces the saved CSV exactly.
It reads the saved run and its input; it selects or tunes nothing.

    python -m src.analysis.endpoints --run outputs/analysis-leagues-2015-16-window-10 --input outputs/leagues-2015-16-window-10/corner_summary.csv --output outputs/endpoints-window-10
"""

import argparse
import csv
import json
from pathlib import Path

from . import evaluation as ev
from .publication import new_output_directory
from .summary import AnalysisError, chronological_splits, load_corners, write_csv

FIELDS = ['target', 'comparison', 'difference', 'ci_low_unrounded', 'ci_high_unrounded',
          'saved_ci_low', 'saved_ci_high', 'interval_includes_zero']


def _unrounded(match_values, statistic, draws, rng):
    """bootstrap_interval without its final round(..., 4)."""
    if draws <= 0 or not match_values:
        return None, None
    results = []
    n = len(match_values)
    for _ in range(draws):
        sample = [match_values[rng.randrange(n)] for _ in range(n)]
        value = statistic(sample)
        if value is not None:
            results.append(value)
    if not results:
        return None, None
    results.sort()
    return (results[int(0.025 * (len(results) - 1))],
            results[int(round(0.975 * (len(results) - 1)))])


def recover(input_path, run_folder):
    manifest = json.loads((Path(run_folder) / 'analysis_manifest.json').read_text(encoding='utf-8'))
    draws = manifest.get('bootstrap_draws', 1000)
    seed = manifest.get('seed', 5118)
    with (Path(run_folder) / 'evaluation' / 'evaluation_differences.csv').open(encoding='utf-8') as handle:
        saved = {(r['target'], r['comparison']): r for r in csv.DictReader(handle)}
    rows = load_corners(input_path)
    original = ev.bootstrap_interval
    ev.bootstrap_interval = _unrounded
    try:
        tables, _ = ev.evaluate(rows, chronological_splits(rows), draws, seed)
    finally:
        ev.bootstrap_interval = original
    out = []
    for r in tables['evaluation_differences']:
        s = saved.get((r['target'], r['comparison']))
        if s is None or r['ci_low'] is None:
            continue
        if (round(r['ci_low'], 4), round(r['ci_high'], 4)) != (float(s['ci_low']), float(s['ci_high'])):
            raise AnalysisError(f"{r['target']} {r['comparison']}: recovered interval does not round "
                                'to the saved one; input or code differs from the run')
        out.append({'target': r['target'], 'comparison': r['comparison'],
                    'difference': r['difference'], 'ci_low_unrounded': repr(r['ci_low']),
                    'ci_high_unrounded': repr(r['ci_high']), 'saved_ci_low': s['ci_low'],
                    'saved_ci_high': s['ci_high'],
                    'interval_includes_zero': r['ci_low'] <= 0 <= r['ci_high']})
    return out, draws, seed


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        rows, draws, seed = recover(args.input, args.run)
        with new_output_directory(args.output) as staging:
            write_csv(staging / 'unrounded_endpoints.csv', FIELDS, rows)
    except (AnalysisError, FileExistsError) as exc:
        parser.exit(1, f'Endpoint recovery failed: {exc}\n')
    print(f'{len(rows)} intervals (seed {seed}, {draws} draws), all reproduce the saved rounding')
    for r in rows:
        print(f"  {r['target']:<9}{r['comparison']:<26}[{float(r['ci_low_unrounded']):.7f}, "
              f"{float(r['ci_high_unrounded']):.7f}]  includes zero: {r['interval_includes_zero']}")


if __name__ == '__main__':
    main()
