"""Dossier reader evaluation (Asaad and Mohamed), see docs/dossier-evaluation-protocol.md.

Measures report usefulness only. Predictive accuracy is the season level test
in docs/evaluation.md and is not re-scored here.

1. Freeze one blank form for a fixed set of built dossier folders:
    python -m src.analysis.reader_eval form --dossier outputs/dossier-a outputs/dossier-b --output outputs/reader-eval-form

2. Each reader copies reader_form.csv, fills `answer`, `section_or_ids` and `reason`
   independently, then checks it:
    python -m src.analysis.reader_eval check --form reader_asaad.csv

3. Compare the finished forms. The command copies every original form into
   the output unchanged, with its hash, before computing anything:
    python -m src.analysis.reader_eval summarize --form-folder outputs/reader-eval-form --forms reader_asaad.csv reader_mohamed.csv --output outputs/reader-eval-results
"""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import shutil

from .publication import new_output_directory
from .summary import AnalysisError, write_csv

PROTOCOL_VERSION = 2
# Items, prompts and ratings copied word for word from
# docs/dossier-reader-evaluation-form.md (PR #29), so this CSV and the
# Markdown recording template are the same instrument.
FORM_SOURCE = 'docs/dossier-reader-evaluation-form.md'
CHECKLIST = [
    ('R1', 'Are observed match/corner counts and denominators clear next to the delivery and shot rates?'),
    ('R2', 'Are historical-frequency intervals shown and distinguished from uncertainty of model estimates?'),
    ('R3', 'Are training eligibility and small-sample/grid-edge limitations visible?'),
    ('R4', 'Is the cutoff explicit, with all historical examples strictly earlier and the whole target date excluded?'),
    ('R5', 'Can a delivery statistic and a shot statistic each be traced to the listed historical corner IDs and source records?'),
    ('R6', 'Are model expectations clearly separated from observed frequencies and provider xG?'),
    ('R7', 'Are unknown categories, unavailable 360 and rare-goal limitations clear, without implying downloads-disabled means provider absence?'),
    ('R8', 'Does the report avoid causal effectiveness, unsupported tactical labels and certainty about an upcoming result?'),
]
CHECK_ANSWERS = {'yes': 'yes', 'y': 'yes', 'no': 'no', 'n': 'no', 'unsure': 'unsure',
                 'na': 'na', 'n/a': 'na', 'not-applicable': 'na', 'not applicable': 'na'}
# Free text, kept verbatim and never scored automatically.
QUESTIONS = [
    ('P1', 'Which delivery is most frequent in the reported history, and what denominator did you use?'),
    ('P2', 'What does the uncertainty interval describe?'),
    ('P3', 'What information is unavailable?'),
    ('P4', 'Which statement would you use in preparation, and what prevents stronger reliance on it?'),
    ('MISSING', 'Missing information / proposed changes.'),
    ('CONFIRM', 'Independent completion confirmation: I completed this record without seeing the other '
                "reader's answers (write your name and the date)."),
]
# 1 = very poor, 3 = mixed, 5 = very good; a reason is required.
RATINGS = [
    ('CLARITY', 'Clarity, 1 (very poor) to 5 (very good), with a reason.'),
    ('USEFULNESS', 'Usefulness, 1 (very poor) to 5 (very good), with a reason.'),
]
OPTIONAL = [
    ('TIME', 'Optional reading time and measurement method (leave blank if not measured).'),
]
FORM_FIELDS = ['form_item', 'dossier', 'report_sha256', 'item_id', 'item_type', 'question',
               'answer', 'section_or_ids', 'reason']


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def dossier_files(folder):
    folder = Path(folder)
    if not folder.is_dir():
        raise AnalysisError(f'dossier folder not found: {folder}')
    files = sorted(p for p in folder.rglob('*') if p.is_file())
    reports = [p for p in files if p.suffix.lower() == '.md']
    if len(reports) != 1:
        raise AnalysisError(f'{folder} must contain exactly one Markdown report, found {len(reports)}')
    return reports[0], {p.relative_to(folder).as_posix(): _sha256(p) for p in files}


