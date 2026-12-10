"""Synthetic rejection probes; no real reader answers or saved experiments."""
import copy
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src.analysis import reader_eval as r, endpoints as e
from src.analysis.summary import AnalysisError
from src.analysis.contracts import sha256
from tests.test_reader_eval import make_dossiers, filled, write
from tests.test_evaluation import make_league, write_rows

ROOT=Path(__file__).resolve().parents[1]


class ReaderRejections(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        rows,_=r.build_form(make_dossiers(self.root))
        self.blank={str(x['form_item']):{k:str(v) for k,v in x.items()} for x in rows}
        self.complete=filled(rows)

    def test_empty_truncated_and_duplicates_rejected(self):
        path=self.root/'form.csv'
        for rows in [[],[self.complete['1']],list(self.complete.values())+[self.complete['1']]]:
            with path.open('w',newline='',encoding='utf-8') as f:
                writer=csv.DictWriter(f,fieldnames=r.FORM_FIELDS);writer.writeheader();writer.writerows(rows)
            with self.assertRaises(AnalysisError):r.read_form(path)

    def test_every_frozen_field_and_missing_dossier_rejected(self):
        for field in r.FROZEN_FIELDS:
            with self.subTest(field=field):
                form=copy.deepcopy(self.complete);form['1'][field]='changed'
                with self.assertRaises(AnalysisError):r.summarize(self.blank,{'reader':form})
        form={k:v for k,v in self.complete.items() if v['dossier']=='villa-arsenal'}
        with self.assertRaises(AnalysisError):r.summarize(self.blank,{'reader':form})

    def test_invalid_metadata_answers_ratings_and_text_rejected(self):
        for field,value in [('reader',''),('review_date','not-a-date'),('answer','maybe'),('section_or_ids','')]:
            form=copy.deepcopy(self.complete);form['1'][field]=value
            with self.assertRaises(AnalysisError):r.summarize(self.blank,{'reader':form})
        for item in ['P1','P2','P3','P4','MISSING','CONFIRM','CLARITY','USEFULNESS']:
            form=copy.deepcopy(self.complete)
            key=next(k for k,v in form.items() if v['item_id']==item)
            form[key]['answer']='6' if item in ['CLARITY','USEFULNESS'] else ''
            with self.assertRaises(AnalysisError):r.summarize(self.blank,{'reader':form})

    def test_optional_time_answer_remains_optional(self):
        self.assertFalse(r.form_problems(self.complete))
        self.assertTrue(all(not x['answer'] for x in self.complete.values() if x['item_id']=='TIME'))

    def test_three_paired_reports_generate_six_stable_team_views(self):
        folders=make_dossiers(self.root,names=('pair-one','pair-two','pair-three'))
        rows,views=r.build_form(folders)
        self.assertEqual(len(views),6)
        self.assertEqual(len({v['view_id'] for v in views}),6)
        self.assertEqual(len(rows),6*len(r.instrument()['items']))
        self.assertEqual(len({v['dossier'] for v in views}),3)
        for folder in folders:
            shared=[v for v in views if v['dossier']==folder.name]
            self.assertEqual(len({v['report_sha256'] for v in shared}),1)
            self.assertEqual(len({v['team_id'] for v in shared}),2)

    def test_entire_team_omission_rejected_and_comparisons_match_view(self):
        rows,_=r.build_form(make_dossiers(self.root,names=('one','two','three')))
        complete=filled(rows)
        blank={str(x['form_item']):{k:str(v) for k,v in x.items()} for x in rows}
        first=next(iter(complete.values()))['view_id']
        partial={k:v for k,v in complete.items() if v['view_id']!=first}
        # Remaining views are each structurally complete; the master catches omission.
        r.structure(partial)
        with self.assertRaises(AnalysisError):r.summarize(blank,{'reader':partial})
        # Reader file order need not match; the frozen team-view/item identities do.
        other=copy.deepcopy(dict(reversed(list(complete.items()))))
        key=next(k for k,v in other.items() if v['view_id']==first and v['item_id']=='R2')
        other[key]['answer']='no';other[key]['reason']='Synthetic team-specific concern'
        counts,disagreements,ratings=r.summarize(blank,{'one':complete,'two':other})
        self.assertEqual(len(disagreements),1)
        self.assertEqual(disagreements[0]['view_id'],first)
        self.assertEqual(disagreements[0]['team_id'],other[key]['team_id'])
        self.assertEqual(next(x for x in counts if x['item_id']=='R2')['team_views'],6)
        self.assertEqual(len({x['view_id'] for x in ratings}),6)
        self.assertEqual(len(ratings),12)

    def test_frozen_instrument_digest_survives_checkout_newline_conversion(self):
        expected=r.instrument_digest()
        path=self.root/'instrument.json'
        path.write_bytes(r.INSTRUMENT_PATH.read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))
        with patch.object(r,'INSTRUMENT_PATH',path):
            self.assertEqual(r.instrument_digest(),expected)


