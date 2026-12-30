"""Run S1 with only the Python standard library."""
from pathlib import Path
import difflib
import subprocess
import sys

if sys.version_info < (3, 10):
    raise SystemExit('Use Python 3.10 or newer.')
base = Path(__file__).resolve().parent
for key in ('examples', 'finite_check', 'recompute'):
    result = subprocess.run([sys.executable, '-I', '-B', key + '.py'],
                            cwd=base, stdout=subprocess.PIPE, check=True)
    observed = result.stdout.decode('ascii').splitlines(keepends=False)
    expected = (base / 'expected' / (key + '.txt')).read_text(encoding='ascii').splitlines()
    if observed != expected:
        print('\n'.join(difflib.unified_diff(expected, observed, 'expected', 'observed', lineterm='')))
        raise SystemExit('Mismatch in ' + key)
    print(f'{key}.py passed ({len(observed)} lines)')
    if key == 'recompute':
        for line in observed:
            if line.startswith(('a ', 'E N ', 'Truncated calculation')):
                print(line)
print('All three numerical checks matched their reference outputs.')
