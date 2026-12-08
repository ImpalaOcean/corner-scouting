"""Additional examples using the existing selector and frozen-plan builder."""
from datetime import datetime, timezone
import json
from pathlib import Path

from . import prematch as d

EXTENSION = {
    'version': 'additional-distinct-teams-v1',
    'agreed_before_generation': '2026-12-07 user instruction',
    'scope': 'Premier League 2015/2016 only (competition 2, season 27)',
    'rule': 'Initialize from hash-verified existing eligible dossiers. Scan dates then numeric '
            'match IDs; both teams must satisfy the original past-only training/validation '
            'coverage rules. Select the earliest qualifying fixture adding a stable '
            'competition/season/team key. Stop at >=5 distinct supported teams; retain '
            'any sixth team. Do not change competitions or weaken eligibility on shortfall.',
    'historical_policy_note': 'New selection extension agreed before generation; not the '
                              'unchanged historical first-fixture policy.',
    'outcomes_used_for_selection': False,
}


def team_key(fixture, team):
    return (int(fixture['competition_id']), int(fixture['season_id']), int(team['team_id']))


def choose_additional(metadata, covered, minimum=5):
    """Pure projected-metadata selection; retain an inspectable decision ledger."""
    covered = {tuple(map(int, k)) for k in covered}
    selected, decisions = [], []
    if len(covered) >= minimum:
        return selected, decisions, covered
    for fixture, decision in d.fixture_candidates(metadata):
        decision = dict(decision)
        if fixture is not None:
            keys = {team_key(fixture, t) for t in fixture['teams']}
            new = keys - covered
            decision.update(team_keys=sorted(keys), new_team_keys=sorted(new))
            if new:
                decision['reason'] = 'selected_adds_uncovered_team'
                fixture = dict(fixture, selection_rule=EXTENSION['rule'])
                selected.append(fixture)
                covered.update(keys)
            else:
                decision['reason'] = 'already_covered_teams'
        decisions.append(decision)
        if len(covered) >= minimum:
            break
    return selected, decisions, covered


def verify_existing(folder, corners_hash, coverage_hash):
    """Read receipt-verified past-only artifacts; never re-fit an existing dossier."""
    folder = Path(folder).resolve()
    result = json.loads((folder / 'dossier.json').read_text(encoding='utf-8'))
    provenance = json.loads((folder / 'provenance.json').read_text(encoding='utf-8'))
    required = {'dossier.json', 'dossier.md', 'historical_corners.csv', 'history_roles.csv'}
    hashes = provenance.get('output_sha256', {})
    if not required <= hashes.keys():
        raise ValueError('Existing dossier lacks required artifact receipts')
    for name, expected in hashes.items():
        path = (folder / name).resolve()
        if not path.is_relative_to(folder) or d.sha(path) != expected:
            raise ValueError('Existing dossier artifact hash mismatch: ' + name)
    if provenance.get('source_input_sha256') != dict(corners=corners_hash, coverage_manifest=coverage_hash):
        raise ValueError('Existing dossier source identity differs from this corpus')
    if provenance['settings'] != d.POLICY:
        raise ValueError('Existing dossier is not the required primary policy')
    if provenance['fixture'] != result['fixture'] or provenance['cutoff'] != result['cutoff']:
        raise ValueError('Existing dossier identity disagrees with its receipt')
    fixture = result['fixture']
    if (int(fixture['competition_id']), int(fixture['season_id'])) != (2, 27):
        raise ValueError('Existing dossier is outside the agreed competition-season')
    if result['cutoff'] != fixture['match_date'] or result['full_season_evaluation_parameters_used']:
        raise ValueError('Existing dossier does not declare the required cutoff-safe scope')
    keys = set()
    for team in result['teams']:
        planned = next(t for t in fixture['teams'] if int(t['team_id']) == int(team['team_id']))
        if not (team['prediction_eligible'] and team['selection_training_matches'] >= d.MIN_MATCHES
                and team['selection_training_corners'] >= d.MIN_CORNERS
                and planned['selection_validation_corners'] >= 1):
            raise ValueError('Existing team is not adequately supported')
        keys.add(team_key(fixture, team))
    if len(keys) != 2:
        raise ValueError('Existing fixture must contain two distinct supported teams')
    import csv
    with (folder / 'historical_corners.csv').open(encoding='utf-8-sig', newline='') as handle:
        history = list(csv.DictReader(handle))
    if not history or any(not d.in_history(row, fixture) for row in history):
        raise ValueError('Existing dossier has nonhistorical evidence')
    if {int(row['match_id']) for row in history} != set(result['included_match_ids']):
        raise ValueError('Existing dossier history does not reconcile')
    return dict(folder=str(folder), fixture=fixture, team_keys=sorted(keys),
                artifact_sha256={name: d.sha(folder / name) for name in sorted(required)},
                provenance_sha256=d.sha(folder / 'provenance.json'))


