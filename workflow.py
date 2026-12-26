"""Generate a trusted synthetic test suite, run each case as an isolated subprocess, and produce a summary of passed, failed and timeout results."""
from pathlib import Path
from tempfile import TemporaryDirectory
from app import run_tests

def run(data):
    with TemporaryDirectory() as d:
        for i, case in enumerate(data['cases']):
            if case not in ('pass', 'fail', 'slow'):
                raise ValueError('Unknown test case')
            script = {'pass': 'assert 2+2==4', 'fail': 'assert False', 'slow': 'import time; time.sleep(2)'}[case]
            (Path(d) / f'test_{i}.py').write_text(script)
        rows = run_tests(d, timeout=data.get('timeout', 1))
        return {'results': rows, 'passed': sum((r['passed'] for r in rows)), 'failed': sum((not r['passed'] for r in rows)), 'timeouts': sum((r['output'] == 'timeout' for r in rows))}
