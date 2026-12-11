"""Additional-team selection and frozen workflow; synthetic fixtures only."""
import copy
from datetime import date, timedelta
import itertools
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

from src.dossier import prematch as d
from src.dossier.additional import choose_additional, select_additional, verify_existing
from test_evaluation import corner, write_rows


def six_teams(matches=105):
    pairs = list(itertools.combinations(range(1, 7), 2))
    rows = []
    for i in range(matches):
        a, b = pairs[i % len(pairs)]
        day = (date(2015, 8, 1) + timedelta(days=i)).isoformat()
        for tid in (a, b):
            for j in range(3):
                r = corner(5000+i, j+(0 if tid == a else 3), 1, 'inswinging', False, day)
                r.update(competition_id=2, competition_name='Premier League', season_id=27,
                         season='2015/2016', team_id=tid, team=f'Team {tid}',
                         home_team=f'Team {a}', away_team=f'Team {b}')
                rows.append(r)
    return rows


class AdditionalSelectionTests(unittest.TestCase):
    def setUp(self):
        self.rows = six_teams()
        self.covered = {(2, 27, 1), (2, 27, 2)}

    def test_adds_earliest_eligible_fixtures_until_five_or_six(self):
        fixtures, ledger, covered = choose_additional(self.rows, self.covered)
        self.assertGreaterEqual(len(covered), 5)
        self.assertLessEqual(len(covered), 6)
        eligible = [f for f, _ in d.fixture_candidates(self.rows) if f]
        remaining = set(self.covered)
        expected = []
        for f in eligible:
            keys = {(2, 27, t['team_id']) for t in f['teams']}
            if keys - remaining:
                expected.append(f['match_id']); remaining |= keys
            if len(remaining) >= 5: break
        self.assertEqual([f['match_id'] for f in fixtures], expected)
        self.assertEqual(len([x for x in ledger if x['reason']=='selected_adds_uncovered_team']), len(fixtures))
        for f in fixtures:
            for t in f['teams']:
                self.assertGreaterEqual(t['selection_training_matches'], 10)
                self.assertGreaterEqual(t['selection_training_corners'], 30)
                self.assertGreaterEqual(t['selection_validation_corners'], 1)

    def test_deterministic_input_order_and_numeric_match_order(self):
        reference = choose_additional(self.rows, self.covered)
        shuffled = list(self.rows); random.Random(8).shuffle(shuffled)
        self.assertEqual(reference, choose_additional(shuffled, self.covered))
        # Several fixtures can share a date; tie order is numeric, not lexical.
        tied = [dict(r, match_date='2016-01-01') if r['match_id']>=5080 else r for r in self.rows]
        mids = [x['match_id'] for _, x in d.fixture_candidates(tied)]
        self.assertEqual(mids, sorted(mids))

    def test_outcome_mutation_with_calendar_and_coverage_fixed(self):
        before = choose_additional(self.rows, self.covered)
        changed = [dict(r, delivery_category='not a label', shot_count='bad', goal_count=999,
                        led_to_shot=True, provider_xg_sum='bad') for r in self.rows]
        self.assertEqual(before, choose_additional(changed, self.covered))

    def test_name_spelling_does_not_change_distinct_team_keys(self):
        renamed = [dict(r, team=r['team']+' FC', home_team=r['home_team']+' FC',
                        away_team=r['away_team']+' FC') for r in self.rows]
        fixtures, _, final = choose_additional(renamed, self.covered)
        self.assertEqual(final, choose_additional(self.rows, self.covered)[2])
        self.assertEqual([f['match_id'] for f in fixtures],
                         [f['match_id'] for f in choose_additional(self.rows, self.covered)[0]])

    def test_insufficient_history_does_not_weaken_rules(self):
        fixtures, decisions, final = choose_additional(six_teams(10), self.covered)
        self.assertEqual(fixtures, [])
        self.assertEqual(final, self.covered)
        self.assertTrue(decisions)
        self.assertTrue(any(x['reason']=='ineligible_team_history' for x in decisions))

    def test_original_first_fixture_and_cutoff_counts_preserved(self):
        first = d.select_fixture(self.rows)
        self.assertEqual(first, next(f for f, _ in d.fixture_candidates(self.rows) if f))
        selected, _, _ = choose_additional(self.rows, self.covered)
        f = selected[0]
        history = [r for r in self.rows if d.in_history(r, f)]
        dates = {r['match_date'] for r in history}
        self.assertTrue(all(day < f['match_date'] for day in dates))
        changed = self.rows + [dict(self.rows[0], match_id=99999, corner_event_id='same-day',
                                    match_date=f['match_date'])]
        original, _ = d.build_dossier(self.rows, f, bootstrap_draws=0)
        actual, _ = d.build_dossier(changed, f, bootstrap_draws=0)
        self.assertEqual(original, actual)

    def test_both_teams_must_qualify_not_only_the_new_team(self):
        # No history exists for the home identity, even though away is eligible.
        later = [dict(r, home_team='Unseen home') if r['match_id']>=5080 else r for r in self.rows]
        for fixture, decision in d.fixture_candidates(later):
            if decision['match_id']>=5080:
                self.assertIsNone(fixture)

    def test_new_fixture_fits_ignore_target_and_future_outcomes(self):
        fixtures, _, _ = choose_additional(self.rows, self.covered)
        for fixture in fixtures:
            changed = [dict(r, delivery_category='invalid future label', shot_count='bad',
                            goal_count=999, provider_xg_sum='bad', led_to_shot=True)
                       if r['match_date'] >= fixture['match_date'] else r for r in self.rows]
            original, _ = d.build_dossier(self.rows, fixture, bootstrap_draws=0)
            actual, history = d.build_dossier(changed, fixture, bootstrap_draws=0)
            self.assertEqual(original, actual)
            self.assertTrue(all(r['match_date'] < fixture['match_date'] for r in history))


class AdditionalWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root/'corners.csv'; write_rows(self.source, six_teams())
        self.coverage = self.root/'coverage.json'; self.coverage.write_text('{"matches": []}')
        self.original = self.root/'original'
        plan = self.root/'original-selection.json'
        d.select(self.source, self.coverage, plan, self.original)
        d.run(plan)
        self.original_bytes = {p.name:p.read_bytes() for p in self.original.iterdir()}

    def test_verified_inventory_and_all_plans_frozen_before_build(self):
        output = self.root/'additional'
        with patch.object(d, 'build_dossier', side_effect=AssertionError('fitting before freeze')):
            ledger = select_additional(self.source, self.coverage, [self.original], output)
        self.assertTrue((output/'execution-plan.json').exists())
        self.assertGreaterEqual(len(ledger['final_team_keys']), 5)
        self.assertTrue(ledger['extension']['historical_policy_note'].startswith('New selection extension'))
        for item in ledger['plans']:
            self.assertEqual(d.sha(item['path']), item['sha256'])
            result = d.run(item['path'])
            self.assertTrue(all(t['prediction_eligible'] for t in result['teams']))
            self.assertTrue(all(x['match_date'] < result['cutoff'] for x in result['history_roles']))
        self.assertEqual(self.original_bytes, {p.name:p.read_bytes() for p in self.original.iterdir()})

    def test_existing_destination_refused_before_accessing_inputs(self):
        with self.assertRaises(FileExistsError):
            select_additional('missing', 'missing', [], self.original)

    def test_altered_existing_artifact_refused_and_no_destination(self):
        (self.original/'dossier.md').write_text('modified')
        output = self.root/'new'
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            select_additional(self.source, self.coverage, [self.original], output)
        self.assertFalse(output.exists())

    def test_changed_source_after_freezing_refused(self):
        ledger = select_additional(self.source, self.coverage, [self.original], self.root/'new')
        self.source.write_bytes(self.source.read_bytes()+b'\n')
        with self.assertRaisesRegex(ValueError, 'source hash mismatch'):
            d.run(ledger['plans'][0]['path'])
        self.assertFalse(Path(json.loads(Path(ledger['plans'][0]['path']).read_text())['output']).exists())

    def test_duplicate_inventory_does_not_inflate_team_count(self):
        ledger = select_additional(self.source, self.coverage, [self.original, self.original], self.root/'new')
        self.assertEqual(len(ledger['initial_team_keys']), 2)

    def test_shortfall_publishes_nothing_and_does_not_expand_scope(self):
        metadata = [r for r in d.read_metadata(self.source)
                    if int(r['team_id']) <= 4 and r['home_team'] in ['Team 1','Team 2','Team 3','Team 4']
                    and r['away_team'] in ['Team 1','Team 2','Team 3','Team 4']]
        with patch.object(d, 'read_metadata', return_value=metadata):
            with self.assertRaisesRegex(ValueError, 'Shortfall'):
                select_additional(self.source, self.coverage, [self.original], self.root/'new')
        self.assertFalse((self.root/'new').exists())


if __name__ == '__main__':
    unittest.main()
