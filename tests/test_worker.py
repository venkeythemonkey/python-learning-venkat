"""Test the Python portion of the dedicated browser worker on native CPython."""
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from validate import load_course

source=(ROOT/'site/worker.js').read_text(encoding='utf8').split('String.raw`',1)[1].split('`;',1)[0]
source=source.replace('json.dumps([run_case','result=json.dumps([run_case')

def run(source_code,inputs,**custom):
    env={'payload':json.dumps(dict(source=source_code,samples=inputs,**custom))}
    exec(source,env)
    return json.loads(env['result'])

class WorkerTests(unittest.TestCase):
    def test_references(self):
        for x in load_course()['exercises']:
            with self.subTest(x['id']):
                results=run(x['solution'],[c['input'] for c in x['cases']])
                for result,case in zip(results,x['cases'],strict=True):
                    self.assertFalse(result['failed'],result['err'])
                    self.assertEqual(result['out'],case['out'])

    def test_custom(self):
        result=run("import pathlib; print(input(),pathlib.Path('input.txt').read_text())",['1'],stdin='custom',file='virtual')
        self.assertEqual(result[0]['out'],'custom virtual')

    def test_wrong(self):
        self.assertNotEqual(run('print(1)',['2'])[0]['out'],'2')
        self.assertIn('ZeroDivisionError',run('print(1/0)',['0'])[0]['err'])
        self.assertTrue(run('print("x"*70000)',['0'])[0]['failed'])
