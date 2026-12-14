"""Re-apply custom patches changed since a resumed CI build tree was made.

CI debugging aid: reverse-applies the old version of each changed patch in
patches/custom (as of BASE_SHA) and applies the checked-out version, so a
restored build tree recompiles only what changed.
"""
import subprocess
import sys

from . import ROOT_DIR


def _apply(patch, reverse):
    cmd = ['git', 'apply', '--ignore-whitespace', '--whitespace=nowarn', '-p1',
           '--directory=build/src']
    if reverse:
        cmd.append('-R')
    subprocess.run(cmd + ['-'], cwd=ROOT_DIR, input=patch, check=True)


def main(base):
    diff = subprocess.run(['git', 'diff', '--name-only', base, 'HEAD', '--', 'patches/custom'],
                          cwd=ROOT_DIR, check=True, capture_output=True, text=True)
    changed = sorted(diff.stdout.split())
    print('changed patches:', changed)
    for path in reversed(changed):
        old = subprocess.run(['git', 'show', f'{base}:{path}'], cwd=ROOT_DIR, capture_output=True)
        if old.returncode == 0:
            print('reverse', path)
            _apply(old.stdout, True)
    for path in changed:
        if (ROOT_DIR / path).exists():
            print('apply', path)
            _apply((ROOT_DIR / path).read_bytes(), False)


if __name__ == '__main__':
    main(sys.argv[1])