def build_form(folders):
    rows, dossiers = [], []
    names = [Path(f).name for f in folders]
    if len(set(names)) != len(names):
        raise AnalysisError('dossier folder names must be unique')
    number = 0
    for folder in folders:
        report, hashes = dossier_files(folder)
        report_hash = hashes[report.relative_to(folder).as_posix()]
        dossiers.append({'dossier': Path(folder).name, 'report': report.name,
                         'report_sha256': report_hash, 'files_sha256': hashes})
        for kind, items in (('check', CHECKLIST), ('text', QUESTIONS), ('rating', RATINGS),
                            ('optional', OPTIONAL)):
            for item_id, question in items:
                number += 1
                rows.append({'form_item': number, 'dossier': Path(folder).name,
                             'report_sha256': report_hash, 'item_id': item_id,
                             'item_type': kind, 'question': question,
                             'answer': '', 'section_or_ids': '', 'reason': ''})
    return rows, dossiers


def read_form(path):
    with Path(path).open(newline='', encoding='utf-8-sig') as handle:
        rows = list(csv.DictReader(handle))
    missing = [f for f in ('form_item', 'dossier', 'report_sha256', 'item_id', 'item_type', 'answer')
               if rows and f not in rows[0]]
    if missing:
        raise AnalysisError(f'{path} is not a reader form (missing {", ".join(missing)})')
    return {row['form_item']: row for row in rows}


def _check_answer(row):
    """Leave unanswered items blank, never default yes (form rule)."""
    answer = (row.get('answer') or '').strip().lower()
    reason = (row.get('reason') or '').strip()
    where = (row.get('section_or_ids') or '').strip()
    if row['item_type'] == 'check':
        if answer not in CHECK_ANSWERS:
            return 'missing'
        if not where:
            return 'needs the report section or supporting IDs'
        if CHECK_ANSWERS[answer] != 'yes' and not reason:
            return 'no, unsure and NA need a reason'
    elif row['item_type'] == 'rating':
        if answer not in ('1', '2', '3', '4', '5'):
            return 'missing'
        if not reason:
            return 'rating needs a reason'
    elif row['item_type'] == 'text' and not answer:
        return 'missing'
    return None


def _norm(value):
    return CHECK_ANSWERS.get((value or '').strip().lower(), (value or '').strip().lower())


def form_problems(form):
    return [(key, form[key]['dossier'], form[key]['item_id'], problem)
            for key in sorted(form, key=int)
            for problem in [_check_answer(form[key])] if problem]


def summarize(blank, forms):
    """Per checklist item agreement across readers, rating spread, and every
    disagreement. Refuses forms that do not match the frozen blank form or
    are incomplete."""
    for name, form in forms.items():
        if set(form) != set(blank):
            raise AnalysisError(f'{name} does not have the same items as the frozen form')
        for key, row in blank.items():
            for field in ('dossier', 'report_sha256', 'item_id', 'item_type'):
                if form[key][field] != row[field]:
                    raise AnalysisError(f'{name} item {key} changed {field}; use the frozen form')
        problems = form_problems(form)
        if problems:
            raise AnalysisError(f'{name} is incomplete: {len(problems)} problems, first {problems[0]}')
    readers = list(forms)
    by_item, disagreements, ratings = [], [], []
    groups = defaultdict(list)
    for key, row in blank.items():
        if row['item_type'] == 'check':
            groups[row['item_id']].append(key)
    for item_id, question in CHECKLIST:
        keys = groups[item_id]
        unanimous = sum(1 for k in keys if len({_norm(forms[r][k]['answer'])
                                                for r in readers}) == 1)
        answers = Counter(_norm(forms[r][k]['answer']) for r in readers for k in keys)
        by_item.append({'item_id': item_id, 'question': question, 'dossiers': len(keys),
                        'readers': len(readers), 'all_readers_agree': unanimous,
                        'percent_agreement': round(100 * unanimous / len(keys), 1) if keys else None,
                        'answers_yes': answers['yes'], 'answers_no': answers['no'],
                        'answers_unsure': answers['unsure'], 'answers_na': answers['na']})
    for key in sorted(blank, key=int):
        row = blank[key]
        values = {r: forms[r][key]['answer'].strip() for r in readers}
        if row['item_type'] == 'check' and len({_norm(v) for v in values.values()}) > 1:
            disagreements.append(dict({'form_item': key, 'dossier': row['dossier'],
                                       'item_id': row['item_id']},
                                      **{f'answer_{r}': values[r] for r in readers},
                                      **{f'reason_{r}': forms[r][key].get('reason', '')
                                         for r in readers}))
        if row['item_type'] == 'rating':
            numbers = sorted(int(v) for v in values.values())
            ratings.append(dict({'dossier': row['dossier'], 'item_id': row['item_id']},
                                **{f'rating_{r}': values[r] for r in readers},
                                low=numbers[0], high=numbers[-1]))
    return by_item, disagreements, ratings


