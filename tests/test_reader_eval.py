"""Tests for src/analysis/reader_eval.py (dossier reader evaluation)."""

import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from src.analysis.reader_eval import (CHECKLIST, OPTIONAL, QUESTIONS, RATINGS, build_form,
                                      form_problems, summarize)
from src.analysis.summary import AnalysisError

ROOT = Path(__file__).resolve().parents[1]
PER_DOSSIER = len(CHECKLIST) + len(QUESTIONS) + len(RATINGS) + len(OPTIONAL)


def make_dossiers(root, names=('villa-arsenal', 'spurs-leicester')):
    folders = []
    for name in names:
        folder = root / name
        folder.mkdir()
        (folder / 'dossier.md').write_text(f'# {name}\n', encoding='utf-8')
        (folder / 'dossier.json').write_text('{}', encoding='utf-8')
        folders.append(folder)
    return folders


def filled(rows, check='yes', rating='4'):
    out = {}
    for r in rows:
        r = dict(r)
        if r['item_type'] == 'check':
            r['answer'] = check
            r['section_or_ids'] = 'Delivery section, corner abc-123'
            r['reason'] = '' if check == 'yes' else 'interval missing in table 2'
        elif r['item_type'] == 'rating':
            r['answer'], r['reason'] = rating, 'clear tables'
        elif r['item_type'] == 'text':
            r['answer'] = 'inswinging, 63 corners'
        out[str(r['form_item'])] = {k: str(v) for k, v in r.items()}
    return out


def write(path, form):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(next(iter(form.values()))))
        writer.writeheader()
        writer.writerows(form[k] for k in sorted(form, key=int))


class FormTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp)

    def test_one_block_per_dossier_with_report_hash(self):
        rows, dossiers = build_form(make_dossiers(self.temp))
        self.assertEqual(len(rows), 2 * PER_DOSSIER)
        self.assertEqual(len(dossiers), 2)
        self.assertEqual(len(dossiers[0]['files_sha256']), 2)
        self.assertTrue(all(len(r['report_sha256']) == 64 for r in rows))

    def test_folder_without_single_report_refused(self):
        folder = self.temp / 'bad'
        folder.mkdir()
        with self.assertRaises(AnalysisError):
            build_form([folder])

    def test_problems_listed(self):
        rows, _ = build_form(make_dossiers(self.temp))
        blank = {str(r['form_item']): {k: str(v) for k, v in r.items()} for r in rows}
        # Every required item is flagged; the optional reading time is not.
        self.assertEqual(len(form_problems(blank)), len(rows) - 2 * len(OPTIONAL))
        form = filled(rows)
        self.assertEqual(form_problems(form), [])
        r5 = next(k for k, r in form.items() if r['item_id'] == 'R5')
        form[r5]['section_or_ids'] = ''
        self.assertEqual(form_problems(form)[0][3], 'needs the report section or supporting IDs')
        unsure = filled(rows, check='unsure')
        first = next(k for k, r in unsure.items() if r['item_type'] == 'check')
        unsure[first]['reason'] = ''
        self.assertEqual(form_problems(unsure)[0][3], 'no, unsure and NA need a reason')


class SummaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp)
        rows, _ = build_form(make_dossiers(self.temp))
        self.rows = rows
        self.blank = {str(r['form_item']): {k: str(v) for k, v in r.items()} for r in rows}

    def test_agreement_disagreement_and_ratings(self):
        a, b = filled(self.rows), filled(self.rows, rating='2')
        key = next(k for k, r in b.items() if r['item_id'] == 'R2')
        b[key]['answer'], b[key]['reason'] = 'no', 'second table has no interval'
        by_item, disagreements, ratings = summarize(self.blank, {'asaad': a, 'mohamed': b})
        r2 = next(r for r in by_item if r['item_id'] == 'R2')
        self.assertEqual((r2['all_readers_agree'], r2['dossiers']), (1, 2))
        self.assertEqual(len(disagreements), 1)
        self.assertEqual((ratings[0]['low'], ratings[0]['high']), (2, 4))
        self.assertEqual({r['item_id'] for r in ratings}, {'CLARITY', 'USEFULNESS'})

    def test_y_and_yes_count_as_the_same_answer(self):
        a, b = filled(self.rows), filled(self.rows)
        for r in b.values():
            if r['item_type'] == 'check':
                r['answer'] = 'Y'
        _, disagreements, _ = summarize(self.blank, {'asaad': a, 'mohamed': b})
        self.assertEqual(disagreements, [])

    def test_items_match_diegos_form_text(self):
        form = (ROOT / 'docs' / 'dossier-reader-evaluation-form.md')
        if not form.exists():
            self.skipTest('form not on this branch yet')
        text = form.read_text(encoding='utf-8')
        for item_id, question in CHECKLIST:
            self.assertIn(f'| {item_id} | {question} |', text)

    def test_incomplete_or_edited_forms_refused(self):
        a, b = filled(self.rows), filled(self.rows)
        b[next(iter(b))]['answer'] = ''
        with self.assertRaises(AnalysisError):
            summarize(self.blank, {'asaad': a, 'mohamed': b})
        c = filled(self.rows)
        c[next(iter(c))]['report_sha256'] = '0' * 64
        with self.assertRaises(AnalysisError):
            summarize(self.blank, {'asaad': a, 'mohamed': c})


class CommandLineTests(unittest.TestCase):
    def test_end_to_end_preserves_original_responses(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, temp)
        folders = make_dossiers(temp)
        frozen = temp / 'form'
        run = lambda *a: subprocess.run([sys.executable, '-m', 'src.analysis.reader_eval', *a],
                                        cwd=ROOT, capture_output=True, text=True)
        result = run('form', '--dossier', *map(str, folders), '--output', str(frozen))
        self.assertEqual(result.returncode, 0, result.stderr)
        with (frozen / 'reader_form.csv').open(encoding='utf-8') as handle:
            rows = list(csv.DictReader(handle))
        paths = []
        for name in ('asaad', 'mohamed'):
            path = temp / f'reader_{name}.csv'
            write(path, filled(rows))
            paths.append(str(path))
        out = temp / 'results'
        result = run('summarize', '--form-folder', str(frozen), '--forms', *paths, '--output', str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((out / 'responses' / 'reader_asaad.csv').read_bytes(),
                         Path(paths[0]).read_bytes())
        manifest = json.loads((out / 'summary_manifest.json').read_text())
        self.assertEqual(manifest['readers'], ['asaad', 'mohamed'])
        # Editing the frozen blank form afterwards is detected.
        with (frozen / 'reader_form.csv').open('a', encoding='utf-8') as handle:
            handle.write('\n')
        result = run('summarize', '--form-folder', str(frozen), '--forms', *paths,
                     '--output', str(temp / 'again'))
        self.assertNotEqual(result.returncode, 0)


if __name__ == '__main__':
    unittest.main()
