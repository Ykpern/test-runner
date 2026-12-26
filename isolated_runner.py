import subprocess, sys, json
from pathlib import Path

def run_tests(root, timeout=10):
    results = []
    for path in sorted(Path(root).resolve().rglob('test_*.py')):
        try:
            proc = subprocess.run([sys.executable, str(path)], cwd=path.parent, capture_output=True, text=True, timeout=timeout)
            results.append({'name': path.name, 'passed': proc.returncode == 0, 'output': proc.stdout + proc.stderr})
        except subprocess.TimeoutExpired:
            results.append({'name': path.name, 'passed': False, 'output': 'timeout'})
    return results
if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('root', nargs='?', default='sample')
    a = p.parse_args()
    print(json.dumps(run_tests(a.root), indent=2))