def _reader_name(path):
    stem = Path(path).stem
    return stem[len('reader_'):] if stem.startswith('reader_') else stem


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    f = sub.add_parser('form', help='freeze a blank reader form for built dossiers')
    f.add_argument('--dossier', type=Path, nargs='+', required=True)
    f.add_argument('--output', type=Path, required=True)
    c = sub.add_parser('check', help='list unfinished answers in one form')
    c.add_argument('--form', type=Path, required=True)
    s = sub.add_parser('summarize', help='compare finished forms')
    s.add_argument('--form-folder', type=Path, required=True,
                   help='the frozen folder made by `form`')
    s.add_argument('--forms', type=Path, nargs='+', required=True)
    s.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'form':
            rows, dossiers = build_form(args.dossier)
            with new_output_directory(args.output) as staging:
                write_csv(staging / 'reader_form.csv', FORM_FIELDS, rows)
                (staging / 'form_provenance.json').write_text(json.dumps({
                    'protocol_version': PROTOCOL_VERSION,
                    'protocol': 'docs/dossier-evaluation-protocol.md',
                    'dossiers': dossiers,
                    'form_source': FORM_SOURCE,
                    'items_per_dossier': len(CHECKLIST) + len(QUESTIONS) + len(RATINGS) + len(OPTIONAL),
                    'reader_form_sha256': _sha256(staging / 'reader_form.csv'),
                }, indent=2), encoding='utf-8')
            print(f'{len(dossiers)} dossiers, {len(rows)} form items -> {args.output}')
            print('Freeze and share this folder. Each reader copies reader_form.csv as '
                  'reader_<name>.csv and fills it without discussing answers.')
        elif args.command == 'check':
            problems = form_problems(read_form(args.form))
            print(f'{len(problems)} problems')
            for key, dossier, item_id, problem in problems[:30]:
                print(f'  item {key} ({dossier} {item_id}): {problem}')
        else:
            frozen = json.loads((args.form_folder / 'form_provenance.json').read_text(encoding='utf-8'))
            blank_path = args.form_folder / 'reader_form.csv'
            if _sha256(blank_path) != frozen['reader_form_sha256']:
                raise AnalysisError('the frozen blank form was changed after freezing')
            names = [_reader_name(p) for p in args.forms]
            if len(set(names)) != len(names) or len(names) < 2:
                raise AnalysisError('give at least two forms named reader_<name>.csv')
            forms = {name: read_form(path) for name, path in zip(names, args.forms)}
            by_item, disagreements, ratings = summarize(read_form(blank_path), forms)
            with new_output_directory(args.output) as staging:
                (staging / 'responses').mkdir()
                originals = {}
                for name, path in zip(names, args.forms):
                    target = staging / 'responses' / f'reader_{name}.csv'
                    shutil.copyfile(path, target)
                    originals[name] = _sha256(target)
                write_csv(staging / 'checklist_agreement.csv', list(by_item[0]), by_item)
                write_csv(staging / 'disagreements.csv',
                          ['form_item', 'dossier', 'item_id']
                          + [f'answer_{n}' for n in names] + [f'reason_{n}' for n in names],
                          disagreements)
                write_csv(staging / 'ratings.csv',
                          ['dossier', 'item_id'] + [f'rating_{n}' for n in names] + ['low', 'high'],
                          ratings)
                (staging / 'summary_manifest.json').write_text(json.dumps({
                    'protocol_version': PROTOCOL_VERSION,
                    'frozen_form_sha256': frozen['reader_form_sha256'],
                    'dossiers': [d['dossier'] for d in frozen['dossiers']],
                    'readers': names, 'responses_sha256': originals,
                    'note': 'Usefulness evidence only. Free text answers (P1 to P4, MISSING) are kept '
                            'verbatim in responses/ and are not scored automatically.',
                }, indent=2), encoding='utf-8')
            for row in by_item:
                print(f"{row['item_id']}  all readers agree on {row['all_readers_agree']} of "
                      f"{row['dossiers']} dossiers")
            print(f'{len(disagreements)} checklist disagreements to resolve -> {args.output}')
    except (AnalysisError, FileExistsError) as exc:
        parser.exit(1, f'Reader evaluation failed: {exc}\n')


if __name__ == '__main__':
    main()