class EndpointRejections(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.input=self.root/'corners.csv';self.run=self.root/'run'
        write_rows(self.input,make_league('same',seed=3))
        result=subprocess.run([sys.executable,'-B','-m','src.analysis','--input',str(self.input),
             '--output',str(self.run),'--bootstrap','10','--seed','123'],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def meta(self,change):
        path=self.run/'analysis_manifest.json';m=json.loads(path.read_text());change(m);path.write_text(json.dumps(m))

    def edit_csv(self,change,rehash=True):
        path=self.run/'evaluation/evaluation_differences.csv'
        with path.open() as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
        rows=change(rows)
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
        if rehash:self.meta(lambda m:m['outputs_sha256'].update({'evaluation/evaluation_differences.csv':sha256(path)}))

    def test_positive_recovery(self):
        rows,draws,seed=e.recover(self.input,self.run)
        self.assertEqual((len(rows),draws,seed),(4,10,123))

    def test_unavailable_targets_and_disabled_bootstrap_are_explicit(self):
        # Build a separate synthetic run with unavailable delivery validation.
        from src.analysis.summary import load_corners, chronological_splits
        rows=make_league('same',seed=3)
        write_rows(self.input,rows)
        typed=load_corners(self.input)
        validation={x['match_id'] for x in chronological_splits(typed) if x['split']=='validation'}
        rows=[dict(x,delivery_category='unknown') if x['match_id'] in validation else x for x in rows]
        write_rows(self.input,rows)
        output=self.root/'unknown'
        run=subprocess.run([sys.executable,'-B','-m','src.analysis','--input',str(self.input),
             '--output',str(output),'--bootstrap','0','--seed','123'],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(run.returncode,0,run.stderr)
        recovered,draws,_=e.recover(self.input,output)
        self.assertEqual((len(recovered),draws),(4,0))
        self.assertTrue(all(x['interval_status']=='unavailable' for x in recovered))
        self.assertTrue(all(x['status']=='unavailable' for x in recovered if x['target']=='delivery'))
        self.assertTrue(all(x['status']=='available' for x in recovered if x['target']=='shot'))

    def test_wrong_input_hash(self):
        self.input.write_bytes(self.input.read_bytes()+b'\n')
        with self.assertRaises(AnalysisError):e.recover(self.input,self.run)

    def test_wrong_artifact_hash(self):
        self.edit_csv(lambda rows:rows,rehash=False)
        # Guarantee different bytes even where platform newline defaults agree.
        path=self.run/'evaluation/evaluation_differences.csv';path.write_bytes(path.read_bytes()+b'\n')
        with self.assertRaises(AnalysisError):e.recover(self.input,self.run)

    def test_missing_duplicate_and_altered_statistics_even_with_updated_receipts(self):
        path=self.run/'evaluation/evaluation_differences.csv';original=path.read_bytes()
        for change in [lambda rows:[],lambda rows:rows+[rows[0]],
                       lambda rows:[dict(x,difference='999') if i==0 else x for i,x in enumerate(rows)],
                       lambda rows:[dict(x,ci_high='999') if i==0 else x for i,x in enumerate(rows)]]:
            path.write_bytes(original);self.edit_csv(change)
            with self.assertRaises(AnalysisError):e.recover(self.input,self.run)

    def test_missing_settings_status_code_and_hash_receipts_rejected(self):
        path=self.run/'analysis_manifest.json';original=path.read_text()
        changes=[lambda m:m.pop('seed'),lambda m:m.pop('bootstrap_draws'),
                 lambda m:m.update(status='failed'),lambda m:m.pop('evaluation_protocol'),
                 lambda m:m['analysis_code_sha256'].update({'evaluation.py':'bad'}),
                 lambda m:m['evaluation'].update(alpha=987654),
                 lambda m:m['outputs_sha256'].pop('evaluation/evaluation_differences.csv')]
        for change in changes:
            path.write_text(original);self.meta(change)
            with self.assertRaises(AnalysisError):e.recover(self.input,self.run)


if __name__=='__main__':unittest.main()
