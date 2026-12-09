"""Hardware exports preserve sample counts and reject unvalidated evidence."""
import contextlib
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from experiments.hardware_assets import build


class AssetTests(unittest.TestCase):
    def test_reject_failed_validation(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            session=Path('results/session')
            session.mkdir(parents=True)
            (session/'validation.json').write_text('{"passed":false}',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'validation failed'):
                build(session)

    def test_export_keeps_sample_count_and_panel_schema(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
            session=Path('results/session')
            session.mkdir(parents=True)
            (session/'validation.json').write_text('{"passed":true,"runs_read":3}',encoding='utf-8')
            rows=[dict(dataset='har',alpha=.5,method='fedavg',variant='cenfl',metric=m,mean=v,std=.01,n=3)
                  for m,v in [('accuracy',.9),('macro_f1',.89),('total_bytes',1048576),('wall_seconds',20)]]
            with (session/'summary.csv').open('w',newline='',encoding='utf-8') as handle:
                writer=csv.DictWriter(handle,fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            try:
                import matplotlib.pyplot as plt
            except ImportError:
                self.skipTest('optional matplotlib unavailable')
            with mock.patch.object(plt.Figure,'savefig'):
                build(session)
            text=(session/'table.tex').read_text(encoding='utf-8')
            self.assertIn('fedavg & CenFL & 3 & 90.00',text)
            with (session/'dashboard/summary.csv').open(encoding='utf-8') as handle:
                exported=list(csv.DictReader(handle))
            self.assertEqual(exported[0]['metric'],'test_accuracy')
            self.assertEqual(exported[0]['paradigm'],'cenfl')
            self.assertEqual(exported[0]['policy'],'')


if __name__=='__main__':
    unittest.main()