def select_additional(corners, coverage_manifest, existing, output, references=None):
    """Publish all selection plans atomically BEFORE callers run any builder."""
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('Refusing existing additional-dossier destination')
    corners, coverage_manifest = Path(corners).resolve(), Path(coverage_manifest).resolve()
    source_hash, coverage_hash = d.sha(corners), d.sha(coverage_manifest)
    inventory = [verify_existing(f, source_hash, coverage_hash) for f in existing]
    if not inventory:
        raise ValueError('Provide the verified existing dossier inventory')
    covered = {tuple(k) for item in inventory for k in item['team_keys']}
    fixtures, decisions, final = choose_additional(d.read_metadata(corners), covered)
    if len(final) < 5:
        raise ValueError(f'Shortfall: only {len(final)} supported distinct teams; no plans or dossiers '
                         f'published. {len(decisions)} candidates checked; no eligibility relaxation.')
    current = d.code_evidence()
    refs = references or {}
    for record in refs.values():
        if d.sha(record['read_only_snapshot']) != record['sha256']:
            raise ValueError('Reference document snapshot hash mismatch')
    now = datetime.now(timezone.utc).isoformat()
    common = dict(label='Additional fixture frozen before fitting; metadata-only selection',
                  selected_utc=now, selection_rule=EXTENSION['rule'],
                  selection_extension=EXTENSION, corners=str(corners),
                  coverage_manifest=str(coverage_manifest), corners_sha256=source_hash,
                  coverage_manifest_sha256=coverage_hash, settings=d.POLICY, **current)
    plans = []
    with d.new_output_directory(output) as stage:
        for fixture in fixtures:
            name = f"selection-{fixture['match_id']}.json"
            plan = dict(common, fixture=fixture, cutoff=fixture['match_date'],
                        output=str(output / f"fixture-{fixture['match_id']}"))
            (stage / name).write_text(json.dumps(plan, indent=2), encoding='utf-8')
            plans.append(dict(path=str(output / name), sha256=d.sha(stage / name),
                              fixture=fixture, cutoff=fixture['match_date']))
        ledger = dict(schema='additional_dossier_selection_v1', frozen_before_build=True,
                      selected_utc=now, extension=EXTENSION, settings=d.POLICY,
                      inputs=dict(corners=str(corners), coverage_manifest=str(coverage_manifest)),
                      input_sha256=dict(corners=source_hash, coverage_manifest=coverage_hash),
                      initial_team_keys=sorted(covered), final_team_keys=sorted(final),
                      minimum_distinct_teams=5, existing_inventory=inventory,
                      candidates=decisions, plans=plans, reference_documents=refs, **current)
        (stage / 'execution-plan.json').write_text(json.dumps(ledger, indent=2), encoding='utf-8')
        if d.sha(corners) != source_hash or d.sha(coverage_manifest) != coverage_hash:
            raise ValueError('Source changed during metadata selection')
    return ledger
