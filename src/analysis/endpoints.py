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
          'saved_ci_low', 'saved_ci_high', 'interval_includes_zero', 'status', 'reason', 'interval_status', 'interval_reason']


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
    from .report import load_run
    from .contracts import sha256
    run = load_run(run_folder, input_override=input_path)
    manifest = run['manifest']
    if manifest.get('status') != 'complete' or not manifest.get('input_sha256'):
        raise AnalysisError('Endpoint recovery requires a complete hash-recorded run')
    if manifest.get('evaluation_protocol') != 'train-60-validation-20-test-20-v1':
        raise AnalysisError('Missing or unsupported evaluation protocol')
    for name in ('summary.py', 'evaluation.py'):
        if manifest.get('analysis_code_sha256', {}).get(name) != sha256(Path(__file__).with_name(name)):
            raise AnalysisError('Unverified calculation code: ' + name)
    draws, seed = manifest.get('bootstrap_draws'), manifest.get('seed')
    if type(draws) is not int or draws < 0 or type(seed) is not int:
        raise AnalysisError('Recorded bootstrap_draws and seed are required integers')
    saved = {}
    for row in run['differences']:
        key = (row['target'], row['comparison'])
        if key in saved:
            raise AnalysisError('Duplicate saved comparison: ' + str(key))
        saved[key] = row
    required = {(target, 'shrunk_minus_' + other) for target in ('delivery', 'shot')
                for other in ('pooled', 'unsmoothed')}
    if set(saved) != required:
        raise AnalysisError('Missing or extra saved comparisons')

    rows = load_corners(input_path)
    original = ev.bootstrap_interval
    ev.bootstrap_interval = _unrounded
    try:
        tables, metadata = ev.evaluate(rows, chronological_splits(rows), draws, seed)
    finally:
        ev.bootstrap_interval = original
    for name in ('alpha', 'beta', 'eligible_teams'):
        if name not in manifest.get('evaluation', {}) or metadata[name] != manifest['evaluation'][name]:
            raise AnalysisError('Recorded evaluation setting mismatch: '+name)
    out = []
    computed = tables['evaluation_differences']
    if {(r['target'], r['comparison']) for r in computed} != required or len(computed) != len(required):
        raise AnalysisError('Unexpected computed comparison population')
    def number(value):
        if value in (None, ''):
            return None
        return float(value)
    for r in computed:
        s = saved[(r['target'], r['comparison'])]
        for field in ('difference', 'corners', 'matches'):
            if number(r[field]) != number(s.get(field)):
                raise AnalysisError('Saved statistic mismatch: ' + field)
        for field in ('status', 'reason', 'metric'):
            if (r.get(field) or '') != (s.get(field) or ''):
                raise AnalysisError('Saved availability/metric mismatch: ' + field)
        for field in ('ci_low', 'ci_high'):
            value = None if r[field] is None else round(r[field], 4)
            if value != number(s.get(field)):
                raise AnalysisError('Recovered interval does not round to saved ' + field)
        available = r['ci_low'] is not None and r['ci_high'] is not None
        out.append({'target': r['target'], 'comparison': r['comparison'],
                    'difference': r['difference'],
                    'ci_low_unrounded': repr(r['ci_low']) if available else None,
                    'ci_high_unrounded': repr(r['ci_high']) if available else None,
                    'saved_ci_low': s['ci_low'], 'saved_ci_high': s['ci_high'],
                    'interval_includes_zero': r['ci_low'] <= 0 <= r['ci_high'] if available else None,
                    'status': r['status'], 'reason': r['reason'],
                    'interval_status': 'available' if available else 'unavailable',
                    'interval_reason': None if available else ('bootstrap_disabled' if draws == 0 else r['reason'] or 'no_bootstrap_statistic')})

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
    except (AnalysisError, OSError, ValueError, KeyError) as exc:
        parser.exit(1, f'Endpoint recovery failed: {exc}\n')
    print(f'{len(rows)} intervals (seed {seed}, {draws} draws), all reproduce the saved rounding')
    for r in rows:
        if r['interval_status'] != 'available':
            print(f"  {r['target']} {r['comparison']}: unavailable ({r['interval_reason']})")
            continue
        print(f"  {r['target']:<9}{r['comparison']:<26}[{float(r['ci_low_unrounded']):.7f}, "
              f"{float(r['ci_high_unrounded']):.7f}]  includes zero: {r['interval_includes_zero']}")


if __name__ == '__main__':
    main()
