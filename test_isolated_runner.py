from isolated_runner import run_tests
from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory() as d:
    p = Path(d)
    (p / 'test_ok.py').write_text('assert True')
    (p / 'test_bad.py').write_text('assert False')
    r = run_tests(p)
    assert [x['passed'] for x in r] == [False, True]
print('Test runner tests passed')
